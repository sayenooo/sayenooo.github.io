"""Offline acceptance of the actual committed source-only exports."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from export_llm_projects import PROJECTS, export, git

ROOT = Path(__file__).resolve().parents[1]

class ExportTest(unittest.TestCase):
    def test_archives(self):
        sha = git(ROOT, "rev-parse", "HEAD").decode().strip()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for project, paths in PROJECTS.items():
                with self.subTest(project=project):
                    for out in (base / "first", base / "second"):
                        export(ROOT, sha, project, out)
                    name = project + "-" + sha[:12] + ".zip"
                    a, b = base / "first" / name, base / "second" / name
                    self.assertEqual(a.read_bytes(), b.read_bytes())
                    with self.assertRaises(FileExistsError):
                        export(ROOT, sha, project, base / "first")
                    dest = base / project
                    with zipfile.ZipFile(a) as z:
                        expected = set(paths) | {"README.md", "requirements.txt", ".gitignore", "SOURCE_MANIFEST.json"}
                        self.assertEqual(set(z.namelist()), expected)
                        self.assertEqual(len(z.namelist()), len(expected))
                        self.assertIsNone(z.testzip())
                        m = json.loads(z.read("SOURCE_MANIFEST.json"))
                        self.assertEqual(m["source_commit"], sha)
                        self.assertEqual(set(m["sha256"]), expected - {"SOURCE_MANIFEST.json"})
                        for path, digest in m["sha256"].items():
                            data = z.read(path)
                            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                            if path in paths:
                                self.assertEqual(data, git(ROOT, "show", sha + ":" + path))
                            if path.endswith(".py"):
                                compile(data, path, "exec")
                            if path.endswith(".json"):
                                json.loads(data)
                        z.extractall(dest)
                    for js in dest.rglob("*.mjs"):
                        subprocess.run(["node", "--check", str(js)], check=True)
                    if project == "advanced-rag":
                        subprocess.run([sys.executable, "labs/advanced-rag/test_core.py"], cwd=dest, check=True)
                        fixture = dest / "fixture"
                        (fixture / "qrels").mkdir(parents=True)
                        (fixture / "corpus.jsonl").write_text('{"_id":"d1","title":"battery","text":"electric vehicle"}\n{"_id":"d2","title":"ocean","text":"marine life"}\n')
                        (fixture / "queries.jsonl").write_text('{"_id":"q1","text":"battery"}\n')
                        (fixture / "qrels/test.tsv").write_text("query-id\tcorpus-id\tscore\nq1\td1\t1\n")
                        subprocess.run(["node", "labs/advanced-rag/lexical.mjs", str(fixture), str(fixture / "rank.json")], cwd=dest, check=True)
                        self.assertEqual(json.loads((fixture / "rank.json").read_text()), {"q1": ["d1"]})

if __name__ == "__main__":
    unittest.main(verbosity=2)
