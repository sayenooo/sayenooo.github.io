"""Synthetic scenes built from disjoint real Fashion-MNIST source images."""
import hashlib
import sys
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import TensorDataset
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"computer-vision"))
# Import the existing checksum-verified downloader under a distinct name.
import importlib.util
spec=importlib.util.spec_from_file_location("fashion_source",Path(__file__).resolve().parent.parent/"computer-vision/experiment.py")
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
SIZE=64
CLASSES=source.CLASSES

def scenes(images,labels,indices,n,seed):
    rng=np.random.default_rng(seed)
    pool=rng.permutation(indices)
    if len(pool)<3*n: raise ValueError("insufficient disjoint source images")
    x=np.empty((n,1,64,64),np.float32)
    mask=np.zeros_like(x); obj=np.zeros((n,4),np.float32)
    cls=np.zeros((n,4),np.int64); box=np.zeros((n,4,4),np.float32)
    used=[]; pos=0
    for i in range(n):
        bg=rng.uniform(0,.25,(64,64)).astype(np.float32)
        for _ in range(4):
            a,b=rng.integers(0,60,2);bg[a:a+4,b:b+4]=rng.uniform(.25,.6)
        for cell in rng.choice(4,int(rng.integers(1,4)),replace=False):
            idx=int(pool[pos]);pos+=1;used.append(idx)
            im=images[idx,0].astype(np.float32)/255
            fg=im>32/255
            ys,xs=np.where(fg)
            if not len(xs):raise ValueError("empty source foreground")
            dy,dx=rng.integers(0,5,2)
            cy,cx=divmod(int(cell),2)
            y0,x0=cy*32+dy,cx*32+dx
            roi=bg[y0:y0+28,x0:x0+28]
            roi[fg]=(.15+.85*im[fg])
            mask[i,0,y0:y0+28,x0:x0+28][fg]=1
            obj[i,cell]=1;cls[i,cell]=labels[idx]
            box[i,cell]=[(dx+xs.min())/32,(dy+ys.min())/32,(dx+xs.max()+1)/32,(dy+ys.max()+1)/32]
        x[i,0]=bg
    return TensorDataset(*map(torch.from_numpy,(x,mask,obj,cls,box))),used

def datasets(root):
    x,y,xt,yt,hashes=source.data(root)
    rng=np.random.default_rng(42); p=rng.permutation(len(y))
    train,ti=scenes(x,y,p[:16000],2048,43)
    val,vi=scenes(x,y,p[16000:20000],384,44)
    test,ei=scenes(xt,yt,np.arange(len(yt)),768,45)
    assert not set(ti)&set(vi)
    def digest(a):return hashlib.sha256(np.asarray(a,dtype="<i8").tobytes()).hexdigest()
    return (train,val,test),dict(data_sha256=hashes,source_counts=[len(ti),len(vi),len(ei)],source_index_sha256=[digest(a) for a in (ti,vi,ei)],train_val_source_disjoint=True,test_source="official Fashion-MNIST test")
