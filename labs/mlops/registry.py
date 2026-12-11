"""Single-operator local model registry; activation takes effect on service restart."""
import argparse,json,re,math
from pathlib import Path
from train import atomic
from service import Model

def read(path):return json.loads(Path(path).read_text())
def model_path(root,mid):
    if not isinstance(mid,str) or not re.fullmatch(r"[0-9a-f]{64}",mid):raise ValueError("Invalid model ID")
    return Path(root)/"versions"/mid/"model.json"
def verify(artifact,report):
    model=Model(artifact)
    gate=report["promotion_gate"]
    f=report["validation"]["macro_f1"];b=report["validation_baseline"]["macro_f1"]
    if report["model_id"]!=model.id or gate["passed"] is not True or not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in (f,b)) or f<.8 or f<b+.05:
        raise ValueError("Report does not satisfy local promotion policy")
    return model.id
def register(root,artifact,report):
    mid=verify(artifact,report)
    path=model_path(root,mid)
    if path.exists():
        if read(path)!=artifact or read(path.with_name("report.json"))!=report:raise ValueError("Version already exists with different content")
    else:
        atomic(path.with_name("report.json"),report);atomic(path,artifact)
    return mid
def checked(root,mid):
    p=model_path(root,mid)
    if verify(read(p),read(p.with_name("report.json")))!=mid:raise ValueError("Registry version mismatch")
    return p
def state(root):
    p=Path(root)/"active.json"
    return read(p) if p.exists() else {"active":None,"previous":None}
def activate(root,mid):
    checked(root,mid)
    s=state(root)
    if s["active"]==mid:return s
    new={"active":mid,"previous":s["active"]}
    atomic(Path(root)/"active.json",new)
    return new
def rollback(root):
    previous=state(root)["previous"]
    if previous is None:raise ValueError("No previous model")
    return activate(root,previous)
def resolve(root):
    return checked(root,state(root)["active"])
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",default="registry");sub=p.add_subparsers(dest="action",required=True)
    reg=sub.add_parser("register");reg.add_argument("model");reg.add_argument("report")
    act=sub.add_parser("activate");act.add_argument("model_id")
    sub.add_parser("rollback");sub.add_parser("resolve");sub.add_parser("status")
    a=p.parse_args()
    if a.action=="register":print(register(a.root,read(a.model),read(a.report)))
    elif a.action=="activate":print(json.dumps(activate(a.root,a.model_id)))
    elif a.action=="rollback":print(json.dumps(rollback(a.root)))
    elif a.action=="resolve":print(resolve(a.root))
    else:print(json.dumps(state(a.root)))
