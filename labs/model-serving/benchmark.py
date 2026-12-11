"""Real loopback HTTP, identical ONNX weights and synthetic payloads; closed-loop load."""
import argparse,asyncio,json,os,platform,socket,subprocess,sys,time
from pathlib import Path
import httpx,numpy as np
from app import Engine,MODEL_SHA

async def load(client,payloads,expected,concurrency,n=384):
    lat=[];statuses={};errors=[]
    gate=asyncio.Semaphore(concurrency)
    async def one(i):
        async with gate:
            start=time.perf_counter()
            try:
                r=await client.post("/predict",json=payloads[i%len(payloads)])
                statuses[str(r.status_code)]=statuses.get(str(r.status_code),0)+1
                if r.status_code==200:
                    a=r.json();z=expected[i%len(payloads)]
                    if a["model_sha256"]!=MODEL_SHA or a["class_id"]!=int(z.argmax()) or not np.allclose(a["logits"],z,atol=1e-4,rtol=1e-4):errors.append("prediction mismatch")
                    lat.append((time.perf_counter()-start)*1000)
            except httpx.HTTPError:statuses["transport_error"]=statuses.get("transport_error",0)+1
    start=time.perf_counter()
    await asyncio.gather(*(one(i) for i in range(n)))
    seconds=time.perf_counter()-start
    assert not errors,errors
    assert lat,"no successful requests"
    return dict(requests=n,concurrency=concurrency,statuses=statuses,successful=len(lat),prediction_mismatches=len(errors),wall_seconds=seconds,successful_rps=len(lat)/seconds,p50_ms=float(np.percentile(lat,50)),p95_ms=float(np.percentile(lat,95)),p99_ms=float(np.percentile(lat,99)))

async def compare(path,out):
    rng=np.random.default_rng(42);pixels=rng.integers(0,256,(64,784),dtype=np.int64)
    expected=Engine(path)(pixels.astype(np.float32).reshape(-1,1,28,28)/255)
    payloads=[{"pixels":row.tolist()} for row in pixels]
    results={}
    for name,batch,wait in (("single",1,0),("dynamic",16,2)):
        with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
        proc=subprocess.Popen([sys.executable,str(Path(__file__).with_name("app.py")),"--model",str(path),"--port",str(port),"--batch",str(batch),"--wait-ms",str(wait)])
        try:
            async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{port}",timeout=5,limits=httpx.Limits(max_connections=64,max_keepalive_connections=64)) as c:
                for _ in range(100):
                    try:
                        if (await c.get("/ready")).status_code==200:break
                    except httpx.HTTPError:pass
                    await asyncio.sleep(.1)
                else:raise RuntimeError("server did not start")
                await load(c,payloads,expected,16,64)
                runs=[]
                for concurrency in (1,16,64):
                    before=(await c.get("/metrics")).json()
                    r=await load(c,payloads,expected,concurrency)
                    after=(await c.get("/metrics")).json()
                    delta={k:after[k]-before[k] for k in ("admitted","completed","batches","model_samples","rejected_full","timed_out","failed")}
                    r["server_delta"]=delta
                    r["mean_batch_size"]=delta["model_samples"]/max(1,delta["batches"])
                    assert r["successful"]==delta["completed"]
                    runs.append(r);print(json.dumps(dict(mode=name,**r)),flush=True)
                results[name]=dict(max_batch=batch,wait_ms=wait,runs=runs,final_metrics=after)
        finally:
            proc.terminate()
            try:proc.wait(10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    report=dict(scope="Loopback HTTP CPU serving microbenchmark, synthetic pixel payloads, fixed order and one shared runner; no model quality or production SLA claim",model_sha256=MODEL_SHA,source_run=48844272591,platform=platform.platform(),seed=42,results=results)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model",required=True);p.add_argument("--out",default="artifacts/report.json");a=p.parse_args();asyncio.run(compare(Path(a.model),a.out))
