import assert from 'node:assert/strict';import {initial,step} from './core.mjs';
let s=initial();const go=t=>{for(let i=0;i<250&&Math.abs(s.x-t)>4;i++)s=step(s,{right:s.x<t,left:s.x>t});};const idle=(n=90)=>{for(let i=0;i<n;i++)s=step(s)};const jumpTo=t=>{s=step(s,{jump:true,right:true});go(t);idle();};
let p=step(initial(),{jump:true});assert(p.y<initial().y);assert(!p.grounded);assert(!step({...initial(),x:751},{right:true}).won);
go(137);s=step(s,{jump:true});idle();assert(s.collected.includes('DATA'));go(222);idle();jumpTo(359);if(!s.collected.includes('MODEL')){s=step(s,{jump:true});idle();}go(492);idle();jumpTo(639);if(!s.collected.includes('DEPLOY')){s=step(s,{jump:true});idle();}go(755);idle();assert(s.won);assert.equal(s.deaths,0);assert.equal(s.collected.length,3);
let dead={...initial(),x:260,y:455,vy:9,collected:['DATA']};dead=step(dead);assert.equal(dead.deaths,1);assert.deepEqual(dead.collected,['DATA']);console.log('Platformer: physics, relics, locked portal, full route, respawn PASS');

import {CUES,createSound} from './sound.mjs';
assert(CUES.fall.notes.length>=3);assert(CUES.fall.notes[0][1]>CUES.fall.notes.at(-1)[1]);assert.equal(CUES.victory.notes.length,6);
const scheduled=[];const param=()=>({value:1,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}});
class FakeContext{constructor(){this.state='suspended';this.currentTime=1;this.destination={};}async resume(){this.state='running';}createGain(){return{gain:param(),connect(){},disconnect(){}};}createOscillator(){return{frequency:param(),connect(){},disconnect(){},start(t){scheduled.push(t);},stop(){}};}}
const sound=createSound({Context:FakeContext});assert.equal(await sound.play('fall'),false);const ready=sound.unlock();assert.equal(await sound.play('fall'),true);await ready;assert.equal(scheduled.length,3);sound.mute(true);assert.equal(await sound.play('victory'),false);sound.mute(false);assert.equal(await sound.play('victory'),true);assert.equal(scheduled.length,9);sound.stop();console.log('Audio: activation, descending fall cue, victory cue and mute PASS');
