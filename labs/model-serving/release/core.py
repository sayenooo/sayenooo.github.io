"""Deterministic quality gate and in-process release routing."""
import hashlib
import math
import numpy as np

LIMITS=dict(max_accuracy_loss=.005,max_macro_f1_loss=.005,min_agreement=.99,min_size_reduction=.5)

def gate(stable,candidate,agreement,size_reduction):
    values=[stable["accuracy"],stable["macro_f1"],candidate["accuracy"],candidate["macro_f1"],agreement,size_reduction]
    if not all(math.isfinite(v) and 0<=v<=1 for v in values):
        raise ValueError("invalid gate metrics")
    checks=dict(accuracy=stable["accuracy"]-candidate["accuracy"]<=LIMITS["max_accuracy_loss"],
                macro_f1=stable["macro_f1"]-candidate["macro_f1"]<=LIMITS["max_macro_f1_loss"],
                agreement=agreement>=LIMITS["min_agreement"],
                size=size_reduction>=LIMITS["min_size_reduction"])
    return dict(passed=all(checks.values()),checks=checks)

def bucket(request_id):
    return int.from_bytes(hashlib.sha256(request_id.encode("ascii")).digest()[:8],"big")%100

class Router:
    def __init__(self,stable,candidate):
        self.stable=stable;self.candidate=candidate
        self.percent=0;self.shadow=False
        self.stats=dict(stable=0,candidate=0,shadow=0,shadow_mismatch=0,shadow_error=0,fallback=0,rollback=0)
    def release(self,decision,percent=20):
        if decision.get("passed") is not True or not 0<=percent<=100 or type(percent) is not int:
            raise ValueError("release denied")
        self.percent=percent
    def rollback(self):
        self.percent=0;self.shadow=False;self.stats["rollback"]+=1
    @staticmethod
    def predict(fn,x):
        z=np.asarray(fn(x))
        if z.shape!=(1,10) or not np.isfinite(z).all():raise ValueError("invalid output")
        return int(z.argmax(1)[0])
    def route(self,request_id,x):
        if bucket(request_id)<self.percent:
            try:
                y=self.predict(self.candidate,x)
                self.stats["candidate"]+=1
                return dict(version="int8",class_id=y)
            except Exception:
                # One candidate inference failure disables candidate routing in this process.
                self.stats["fallback"]+=1;self.rollback()
        y=self.predict(self.stable,x)
        self.stats["stable"]+=1
        if self.shadow:
            try:
                other=self.predict(self.candidate,x)
                self.stats["shadow"]+=1
                self.stats["shadow_mismatch"]+=int(other!=y)
            except Exception:self.stats["shadow_error"]+=1
        return dict(version="fp32",class_id=y)
