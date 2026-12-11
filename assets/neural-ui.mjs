import {createNetwork,train,metrics,XOR} from './neural-core.mjs';
const el=id=>document.getElementById(id),ns='http://www.w3.org/2000/svg';
function add(svg,t,attrs,content){const node=document.createElementNS(ns,t);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,String(v));if(content!==undefined)node.textContent=content;svg.append(node);return node}
let model,history;
function network(){const svg=el('nn-network');svg.replaceChildren();const ys=Array.from({length:model.width},(_,j)=>38+j*(154/Math.max(1,model.width-1))),inputs=[80,150],out=115;
function edge(x1,y1,x2,y2,w){add(svg,'line',{x1,y1,x2,y2,stroke:w>=0?'#63caff':'#e5ac70','stroke-width':Math.min(5,.6+Math.abs(w)*.85),opacity:.65})}
ys.forEach((y,j)=>{inputs.forEach((iy,k)=>edge(45,iy,170,y,model.w[j][k]));edge(170,y,295,out,model.v[j])});
function node(x,y,r,label){add(svg,'circle',{cx:x,cy:y,r,fill:'#101827',stroke:'#79c9ff','stroke-width':1.5});add(svg,'text',{x,y:y+3,'text-anchor':'middle','font-size':9,fill:'#d7e8ff'},label)}
inputs.forEach((y,j)=>node(45,y,13,'x'+(j+1)));ys.forEach((y,j)=>node(170,y,model.width===8?8:12,'h'+(j+1)));node(295,out,15,'p');
[['INPUT',45],['HIDDEN',170],['OUTPUT',295]].forEach(([t,x])=>add(svg,'text',{x,y:218,'text-anchor':'middle','font-size':9,fill:'currentColor',opacity:.7},t));}
function lossPlot(){const svg=el('nn-loss-plot');svg.replaceChildren();const max=Math.max(.8,...history.map(p=>p.loss))*1.05,last=Math.max(1,model.epoch),X=e=>34+e/last*286,Y=v=>196-v/max*172;
for(let i=0;i<=4;i++){const v=max*i/4;add(svg,'line',{x1:34,x2:320,y1:Y(v),y2:Y(v),stroke:'currentColor',opacity:.13});add(svg,'text',{x:29,y:Y(v)+3,'text-anchor':'end','font-size':9,fill:'currentColor',opacity:.8},v.toFixed(2))}
add(svg,'path',{d:history.map((p,i)=>(i?'L':'M')+X(p.epoch)+' '+Y(p.loss)).join(' '),fill:'none',stroke:'#63caff','stroke-width':2});const end=history.at(-1);add(svg,'circle',{cx:X(end.epoch),cy:Y(end.loss),r:3,fill:'#63caff'});add(svg,'text',{x:34,y:215,'font-size':9,fill:'currentColor'},'0');add(svg,'text',{x:320,y:215,'font-size':9,fill:'currentColor','text-anchor':'end'},String(model.epoch)+' epochs')}
function render(){const m=metrics(model);el('nn-epoch').textContent=model.epoch;el('nn-loss').textContent=m.loss.toFixed(4);el('nn-accuracy').textContent=m.correct+'/4';const host=el('nn-predictions');host.replaceChildren();XOR.forEach((row,i)=>{const box=document.createElement('div'),lab=document.createElement('span'),val=document.createElement('strong'),target=document.createElement('span');lab.textContent=row.x.join(' XOR ');val.textContent=m.predictions[i].toFixed(3);target.textContent='Target '+row.y;box.append(lab,val,target);host.append(box)});network();lossPlot()}
function reset(){model=createNetwork(Number(el('nn-width').value),el('nn-activation').value);history=[{epoch:0,loss:metrics(model).loss}];render()}
function run(count){const rate=Number(el('nn-rate').value);for(let i=0;i<count;i+=25){train(model,rate,Math.min(25,count-i));history.push({epoch:model.epoch,loss:metrics(model).loss})}if(history.length>1000)history=[history[0],...history.slice(-999)];render()}
el('nn-width').addEventListener('change',reset);el('nn-activation').addEventListener('change',reset);el('nn-reset').addEventListener('click',reset);el('nn-step').addEventListener('click',()=>run(100));el('nn-run').addEventListener('click',()=>run(2500));reset();
