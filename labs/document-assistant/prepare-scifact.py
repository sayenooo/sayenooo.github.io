"""Download the official BEIR SciFact archive and verify its published checksum."""
import argparse, hashlib, json, pathlib, tempfile, urllib.request, zipfile

URL = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
MD5 = "5f7d1de60b170fc8027bb7898e2efca1"
FILES = ("corpus.jsonl", "queries.jsonl", "qrels/test.tsv")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=pathlib.Path)
    p.add_argument("--archive", type=pathlib.Path)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        source = a.archive or pathlib.Path(tmp) / "scifact.zip"
        if not a.archive:
            with urllib.request.urlopen(URL, timeout=90) as response, source.open("wb") as out:
                data = response.read(30_000_001)
                if len(data) > 30_000_000:
                    raise ValueError("Archive exceeds limit")
                out.write(data)
        data = source.read_bytes()
        if hashlib.md5(data).hexdigest() != MD5:
            raise ValueError("Published MD5 does not match")
        a.output.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(source) as z:
            for name in FILES:
                member = z.getinfo("scifact/" + name)
                if member.file_size > 80_000_000:
                    raise ValueError("Unexpected member size")
                target = a.output / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(member))
        meta = {"url": URL, "published_md5": MD5, "archive_sha256": hashlib.sha256(data).hexdigest(), "files": {n: hashlib.sha256((a.output/n).read_bytes()).hexdigest() for n in FILES}}
        (a.output/"provenance.json").write_text(json.dumps(meta, indent=2)+"\n", encoding="utf8")
        print(json.dumps(meta, indent=2))

if __name__ == "__main__":
    main()
