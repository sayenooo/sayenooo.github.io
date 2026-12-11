"""Reproducible synthetic associative recall; train/validation/test contexts disjoint."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import torch
from torch.nn import functional as F
from model import Decoder, N_KEYS, N_VALUES, PAIRS

def make_splits(sizes=(8192, 1024, 2048), seed=20261212):
    rng = random.Random(seed)
    seen = set()
    splits = []
    for size in sizes:
        x, y = [], []
        while len(x) < size:
            keys = rng.sample(range(N_KEYS), PAIRS)
            vals = [rng.randrange(N_VALUES) for _ in keys]
            # Group by unordered mapping, not query or ordering: no context mapping crosses splits.
            mapping = tuple(sorted(zip(keys, vals)))
            if mapping in seen:
                continue
            seen.add(mapping)
            query = rng.randrange(PAIRS)
            tokens = [tok for k, v in zip(keys, vals) for tok in (k, N_KEYS + v)]
            x.append(tokens + [keys[query]])
            y.append(vals[query])
        splits.append((torch.tensor(x), torch.tensor(y)))
    return splits

def fingerprint(split):
    return hashlib.sha256(json.dumps([t.tolist() for t in split], separators=(",", ":")).encode()).hexdigest()

@torch.no_grad()
def evaluate(model, x, y):
    model.eval()
    logits = torch.cat([model(z)[:, -1, :] for z in x.split(256)])
    return {"accuracy": float((logits.argmax(1) == y).double().mean()),
            "cross_entropy": float(F.cross_entropy(logits, y))}

def run(output, epochs=16):
    torch.manual_seed(42)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    train, val, test = make_splits()
    x, y = train
    model = Decoder()
    optimizer = torch.optim.AdamW(model.parameters(), lr=.002, weight_decay=.01)
    rng = torch.Generator().manual_seed(43)
    history, best, best_state = [], float("inf"), None
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.
        for indices in torch.randperm(len(y), generator=rng).split(128):
            optimizer.zero_grad()
            loss = F.cross_entropy(model(x[indices])[:, -1, :], y[indices])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
            optimizer.step()
            total += float(loss.detach()) * len(indices)
        metrics = evaluate(model, *val)
        history.append({"epoch": epoch, "train_loss": total / len(y), **metrics})
        print(json.dumps(history[-1]), flush=True)
        if metrics["cross_entropy"] < best:
            best = metrics["cross_entropy"]
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            best_epoch = epoch
    model.load_state_dict(best_state)
    tx, ty = test
    # Train-only query-key conditional frequency baseline, Laplace smoothed.
    counts = torch.ones(N_KEYS, N_VALUES)
    for key, target in zip(x[:, -1], y):
        counts[key, target] += 1
    logp = (counts / counts.sum(1, keepdim=True)).log()[tx[:, -1]]
    baseline = {"accuracy": float((logp.argmax(1) == ty).double().mean()),
                "cross_entropy": float(F.nll_loss(logp, ty))}
    # Counterfactual: alter context values by a fixed nonzero cyclic offset, query unchanged.
    # Accuracy on transformed target measures contextual dependence, not external generalization.
    shifted = tx.clone()
    shifted[:, 1:-1:2] = N_KEYS + (shifted[:, 1:-1:2] - N_KEYS + 1) % N_VALUES
    shifted_y = (ty + 1) % N_VALUES
    result = {"scope": "synthetic query-answer task, not natural-language pretraining",
              "torch": torch.__version__, "seed": 42, "data_seed": 20261212,
              "split_sizes": [len(a[1]) for a in (train, val, test)],
              "split_sha256": [fingerprint(a) for a in (train, val, test)],
              "parameters": sum(p.numel() for p in model.parameters()),
              "epochs": epochs, "selected_epoch": best_epoch, "selection": "minimum validation cross entropy",
              "uniform_accuracy_expectation": 1 / N_VALUES,
              "query_frequency_baseline": baseline, "decoder_test": evaluate(model, tx, ty),
              "counterfactual_value_shift": evaluate(model, shifted, shifted_y),
              "history": history}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    torch.save(best_state, output / "decoder.pt")
    (output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k!="history"}), flush=True)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", default="artifacts")
    p.add_argument("--epochs", type=int, default=16)
    args = p.parse_args()
    if not 1 <= args.epochs <= 100:
        p.error("epochs must be in 1..100")
    run(args.output, args.epochs)
