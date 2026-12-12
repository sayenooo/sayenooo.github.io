import assert from 'node:assert/strict';import {levels,initial,step,nextLevel} from './core.mjs';
assert.equal(levels.length,10);assert.equal(new Set(levels.map(l=>l.name)).size,10);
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
console.log('Campaign: all 10 levels, locked portal, next level, final guard and respawn PASS');
import {CUES,createSound} from './sound.mjs';
assert(CUES.fall.notes.length>=3);assert(CUES.fall.notes[0][1]>CUES.fall.notes.at(-1)[1]);assert.equal(CUES.victory.notes.length,6);
const scheduled=[];const param=()=>({value:1,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}});
class FakeContext{constructor(){this.state='suspended';this.currentTime=1;this.destination={};}async resume(){this.state='running';}createGain(){return{gain:param(),connect(){},disconnect(){}};}createOscillator(){return{frequency:param(),connect(){},disconnect(){},start(t){scheduled.push(t);},stop(){}};}}
const sound=createSound({Context:FakeContext});assert.equal(await sound.play('fall'),false);const ready=sound.unlock();assert.equal(await sound.play('fall'),true);await ready;assert.equal(scheduled.length,3);sound.mute(true);assert.equal(await sound.play('victory'),false);sound.mute(false);assert.equal(await sound.play('victory'),true);assert.equal(scheduled.length,9);sound.stop();console.log('Audio: activation, descending fall cue, victory cue and mute PASS');
