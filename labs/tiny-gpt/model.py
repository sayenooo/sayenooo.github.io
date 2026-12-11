import math
import torch
from torch import nn
VOCAB, CONTEXT = 256, 64

def encode(text): return list(text.encode("utf-8"))
def decode(ids): return bytes(ids).decode("utf-8", errors="replace")

class Attention(nn.Module):
    def __init__(self, width=64, heads=4):
        super().__init__()
        assert width % heads == 0
        self.heads, self.dim = heads, width // heads
        self.qkv, self.proj = nn.Linear(width, 3*width), nn.Linear(width, width)
        self.register_buffer("mask", torch.ones(CONTEXT, CONTEXT, dtype=torch.bool).tril())
    def forward(self, x):
        b,t,w = x.shape
        q,k,v = self.qkv(x).reshape(b,t,3,self.heads,self.dim).permute(2,0,3,1,4)
        a = (q @ k.transpose(-1,-2) / math.sqrt(self.dim)).masked_fill(~self.mask[:t,:t], float("-inf")).softmax(-1)
        return self.proj((a @ v).transpose(1,2).reshape(b,t,w))

class Block(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.n1,self.n2 = nn.LayerNorm(width),nn.LayerNorm(width)
        self.attn = Attention(width)
        self.mlp = nn.Sequential(nn.Linear(width,4*width),nn.GELU(),nn.Linear(4*width,width))
    def forward(self,x):
        x = x + self.attn(self.n1(x))
        return x + self.mlp(self.n2(x))

class GPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.token,self.pos = nn.Embedding(VOCAB,64),nn.Embedding(CONTEXT,64)
        self.blocks = nn.Sequential(Block(64),Block(64))
        self.norm,self.head = nn.LayerNorm(64),nn.Linear(64,VOCAB,bias=False)
        self.head.weight = self.token.weight
    def forward(self,ids):
        if ids.ndim != 2 or not 1 <= ids.shape[1] <= CONTEXT: raise ValueError("invalid sequence")
        return self.head(self.norm(self.blocks(self.token(ids)+self.pos(torch.arange(ids.shape[1],device=ids.device)))))

@torch.no_grad()
def generate(model,prompt,new_bytes=160,temperature=.8,top_k=20,seed=123):
    if not prompt or not 1<=top_k<=VOCAB or temperature<=0: raise ValueError("invalid sampling")
    model.eval()
    ids=torch.tensor([encode(prompt)])
    rng=torch.Generator().manual_seed(seed)
    for _ in range(new_bytes):
        v,i=torch.topk(model(ids[:,-CONTEXT:])[:,-1]/temperature,top_k)
        ids=torch.cat([ids,i.gather(1,torch.multinomial(v.softmax(-1),1,generator=rng))],1)
    return decode(ids[0].tolist())
