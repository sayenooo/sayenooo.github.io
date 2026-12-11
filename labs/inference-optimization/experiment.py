"""Measure CPU inference tradeoffs for one frozen Fashion-MNIST MLP."""
import argparse,hashlib,importlib.util,json,platform,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader,TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
import onnx,onnxruntime as ort
from onnxruntime.quantization import quantize_dynamic,QuantType

spec=importlib.util.spec_from_file_location("fashion_source",Path(__file__).resolve().parent.parent/"computer-vision/experiment.py")
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)

def model():
    return nn.Sequential(nn.Flatten(),nn.Linear(784,128),nn.ReLU(),nn.Linear(128,64),nn.ReLU(),nn.Linear(64,10))

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def session(path):
    o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
    o.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    return ort.InferenceSession(str(path),sess_options=o,providers=["CPUExecutionProvider"])

def latency(fn,inputs,batch,repeats=300,warmup=50):
    samples=[np.ascontiguousarray(inputs[(i*batch)%(len(inputs)-batch+1):][:batch]) for i in range(repeats+warmup)]
    for x in samples[:warmup]:fn(x)
    elapsed=[]
    for x in samples[warmup:]:
        start=time.perf_counter_ns();fn(x);elapsed.append((time.perf_counter_ns()-start)/1e6)
    return dict(batch=batch,repeats=repeats,warmup=warmup,p50_ms=float(np.percentile(elapsed,50)),p95_ms=float(np.percentile(elapsed,95)),mean_ms=float(np.mean(elapsed)),samples_per_second=batch*1000/float(np.mean(elapsed)))

def scores(logits,truth):
    pred=logits.argmax(1)
    return dict(accuracy=float(np.mean(pred==truth)),macro_f1=float(f1_score(truth,pred,average="macro")),n=len(truth))

def run(root,out):
    torch.manual_seed(42);torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    x,y,xt,yt,hashes=source.data(root)
    tr,va=train_test_split(np.arange(len(y)),test_size=10000,stratify=y,random_state=42)
    train=TensorDataset(torch.from_numpy(x[tr]).float()/255,torch.from_numpy(y[tr]).long())
    val=torch.from_numpy(x[va]).float()/255
    m=model();opt=torch.optim.AdamW(m.parameters(),lr=.001)
    history=[]
    for epoch in range(1,6):
        m.train();total=0.
        for xb,yb in DataLoader(train,batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(42+epoch)):
            opt.zero_grad();loss=nn.functional.cross_entropy(m(xb),yb);loss.backward();opt.step();total+=float(loss.detach())*len(xb)
        m.eval()
        with torch.inference_mode():v=torch.cat([m(z) for z in val.split(256)]).numpy()
        row=dict(epoch=epoch,train_loss=total/len(train),validation=scores(v,y[va]))
        history.append(row);print(json.dumps(row),flush=True)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    m.eval();pt=out/"model.pt";fp=out/"model.fp32.onnx";q=out/"model.int8.onnx"
    torch.save(m.state_dict(),pt)
    torch.onnx.export(m,torch.zeros(1,1,28,28),str(fp),input_names=["pixels"],output_names=["logits"],dynamic_axes={"pixels":{0:"batch"},"logits":{0:"batch"}},opset_version=17)
    onnx.checker.check_model(str(fp))
    quantize_dynamic(str(fp),str(q),weight_type=QuantType.QInt8,op_types_to_quantize=["MatMul","Gemm"])
    onnx.checker.check_model(str(q))
    ops=[n.op_type for n in onnx.load(str(q)).graph.node]
    assert any(n in ("MatMulInteger","DynamicQuantizeLinear","QLinearMatMul") for n in ops),ops
    s1,s2=session(fp),session(q)
    @torch.inference_mode()
    def native(a):return m(torch.from_numpy(a)).numpy()
    funcs={"pytorch":native,"onnx_fp32":lambda a:s1.run(["logits"],{"pixels":a})[0],"onnx_int8":lambda a:s2.run(["logits"],{"pixels":a})[0]}
    inputs=np.ascontiguousarray(xt.astype(np.float32)/255)
    logits={k:np.concatenate([fn(inputs[i:i+128]) for i in range(0,len(inputs),128)]) for k,fn in funcs.items()}
    assert all(z.shape==(len(yt),10) and np.isfinite(z).all() for z in logits.values())
    np.testing.assert_allclose(logits["pytorch"],logits["onnx_fp32"],rtol=1e-4,atol=1e-4)
    results={}
    for k,p in zip(funcs,(pt,fp,q)):
        z=logits[k]
        results[k]=dict(**scores(z,yt),bytes=p.stat().st_size,sha256=sha(p),max_abs_logit_difference=float(np.max(np.abs(z-logits["pytorch"]))),prediction_agreement=float(np.mean(z.argmax(1)==logits["pytorch"].argmax(1))),latency=[latency(funcs[k],inputs,b) for b in (1,32)])
    report=dict(scope="CPU forward-only local microbenchmark, same trained MLP, official Fashion-MNIST test; not HTTP or accelerator performance",torch=torch.__version__,onnx=onnx.__version__,onnxruntime=ort.__version__,platform=platform.platform(),cpu=platform.processor(),threads=2,seed=42,parameters=sum(p.numel() for p in m.parameters()),split_sizes=[len(tr),len(va),len(yt)],data_sha256=hashes,split_sha256=hashlib.sha256(tr.astype("<i8").tobytes()+va.astype("<i8").tobytes()).hexdigest(),quantized_ops=ops,history=history,results=results)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
