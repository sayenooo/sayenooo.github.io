import torch
from torch import nn
from torch.nn import functional as F

def conv(a,b):
    return nn.Sequential(nn.Conv2d(a,b,3,padding=1),nn.ReLU(),nn.Conv2d(b,b,3,padding=1),nn.ReLU())

class Detector(nn.Module):
    """Four cell detector with dense binary mask head; optional skip features."""
    def __init__(self,skip=False):
        super().__init__()
        self.skip=skip
        self.enc1=conv(1,12); self.enc2=conv(12,24);self.enc3=conv(24,32)
        self.det=nn.Sequential(nn.Conv2d(32,32,3,padding=1),nn.ReLU(),nn.AdaptiveAvgPool2d((2,2)),nn.Conv2d(32,15,1))
        self.dec2=conv(32+(24 if skip else 0),24)
        self.dec1=conv(24+(12 if skip else 0),12)
        self.seg=nn.Conv2d(12,1,1)
    def forward(self,x):
        a=self.enc1(x);b=self.enc2(F.max_pool2d(a,2));c=self.enc3(F.max_pool2d(b,2))
        d=self.det(c).permute(0,2,3,1).reshape(len(x),4,15)
        u=F.interpolate(c,scale_factor=2,mode="nearest")
        u=self.dec2(torch.cat([u,b],1) if self.skip else u)
        u=F.interpolate(u,scale_factor=2,mode="nearest")
        u=self.dec1(torch.cat([u,a],1) if self.skip else u)
        return d[...,0],d[...,1:11],d[...,11:].sigmoid(),self.seg(u)

def loss(outputs,mask,obj,cls,box):
    o,c,b,s=outputs
    active=obj.bool()
    return (F.binary_cross_entropy_with_logits(o,obj)+F.cross_entropy(c[active],cls[active])
        +5*F.smooth_l1_loss(b[active],box[active])+F.binary_cross_entropy_with_logits(s,mask))
