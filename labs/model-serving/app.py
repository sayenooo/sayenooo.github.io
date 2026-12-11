"""Bounded, single-worker ONNX inference service. Loopback research deployment only."""
import asyncio
from contextlib import asynccontextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import onnxruntime as ort
from fastapi import FastAPI,Request,HTTPException,Response
from prometheus_client import CollectorRegistry,Counter,Histogram,Gauge,generate_latest,CONTENT_TYPE_LATEST
from pydantic import BaseModel,ConfigDict,Field,StrictInt,ValidationError
from typing import Annotated

MODEL_SHA="4c246e7bea7b2719942a9514b2d9385359c8540e559796103e63340278f86ed9"
LIMIT=8192
Pixel=Annotated[StrictInt,Field(ge=0,le=255)]
class Payload(BaseModel):
    model_config=ConfigDict(extra="forbid")
    pixels:Annotated[list[Pixel],Field(min_length=784,max_length=784)]

@dataclass
class Job:
    x: np.ndarray
    future: asyncio.Future
    enqueued: float

class Engine:
    def __init__(self,path):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=MODEL_SHA:
            raise ValueError("unexpected model checksum")
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(path),sess_options=opts,providers=["CPUExecutionProvider"])
    def __call__(self,x):
        z=self.session.run(["logits"],{"pixels":x})[0]
        if z.shape!=(len(x),10) or not np.isfinite(z).all():
            raise ValueError("invalid model output")
        return z

class Batcher:
    def __init__(self,infer,max_batch=16,wait_ms=2,capacity=128,timeout=2):
        if not 1<=max_batch<=64 or not 0<=wait_ms<=20 or capacity<1 or timeout<=0:raise ValueError("invalid config")
        self.infer=infer;self.max_batch=max_batch;self.wait=wait_ms/1000
        self.timeout=timeout;self.q=asyncio.Queue(maxsize=capacity);self.task=None
        self.stats=dict(admitted=0,rejected_full=0,timed_out=0,completed=0,failed=0,batches=0,model_samples=0,max_batch_observed=0,queue_high_water=0,queue_wait_ms_sum=0.,inference_ms_sum=0.)
    async def submit(self,x):
        if self.task is None or self.task.done():raise HTTPException(503,"not ready")
        f=asyncio.get_running_loop().create_future()
        try:self.q.put_nowait(Job(x,f,time.perf_counter()))
        except asyncio.QueueFull:
            self.stats["rejected_full"]+=1;raise HTTPException(503,"queue full")
        self.stats["admitted"]+=1
        self.stats["queue_high_water"]=max(self.stats["queue_high_water"],self.q.qsize())
        try:return await asyncio.wait_for(f,self.timeout)
        except TimeoutError:
            self.stats["timed_out"]+=1;raise HTTPException(504,"inference deadline")
    async def run(self):
        active=[]
        try:
            while True:
                active=[await self.q.get()]
                until=time.perf_counter()+self.wait
                while len(active)<self.max_batch:
                    try:active.append(self.q.get_nowait());continue
                    except asyncio.QueueEmpty:pass
                    remaining=until-time.perf_counter()
                    if remaining<=0:break
                    try:active.append(await asyncio.wait_for(self.q.get(),remaining))
                    except TimeoutError:break
                live=[j for j in active if not j.future.done()]
                if live:
                    start=time.perf_counter()
                    self.stats["queue_wait_ms_sum"]+=sum((start-j.enqueued)*1000 for j in live)
                    try:
                        z=await asyncio.to_thread(self.infer,np.stack([j.x for j in live]))
                        if z.shape!=(len(live),10) or not np.isfinite(z).all():raise ValueError("invalid output")
                        self.stats["batches"]+=1;self.stats["model_samples"]+=len(live)
                        self.stats["max_batch_observed"]=max(self.stats["max_batch_observed"],len(live))
                        for j,row in zip(live,z):
                            if not j.future.done():
                                j.future.set_result(dict(class_id=int(row.argmax()),logits=row.tolist(),model_sha256=MODEL_SHA))
                                self.stats["completed"]+=1
                    except Exception:
                        for j in live:
                            if not j.future.done():
                                j.future.set_exception(HTTPException(503,"inference failed"))
                                self.stats["failed"]+=1
                    finally:self.stats["inference_ms_sum"]+=(time.perf_counter()-start)*1000
                for j in active:self.q.task_done()
                active=[]
        finally:
            for j in active:
                if not j.future.done():j.future.cancel()
                self.q.task_done()
            while not self.q.empty():
                j=self.q.get_nowait()
                if not j.future.done():j.future.cancel()
                self.q.task_done()

