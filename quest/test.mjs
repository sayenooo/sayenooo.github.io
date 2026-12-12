import assert from 'node:assert/strict';import {MAP,initial,move} from './core.mjs';
assert.equal(MAP.length,9);assert(MAP.every(row=>row.length===16));
let s=initial();assert.deepEqual(move(s,'left'),s);
const run=(state,dir,n)=>{for(let i=0;i<n;i++)state=move(state,dir);return state;};
let locked=run(s,'right',12);locked=run(locked,'down',2);assert.equal(locked.won,false);assert.match(locked.message,/locked/);
for(const [dir,n] of [['up',2],['right',2],['down',2],['right',7],['up',2],['down',2],['left',5],['down',2],['down',1],['right',8],['up',1]])s=run(s,dir,n);
assert.deepEqual(s.modules,['D','M','I']);assert.equal(s.won,true);assert.deepEqual(move(s,'left'),s);assert.equal(initial().modules.length,0);console.log('Quest: collision, locked exit, collection, win, reset PASS');
