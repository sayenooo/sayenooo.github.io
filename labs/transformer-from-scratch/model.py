"""Small causal decoder, explicit multi-head attention; query-answer objective."""
import math
import torch
from torch import nn

N_KEYS, N_VALUES, PAIRS = 16, 8, 4
VOCAB = N_KEYS + N_VALUES
SEQ_LEN = 2 * PAIRS + 1

class CausalAttention(nn.Module):
    def __init__(self, width, heads):
        super().__init__()
        if width % heads:
            raise ValueError("width must be divisible by heads")
        self.heads, self.dim = heads, width // heads
        self.qkv = nn.Linear(width, 3 * width)
        self.out = nn.Linear(width, width)
        self.register_buffer("mask", torch.ones(SEQ_LEN, SEQ_LEN, dtype=torch.bool).tril())

    def forward(self, x):
        b, t, w = x.shape
        q, k, v = self.qkv(x).reshape(b, t, 3, self.heads, self.dim).permute(2, 0, 3, 1, 4)
        scores = q @ k.transpose(-1, -2) / math.sqrt(self.dim)
        scores = scores.masked_fill(~self.mask[:t, :t], float("-inf"))
        h = (scores.softmax(dim=-1) @ v).transpose(1, 2).reshape(b, t, w)
        return self.out(h)

class Block(nn.Module):
    def __init__(self, width, heads):
        super().__init__()
        self.n1, self.n2 = nn.LayerNorm(width), nn.LayerNorm(width)
        self.attn = CausalAttention(width, heads)
        self.ff = nn.Sequential(nn.Linear(width, 4 * width), nn.GELU(), nn.Linear(4 * width, width))

    def forward(self, x):
        x = x + self.attn(self.n1(x))
        return x + self.ff(self.n2(x))

class Decoder(nn.Module):
    def __init__(self, width=64, heads=4, layers=2):
        super().__init__()
        self.token = nn.Embedding(VOCAB, width)
        self.position = nn.Embedding(SEQ_LEN, width)
        self.blocks = nn.Sequential(*(Block(width, heads) for _ in range(layers)))
        self.head = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, N_VALUES))

    def forward(self, tokens):
        if tokens.ndim != 2 or not 1 <= tokens.shape[1] <= SEQ_LEN:
            raise ValueError("invalid sequence shape")
        x = self.token(tokens) + self.position(torch.arange(tokens.shape[1], device=tokens.device))
        return self.head(self.blocks(x))
