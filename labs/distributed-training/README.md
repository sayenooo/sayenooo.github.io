# Distributed training — PyTorch DDP numerical parity

developed using AI tools ML systems experiment. Compare single-process training and actual two-process CPU Gloo DistributedDataParallel with equal global batch 64 (local 32 per rank), identical initialization, SGD momentum, deterministic synthetic classification data, four epochs. 1,024 train and 256 held-out samples, no GPU requirement. DistributedSampler shuffles with fixed seed and epoch, exact rank partition interleaving must reproduce single-process sample order. Loss is reduced by sample count. Require exact final parameter agreement between ranks and tolerance 1e-5 for parameters and epoch loss against the one-process baseline. Three unit tests plus actual distributed assertions.

Measure training-loop time (excludes process launch and rendezvous), but two ranks use two CPU threads in total versus one for single process; this is not a fair speed scaling study. No multi-node, NCCL, GPU, FSDP or large-model capability claim. Initial and repeat runs completed.

```bash
pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6
python labs/distributed-training/test_ddp.py
python labs/distributed-training/experiment.py --out artifacts
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/distributed-training.yml).

## Initial CI failure

[Run 48844786010](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48844786010): all three unit tests passed and both Gloo ranks connected, but all_gather_object failed because PyTorch's deserialization calls tensor.numpy() and NumPy was missing. Pin NumPy 2.2.6 in CI and reproduction instructions; no parity tolerance or training protocol changed. Re-run completed successfully; see below.

## Verified parity

[CI 48845260291](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48845260291) · [receipt](reports/ddp-20261212.json). Three unit tests passed; exact rank state equality and sampler coverage; maximum parameter difference 2.3842e-7, epoch loss difference 6.9849e-9 (both below 1e-5). Both test accuracies 92.1875% on 256 synthetic examples. Training loop 27.75 ms single vs 65.82 ms two ranks: no speedup, unequal total CPU threads and excludes launch; no GPU scaling claim.
