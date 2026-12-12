// Deterministic scalar gradient descent on L(w)=(w-2)^2.
export const optimum=2;
export const loss=w=>(w-optimum)**2;
export const gradient=w=>2*(w-optimum);
export function start(w,rate){if(!Number.isFinite(w)||!Number.isFinite(rate)||rate<=0||rate>1.2)throw new RangeError('Invalid starting configuration');return {rate,values:[w],status:loss(w)<=1e-8?'converged':'ready'};}
export function step(s){if(s.status==='converged'||s.status==='diverged'||s.status==='limit')return s;const w=s.values.at(-1),next=w-s.rate*gradient(w);const values=[...s.values,next];return {rate:s.rate,values,status:loss(next)<=1e-8?'converged':Math.abs(next-optimum)>100?'diverged':values.length>=31?'limit':'running'};}
export function run(s){let result=s;for(let i=0;i<30;i++){const next=step(result);if(next===result)break;result=next;}return result;}
