"""Limited, redacted scan of tracked files in a Git checkout, not history."""
import argparse,json,re,subprocess
from pathlib import Path

RULES={
    "private-key":re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----"),
    "github-token":re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{60,})\b"),
    "openai-style-key":re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b"),
    "aws-access-id":re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "jwt-like":re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{20,}\b"),
    "slack-token":re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
}
MAX_BYTES=5*1024*1024
def scan(root):
    root=Path(root).resolve()
    names=subprocess.check_output(["git","-C",str(root),"ls-files","-z"]).decode("utf-8",errors="surrogateescape").split("\0")
    head=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    report={"revision":head,"tracked":0,"text_scanned":0,"skipped_binary":0,"skipped_large":0,"skipped_nonregular":0,"findings":[]}
    for name in filter(None,names):
        report["tracked"]+=1
        p=root/name
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root):
            report["skipped_nonregular"]+=1;continue
        if p.stat().st_size>MAX_BYTES:
            report["skipped_large"]+=1;continue
        raw=p.read_bytes()
        if b"\0" in raw:
            report["skipped_binary"]+=1;continue
        try:s=raw.decode("utf-8")
        except UnicodeDecodeError:report["skipped_binary"]+=1;continue
        report["text_scanned"]+=1
        for number,line in enumerate(s.splitlines(),1):
            for rule,pattern in RULES.items():
                if pattern.search(line):
                    report["findings"].append({"path":name,"line":number,"rule":rule})
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");p.add_argument("--output",required=True);a=p.parse_args()
    r=scan(a.root)
    Path(a.output).write_text(json.dumps(r,ensure_ascii=True,indent=2)+"\n")
    print(json.dumps(r,ensure_ascii=True))
    raise SystemExit(bool(r["findings"]))
