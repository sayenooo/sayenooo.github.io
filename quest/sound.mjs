// Original synthesized game cues; no audio downloads.
export const CUES={
 jump:{wave:'square',volume:.035,notes:[[0,330,.11,620]]},
 land:{wave:'triangle',volume:.045,notes:[[0,140,.08,85]]},
 collect:{wave:'triangle',volume:.10,notes:[[0,659.25,.14],[.10,880,.19]]},
 portal:{wave:'triangle',volume:.10,notes:[[0,523.25,.15],[.11,659.25,.15],[.22,987.77,.28]]},
 fall:{wave:'triangle',volume:.13,notes:[[0,392,.16,330],[.16,293.66,.18,220],[.34,196,.28,98]]},
 victory:{wave:'triangle',volume:.12,notes:[[0,523.25,.16],[.14,659.25,.16],[.28,783.99,.16],[.42,659.25,.16],[.56,880,.18],[.72,1046.5,.42]]},
 restart:{wave:'triangle',volume:.045,notes:[[0,261.63,.1],[.1,392,.12]]}
};
export function createSound({Context,report=()=>{}}={}){
 let ctx=null,bus=null,muted=false,pending=null,generation=0;
 const voices=new Set();
 function status(){report(muted?'muted':ctx?.state==='running'?'ready':ctx?'locked':'waiting');}
 function unlock(){if(muted||!Context)return Promise.resolve(false);try{
  if(!ctx){ctx=new Context();bus=ctx.createGain();bus.gain.value=.75;bus.connect(ctx.destination);ctx.onstatechange=status;}
  if(ctx.state==='running'){status();return Promise.resolve(true);}
  if(!pending)pending=Promise.resolve(ctx.resume()).then(()=>ctx.state==='running',()=>false).finally(()=>{pending=null;status();});
  return pending;
 }catch{status();return Promise.resolve(false);}}
 function stop(){generation++;for(const voice of voices){try{voice.stop();}catch{}}voices.clear();}
 function mute(value){muted=Boolean(value);if(muted)stop();if(bus)bus.gain.value=muted?0:.75;status();}
 function play(name){const cue=CUES[name];if(muted||!cue||!ctx)return Promise.resolve(false);const token=generation;
  const ready=ctx.state==='running'?Promise.resolve(true):pending||Promise.resolve(false);
  return ready.then(ok=>{if(!ok||muted||token!==generation||ctx.state!=='running')return false;
   const start=ctx.currentTime+.012;
   for(const [delay,freq,duration,end] of cue.notes){const at=start+delay,o=ctx.createOscillator(),g=ctx.createGain();o.type=cue.wave;o.frequency.setValueAtTime(freq,at);if(end)o.frequency.exponentialRampToValueAtTime(end,at+duration);g.gain.setValueAtTime(.001,at);g.gain.linearRampToValueAtTime(cue.volume,at+.012);g.gain.exponentialRampToValueAtTime(.001,at+duration);o.connect(g);g.connect(bus);voices.add(o);o.onended=()=>{voices.delete(o);o.disconnect();g.disconnect();};o.start(at);o.stop(at+duration+.025);}
   return true;
  }).catch(()=>false);
 }
 return {unlock,play,mute,stop};
}
