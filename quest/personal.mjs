import {start as gdStart,step as gdStep,run as gdRun,loss as gdLoss} from './gradient-core.mjs?v=31';
import {loraData,ragData,ragNames,bestRetrieval} from './language-evidence.mjs?v=24';
import {getHttp,models as msModels,phases as msPhases} from './ml-systems-evidence.mjs?v=23';
import {compare as healthcarCompare} from './healthcar-evidence.mjs?v=22';
import {answerGuide} from './guide-core.mjs?v=18';
import {dataset,initialize,iterate} from '../assets/playground-core.mjs';
const root=document.querySelector('#portfolio.personal');const $=s=>root.querySelector(s);const $$=s=>[...root.querySelectorAll(s)];
let category='all';
const search=$('#project-search');
function filterProjects(){const terms=search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let count=0;$$('.personal-project').forEach(p=>{const matches=terms.every(t=>p.textContent.toLowerCase().includes(t));p.hidden=!matches||(category!=='all'&&p.dataset.category!==category);if(!p.hidden)count++;});$('#personal-project-count').textContent=count+' project'+(count===1?'':'s');$('#project-empty').hidden=count!==0;}
$$('[data-project-filter]').forEach(b=>b.addEventListener('click',()=>{category=b.dataset.projectFilter;$$('[data-project-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));filterProjects();}));
search.addEventListener('input',filterProjects);$('#clear-project-search').addEventListener('click',()=>{search.value='';filterProjects();search.focus();});
const nav=$$('[data-nav]'),panels=$$('[data-panel]'),caseIds=["case-healthcar","case-ml-systems","case-lora","case-rag"];
let currentPage=null,currentHash=null;
function pageHeading(){return panels.find(p=>!p.hidden)?.querySelector('h2');}
function focusPage(){const heading=pageHeading();if(heading){heading.tabIndex=-1;heading.focus({preventScroll:true});}}
function route({focus=false,restore=false,force=false}={}){
 if(root.hidden){currentPage=null;currentHash=null;document.title='Zhansaya Kenzhalieva — The ML Quest';return;}
 const hash=location.hash.slice(1)||'portfolio',alias=['experience','stack'].includes(hash)?'about':hash;
 const id=panels.some(p=>p.dataset.panel===alias)?alias:'portfolio';
 if(!force&&currentPage===id&&currentHash===hash)return;
 currentPage=id;currentHash=hash;
 panels.forEach(p=>p.hidden=p.dataset.panel!==id);
 const navId=caseIds.includes(id)?'work':id,label=pageHeading()?.textContent?.trim();
 document.title=id==='portfolio'?'Zhansaya Kenzhalieva — Digital Studio':(label||'Digital Studio')+' | Zhansaya Kenzhalieva';
 nav.forEach(n=>{const active=n.dataset.nav===navId;n.classList.toggle('active',active);if(active)n.setAttribute('aria-current','page');else n.removeAttribute('aria-current');});
 if(['experience','stack'].includes(hash))document.getElementById(hash).open=true;
 if(focus)focusPage();
 const y=restore&&Number.isFinite(history.state?.studioScroll)?history.state.studioScroll:0;
 window.scrollTo({top:y,behavior:'instant'});
}
function navigate(target){
 if(location.hash!==target){history.replaceState({...history.state,studioScroll:window.scrollY},'');history.pushState({studioScroll:0},'',target);}
 route({focus:true,force:true});
}
root.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;const target=a.getAttribute('href');if(!target||target==='#')return;e.preventDefault();navigate(target);});
window.addEventListener('popstate',()=>route({focus:true,restore:true}));
window.addEventListener('hashchange',()=>route({focus:true,restore:true}));
new MutationObserver(()=>route()).observe(root,{attributes:true,attributeFilter:['hidden']});
$('.studio-skip-content').addEventListener('click',()=>{focusPage();pageHeading()?.scrollIntoView({block:'start',behavior:'instant'});});
route();
$$('[data-case]').forEach(button=>button.addEventListener('click',()=>navigate('#'+caseIds[Number(button.dataset.case)])));
const featured=$$('.studio-case');let featureIndex=0;
function showFeature(index){featureIndex=(index+featured.length)%featured.length;const card=featured[featureIndex],cover=card.querySelector('.case-cover'),source=card.querySelector('.case-source');$('#feature-index').textContent=String(featureIndex+1).padStart(2,'0')+' / '+String(featured.length).padStart(2,'0');$('#feature-kind').textContent=cover.querySelector('.cover-kind').textContent;$('#feature-title').textContent=source.querySelector('h3').textContent;$('#feature-question').textContent=cover.querySelector('.cover-question').textContent;$('#feature-metric').textContent=source.querySelector('.personal-result b').textContent;$('#feature-scope').textContent=source.querySelector('.personal-result span').textContent;const art=cover.querySelector('svg').cloneNode(true);for(const e of art.querySelectorAll('[id]')){const old=e.id;e.id='feature-'+old;for(const child of art.querySelectorAll('*'))for(const attr of Array.from(child.attributes)){if(attr.value.includes('url(#'+old+')'))child.setAttribute(attr.name,attr.value.replaceAll('url(#'+old+')','url(#feature-'+old+')'));}}$('#feature-art').replaceChildren(art);$('#feature-art').dataset.project=art.dataset.illustration;$$('[data-feature]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.feature)===featureIndex)));}
$('#feature-prev').addEventListener('click',()=>showFeature(featureIndex-1));$('#feature-next').addEventListener('click',()=>showFeature(featureIndex+1));$$('[data-feature]').forEach(b=>b.addEventListener('click',()=>showFeature(Number(b.dataset.feature))));$('#feature-open').addEventListener('click',()=>navigate('#'+caseIds[featureIndex]));showFeature(0);

$$('[data-copy-case]').forEach(button=>button.addEventListener('click',async()=>{const url=new URL('/quest/',location.origin);url.hash=button.dataset.copyCase;const status=$('[data-copy-status="'+button.dataset.copyCase+'"]');try{await navigator.clipboard.writeText(url.href);status.textContent='Link copied!';}catch{status.textContent=url.href;}}));
const pts=[[17,24,0],[22,47,0],[28,34,0],[31,61,0],[39,43,0],[42,28,0],[48,54,0],[52,70,1],[62,50,1],[65,74,1],[71,39,1],[74,62,1],[83,77,1],[87,51,1],[80,88,1],[30,76,0]];
const svg=$('#personal-knn'),x=$('#personal-x'),y=$('#personal-y'),k=$('#personal-k');const ns='http://www.w3.org/2000/svg';
function el(tag,attrs){const e=document.createElementNS(ns,tag);for(const [key,v] of Object.entries(attrs))e.setAttribute(key,v);return e;}
function sx(v){return 22+v*2.96;}function sy(v){return 238-v*2.16;}
function draw(){const qx=Number(x.value),qy=Number(y.value),n=Number(k.value);$('#personal-x-value').value=qx;$('#personal-y-value').value=qy;const nearest=pts.map((p,i)=>({p,i,d:(p[0]-qx)**2+(p[1]-qy)**2})).sort((a,b)=>a.d-b.d||a.i-b.i).slice(0,n);const a=nearest.filter(o=>o.p[2]===0).length,b=n-a;const ink=root.dataset.theme==='dark'?'#c6d7ef':'#354c70';svg.replaceChildren();for(let i=0;i<=100;i+=20){svg.append(el('path',{d:'M'+sx(i)+' 22V238M22 '+sy(i)+'H318',stroke:ink,opacity:.15,fill:'none'}));}for(const {p} of nearest)svg.append(el('line',{x1:sx(qx),y1:sy(qy),x2:sx(p[0]),y2:sy(p[1]),stroke:ink,'stroke-dasharray':'4 4',opacity:.65}));for(const [i,p] of pts.entries())svg.append(el('circle',{cx:sx(p[0]),cy:sy(p[1]),r:nearest.some(o=>o.i===i)?7:5,fill:p[2]?'#e88747':'#5278e9',stroke:nearest.some(o=>o.i===i)?ink:'none','stroke-width':1.4}));const xx=sx(qx),yy=sy(qy);svg.append(el('path',{d:'M'+xx+' '+(yy-9)+'L'+(xx+9)+' '+yy+' '+xx+' '+(yy+9)+' '+(xx-9)+' '+yy+'Z',fill:a>b?'#5278e9':'#e88747',stroke:ink,'stroke-width':2}));$('#personal-prediction').textContent=a>b?'Class A':'Class B';$('#personal-votes').textContent=a+' A / '+b+' B votes';}
[x,y,k].forEach(e=>e.addEventListener('input',draw));$('#personal-reset').addEventListener('click',()=>{x.value=y.value='50';k.value='3';draw();});draw();
$('#personal-copy').addEventListener('click',async()=>{const email='dearsayaaa@gmail.com';try{await navigator.clipboard.writeText(email);$('#personal-copy-status').textContent='Email copied!';}catch{$('#personal-copy-status').textContent='Copy manually: '+email;}});

svg.addEventListener('pointerdown',e=>{const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const matrix=svg.getScreenCTM();if(!matrix)return;const q=p.matrixTransform(matrix.inverse());x.value=String(Math.round(Math.max(0,Math.min(100,(q.x-22)/2.96))));y.value=String(Math.round(Math.max(0,Math.min(100,(238-q.y)/2.16))));draw();});
$$('[data-lab]').forEach(b=>b.addEventListener('click',()=>{for(const name of ['knn','kmeans','gradient'])$('#'+name+'-lab').hidden=name!==b.dataset.lab;$$('[data-lab]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));}));
const kmData=$('#studio-km-data'),kmK=$('#studio-km-k'),kmSvg=$('#studio-km-plot');let points,kmState;
const palette=['#86aaff','#edac78','#6ecfb4','#c8a5ee','#e8d477'];
function kmDraw(){kmSvg.replaceChildren();for(let i=0;i<=100;i+=20)kmSvg.append(el('path',{d:'M'+sx(i)+' 22V238M22 '+sy(i)+'H318',stroke:'#9db4d6',opacity:.15,fill:'none'}));points.forEach((p,i)=>kmSvg.append(el('circle',{cx:sx(p.x*100),cy:sy(p.y*100),r:4,fill:palette[kmState.assignments[i]],opacity:.85})));kmState.centers.forEach((p,i)=>{const xx=sx(p.x*100),yy=sy(p.y*100);kmSvg.append(el('circle',{cx:xx,cy:yy,r:9,fill:'#0f1a2d',stroke:palette[i],'stroke-width':2}));kmSvg.append(el('path',{d:'M'+(xx-5)+' '+yy+'h10M'+xx+' '+(yy-5)+'v10',stroke:palette[i],'stroke-width':2}));});$('#studio-km-iteration').textContent=kmState.iteration;$('#studio-km-inertia').textContent=kmState.inertia.toFixed(4);$('#studio-km-status').textContent=kmState.converged?'Converged':kmState.iteration?'Ready for next iteration':'Initialized';$('#studio-km-step').disabled=kmState.converged;$('#studio-km-run').disabled=kmState.converged;}
function kmReset(){points=dataset(kmData.value);kmState=initialize(points,Number(kmK.value));kmDraw();}
function kmStep(){kmState=iterate(points,kmState);kmDraw();}
kmData.addEventListener('change',kmReset);kmK.addEventListener('change',kmReset);$('#studio-km-step').addEventListener('click',kmStep);$('#studio-km-reset').addEventListener('click',kmReset);$('#studio-km-run').addEventListener('click',()=>{for(let i=0;i<100&&!kmState.converged;i++)kmState=iterate(points,kmState);kmDraw();if(!kmState.converged)$('#studio-km-status').textContent='Iteration limit reached';});kmReset();

const searchDialog=$('#studio-search-dialog'),quickInput=$('#studio-search-input'),quickResults=$('#studio-search-results');
const quickItems=[
 {name:'Home',kind:'PAGE',id:'portfolio',terms:'home introduction'},
 {name:'Project collection',kind:'PAGE',id:'work',terms:'gallery projects research'},
 {name:'AI Lab',kind:'PLAYGROUND',id:'playground',terms:'knn k nearest neighbors kmeans k-means clustering classification algorithm'},
 {name:'My story',kind:'PAGE',id:'about',terms:'about education interests journey skills'},
 {name:'Research notes',kind:'PAGE',id:'notes',terms:'notes lessons research results limitations experiments baseline'},
 {name:'Contact',kind:'PAGE',id:'contact',terms:'email github linkedin'},
 ...caseIds.map((id,i)=>({name:featured[i].querySelector('.case-source h3').textContent,kind:'PROJECT',id,terms:featured[i].textContent.toLowerCase()}))
];let quickMatches=[],quickIndex=0;
function renderQuick(){const words=quickInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);quickMatches=quickItems.filter(item=>words.every(word=>(item.name+' '+item.terms+' '+item.kind).toLowerCase().includes(word)));quickIndex=0;quickResults.replaceChildren();quickMatches.forEach((item,i)=>{const b=document.createElement('button');b.type='button';b.className='quick-result';const t=document.createElement('span');t.textContent=item.name;const kind=document.createElement('small');kind.textContent=item.kind+' ↗';b.append(t,kind);b.addEventListener('click',()=>openQuick(i));quickResults.append(b);});$('#studio-search-status').textContent=quickMatches.length?quickMatches.length+' results':'No matches. Try a different search.';markQuick();}
function markQuick(){Array.from(quickResults.children).forEach((b,i)=>b.classList.toggle('selected',i===quickIndex));}
function openQuick(i){const item=quickMatches[i];if(!item)return;searchDialog.close();navigate('#'+item.id);}
function showQuick(){if(root.hidden||searchDialog.open)return;quickInput.value='';renderQuick();searchDialog.showModal();quickInput.focus();}
$('#studio-search-open').addEventListener('click',showQuick);$('#studio-search-close').addEventListener('click',()=>searchDialog.close());searchDialog.addEventListener('click',e=>{if(e.target===searchDialog)searchDialog.close();});quickInput.addEventListener('input',renderQuick);
searchDialog.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();searchDialog.close();return;}if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(quickMatches.length){quickIndex=(quickIndex+(e.key==='ArrowDown'?1:-1)+quickMatches.length)%quickMatches.length;markQuick();quickResults.children[quickIndex].scrollIntoView({block:'nearest'});}}else if(e.key==='Enter'&&e.target===quickInput){e.preventDefault();openQuick(quickIndex);}});
document.addEventListener('keydown',e=>{if(!root.hidden&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();showQuick();}});

const guideDialog=$('#guide-dialog'),guideInput=$('#guide-input'),guideLog=$('#guide-messages');
const originalGuide=guideLog.firstElementChild.cloneNode(true);
function showGuide(){if(root.hidden||guideDialog.open)return;guideDialog.showModal();guideInput.focus();}
function appendGuide(kind,message,links=[]){const wrap=document.createElement('div');wrap.className=kind==='user'?'guide-user':'guide-answer';const title=document.createElement('b');title.textContent=kind==='user'?'You':'Studio Guide';const p=document.createElement('p');p.textContent=message;wrap.append(title,p);if(links.length){const row=document.createElement('div');row.className='guide-links';for(const item of links){const a=document.createElement('a');a.href='#'+item.id;a.textContent=item.title+' ↗';a.addEventListener('click',()=>guideDialog.close());row.append(a);}wrap.append(row);}guideLog.append(wrap);while(guideLog.children.length>41)guideLog.firstElementChild.remove();guideLog.scrollTop=guideLog.scrollHeight;}
function askGuide(q){q=String(q).trim().slice(0,220);if(!q)return;appendGuide('user',q);const answer=answerGuide(q);appendGuide('answer',answer.text,answer.links);guideInput.value='';guideInput.focus();}
$('#guide-open').addEventListener('click',showGuide);$('#guide-header-open').addEventListener('click',showGuide);$('#guide-close').addEventListener('click',()=>guideDialog.close());guideDialog.addEventListener('click',e=>{if(e.target===guideDialog)guideDialog.close();});$('#guide-form').addEventListener('submit',e=>{e.preventDefault();askGuide(guideInput.value);});$$('[data-guide-prompt]').forEach(b=>b.addEventListener('click',()=>askGuide(b.dataset.guidePrompt)));$('#guide-reset').addEventListener('click',()=>{guideLog.replaceChildren(originalGuide.cloneNode(true));guideInput.value='';guideInput.focus();});

guideDialog.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();guideDialog.close();}});

