/* Homepage interactions, Professional Edition */

const buttons=[...document.querySelectorAll('.filter')],cards=[...document.querySelectorAll('.project')],search=document.getElementById('project-search'),reset=document.getElementById('reset-search'),count=document.getElementById('result-count'),empty=document.getElementById('empty-results');
let category='all';
const normalize=s=>s.toLowerCase().trim().replace(/\s+/g,' ');
const entries=cards.map(card=>({card,text:normalize(card.querySelector('.project-info').textContent)}));
function renderProjects(){const words=normalize(search.value).split(' ').filter(Boolean);let n=0;entries.forEach(({card,text})=>{const matchCategory=category==='all'||card.dataset.category.split(' ').includes(category);card.hidden=!(matchCategory&&words.every(w=>text.includes(w)));if(!card.hidden)n++});count.textContent=n+(n===1?' project':' projects');empty.hidden=n!==0;}
buttons.forEach(b=>b.addEventListener('click',()=>{category=b.dataset.filter;buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));renderProjects()}));search.addEventListener('input',renderProjects);reset.addEventListener('click',()=>{search.value='';category='all';buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter==='all')));renderProjects();search.focus()});
const links=[...document.querySelectorAll('.side-nav a[href^="#"]')];
function setActive(id){links.forEach(a=>{if(a.getAttribute('href')==='#'+id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}
const anchors=['top','projects','about','experience','contact'].map(id=>document.getElementById(id));
let scheduled=false;function syncActive(){scheduled=false;const mobile=window.innerWidth<=850,threshold=mobile?145:95;let id='top';anchors.slice(1).forEach(a=>{if(a.getBoundingClientRect().top<=threshold)id=a.id});if(window.scrollY>0&&window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-8)id='contact';setActive(id)}
window.addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(syncActive)}},{passive:true});window.addEventListener('hashchange',()=>{const id=location.hash.slice(1);if(anchors.some(a=>a.id===id))setActive(id)});syncActive();

const projectGrid=document.getElementById('project-grid'),gridView=document.getElementById('grid-view'),listView=document.getElementById('list-view');
function setView(view){projectGrid.classList.toggle('list-view',view==='list');gridView.setAttribute('aria-pressed',String(view==='grid'));listView.setAttribute('aria-pressed',String(view==='list'));try{localStorage.setItem('zk-project-view',view)}catch(e){}}
gridView.addEventListener('click',()=>setView('grid'));listView.addEventListener('click',()=>setView('list'));try{if(localStorage.getItem('zk-project-view')==='list')setView('list')}catch(e){}
const visualDialog=document.getElementById('visual-dialog'),visualContent=document.getElementById('visual-content');
cards.forEach(card=>{card.querySelector('.preview-button').addEventListener('click',()=>{const media=card.querySelector('.project-media');const content=media.querySelector('img:not([hidden]), .architecture, .chart-visual, .linko-visual');visualContent.replaceChildren();if(content){const clone=content.cloneNode(true);if(clone.tagName==='IMG'){clone.removeAttribute('onerror');clone.loading='eager';clone.addEventListener('error',()=>{visualContent.textContent='Image unavailable. Please see the original source in the case study.'})}visualContent.append(clone)}else{visualContent.textContent='Visual unavailable. See the case study for source materials.'}document.getElementById('visual-title').textContent=card.querySelector('h3').textContent.replace('↗','').trim();document.getElementById('visual-caption').textContent=media.querySelector('.media-caption').textContent;document.getElementById('visual-case').href=card.querySelector('.case-link').href;visualDialog.showModal()})});visualDialog.addEventListener('click',e=>{if(e.target===visualDialog){const rect=visualDialog.getBoundingClientRect();if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)visualDialog.close()}});


/* User-triggered contact sharing. Report success only after clipboard resolves. */
const contactFeedback=document.getElementById('contact-feedback');
document.querySelectorAll('[data-copy-contact]').forEach(button=>{
 button.addEventListener('click',async()=>{
  const value=button.dataset.copyContact==='email'
    ?document.querySelector('#contact a[href^="mailto:"]').getAttribute('href').slice(7)
    :document.querySelector('link[rel="canonical"]').href;
  try {
   await navigator.clipboard.writeText(value);
   contactFeedback.textContent=button.dataset.copyContact==='email'?'Email copied.':'Portfolio link copied.';
  } catch {
   contactFeedback.textContent='Copy manually: '+value;
  }
 });
});
