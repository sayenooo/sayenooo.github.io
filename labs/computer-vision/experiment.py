"""Fashion-MNIST classification: fixed linear baseline and CNN, CPU reproducibility."""
import argparse,gzip,hashlib,json,struct,urllib.request
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader,TensorDataset
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix
from sklearn.model_selection import train_test_split

BASE="https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FILES={"train-images-idx3-ubyte.gz":"8d4fb7e6c68d591d4c3dfef9ec88bf0d","train-labels-idx1-ubyte.gz":"25c81989df183df01b3e8a0aad5dffbe","t10k-images-idx3-ubyte.gz":"bef4ecab320f06d8554ea6380940ec79","t10k-labels-idx1-ubyte.gz":"bb300cfdad3c16e7a12a480ee83cd310"}
CLASSES=["T-shirt/top","Trouser","Pullover","Dress","Coat","Sandal","Shirt","Sneaker","Bag","Ankle boot"]
SEED=42

def read_idx(raw,images):
    head=16 if images else 8
    if len(raw)<head:raise ValueError("Truncated IDX header")
    magic,n=struct.unpack(">II",raw[:8])
    if n<1 or magic!=(2051 if images else 2049):raise ValueError("Invalid IDX")
    if images:
        if struct.unpack(">II",raw[8:16])!=(28,28) or len(raw)!=head+n*784:raise ValueError("Invalid image dimensions")
        return np.frombuffer(raw[head:],dtype=np.uint8).copy().reshape(n,1,28,28)
    if len(raw)!=head+n:raise ValueError("Invalid labels length")
    a=np.frombuffer(raw[head:],dtype=np.uint8).copy()
    if np.any(a>9):raise ValueError("Invalid class")
    return a

def data(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    arrays=[];fingerprints={}
    for name,expected in FILES.items():
        p=root/name
        if p.exists():blob=p.read_bytes()
        else:
            with urllib.request.urlopen(BASE+name,timeout=120) as response:blob=response.read(50_000_001)
        if len(blob)>50_000_000 or hashlib.md5(blob).hexdigest()!=expected:raise ValueError("Dataset checksum failed: "+name)
        if not p.exists():p.write_bytes(blob)
        fingerprints[name]=hashlib.sha256(blob).hexdigest()
        arrays.append(read_idx(gzip.decompress(blob),"images" in name))
    x,y,xt,yt=arrays
    if len(x)!=60000 or len(y)!=60000 or len(xt)!=10000 or len(yt)!=10000:raise ValueError("Unexpected dataset sizes")
    return x,y,xt,yt,fingerprints

class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Conv2d(1,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten(),nn.Linear(32*7*7,64),nn.ReLU(),nn.Linear(64,10))
    def forward(self,x):return self.net(x)

def tensor_set(x,y):
    return TensorDataset(torch.from_numpy(x).float()/255.,torch.from_numpy(y).long())

def evaluate(model,loader):
    model.eval();truth=[];pred=[]
    with torch.inference_mode():
        for x,y in loader:
            truth.extend(y.tolist());pred.extend(model(x).argmax(dim=1).tolist())
    return {"accuracy":float(accuracy_score(truth,pred)),"macro_f1":float(f1_score(truth,pred,average="macro")),"confusion_matrix":confusion_matrix(truth,pred,labels=list(range(10))).tolist()}

def run(root,out,epochs=5):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    x,y,xt,yt,fingerprints=data(root)
    tr,va=train_test_split(np.arange(len(y)),test_size=10000,stratify=y,random_state=SEED)
    assert not set(tr)&set(va)
    split_hash=hashlib.sha256(tr.astype("<i8").tobytes()+va.astype("<i8").tobytes()).hexdigest()
    train=tensor_set(x[tr],y[tr]);val=DataLoader(tensor_set(x[va],y[va]),batch_size=256)
    test=DataLoader(tensor_set(xt,yt),batch_size=256)
    out=Path(out);out.mkdir(parents=True,exist_ok=True);results={}
    for name,make in (("linear",lambda:nn.Sequential(nn.Flatten(),nn.Linear(784,10))),("cnn",CNN)):
        torch.manual_seed(SEED);model=make()
        loader=DataLoader(train,batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(SEED))
        optimizer=torch.optim.Adam(model.parameters(),lr=.001)
        history=[]
        for epoch in range(epochs):
            model.train();loss_sum=0
            for xb,yb in loader:
                optimizer.zero_grad();loss=nn.functional.cross_entropy(model(xb),yb);loss.backward();optimizer.step();loss_sum+=loss.item()*len(yb)
            v=evaluate(model,val)
            history.append({"epoch":epoch+1,"train_loss":loss_sum/len(train),"validation_accuracy":v["accuracy"],"validation_macro_f1":v["macro_f1"]})
            print(name,history[-1],flush=True)
        # Fixed final epoch for both models; no tuning against the official test set.
        path=out/(name+".pt")
        torch.save(model.state_dict(),path)
        results[name]={"parameters":sum(p.numel() for p in model.parameters()),"history":history,"test":evaluate(model,test),"weights_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    report={"dataset":"Fashion-MNIST","classes":CLASSES,"sizes":{"train":len(tr),"validation":len(va),"test":len(yt)},"scope":"Fixed five-epoch CPU classification experiment; official test split; not real-world deployment validation","seed":SEED,"epochs":epochs,"torch":torch.__version__,"data_sha256":fingerprints,"split_sha256":split_hash,"results":results}
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
