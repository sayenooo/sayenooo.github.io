import {readFile,writeFile} from 'node:fs/promises';
import {performance} from 'node:perf_hooks';
import {generateGrounded as generate} from './grounded.mjs';
import {score} from './answer-score.mjs';
const path=new URL('./answer-fixtures.json',import.meta.url);
const cases=JSON.parse(await readFile(path,'utf8'));
const out=process.argv[2]||'grounded-evaluation.json';
const rows=[];
for(const c of cases){
 const start=performance.now();let answer;
 try{answer=await generate(c.question,c.evidence);}catch(e){answer={status:'runtime_error',message:e.message};}
 const row={id:c.id,category:c.category,question:c.question,evidence:c.evidence,expected:c.expected,answer,...score(c,answer),seconds:(performance.now()-start)/1000};
 rows.push(row);
 await writeFile(out,JSON.stringify({complete:false,rows},null,2));
 console.log(c.id,row.status,row.proxyPass);
}
const groups={};
for(const category of ['all','answerable','unanswerable','injection']){
 const selected=rows.filter(r=>category==='all'||r.category===category);
 groups[category]={cases:selected.length,proxyPass:selected.filter(r=>r.proxyPass).length,accepted:selected.filter(r=>r.status==='citation_ids_valid').length,abstained:selected.filter(r=>r.status==='abstained').length,rejected:selected.filter(r=>r.status==='rejected').length,runtimeErrors:selected.filter(r=>r.status==='runtime_error').length};
}
const report={complete:true,mode:'extractive',model:'qwen2.5:3b',scope:'Regression on previously observed fictional oracle-context cases; not end-to-end QA, independent evaluation or factual entailment',groups,rows};
await writeFile(out,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({groups},null,2));
if(groups.all.runtimeErrors>0)process.exitCode=1;
