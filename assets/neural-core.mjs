// Educational 2-H-1 MLP, full-batch gradient descent on the four XOR samples.
export const XOR=[{x:[0,0],y:0},{x:[0,1],y:1},{x:[1,0],y:1},{x:[1,1],y:0}];
const sigmoid=z=>1/(1+Math.exp(-Math.max(-60,Math.min(60,z))));
export function createNetwork(width=4,activation='tanh',seed=42){
 if(![2,4,8].includes(width)||!['tanh','relu','sigmoid'].includes(activation))throw Error('Invalid architecture');
 let s=seed>>>0;const rand=()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return (s/4294967296-.5)*2};
 return {width,activation,w:Array.from({length:width},()=>[rand(),rand()]),b:Array.from({length:width},()=>rand()*.3),v:Array.from({length:width},()=>rand()),c:0,epoch:0};
}
const act=(z,a)=>a==='relu'?Math.max(0,z):a==='sigmoid'?sigmoid(z):Math.tanh(z);
const deriv=(z,h,a)=>a==='relu'?(z>0?1:0):a==='sigmoid'?h*(1-h):1-h*h;
export function forward(m,x){
 const z=m.w.map((w,j)=>w[0]*x[0]+w[1]*x[1]+m.b[j]),h=z.map(v=>act(v,m.activation)),logit=h.reduce((s,v,j)=>s+v*m.v[j],m.c);
 return {z,h,logit,p:sigmoid(logit)};
}
export function metrics(m){let loss=0,correct=0;const predictions=XOR.map(({x,y})=>{const {p,logit}=forward(m,x);loss+=Math.max(logit,0)-y*logit+Math.log1p(Math.exp(-Math.abs(logit)));correct+=Number(Number(p>=.5)===y);return p});return {loss:loss/4,correct,predictions}}
export function gradients(m){
 const g={w:m.w.map(()=>[0,0]),b:m.b.map(()=>0),v:m.v.map(()=>0),c:0};
 for(const {x,y} of XOR){const {z,h,p}=forward(m,x),d=(p-y)/4;g.c+=d;for(let j=0;j<m.width;j++){g.v[j]+=d*h[j];const dh=d*m.v[j]*deriv(z[j],h[j],m.activation);g.b[j]+=dh;g.w[j][0]+=dh*x[0];g.w[j][1]+=dh*x[1]}}
 return g;
}
export function train(m,rate=.3,epochs=1){
 if(!Number.isFinite(rate)||rate<=0||rate>1||!Number.isInteger(epochs)||epochs<1||epochs>5000)throw Error('Invalid training parameters');
 for(let i=0;i<epochs;i++){const g=gradients(m);m.c-=rate*g.c;for(let j=0;j<m.width;j++){m.v[j]-=rate*g.v[j];m.b[j]-=rate*g.b[j];for(let k=0;k<2;k++)m.w[j][k]-=rate*g.w[j][k]}m.epoch++}
 return m;
}
