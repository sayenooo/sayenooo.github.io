"""Actual HTTP lifecycle acceptance using two fitted validation-gated models."""
import json,os,socket,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
from sklearn.datasets import load_wine
from train import train
from registry import register,activate,rollback,resolve,state

def run():
    a,ra=train(include_test=False)
    b,rb=train(C=.3,include_test=False)
    assert a["model_id"]!=b["model_id"]
    assert a["payload"]["coef"]!=b["payload"]["coef"]
    assert ra["promotion_gate"]["passed"] and rb["promotion_gate"]["passed"]
    assert a["payload"]["split_sha256"]==b["payload"]["split_sha256"]
    d=load_wine()
    x=dict(zip(d.feature_names,map(float,d.data[0])))
    with tempfile.TemporaryDirectory() as root:
        one=register(root,a,ra);two=register(root,b,rb)
        def serve(expected):
            with socket.socket() as sock:
                sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
            env={**os.environ,"MODEL_PATH":str(resolve(root))}
            with tempfile.TemporaryFile() as log:
                proc=subprocess.Popen([sys.executable,"-m","uvicorn","service:create_app","--factory","--host","127.0.0.1","--port",str(port)],cwd=Path(__file__).parent,env=env,stdout=log,stderr=log)
                url=f"http://127.0.0.1:{port}"
                try:
                    for _ in range(100):
                        if proc.poll() is not None:raise RuntimeError("Server exited")
                        try:
                            with urllib.request.urlopen(url+"/health",timeout=1) as f:health=json.load(f)
                            break
                        except OSError:time.sleep(.1)
                    else:raise RuntimeError("Server not ready")
                    assert health["model_id"]==expected
                    req=urllib.request.Request(url+"/predict",data=json.dumps({"features":x}).encode(),headers={"Content-Type":"application/json"})
                    with urllib.request.urlopen(req,timeout=5) as f:prediction=json.load(f)
                    assert prediction["model_id"]==expected
                    return prediction
                except Exception:
                    log.seek(0);print(log.read().decode(errors="replace"),file=sys.stderr);raise
                finally:
                    proc.terminate()
                    try:proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
        activate(root,one);first=serve(one)
        activate(root,two);second=serve(two)
        assert first["probabilities"]!=second["probabilities"]
        rollback(root);restored=serve(one)
        assert restored==first
        assert state(root)=={"active":one,"previous":two}
        return {"status":"pass","scope":"Local HTTP activation and restart rollback; two genuinely fitted models, validation-only gate; no fresh test evaluation or external deployment","versions":[{"model_id":one,"C":1,"validation":ra["validation"]},{"model_id":two,"C":.3,"validation":rb["validation"]}],"served_sequence":[one,two,one],"prediction_changed":True,"rollback_prediction_exact":True}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--output",default="lifecycle-receipt.json");a=p.parse_args()
    receipt=run();Path(a.output).write_text(json.dumps(receipt,indent=2)+"\n");print(json.dumps(receipt,indent=2))
