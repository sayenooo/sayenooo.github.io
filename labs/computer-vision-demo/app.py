"""Local inference demo for verified Fashion-MNIST model artifacts."""
import argparse,hashlib,json,math,sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import torch
from torch import nn
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"computer-vision"))
from experiment import CNN,CLASSES

class Predictor:
    def __init__(self,root):
        root=Path(root);report=json.loads((root/"report.json").read_text())
        if report["classes"]!=CLASSES:raise ValueError("Class order mismatch")
        self.models={}
        for name,make in (("linear",lambda:nn.Sequential(nn.Flatten(),nn.Linear(784,10))),("cnn",CNN)):
            path=root/(name+".pt")
            if hashlib.sha256(path.read_bytes()).hexdigest()!=report["results"][name]["weights_sha256"]:raise ValueError("Weight checksum mismatch")
            model=make();model.load_state_dict(torch.load(path,map_location="cpu",weights_only=True),strict=True);model.eval()
            if not all(torch.isfinite(p).all() for p in model.parameters()):raise ValueError("Nonfinite weights")
            self.models[name]=model
    def predict(self,pixels,method):
        if method not in self.models:raise ValueError("Unknown model")
        if not isinstance(pixels,list) or len(pixels)!=784 or any(type(x) is not int or not 0<=x<=255 for x in pixels):raise ValueError("Expected 784 integer pixels, 0-255")
        x=torch.tensor(pixels,dtype=torch.float32).reshape(1,1,28,28)/255
        with torch.inference_mode():p=self.models[method](x).softmax(dim=1)[0].tolist()
        if not all(math.isfinite(v) for v in p):raise ValueError("Nonfinite output")
        return {"model":method,"scores":[{"label":CLASSES[i],"score":p[i]} for i in sorted(range(10),key=lambda i:(-p[i],i))],"warning":"Softmax scores are not calibrated confidence. Only Fashion-MNIST-style inputs were evaluated."}

def main():
    a=argparse.ArgumentParser();a.add_argument("--artifacts",required=True);a.add_argument("--port",type=int,default=8767);args=a.parse_args()
    torch.set_num_threads(2);model=Predictor(args.artifacts);page=Path(__file__).with_name("index.html").read_bytes();host=f"127.0.0.1:{args.port}"
    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self,status,body,content_type):
            self.send_response(status);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; img-src 'self' blob:");self.end_headers();self.wfile.write(body)
        def reply(self,status,obj):self.send_bytes(status,json.dumps(obj,allow_nan=False).encode(),"application/json")
        def do_GET(self):
            if self.headers.get("Host")!=host:return self.reply(403,{"error":"Invalid host"})
            if self.path=="/":return self.send_bytes(200,page,"text/html; charset=utf-8")
            if self.path=="/health":return self.reply(200,{"status":"ok","models":list(model.models)})
            return self.reply(404,{"error":"Not found"})
        def do_POST(self):
            if self.headers.get("Host")!=host or self.headers.get("Origin") not in (None,"http://"+host):return self.reply(403,{"error":"Invalid origin"})
            if self.path!="/predict":return self.reply(404,{"error":"Not found"})
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=8192 or self.headers.get_content_type()!="application/json":raise ValueError("Invalid body")
                body=json.loads(self.rfile.read(n))
                if not isinstance(body,dict):raise ValueError("Invalid body")
                return self.reply(200,model.predict(body.get("pixels"),body.get("model")))
            except (TypeError,ValueError,KeyError):return self.reply(400,{"error":"Invalid pixel array or model"})
    print("Local demo http://"+host,flush=True);ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
if __name__=="__main__":main()
