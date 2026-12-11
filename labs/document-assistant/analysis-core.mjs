export function analyze(report,reference=null){
 const keys=["ndcgAt10","recallAt10","mrrAt10","hitAt10","recallAt100"];
 if(report.benchmark!=="BEIR SciFact test"||report.corpusDocuments!==5183||report.testQueries!==300||report.perQuery?.length!==300)throw Error("Unexpected benchmark scope");
 const rows=report.perQuery, ids=rows.map(r=>r.queryId);
 if(new Set(ids).size!==300)throw Error("Duplicate query IDs");
 const modes=Object.keys(report.results);
 if(!modes.includes("bm25")||modes.some(m=>!["bm25","dense","hybrid"].includes(m)))throw Error("Unexpected modes");
 const means={},failures={},comparisons={};
 for(const m of modes){
  means[m]={};
  for(const k of keys){
   const values=rows.map(r=>r.modes[m]?.[k]);
   if(values.some(x=>!Number.isFinite(x)||x<0||x>1))throw Error("Invalid metric "+m+" "+k);
   const avg=values.reduce((a,b)=>a+b,0)/rows.length;
   if(Math.abs(avg-report.results[m][k])>1e-9)throw Error("Aggregate mismatch "+m+" "+k);
   means[m][k]=avg;
  }
  if(rows.some(r=>![0,1].includes(r.modes[m].hitAt10)||((r.modes[m].recallAt10>0)!==Boolean(r.modes[m].hitAt10))||r.modes[m].recallAt100+1e-12<r.modes[m].recallAt10))throw Error("Inconsistent recall/hit");
  failures[m]={noRelevantTop10:rows.filter(r=>!r.modes[m].hitAt10).map(r=>r.queryId),noRelevantTop100:rows.filter(r=>!r.modes[m].recallAt100).map(r=>r.queryId),partialRecallTop10:rows.filter(r=>r.modes[m].recallAt10>0&&r.modes[m].recallAt10<1).map(r=>r.queryId)};
 }
 if(reference){
  if(reference.provenance?.archive_sha256!==report.provenance?.archive_sha256||JSON.stringify(reference.settings.bm25)!==JSON.stringify(report.settings.bm25))throw Error("Different dataset or baseline settings");
  for(const k of ["corpus.jsonl","queries.jsonl","qrels/test.tsv"])if(!reference.provenance?.files?.[k]||reference.provenance.files[k]!==report.provenance?.files?.[k])throw Error("Different dataset file "+k);
  const previous=new Map(reference.perQuery.map(r=>[r.queryId,r.modes.bm25]));
  if(previous.size!==300||ids.some(id=>!previous.has(id)))throw Error("Query mismatch");
  for(const r of rows)for(const k of keys)if(Math.abs(r.modes.bm25[k]-previous.get(r.queryId)[k])>1e-12)throw Error("Baseline replay mismatch");
 }
 for(const mode of modes.filter(x=>x!=="bm25")){
  const delta=rows.map(r=>r.modes[mode].ndcgAt10-r.modes.bm25.ndcgAt10);
  let state=20261211;
  const random=()=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296;};
  const draws=[];
  for(let i=0;i<2000;i++){let sum=0;for(let j=0;j<delta.length;j++)sum+=delta[Math.floor(random()*delta.length)];draws.push(sum/delta.length);}
  draws.sort((a,b)=>a-b);
  comparisons[mode]={ndcgDelta:delta.reduce((a,b)=>a+b,0)/delta.length,bootstrap95:[draws[50],draws[1949]],improved:delta.filter(x=>x>1e-12).length,tied:delta.filter(x=>Math.abs(x)<=1e-12).length,worse:delta.filter(x=>x< -1e-12).length,rescued:rows.filter(r=>!r.modes.bm25.hitAt10&&r.modes[mode].hitAt10).map(r=>r.queryId),lost:rows.filter(r=>r.modes.bm25.hitAt10&&!r.modes[mode].hitAt10).map(r=>r.queryId)};
 }
 return {benchmark:report.benchmark,queries:300,archiveSha256:report.provenance?.archive_sha256,means,failures,comparisons,baselineReplayVerified:Boolean(reference),bootstrap:{samples:2000,seed:20261211,scope:"paired query bootstrap, descriptive; no multiple-comparison correction"}};
}
