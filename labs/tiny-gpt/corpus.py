import hashlib
from pathlib import Path
import urllib.request
REVISION="6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e"
BLOB="7dcb3a2d4cc3b48b6283dd46870bfeb78f88aac9"
SIZE=1115394
URL=f"https://raw.githubusercontent.com/karpathy/char-rnn/{REVISION}/data/tinyshakespeare/input.txt"
def load(path):
    path=Path(path)
    if path.exists(): data=path.read_bytes()
    else:
        with urllib.request.urlopen(URL,timeout=60) as r: data=r.read(SIZE+1)
    if len(data)!=SIZE or hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=BLOB:
        raise ValueError("pinned corpus mismatch")
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    return data
def split(data):
    n=len(data)
    return data[:n*8//10],data[n*8//10:n*9//10],data[n*9//10:]
