"""Export reviewed source-only project bundles from a committed Git revision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

PROJECTS = {
    "lora-sentiment": [
        "labs/lora-sentiment/README.md",
        "labs/lora-sentiment/experiment.py",
        "labs/lora-sentiment/optimize.py",
        "labs/lora-sentiment/external_eval.py",
        "labs/lora-sentiment/test_split.py",
        "labs/lora-sentiment/test_optimize.py",
        "labs/lora-sentiment/test_external.py",
        "labs/lora-sentiment/reports/lora-20261212.json",
        "labs/lora-sentiment/reports/lora-optimization-20261212.json",
        "labs/lora-sentiment/reports/lora-external-imdb-20261212.json"
    ],
    "advanced-rag": [
        "labs/advanced-rag/README.md",
        "labs/advanced-rag/experiment.py",
        "labs/advanced-rag/core.py",
        "labs/advanced-rag/test_core.py",
        "labs/advanced-rag/lexical.mjs",
        "labs/advanced-rag/reports/scifact-retrieval-20261212.json",
        "labs/document-assistant/prepare-scifact.py",
        "labs/document-assistant/engine.mjs",
        "labs/document-assistant/benchmark-core.mjs",
        "labs/document-assistant/reports/scifact-bm25-20261211.json"
    ]
}

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def export(root, revision, project, output):
    sha = git(root, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
    files = {}
    for path in PROJECTS[project]:
        mode = git(root, "ls-tree", sha, "--", path).decode().split()
        if not mode or mode[0] not in ("100644", "100755"):
            raise ValueError("Expected regular tracked file: " + path)
        files[path] = git(root, "show", sha + ":" + path)
    if project == "lora-sentiment":
        title = "LoRA sentiment adaptation"
        deps = "transformers==4.57.1\npeft==0.17.1\npyarrow==20.0.0\nscikit-learn==1.6.1\nrequests==2.32.5\n"
        commands = "cd labs/lora-sentiment\npython test_split.py\npython test_optimize.py\npython test_external.py\npython optimize.py"
        notes = "The frozen external IMDb evaluation requires access to the original unexpired adapter artifact; see the lab README. No model weights or datasets are included."
    else:
        title = "SciFact hybrid retrieval benchmark"
        deps = "sentence-transformers==5.1.2\ntransformers==4.57.1\n"
        commands = "python labs/advanced-rag/test_core.py\npython labs/document-assistant/prepare-scifact.py scifact\nnode labs/advanced-rag/lexical.mjs scifact lexical.json\npython labs/advanced-rag/experiment.py scifact lexical.json report.json --dense-revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 --cross-revision 81d1926f67cb8eee2c2be17ca9f793c7c3bd20cc"
        notes = "Node.js 22 is required. The historical lexical baseline and its implementation are included. This is a retrieval benchmark, not answer-generation validation."
    origin = "https://github.com/sayenooo/sayenooo.github.io"
    files["requirements.txt"] = deps.encode()
    files["README.md"] = (f"# {title}\n\n"
        f"Source-only export of the AI-assisted research lab at [{sha}]({origin}/tree/{sha}). "
        f"See [full protocol and historical evidence](labs/{project}/README.md).\n\n"
        "## Reproduce\n\nPython 3.12; CPU environment. Network access is required for model and dataset downloads. "
        "Review dataset/model terms before use.\n\n"
        "```bash\npython -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu\n"
        "python -m pip install -r requirements.txt\n" + commands + "\n```\n\n"
        + notes + "\n\nHistorical receipts and CI links refer to the original repository, not a fresh run of this bundle. "
        "Review licensing before redistribution. No production claim.\n").encode()
    files[".gitignore"] = b".venv/\n__pycache__/\nartifacts*/\nexternal-source/\nexternal-results/\nscifact/\nlexical.json\nreport.json\n.env\n"
    manifest = {"project": project, "source_repository": origin, "source_commit": sha,
                "sha256": {p: hashlib.sha256(b).hexdigest() for p,b in sorted(files.items())}}
    files["SOURCE_MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    output.mkdir(parents=True, exist_ok=True)
    target = output / (project + "-" + sha[:12] + ".zip")
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None or set(z.namelist()) != set(files):
            raise RuntimeError("Archive integrity check failed")
        for path, digest in manifest["sha256"].items():
            if hashlib.sha256(z.read(path)).hexdigest() != digest:
                raise RuntimeError("Hash mismatch: " + path)
    print(target)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--revision", default="HEAD")
    p.add_argument("--project", choices=[*PROJECTS, "all"], default="all")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    for project in PROJECTS if a.project == "all" else [a.project]:
        export(a.root, a.revision, project, a.output)

if __name__ == "__main__":
    main()
