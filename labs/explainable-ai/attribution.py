"""Attribution methods for fixed predicted logits and a shared zero reference."""
import math
import numpy as np
import torch
from torch.nn import functional as F

GROUPS=8
def group_masks():
    masks=torch.zeros(GROUPS,1,28,28)
    for i in range(GROUPS):
        r,c=divmod(i,4)
        masks[i,0,r*14:(r+1)*14,c*7:(c+1)*7]=1
    return masks

def group_scores(attr):
    return (attr[:,None]*group_masks()[None]).sum((2,3,4))

def integrated_gradients(model,x,target,steps=32):
    if steps<1:raise ValueError("steps must be positive")
    total=torch.zeros_like(x)
    for i in range(steps+1):
        z=(x*(i/steps)).detach().requires_grad_(True)
        score=model(z).gather(1,target[:,None]).sum()
        grad=torch.autograd.grad(score,z)[0]
        total+=grad*(.5 if i in (0,steps) else 1.)
    return x*total/steps

def grad_cam(model,x,target,layer):
    saved=[]
    hook=layer.register_forward_hook(lambda m,a,b:saved.append(b))
    try:
        z=model(x.detach().requires_grad_(True))
        act=saved[0]
        g=torch.autograd.grad(z.gather(1,target[:,None]).sum(),act)[0]
        cam=(g.mean((2,3),keepdim=True)*act).sum(1,keepdim=True).relu()
        return F.interpolate(cam,size=x.shape[-2:],mode="bilinear",align_corners=False).detach()
    finally:hook.remove()

@torch.inference_mode()
def exact_group_shapley(model,x,target):
    # Value function v(S) = target logit with only coalition S retained.
    masks=group_masks()
    ids=torch.arange(2**GROUPS)
    bits=((ids[:,None]>>torch.arange(GROUPS))&1).float()
    coalition=torch.einsum("sg,gchw->schw",bits,masks)
    results=[]
    for image,label in zip(x,target):
        v=torch.cat([model(image[None]*m)[:,int(label)] for m in coalition.split(64)]).double()
        phi=torch.zeros(GROUPS,dtype=torch.float64)
        for j in range(GROUPS):
            for s in range(2**GROUPS):
                if s&(1<<j):continue
                k=s.bit_count()
                w=1/(GROUPS*math.comb(GROUPS-1,k))
                phi[j]+=w*(v[s|(1<<j)]-v[s])
        results.append(phi)
    return torch.stack(results)

@torch.inference_mode()
def deletion(model,x,target,rank):
    masks=group_masks()
    keep=torch.ones_like(x);values=[]
    for i in range(GROUPS+1):
        values.append(model(x*keep).gather(1,target[:,None]).squeeze(1).double())
        if i<GROUPS:keep=keep-masks[rank[:,i]]
    return torch.stack(values,1).numpy()

def deletion_metrics(curve):
    drop=curve[:,0,None]-curve
    # Area of logit drop, integrating over the fraction of regions removed.
    return dict(drop_first=float(drop[:,1].mean()),drop_half=float(drop[:,GROUPS//2].mean()),drop_auc=float(np.trapz(drop,dx=1/GROUPS,axis=1).mean()))
