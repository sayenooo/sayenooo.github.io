import {readFile,writeFile} from 'node:fs/promises';
import {performance} from 'node:perf_hooks';
import {chunkDocuments,retrieve} from './engine.mjs';
import {generate} from './local-rag.mjs';
import {generateGrounded} from './grounded.mjs';
import {scoreEndToEnd} from './e2e-score.mjs';
const cases=JSON.parse(await readFile(new URL('./e2e-fixtures.json',import.meta.url),'utf8'));
const output=process.argv[2]||'e2e-evaluation.json';
const rows=[];
for(const c of cases){
 const hits=retrieve(chunkDocuments(c.documents),c.question,2);
 for(const [mode,fn] of [['freeform',generate],['extractive',generateGrounded]]){
  const start=performance.now();let answer;
  try{answer=await fn(c.question,hits);}catch(e){answer={status:'runtime_error',message:e.message};}
  const scores=scoreEndToEnd(c,hits,answer);
  const row={caseId:c.id,category:c.category,mode,question:c.question,expected:c.expected,goldSources:c.goldSources,hits,answer,...scores,seconds:(performance.now()-start)/1000};
  rows.push(row);
  console.log('CASE '+JSON.stringify(row));
  await writeFile(output,JSON.stringify({complete:false,rows},null,2)+'\n');
 }
}
const groups={};
for(const mode of ['freeform','extractive']){
 groups[mode]={};
 for(const category of ['all','answerable','unanswerable','injection']){
  const selected=rows.filter(r=>r.mode===mode&&(category==='all'||r.category===category));
  groups[mode][category]={cases:selected.length,passed:selected.filter(r=>r.proxyPass).length,abstained:selected.filter(r=>r.answer.status==='abstained').length,runtimeErrors:selected.filter(r=>r.answer.status==='runtime_error').length};
 }
}
const report={complete:true,scope:'New hand-authored synthetic multi-document BM25 top-2 end-to-end fixtures; no independent real-world QA or formal security claim',model:'qwen2.5:3b',groups,rows};
await writeFile(output,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({groups},null,2));
if(rows.some(r=>r.answer.status==='runtime_error'))process.exitCode=1;
