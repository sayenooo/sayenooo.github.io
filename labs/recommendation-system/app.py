"""Local MovieLens cold-start seed-profile recommender. Run only on loopback."""
import argparse, hashlib, io, json, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import numpy as np
from experiment import load_archive, temporal_split, MD5, topk

class SeedRecommender:
    def __init__(self, train, titles):
        users=sorted({r[0] for r in train})
        self.items=sorted({r[1] for r in train})
        self.index={i:j for j,i in enumerate(self.items)}
        self.titles={i:titles.get(i,"Movie "+str(i)) for i in self.items}
        um={u:j for j,u in enumerate(users)}
        liked=np.zeros((len(users),len(self.items)),dtype=float)
        for u,i,r,_ in train:
            liked[um[u],self.index[i]]=r>=4
        self.popularity=liked.sum(axis=0)
        n=np.sqrt(self.popularity)
        denom=n[:,None]*n[None,:]
        self.sim=np.divide(liked.T@liked,denom,out=np.zeros_like(denom),where=denom>0)
        np.fill_diagonal(self.sim,0)
        _,_,vt=np.linalg.svd(liked,full_matrices=False)
        self.factors=vt[:min(32,len(vt)),:]
    def catalog(self,query):
        q=query.strip().casefold()
        matches=[i for i in self.items if q in self.titles[i].casefold()]
        matches.sort(key=lambda i:(-self.popularity[self.index[i]],i))
        return [{"id":i,"title":self.titles[i]} for i in matches[:30]]
    def rank(self,seeds,method,excluded_items=()):
        if not isinstance(seeds,list) or len(seeds)>20 or any(type(i) is not int or i not in self.index for i in seeds):
            raise ValueError("Choose up to 20 known movie IDs")
        if method not in ("popularity","item_cf","svd32","hybrid"):
            raise ValueError("Unknown method")
        if method!="popularity" and not seeds:
            raise ValueError("Choose at least one film for personalization")
        indices=[self.index[i] for i in sorted(set(seeds))]
        excluded=np.zeros(len(self.items),dtype=bool)
        for i in set(seeds)|set(excluded_items):
            if i in self.index:excluded[self.index[i]]=True
        if method=="popularity":scores=self.popularity
        elif method=="item_cf":scores=self.sim[indices].sum(axis=0)
        elif method=="svd32":scores=self.factors[:,indices].sum(axis=1)@self.factors
        else:
            # Equal-weight reciprocal rank fusion of the three full candidate rankings.
            scores=np.zeros(len(self.items),dtype=float)
            for raw in (self.popularity,self.sim[indices].sum(axis=0),self.factors[:,indices].sum(axis=1)@self.factors):
                for rank,i in enumerate(topk(raw,excluded,self.items,len(self.items)),1):
                    scores[self.index[i]]+=1/(60+rank)
        return [(i,float(scores[self.index[i]])) for i in topk(scores,excluded,self.items,10)]
    def recommend(self,seeds,method):
        return [{"id":i,"title":self.titles[i],"score":score} for i,score in self.rank(seeds,method)]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive",required=True,help="Official ml-100k.zip, downloaded locally")
    p.add_argument("--port",type=int,default=8765)
    a=p.parse_args()
    rows,_=load_archive(a.archive)
    data=Path(a.archive).read_bytes()
    if hashlib.md5(data).hexdigest()!=MD5:raise ValueError("Archive changed")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        titles={}
        for line in z.read("ml-100k/u.item").decode("latin-1").splitlines():
            parts=line.split("|")
            titles[int(parts[0])]=parts[1]
    train,_,_=temporal_split(rows)
    model=SeedRecommender(train,titles)
    page=Path(__file__).with_name("app.html").read_bytes()
    host=f"127.0.0.1:{a.port}"
    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self,code,body,typ):
            self.send_response(code);self.send_header("Content-Type",typ)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
            self.end_headers();self.wfile.write(body)
        def send_json(self,code,obj):
            self.send_bytes(code,json.dumps(obj,ensure_ascii=False,allow_nan=False).encode("utf8"),"application/json; charset=utf-8")
        def valid_host(self):
            return self.headers.get("Host")==host
        def do_GET(self):
            if not self.valid_host():return self.send_json(403,{"error":"Invalid host"})
            u=urlsplit(self.path)
            if u.path=="/":return self.send_bytes(200,page,"text/html; charset=utf-8")
            if u.path=="/api/catalog":
                return self.send_json(200,model.catalog(parse_qs(u.query).get("q",[""])[0][:100]))
            return self.send_json(404,{"error":"Not found"})
        def do_POST(self):
            if not self.valid_host() or self.headers.get("Origin") not in (None,"http://"+host):return self.send_json(403,{"error":"Invalid origin"})
            if self.path!="/api/recommend":return self.send_json(404,{"error":"Not found"})
            try:
                if self.headers.get_content_type()!="application/json":raise ValueError("Expected JSON")
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=4096:raise ValueError("Invalid request size")
                body=json.loads(self.rfile.read(size))
                if not isinstance(body,dict):raise ValueError("Expected object")
                return self.send_json(200,model.recommend(body.get("seeds"),body.get("method")))
            except (ValueError,TypeError,KeyError):
                return self.send_json(400,{"error":"Invalid request or unsupported selection"})
    print("Local recommendation app: http://"+host,flush=True)
    ThreadingHTTPServer(("127.0.0.1",a.port),Handler).serve_forever()
if __name__=="__main__":main()
