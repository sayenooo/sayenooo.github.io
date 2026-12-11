import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {performance} from 'node:perf_hooks';
import {tokenize} from './engine.mjs';
import {embed,fuse} from './local-rag.mjs';
import {buildIndex,rankBM25,rankDense,metrics} from './benchmark-core.mjs';
const sha=x=>createHash('sha256').update(x).digest('hex');
async function main(){
 const [dir,out,...flags]=process.argv.slice(2);
 if(!dir||!out||flags.some(x=>x!=='--dense'))throw Error('Usage: node benchmark.mjs DATA_DIR REPORT.json [--dense]');
 const useDense=flags.includes('--dense');
 const provenance=JSON.parse(await readFile(join(dir,'provenance.json'),'utf8'));
 async function load(name){const bytes=await readFile(join(dir,name));if(sha(bytes)!==provenance.files[name])throw Error('Checksum mismatch: '+name);return bytes.toString('utf8');}
 const jsonl=s=>s.trim().split(/\r?\n/).map(JSON.parse);
 const docs=jsonl(await load('corpus.jsonl')).map(x=>({id:String(x._id),text:[x.title,x.text].filter(Boolean).join(' ')}));
 const queries=new Map(jsonl(await load('queries.jsonl')).map(x=>[String(x._id),x.text]));
 const qrels=new Map();
 const rows=(await load('qrels/test.tsv')).trim().split(/\r?\n/);
 if(rows.shift()!=='query-id\tcorpus-id\tscore')throw Error('Unexpected qrels header');
 const ids=new Set(docs.map(x=>x.id));
 if(ids.size!==5183||docs.length!==5183)throw Error('Unexpected corpus size or duplicate IDs');
 for(const row of rows){const [q,d,s]=row.split('\t');const score=Number(s);if(!queries.has(q)||!ids.has(d)||!Number.isFinite(score)||score<0)throw Error('Invalid qrel');if(!qrels.has(q))qrels.set(q,new Map());if(qrels.get(q).has(d))throw Error('Duplicate qrel');qrels.get(q).set(d,score);}
 if(qrels.size!==300)throw Error('Unexpected test query count');
 const index=buildIndex(docs,tokenize);
 let vectors=null, qvectors=null;
 const qids=[...qrels.keys()].sort();
 if(useDense){vectors=await embed(docs.map(d=>'search_document: '+d.text));qvectors=await embed(qids.map(q=>'search_query: '+queries.get(q)));}
 const modes=useDense?['bm25','dense','hybrid']:['bm25'],results={};
 for(const mode of modes)results[mode]={ndcgAt10:0,recallAt10:0,mrrAt10:0,hitAt10:0,recallAt100:0};
 const perQuery=[];
 const start=performance.now();
 for(let i=0;i<qids.length;i++){
  const q=qids[i],lex=rankBM25(index,queries.get(q),tokenize,100);
  const rankings={bm25:lex};
  if(useDense){rankings.dense=rankDense(docs,vectors,qvectors[i],100);rankings.hybrid=fuse(lex,rankings.dense,100);}
  const row={queryId:q,modes:{}};
  for(const mode of modes){const ranked=rankings[mode],m=metrics(ranked,qrels.get(q),10),r100=metrics(ranked,qrels.get(q),100).recall;const vals={ndcgAt10:m.ndcg,recallAt10:m.recall,mrrAt10:m.mrr,hitAt10:m.hit,recallAt100:r100};for(const key of Object.keys(vals))results[mode][key]+=vals[key]/qids.length;row.modes[mode]=vals;}
  perQuery.push(row);
 }
 const report={benchmark:'BEIR SciFact test',scope:'Document-level evidence retrieval; not answer generation',corpusDocuments:docs.length,testQueries:qids.length,settings:{bm25:{k1:1.2,b:0.75,tokenizer:'existing lab tokenizer'},dense:useDense?{model:'nomic-embed-text',ranking:'exact cosine, no score threshold'}:null,hybrid:useDense?{rrfConstant:60,candidateDepth:100}:null},provenance,results,rankingSeconds:(performance.now()-start)/1000,perQuery};
 await writeFile(out,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({...report,perQuery:undefined},null,2));
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
