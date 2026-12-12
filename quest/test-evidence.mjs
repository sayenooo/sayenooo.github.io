import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {comparisons,compare} from './healthcar-evidence.mjs';
import {http,models,phases,getHttp} from './ml-systems-evidence.mjs';
import {loraData,ragData,ragNames,bestRetrieval} from './language-evidence.mjs';
const read=path=>JSON.parse(readFileSync(new URL('../'+path,import.meta.url),'utf8'));
const close=(a,b)=>assert(Math.abs(a-b)<1e-10,`${a} != ${b}`);
// HealthCar is in a separate repository: these are the retained report values,
// not an automated remote-source fetch or a new evaluation.
const expected=[
 ['thermal-10',.286,.292,null],['thermal-30',.366,.442,null],['thermal-60',.454,.614,null],['thermal-120',.602,.914,null],
 ['nasa-1',.468695,.565964,.468695],['nasa-5',1.259158,1.561513,1.143590],['nasa-10',1.646448,2.287225,1.566252],
 ['inl',2.304,4.2,null],['bmw',1.42,1.143,null],['motor',.04732,.04069,null]
];
assert.equal(comparisons.length,expected.length);
for(const [id,model,baseline,drift] of expected){const r=compare(id);assert.equal(r.model,model);assert.equal(r.baseline,baseline);assert.equal(r.drift,drift);close(r.relative,(baseline-model)/baseline*100);}
assert(compare('bmw').relative<0&&compare('motor').relative<0);
assert(compare('nasa-5').model>compare('nasa-5').drift);
assert.throws(()=>compare('missing'),RangeError);
for(const [run,path] of Object.entries({v1:'serving-20261212.json',v2:'serving-observed-20261212.json'})){
 const src=read('labs/model-serving/reports/'+path);
 assert.equal(http[run].run,src.run_id);
 for(const mode of ['single','dynamic']){
  for(const row of http[run].values[mode]){
   const actual=src.results[mode].runs.find(r=>r.concurrency===row.concurrency);
   for(const key of Object.keys(row))assert.equal(row[key],actual[key]);
  }
 }
 for(const concurrency of [1,16,64])for(const metric of ['successful_rps','p95_ms','p99_ms','mean_batch_size']){
  const r=getHttp(run,concurrency,metric),a=src.results.single.runs.find(x=>x.concurrency===concurrency),b=src.results.dynamic.runs.find(x=>x.concurrency===concurrency);
  assert.equal(r.single,a[metric]);assert.equal(r.dynamic,b[metric]);close(r.delta,(b[metric]-a[metric])/a[metric]*100);assert.equal(r.success,a.successful+b.successful);assert.equal(r.mismatches,a.prediction_mismatches+b.prediction_mismatches);
 }
}
const inf=read('labs/inference-optimization/reports/inference-20261212.json');
for(const [key,r] of Object.entries(models)){const v=inf.results[key];assert.equal(r.bytes,v.bytes);close(r.accuracy,100*v.accuracy);close(r.macro_f1,100*v.macro_f1);assert.equal(r.p95_1,v.latency.find(x=>x.batch===1).p95_ms);assert.equal(r.p95_32,v.latency.find(x=>x.batch===32).p95_ms);}
const hpa=read('labs/model-serving/reports/hpa-20261212.json');
for(const [key,row] of Object.entries(phases))assert.deepEqual(row,hpa[key]);
assert.deepEqual(Object.values(phases).map(x=>x.ready),[1,3,1]);
const s=read('labs/lora-sentiment/reports/lora-optimization-20261212.json'),i=read('labs/lora-sentiment/reports/lora-external-imdb-20261212.json');
for(const [id,src,keys,paired] of [['sst',s,['base','tfidf_logistic','selected_lora'],'paired_lora_minus_base_accuracy'],['imdb',i,['base','source_tfidf','frozen_lora'],'paired_lora_minus_base']]){
 const row=loraData[id];assert.equal(row.run,src.run_id);assert.deepEqual(row.paired,src[paired]);
 ['base','tfidf','lora'].forEach((name,j)=>{const model=row.models[name];assert.deepEqual(model,src.results[keys[j]]);const m=model.confusion_matrix;assert.equal(m.flat().reduce((a,b)=>a+b,0),model.n);close((m[0][0]+m[1][1])/model.n,model.accuracy);close(m[1][1]/(m[1][0]+m[1][1]),model.positive_recall);close(m[0][0]/(m[0][0]+m[0][1]),model.negative_recall);});
 close(row.paired.mean,row.models.lora.accuracy-row.models.base.accuracy);
}
const rag=read('labs/advanced-rag/reports/scifact-retrieval-20261212.json');
assert.deepEqual(ragData,rag.results);
for(const metric of Object.keys(rag.results.bm25)){const best=bestRetrieval(metric),max=Math.max(...Object.values(rag.results).map(r=>r[metric]));assert.equal(best.value,max);assert.deepEqual(best.names,Object.keys(rag.results).filter(k=>rag.results[k][metric]===max).map(k=>ragNames[k]));close(best.delta,max-rag.results.bm25[metric]);}
assert.deepEqual(bestRetrieval('recallAt100').names,['Hybrid RRF','Cross-encoder reranked']);
assert.throws(()=>bestRetrieval('unknown'),RangeError);
console.log('PASS studio evidence integrity: 10 retained HealthCar comparisons, 12 HTTP settings, 3 model variants, 3 HPA snapshots, 6 sentiment model/dataset pairs, 20 retrieval metrics');
