"""Verify and extract only the two frozen model files from the original CI artifact."""
import hashlib,io,os,zipfile
from pathlib import Path
import requests
ARTIFACT=16555875161
ARCHIVE_SHA="de7c45a227c6b5f4e16555bcf8d38d1b31723fcbe657e60f02440b025e22e623"
MODELS={"model.fp32.onnx":("4c246e7bea7b2719942a9514b2d9385359c8540e559796103e63340278f86ed9",438299),"model.int8.onnx":("3b46155cb8f418960ebc88969902d699691c28184b7e6e683319f5225cba96a4",113460)}
def sha(b):return hashlib.sha256(b).hexdigest()
def retrieve(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    r=requests.get(f"https://api.github.com/repos/sayenooo/sayenooo.github.io/actions/artifacts/{ARTIFACT}/zip",headers={"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Accept":"application/vnd.github+json"},timeout=90)
    r.raise_for_status()
    if len(r.content)>2_000_000 or sha(r.content)!=ARCHIVE_SHA:raise ValueError("archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        for name,(digest,size) in MODELS.items():
            names=[n for n in z.namelist() if n==name or n.endswith("/"+name)]
            if len(names)!=1 or z.getinfo(names[0]).file_size!=size:raise ValueError("unexpected artifact layout")
            b=z.read(names[0])
            if sha(b)!=digest:raise ValueError("model digest mismatch")
            (root/name).write_bytes(b)
