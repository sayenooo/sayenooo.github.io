// Deterministic educational algorithms, using only synthetic data.
export function dataset(mode='clusters'){
 const centers=mode==='overlap'?[[.37,.38],[.62,.42],[.5,.67]]:[[.23,.25],[.76,.30],[.49,.78]];
 return centers.flatMap(([cx,cy],c)=>Array.from({length:24},(_,i)=>{
  const a=i*2.399963+c*.87,r=Math.sqrt((i+.5)/24)*(mode==='overlap'?.25:.145);
  return {x:Math.max(.025,Math.min(.975,cx+Math.cos(a)*r)),y:Math.max(.025,Math.min(.975,cy+Math.sin(a)*r))};
 }));
}
const distance=(a,b)=>(a.x-b.x)**2+(a.y-b.y)**2;
export function initialize(points,k){
 if(!Number.isInteger(k)||k<2||k>5||points.length<k)throw Error('Invalid cluster count');
 const centers=[{...points[0]}];
 while(centers.length<k){let best=points[0],score=-1;for(const p of points){const d=Math.min(...centers.map(c=>distance(p,c)));if(d>score){score=d;best=p}}centers.push({...best})}
 return summarize(points,centers,0,false);
}
function summarize(points,centers,iteration,converged){
 const assignments=points.map(p=>centers.reduce((best,c,i)=>distance(p,c)<distance(p,centers[best])?i:best,0));
 const inertia=points.reduce((sum,p,i)=>sum+distance(p,centers[assignments[i]]),0);
 return {centers,assignments,inertia,iteration,converged};
}
export function iterate(points,state){
 if(state.converged)return state;
 const centers=state.centers.map((c,i)=>{const members=points.filter((_,j)=>state.assignments[j]===i);return members.length?{x:members.reduce((s,p)=>s+p.x,0)/members.length,y:members.reduce((s,p)=>s+p.y,0)/members.length}:{...c}});
 const next=summarize(points,centers,state.iteration+1,false);
 next.converged=next.assignments.every((a,i)=>a===state.assignments[i])&&centers.every((c,i)=>distance(c,state.centers[i])<1e-12);
 return next;
}
export function classify(points,q,k){
 const nearest=points.map((p,i)=>({i,label:p.label,d:distance(p,q)})).sort((a,b)=>a.d-b.d||a.i-b.i).slice(0,k);
 const votes=nearest.reduce((v,p)=>(v[p.label]++,v),[0,0]);return {nearest,votes,label:votes[1]>votes[0]?1:0};
}
export function labeledData(){
 return Array.from({length:40},(_,i)=>{const x=.1+((i*17)%37)/46,y=.1+((i*23+5)%41)/51;return {x,y,label:x+.65*y+(i%7===0?.18:-.02)>.83?1:0}});
}
