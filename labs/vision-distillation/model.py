"""Compact ViT and a controlled teacher/student architecture pair."""
import torch
from torch import nn
from torch.nn import functional as F

class VisionTransformer(nn.Module):
    def __init__(self):
        super().__init__()
        self.patch=nn.Conv2d(1,48,kernel_size=7,stride=7)
        self.cls=nn.Parameter(torch.zeros(1,1,48))
        self.pos=nn.Parameter(torch.zeros(1,17,48))
        nn.init.trunc_normal_(self.pos,std=.02)
        self.blocks=nn.ModuleList([nn.TransformerEncoderLayer(48,4,dim_feedforward=96,dropout=0.,activation="gelu",batch_first=True,norm_first=True) for _ in range(2)])
        self.head=nn.Sequential(nn.LayerNorm(48),nn.Linear(48,10))
    def forward(self,x):
        z=self.patch(x).flatten(2).transpose(1,2)
        z=torch.cat([self.cls.expand(len(x),-1,-1),z],1)+self.pos
        for block in self.blocks:z=block(z)
        return self.head(z[:,0])

class Student(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Conv2d(1,8,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Conv2d(8,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten(),nn.Linear(16*7*7,16),nn.ReLU(),nn.Linear(16,10))
    def forward(self,x):return self.net(x)

def distillation(logits,teacher_logits,y,alpha=.5,temperature=2.):
    ce=F.cross_entropy(logits,y)
    soft=F.kl_div(F.log_softmax(logits/temperature,dim=1),F.softmax(teacher_logits.detach()/temperature,dim=1),reduction="batchmean")
    return (1-alpha)*ce+alpha*temperature**2*soft
