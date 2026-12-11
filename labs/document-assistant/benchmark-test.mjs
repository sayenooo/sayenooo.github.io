import assert from 'node:assert/strict';
import {retrieve,tokenize} from './engine.mjs';
import {buildIndex,rankBM25,rankDense,metrics} from './benchmark-core.mjs';
const docs=[{id:'a',text:'alpha alpha beta'},{id:'b',text:'beta gamma'},{id:'c',text:'delta'}];
const index=buildIndex(docs,tokenize);
for(const q of ['alpha','beta','beta gamma','absent','the and']){
 const expected=retrieve(docs,q,100).map(({id,score})=>({id,score}));
 const actual=rankBM25(index,q,tokenize,100);
 assert.deepEqual(actual.map(x=>x.id),expected.map(x=>x.id));
 for(let i=0;i<actual.length;i++)assert(Math.abs(actual[i].score-expected[i].score)<1e-12);
}
assert.equal(rankDense(docs,[[1,0],[0,1],[-1,0]],[1,0])[0].id,'a');
const m=metrics(['b','a'],new Map([['a',1]]));
assert(Math.abs(m.ndcg-1/Math.log2(3))<1e-12);
assert.equal(m.mrr,.5);
assert.equal(metrics(['a','a'],new Map([['a',1],['b',1]])).recall,.5);
assert.equal(metrics([],new Map([['a',1]])).hit,0);
console.log('Benchmark fixture checks passed: BM25 parity, dense ranking, nDCG/MRR/recall/hit.');
