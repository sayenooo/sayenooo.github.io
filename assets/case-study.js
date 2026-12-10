/* Highlight the active section without modifying URL history. */
(function(){const links=[...document.querySelectorAll('.case-outline a[href^="#"]')];const sections=links.map(a=>document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);if(!sections.length)return;let pending=false;function refresh(){pending=false;let active=sections[0];for(const s of sections){if(s.getBoundingClientRect().top<=120)active=s}if(window.scrollY>0&&window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-6)active=sections[sections.length-1];for(const a of links){if(a.getAttribute('href')==='#'+active.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')}}window.addEventListener('scroll',()=>{if(!pending){pending=true;requestAnimationFrame(refresh)}},{passive:true});window.addEventListener('resize',refresh);refresh()})();
/* Reading progress and explicit share feedback; no third-party services. */
(function(){
 const main=document.querySelector('.case-study');if(!main)return;
 const progress=document.createElement('div');progress.className='reading-progress';progress.setAttribute('aria-hidden','true');const fill=document.createElement('div');progress.append(fill);document.body.append(progress);
 function update(){const range=document.documentElement.scrollHeight-window.innerHeight;fill.style.transform='scaleX('+(range>0?Math.min(1,Math.max(0,window.scrollY/range)):0)+')'}
 let pending=false;window.addEventListener('scroll',()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;update()})}},{passive:true});window.addEventListener('resize',update);update();
 const hero=main.querySelector('.hero');if(!hero)return;
 const button=document.createElement('button');button.type='button';button.className='copy-link';button.textContent='Copy case study link';
 const status=document.createElement('span');status.className='copy-status';status.setAttribute('role','status');hero.append(button,status);
 button.addEventListener('click',async()=>{try{if(!navigator.clipboard)throw Error('Clipboard unavailable');await navigator.clipboard.writeText(location.origin+location.pathname);status.textContent='Link copied';}catch(e){status.textContent='Copy the address from your browser.'}});
})();