const hcTask=$('#hc-task');
function drawHealthcar(){const r=healthcarCompare(hcTask.value), values=[['Candidate / selected',r.model], [r.baselineName,r.baseline]];if(r.drift!==null)values.push(['Drift',r.drift]);const max=Math.max(...values.map(v=>v[1]));const bars=$('#hc-bars');bars.replaceChildren();for(const [i,[label,value]] of values.entries()){const row=document.createElement('div');row.className='chart-row';const head=document.createElement('div');const name=document.createElement('span');name.textContent=label;const number=document.createElement('b');number.textContent=String(value);head.append(name,number);const track=document.createElement('div');track.className='chart-track';const fill=document.createElement('i');fill.className=i===0?'measured':'baseline';fill.style.width=(100*value/max)+'%';track.append(fill);row.append(head,track);bars.append(row);}$('#hc-unit').textContent='MAE · '+r.unit+' · lower is better';$('#hc-comparison-label').textContent='VS '+r.baselineName.toUpperCase();$('#hc-delta').textContent=Math.abs(r.relative).toFixed(1)+'% '+(r.relative>=0?'lower':'higher');$('#hc-scope').textContent=r.note;}
hcTask.addEventListener('change',drawHealthcar);drawHealthcar();

const msMetrics={successful_rps:['Throughput · requests/s · higher is better',2],p95_ms:['P95 HTTP latency · ms · lower is better',2],p99_ms:['P99 HTTP latency · ms · lower is better',2],mean_batch_size:['Mean batch size · descriptive',2],bytes:['Artifact size · bytes · lower is smaller',0],accuracy:['Accuracy · % · higher is better',2],macro_f1:['Macro F1 · % · higher is better',2],p95_1:['Batch 1 P95 forward latency · ms · lower is better',6],p95_32:['Batch 32 P95 forward latency · ms · lower is better',6]};
function msBars(container,values,digits,highlight=null){container.replaceChildren();const max=Math.max(...values.map(v=>v[1]));for(const [i,[label,value]] of values.entries()){const row=document.createElement('div');row.className='chart-row';const head=document.createElement('div'),name=document.createElement('span'),number=document.createElement('b');name.textContent=label;number.textContent=value.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits});head.append(name,number);const track=document.createElement('div');track.className='chart-track';const bar=document.createElement('i');bar.className=(highlight===null?i===values.length-1:highlight.includes(label))?'measured':'baseline';bar.style.width=(value/max*100)+'%';track.append(bar);row.append(head,track);container.append(row);}}
function msRelative(v){return Math.abs(v).toFixed(1)+'% '+(v<0?'lower':v>0?'higher':'difference');}
function drawMsHttp(){const metric=$('#ms-metric').value;const r=getHttp($('#ms-run').value,$('#ms-concurrency').value,metric);$('#ms-unit').textContent=msMetrics[metric][0];msBars($('#ms-bars'),[['Single · batch 1',r.single],['Dynamic · max 16',r.dynamic]],msMetrics[metric][1]);$('#ms-delta').textContent=msRelative(r.delta);$('#ms-note').textContent=r.success+' successful measured requests across these two settings, '+r.mismatches+' prediction mismatches. Dynamic batching did not consistently improve throughput across the retained runs.';$('#ms-source').href='https://github.com/sayenooo/sayenooo.github.io/actions/runs/'+r.run;}
function drawMsModel(){const k=$('#ms-model-metric').value;const values=[['PyTorch',msModels.pytorch[k]],['ONNX FP32',msModels.onnx_fp32[k]],['ONNX INT8',msModels.onnx_int8[k]]];$('#ms-model-unit').textContent=msMetrics[k][0];msBars($('#ms-model-bars'),values,msMetrics[k][1]);const a=values[1][1],b=values[2][1];$('#ms-model-delta').textContent=['accuracy','macro_f1'].includes(k)?(b-a).toFixed(2)+' pp':msRelative((b-a)/a*100);$('#ms-model-note').textContent=k==='bytes'?'Smaller artifact does not imply faster execution.':k.startsWith('p95')?'Forward-only CPU measurements; not HTTP or cloud latency.':'Historical known-test evaluation; not independent validation.';}
function drawMsHpa(){const r=msPhases[$('#ms-phase').value];$('#ms-replicas-label').textContent=r.ready+' ready / '+r.desired+' desired replicas';$('#ms-cpu').textContent='Reported CPU utilization: '+r.cpu_percent+'%';const target=$('#ms-replicas');target.replaceChildren();for(let i=0;i<3;i++){const node=document.createElement('span');node.className=i<r.ready?'ms-pod ready':'ms-pod';node.textContent='POD '+(i+1);target.append(node);}}
$$('[data-ms-mode]').forEach(b=>b.addEventListener('click',()=>{$$('[data-ms-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));for(const mode of ['http','model','hpa'])$('#ms-'+mode).hidden=mode!==b.dataset.msMode;}));['#ms-run','#ms-concurrency','#ms-metric'].forEach(s=>$(s).addEventListener('change',drawMsHttp));$('#ms-model-metric').addEventListener('change',drawMsModel);$('#ms-phase').addEventListener('change',drawMsHpa);drawMsHttp();drawMsModel();drawMsHpa();

const loraLabels={accuracy:'Accuracy',macro_f1:'Macro F1',positive_recall:'Positive recall',negative_recall:'Negative recall'};
function drawLora(){const d=loraData[$('#lora-dataset').value],k=$('#lora-metric').value;$('#lora-unit').textContent=loraLabels[k]+' · % · higher is better';msBars($('#lora-bars'),[['Base',d.models.base[k]*100],['TF-IDF',d.models.tfidf[k]*100],['LoRA',d.models.lora[k]*100]],2);$('#lora-gain').textContent='+'+(d.paired.mean*100).toFixed(2)+' pp accuracy vs base';$('#lora-interval').textContent='Descriptive 95% paired bootstrap: ['+d.paired.bootstrap95.map(x=>(x*100).toFixed(2)).join(', ')+'] pp';const m=d.models[$('#lora-model').value].confusion_matrix;for(let a=0;a<2;a++)for(let b=0;b<2;b++)$('#lora-c'+a+b).textContent=m[a][b];$('#lora-scope').textContent=d.scope;$('#lora-source').href='https://github.com/sayenooo/sayenooo.github.io/actions/runs/'+d.run;}
['#lora-dataset','#lora-metric','#lora-model'].forEach(s=>$(s).addEventListener('change',drawLora));drawLora();
const ragLabels={ndcgAt10:'nDCG@10',recallAt10:'Recall@10',recallAt100:'Recall@100',mrrAt10:'MRR@10',hitAt10:'Hit@10'};
function drawRag(){const k=$('#rag-metric').value;$('#rag-unit').textContent=ragLabels[k]+' · higher is better';const b=bestRetrieval(k);msBars($('#rag-bars'),Object.entries(ragData).map(([id,v])=>[ragNames[id],v[k]]),4,b.names);$('#rag-best').textContent=b.value.toFixed(4);$('#rag-delta').textContent=b.names.join(' / ')+' · +'+b.delta.toFixed(4)+' absolute vs BM25. Observed ranking only; no significance claim.';}
$('#rag-metric').addEventListener('change',drawRag);drawRag();

$$('[data-evidence-jump]').forEach(button=>button.addEventListener('click',()=>{const target=document.getElementById(button.dataset.evidenceJump);if(!target)return;target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});}));

// Research atlas: explicit conceptual links, independent of the collection filter.
const atlasDirections={"applied":{"cases":[0],"description":"Source-specific EV component experiments, time-series forecasting and baseline comparisons."},"systems":{"cases":[1],"description":"Model export, CPU serving, optimization benchmarks, monitoring and local autoscaling."},"language":{"cases":[2],"description":"Parameter-efficient adaptation, held-out evaluation and frozen-adapter transfer."},"retrieval":{"cases":[3],"description":"Lexical and dense search, reciprocal rank fusion and retrieval evaluation."},"evaluation":{"cases":[0,1,2,3],"description":"Every case compares measured outcomes against a reference or alternative under a documented protocol."}};
function selectAtlas(key){const item=atlasDirections[key];if(!item)return;$$('[data-atlas]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.atlas===key)));$$('[data-atlas-node]').forEach(n=>n.classList.toggle('atlas-dim',!item.cases.includes(Number(n.dataset.atlasNode))));$$('[data-atlas-project]').forEach(a=>{const related=item.cases.includes(Number(a.dataset.atlasProject));a.classList.toggle('atlas-related',related);a.classList.toggle('atlas-dim',!related);});$('#atlas-description').textContent=item.description;}
$$('[data-atlas]').forEach(b=>b.addEventListener('click',()=>selectAtlas(b.dataset.atlas)));selectAtlas('evaluation');

// Interactive scalar gradient descent; bounded iterations and no timers.
let gdState=gdStart(-2,.2);
function gdRender(){
 const values=gdState.values,w=values.at(-1),l=gdLoss(w),rate=gdState.rate;
 $('#gd-rate-value').textContent=rate.toFixed(2);$('#gd-start-value').textContent=String(values[0]);
 $('#gd-step-value').textContent=String(values.length-1);$('#gd-weight').textContent=w.toFixed(4);$('#gd-loss').textContent=l.toFixed(4);
 const message={ready:'Ready to optimize.',running:rate===1?'Oscillating: loss stays constant.':rate>1?'Moving away from the minimum.':rate>.5?'Alternating around the minimum.':'Moving toward the minimum.',converged:'Converged: loss ≤ 0.00000001.',diverged:'Stopped: parameter moved more than 100 units from the minimum.',limit:'Stopped at the 30-step demonstration limit.'};
 $('#gd-status').textContent=message[gdState.status];
 const done=['converged','diverged','limit'].includes(gdState.status);$('#gd-step').disabled=done;$('#gd-run').disabled=done;
 const span=Math.max(4,...values.map(v=>Math.abs(v-2)))*1.12,top=span*span;
 const X=v=>30+(v-(2-span))/(2*span)*280,Y=v=>224-v/top*194;
 const p=Array.from({length:121},(_,i)=>{const v=2-span+i/120*span*2;return (i?'L':'M')+X(v).toFixed(2)+' '+Y(gdLoss(v)).toFixed(2);}).join(' ');
 const trajectory=values.map((v,i)=>(i?'L':'M')+X(v).toFixed(2)+' '+Y(gdLoss(v)).toFixed(2)).join(' ');
 const dots=values.slice(0,-1).map(v=>'<circle cx="'+X(v).toFixed(2)+'" cy="'+Y(gdLoss(v)).toFixed(2)+'" r="3" fill="#718db8" opacity=".8"/>').join('');
 $('#gd-plot').innerHTML='<g stroke="#344967" fill="none"><path d="M30 30V224H310"/><path d="M170 30V224" stroke-dasharray="4 5"/><path d="M30 127H310" stroke-dasharray="3 5"/></g><g fill="#aab8d0" font-size="10" font-family="monospace"><text x="10" y="20">Loss</text><text x="170" y="245" text-anchor="middle">w = 2</text><text x="310" y="245" text-anchor="end">w</text></g><path d="'+p+'" stroke="#789bc9" stroke-width="2" fill="none"/><path d="'+trajectory+'" stroke="#adc8f6" stroke-width="1.5" stroke-dasharray="3 4" fill="none"/>'+dots+'<circle cx="'+X(w).toFixed(2)+'" cy="'+Y(l).toFixed(2)+'" r="5" fill="#dceaff" stroke="#668dbf" stroke-width="2"/>';
}
function gdReset(){gdState=gdStart(Number($('#gd-start').value),Number($('#gd-rate').value));gdRender();}
['#gd-rate','#gd-start'].forEach(id=>$(id).addEventListener('input',gdReset));
$('#gd-step').addEventListener('click',()=>{gdState=gdStep(gdState);gdRender();});
$('#gd-run').addEventListener('click',()=>{gdState=gdRun(gdState);gdRender();});
$('#gd-reset').addEventListener('click',gdReset);gdRender();
