import {readFile} from 'node:fs/promises';
import {chunkDocuments,retrieve} from './engine.mjs';
import {sample,cases} from './fixtures.mjs';
import {embed,denseRank,fuse,generate} from './local-rag.mjs';
import {generateGrounded} from './grounded.mjs';
import {generateEntityAware} from './entity-aware.mjs';
async function main(){
 const args=process.argv.slice(2), mode=args.find(x=>x.startsWith('--mode='))?.slice(7)||'hybrid', evaluation=args.includes('--evaluate');
 if(!['bm25','dense','hybrid'].includes(mode))throw Error('Invalid mode');
 if(args.some(x=>x.startsWith('--')&&!['--generate','--evaluate','--grounded','--entity-aware'].includes(x)&&!x.startsWith('--mode=')&&!x.startsWith('--question=')))throw Error('Unknown flag');
 const files=args.filter(x=>!x.startsWith('--'));
 if(evaluation&&files.length)throw Error('Evaluation uses fixed synthetic fixture');
 const docs=files.length?await Promise.all(files.map(async name=>({name,text:await readFile(name,'utf8')}))):sample;
 const chunks=chunkDocuments(docs);
 if(!chunks.length||chunks.length>1000)throw Error('Corpus must contain 1–1000 chunks');
 const vectors=mode==='bm25'?null:await embed(chunks.map(c=>'search_document: '+c.text));
 async function search(q){
  const lexical=retrieve(chunks,q,20);
  if(mode==='bm25')return lexical.slice(0,3);
  const [query]=await embed(['search_query: '+q]);
  const dense=denseRank(chunks,vectors,query,20);
  return mode==='dense'?dense.slice(0,3):fuse(lexical,dense);
 }
 if(evaluation){let hit=0,rr=0;for(const c of cases){const rank=(await search(c.question)).findIndex(h=>h.source===c.source)+1;if(rank){hit++;rr+=1/rank;}}console.log(JSON.stringify({mode,questions:cases.length,hitAt3:hit/cases.length,mrrAt3:rr/cases.length,scope:'synthetic smoke fixture'},null,2));return;}
 const question=args.find(x=>x.startsWith('--question='))?.slice(11)??cases[0].question;
 if(!question.trim())throw Error('Empty question');
 const hits=await search(question);
 console.log(JSON.stringify({mode,question,evidence:hits,answer:args.includes('--entity-aware')?await generateEntityAware(question,hits):args.includes('--grounded')?await generateGrounded(question,hits):args.includes('--generate')?await generate(question,hits):null},null,2));
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
