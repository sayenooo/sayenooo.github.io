import assert from 'node:assert/strict';import {levels,initial,step,nextLevel} from './core.mjs';
assert.equal(levels.length,1);
let s=initial();assert.equal(nextLevel(s),s);let p=step(s,{jump:true});assert(p.y<s.y&&!p.grounded);assert(!step({...s,x:751},{right:true}).won);
for(let level=0;level<levels.length;level++){
 assert.equal(s.level,level);const l=levels[level];
 const go=t=>{for(let i=0;i<250&&!s.won&&Math.abs(s.x-t)>4;i++)s=step(s,{right:s.x<t,left:s.x>t});};
 const idle=()=>{for(let i=0;i<90;i++)s=step(s);};const jump=()=>{s=step(s,{jump:true});};
 for(let i=0;i<3;i++){go(l.gems[i].x-11);idle();if(!s.collected.includes(l.gems[i].id)){jump();idle();}assert(s.collected.includes(l.gems[i].id),l.name+' relic '+i);if(i<2){go(l.gaps[i][0]-24);idle();jump();go(l.gaps[i][0]+l.gaps[i][1]+24);idle();}}
 go(755);idle();assert(s.won,l.name);assert.equal(s.deaths,0);assert.equal(s.collected.length,3);
 let dead=step({...initial(level),x:260,y:455,vy:9,collected:['DATA']});assert.equal(dead.deaths,1);assert.equal(dead.level,level);assert.deepEqual(dead.collected,['DATA']);
 console.log('PASS level',level+1,l.name);
 const n=nextLevel(s);if(level===levels.length-1)assert.equal(n,s);else{assert.equal(n.level,level+1);assert.equal(n.collected.length,0);assert(!n.won);}s=n;
}
console.log('Platformer: locked portal, full route and respawn PASS');
import {CUES,createSound} from './sound.mjs';
assert(CUES.fall.notes.length>=3);assert(CUES.fall.notes[0][1]>CUES.fall.notes.at(-1)[1]);assert.equal(CUES.victory.notes.length,6);
const scheduled=[];const param=()=>({value:1,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}});
class FakeContext{constructor(){this.state='suspended';this.currentTime=1;this.destination={};}async resume(){this.state='running';}createGain(){return{gain:param(),connect(){},disconnect(){}};}createOscillator(){return{frequency:param(),connect(){},disconnect(){},start(t){scheduled.push(t);},stop(){}};}}
const sound=createSound({Context:FakeContext});assert.equal(await sound.play('fall'),false);const ready=sound.unlock();assert.equal(await sound.play('fall'),true);await ready;assert.equal(scheduled.length,3);sound.mute(true);assert.equal(await sound.play('victory'),false);sound.mute(false);assert.equal(await sound.play('victory'),true);assert.equal(scheduled.length,9);sound.stop();console.log('Audio: activation, descending fall cue, victory cue and mute PASS');

import {games,maze,mazeStart,mazeMove,memoryStart,memoryFlip,memoryClose,circuitStart,circuitToggle,circuitSolution,catchStart,catchMove,catchTick} from './arcade-core.mjs';
assert.equal(games.length,5);assert.equal(new Set(games.map(g=>g.kind)).size,5);
const queue=[[mazeStart(),[]]],seen=new Set();let route=null;while(queue.length){const [s,p]=queue.shift(),key=s.x+','+s.y;if(seen.has(key))continue;seen.add(key);if(s.won){route=p;break;}for(const d of ['up','down','left','right']){const n=mazeMove(s,d);if(n!==s)queue.push([n,[...p,d]]);}}assert(route);console.log('Maze solved in',route.length,'moves');
let m=memoryStart();m=memoryFlip(m,0);m=memoryFlip(m,1);assert.equal(m.open.length,2);assert.equal(memoryFlip(m,2),m);m=memoryClose(m);for(const i of [0,2,1,4,3,6,5,7])m=memoryFlip(m,i);assert(m.won);
let c=circuitStart();assert(!c.won);for(const i of circuitSolution)c=circuitToggle(c,i);assert(c.won);
let star=catchStart();for(let i=0;i<40;i++)star=catchTick(star);assert.equal(star.missed,1);for(let r=0;r<5;r++){star=catchMove(star,star.target);for(let i=0;i<40;i++)star=catchTick(star);}assert(star.won);assert.equal(star.caught,5);console.log('All five game mechanics PASS');
