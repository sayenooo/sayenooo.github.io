import assert from 'node:assert/strict';
import {createNetwork,metrics,train,gradients,forward,XOR} from '../assets/neural-core.mjs';
for(const activation of ['tanh','relu','sigmoid']){
 const m=createNetwork(4,activation),g=gradients(m),eps=1e-5;
 const old=m.w[0][0];m.w[0][0]=old+eps;const plus=metrics(m).loss;m.w[0][0]=old-eps;const minus=metrics(m).loss;m.w[0][0]=old;
 assert(Math.abs(g.w[0][0]-(plus-minus)/(2*eps))<1e-6,activation+' finite difference');
 const start=metrics(m).loss;train(m,.3,100);assert(metrics(m).loss<start);assert.equal(m.epoch,100);
}
const m=createNetwork(4,'tanh');train(m,.3,2500);assert.equal(metrics(m).correct,4);assert(metrics(m).loss<.08);
assert.deepEqual(createNetwork(),createNetwork());assert.throws(()=>train(m,0,1));assert.throws(()=>createNetwork(3));
for(const row of XOR)assert(forward(m,row.x).p>=0&&forward(m,row.x).p<=1);
console.log('PASS finite-difference gradients, loss reduction, deterministic initialization and XOR convergence');
