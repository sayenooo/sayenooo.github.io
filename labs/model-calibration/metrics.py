"""Calibration and selective prediction metrics, with fixed bin semantics."""
import numpy as np
from scipy.special import logsumexp
from scipy.optimize import minimize_scalar

def log_prob(logits, temperature=1.):
    z=np.asarray(logits,dtype=np.float64)
    if z.ndim!=2 or len(z)==0 or z.shape[1]<2 or not np.isfinite(z).all():
        raise ValueError("invalid logits")
    if not np.isfinite(temperature) or temperature<=0:
        raise ValueError("invalid temperature")
    z=z/temperature
    return z-logsumexp(z,axis=1,keepdims=True)

def nll(logits,y,temperature=1.):
    lp=log_prob(logits,temperature)
    return float(-lp[np.arange(len(y)),y].mean())

def fit_temperature(logits,y):
    # Bounded scalar optimization in log-temperature, on calibration data only.
    r=minimize_scalar(lambda log_t:nll(logits,y,float(np.exp(log_t))),bounds=(np.log(.05),np.log(20.)),method="bounded",options={"xatol":1e-8})
    if not r.success:raise RuntimeError("temperature fit failed")
    t=float(np.exp(r.x))
    # Identity is a predeclared fallback if the optimizer cannot improve calibration NLL.
    return t if nll(logits,y,t)<=nll(logits,y,1.) else 1.

def confidence(logits,t=1.):
    return np.exp(log_prob(logits,t)).max(1)

def summarize(logits,y,t=1.,bins=15):
    lp=log_prob(logits,t);p=np.exp(lp)
    pred=p.argmax(1);correct=pred==y;conf=p.max(1)
    idx=np.minimum((conf*bins).astype(int),bins-1)
    rows=[];ece=0.
    for i in range(bins):
        chosen=idx==i;count=int(chosen.sum())
        acc=float(correct[chosen].mean()) if count else None
        avg=float(conf[chosen].mean()) if count else None
        if count:ece+=count/len(y)*abs(acc-avg)
        rows.append(dict(lower=i/bins,upper=(i+1)/bins,count=count,accuracy=acc,confidence=avg))
    target=np.eye(p.shape[1])[y]
    return dict(n=len(y),accuracy=float(correct.mean()),mean_confidence=float(conf.mean()),nll=float(-lp[np.arange(len(y)),y].mean()),brier=float(((p-target)**2).sum(1).mean()),ece=float(ece),bins=rows)

def choose_threshold(logits,t,target=.8):
    # Fixed calibration coverage target; ties may yield more accepted examples.
    c=np.sort(confidence(logits,t))[::-1]
    return float(c[max(0,int(np.ceil(target*len(c)))-1)])

def selective(logits,y,t,threshold):
    c=confidence(logits,t);accepted=c>=threshold
    n=int(accepted.sum())
    return dict(threshold=threshold,accepted=n,coverage=n/len(y),risk=float((logits.argmax(1)[accepted]!=y[accepted]).mean()) if n else None)

def corrupt(x,mode,seed=20261212):
    x=np.asarray(x,dtype=np.float32)
    if mode=="clean":return x.copy()
    if mode=="shift":
        out=np.zeros_like(x);out[:,:,:,3:]=x[:,:,:,:-3];return out
    if mode=="dim":return x*.5
    if mode=="noise":
        return np.clip(x+np.random.default_rng(seed).normal(0,.15,x.shape).astype(np.float32),0,1)
    raise ValueError("unknown corruption")
