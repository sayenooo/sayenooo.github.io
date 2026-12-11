"""Retrieve only the previously benchmarked FP32 ONNX file; no retraining."""
import hashlib,io,os,zipfile
from pathlib import Path
import requests
from app import MODEL_SHA
ARTIFACT=16555875161
ARCHIVE_SHA="de7c45a227c6b5f4e16555bcf8d38d1b31723fcbe657e60f02440b025e22e623"
def retrieve(out):
    url=f"https://api.github.com/repos/sayenooo/sayenooo.github.io/actions/artifacts/{ARTIFACT}/zip"
    r=requests.get(url,headers={"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Accept":"application/vnd.github+json"},timeout=90)
    r.raise_for_status()
    if len(r.content)>2_000_000 or hashlib.sha256(r.content).hexdigest()!=ARCHIVE_SHA:raise ValueError("archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        names=[n for n in z.namelist() if n=="model.fp32.onnx" or n.endswith("/model.fp32.onnx")]
        if len(names)!=1 or z.getinfo(names[0]).file_size!=438299:raise ValueError("unexpected artifact layout")
        data=z.read(names[0])
    if hashlib.sha256(data).hexdigest()!=MODEL_SHA:raise ValueError("model digest mismatch")
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
if __name__=="__main__":
    import sys
    retrieve(sys.argv[1])