def create_app(path=None,max_batch=16,wait_ms=2,capacity=128,timeout=2,infer=None):
    @asynccontextmanager
    async def lifespan(app):
        batcher=Batcher(infer if infer is not None else Engine(path),max_batch,wait_ms,capacity,timeout)
        app.state.batcher=batcher;batcher.task=asyncio.create_task(batcher.run())
        try:yield
        finally:
            batcher.task.cancel()
            try:await batcher.task
            except asyncio.CancelledError:pass
    app=FastAPI(lifespan=lifespan)
    registry=CollectorRegistry()
    requests=Counter("ml_predict_requests","Completed prediction HTTP responses",["status"],registry=registry)
    duration=Histogram("ml_predict_duration_seconds","Prediction handler duration",["status"],buckets=(.001,.005,.01,.025,.05,.1,.25,.5,1.,2.,5.),registry=registry)
    gauges={k:Gauge("ml_"+k,"Process-local "+k,registry=registry) for k in ("queue_depth","queue_high_water","max_batch_observed")}
    counters={k:Counter("ml_"+k,"Process-local "+k,registry=registry) for k in ("admitted","rejected_full","timed_out","completed","failed","batches","model_samples")}
    previous={k:0 for k in counters}
    @app.middleware("http")
    async def observe(request,call_next):
        if request.url.path!="/predict" or request.method!="POST":
            return await call_next(request)
        start=time.perf_counter();status="500"
        try:
            result=await call_next(request);status=str(result.status_code)
            return result
        finally:
            # Bounded status labels; no request IDs or user-supplied values.
            label=status if status in ("200","413","415","422","503","504") else "other"
            requests.labels(label).inc()
            duration.labels(label).observe(time.perf_counter()-start)
    @app.get("/prometheus",include_in_schema=False)
    async def prometheus():
        b=app.state.batcher
        gauges["queue_depth"].set(b.q.qsize())
        for k in ("queue_high_water","max_batch_observed"):gauges[k].set(b.stats[k])
        for k,c in counters.items():
            current=b.stats[k]
            c.inc(current-previous[k]);previous[k]=current
        return Response(generate_latest(registry),media_type=CONTENT_TYPE_LATEST)

    @app.get("/health")
    async def health():return {"status":"alive"}
    @app.get("/ready")
    async def ready():
        b=app.state.batcher
        if b.task.done():raise HTTPException(503,"not ready")
        return {"status":"ready","model_sha256":MODEL_SHA}
    @app.get("/metrics")
    async def metrics():
        b=app.state.batcher
        return {**b.stats,"queue_depth":b.q.qsize(),"max_batch":b.max_batch}
    @app.post("/predict")
    async def predict(request:Request):
        if request.headers.get("content-type","").split(";")[0].strip().lower()!="application/json":raise HTTPException(415,"JSON required")
        body=bytearray()
        async for chunk in request.stream():
            if len(body)+len(chunk)>LIMIT:raise HTTPException(413,"body too large")
            body.extend(chunk)
        try:p=Payload.model_validate_json(body)
        except ValidationError:raise HTTPException(422,"invalid pixels")
        return await app.state.batcher.submit(np.asarray(p.pixels,dtype=np.float32).reshape(1,28,28)/255)
    return app

if __name__=="__main__":
    import argparse,uvicorn
    p=argparse.ArgumentParser();p.add_argument("--model",required=True);p.add_argument("--port",type=int,default=8768);p.add_argument("--host",default="127.0.0.1",choices=["127.0.0.1","0.0.0.0"]);p.add_argument("--batch",type=int,default=16);p.add_argument("--wait-ms",type=float,default=2);a=p.parse_args()
    uvicorn.run(create_app(a.model,a.batch,a.wait_ms),host=a.host,port=a.port,access_log=False)
