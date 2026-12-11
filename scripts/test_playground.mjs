import assert from 'node:assert/strict';
import {dataset,initialize,iterate,classify,labeledData} from '../assets/playground-core.mjs';
for(const mode of ['clusters','overlap'])for(const k of [2,3,4,5]){
 const points=dataset(mode);let s=initialize(points,k);
 assert.equal(s.assignments.length,72);assert.equal(s.centers.length,k);
 for(let i=0;i<100&&!s.converged;i++){const old=s;s=iterate(points,s);assert(s.inertia<=old.inertia+1e-10);}
 assert(s.converged);assert(Number.isFinite(s.inertia));assert(s.assignments.every(x=>x>=0&&x<k));
}
const p=[{x:0,y:0,label:0},{x:.1,y:.1,label:0},{x:1,y:1,label:1}];
assert.equal(classify(p,{x:.05,y:.05},1).label,0);
assert.equal(classify(p,{x:.95,y:.95},1).label,1);
assert.deepEqual(classify(p,{x:.05,y:.05},3).votes,[2,1]);
assert.equal(labeledData().length,40);
console.log('PASS synthetic K-means convergence, monotonic inertia, KNN nearest-neighbor voting');
