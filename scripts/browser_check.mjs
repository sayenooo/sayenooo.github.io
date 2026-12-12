import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import {levels as questLevels} from '../quest/core.mjs';
import {mazeStart,mazeMove,circuitSolution} from '../quest/arcade-core.mjs';
import '../labs/document-assistant/test.mjs';
const base=process.env.PORTFOLIO_URL || 'http://127.0.0.1:8000/';
const routes=['','dream/','studio/','quest/','legacy/','achievements/','healthcar/','projects/activitymap/','projects/ev-predictive-maintenance/','projects/flight-trajectory-analysis/','projects/gaussian-mixture-models/','projects/healthcar-iot/','projects/linko/','showcase/','labs/document-assistant/'];
const browser=await chromium.launch({headless:true});
try {
 for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
  const context=await browser.newContext({viewport,colorScheme:'light',reducedMotion:'reduce'});
  const page=await context.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  // Test local UI without relying on availability of third-party media.
  await page.route('**/*',route=>route.request().url().startsWith(base)||route.request().url().startsWith('data:')?route.continue():route.abort());
  for(const route of routes){
   const response=await page.goto(base+route,{waitUntil:'domcontentloaded'});
   assert(response?.ok(),route+' response');
   assert.equal(await page.locator('h1').count(),1,route+' heading');
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
   assert(overflow<=2,route+' horizontal overflow '+overflow);
  }
  for(const route of routes.filter(x=>x.startsWith('projects/'))){
   await page.goto(base+route);
   const explorer=page.locator('.workflow-explorer');
   const nodes=explorer.locator('.workflow-node');
   const steps=await nodes.count();
   assert(steps>=3,route+' workflow stages');
   assert.equal(await explorer.locator('.workflow-step:visible').count(),1);
   assert(await explorer.locator('.workflow-prev').isDisabled());
   await explorer.locator('.workflow-next').click();
   assert.equal(await nodes.nth(1).getAttribute('aria-pressed'),'true');
   await nodes.last().click();
   assert(await explorer.locator('.workflow-next').isDisabled());
   assert.equal(await explorer.locator('.workflow-step:visible').count(),1);
   assert.match(await explorer.locator('.workflow-count').innerText(),new RegExp('Step '+steps+' of '+steps));
   await nodes.first().click();
   assert(await explorer.locator('.workflow-prev').isDisabled());
   await nodes.first().focus();
   await page.keyboard.press('ArrowRight');
   assert.equal(await nodes.nth(1).getAttribute('aria-pressed'),'true');
   await page.keyboard.press('Home');
   assert.equal(await nodes.first().getAttribute('aria-pressed'),'true');
   assert.equal(await page.locator('.reading-progress').count(),1);
   assert(await page.locator('.copy-link').isVisible());
   await page.locator('.copy-link').click();
   await page.waitForFunction(()=>document.querySelector('.copy-status').textContent.length>0);
   assert.match(await page.locator('.copy-status').innerText(),/Link copied|Copy the address/);
  }
  await page.goto(base);
  assert.equal(await page.locator('link[rel=canonical]').getAttribute('href'),'https://sayenooo.github.io/');
  assert.equal(await page.locator('.work').count(),6);
  await page.goto(base+'dream/');
  assert.equal(await page.locator('link[rel=canonical]').getAttribute('href'),'https://sayenooo.github.io/');
  assert.equal(await page.locator('.work:visible').count(),6);
  assert(await page.locator('.portrait img').evaluate(img=>img.complete && img.naturalWidth>0),'Dream portrait loaded');
  assert(await page.locator('.hero h1').isVisible(),'Dream hero');
  const heroGeometry=await page.evaluate(()=>{const rect=s=>{const r=document.querySelector(s).getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,bottom:r.bottom}};return {hero:rect('.hero'),title:rect('.hero h1'),portrait:rect('.portrait'),buttons:rect('.hero .buttons'),socials:rect('.hero .socials'),viewport:innerHeight}});
  console.log('Dream geometry',viewport.width,JSON.stringify(heroGeometry));
  if(process.env.CI)await page.screenshot({path:'dream-hero-'+viewport.width+'.png'});
  assert(heroGeometry.title.bottom<heroGeometry.portrait.y,'Dream title and portrait do not overlap');
  assert(heroGeometry.portrait.bottom<heroGeometry.buttons.y,'Dream portrait and buttons do not overlap');
  assert(heroGeometry.buttons.bottom<heroGeometry.socials.y,'Dream buttons and social icons do not overlap');
  if(viewport.width>600){
   assert(Math.abs(heroGeometry.portrait.w/heroGeometry.hero.h-.35)<.04,'Dream reference portrait proportion');
   assert(Math.abs(heroGeometry.title.y/heroGeometry.hero.h-.119)<.04,'Dream reference title proportion');
   assert(heroGeometry.socials.bottom<=heroGeometry.viewport,'Dream hero fits desktop viewport');
  }


  for(const [kind,count] of [['ml',3],['software',2],['systems',1],['all',6]]){
   await page.locator('.filters [data-filter="'+kind+'"]').click();
   assert.equal(await page.locator('.work:visible').count(),count,'Dream '+kind+' filter');
  }
  assert.equal(await page.locator('section.section').count(),6,'Approved V4 section structure');
  assert.equal(await page.locator('#playground').count(),0,'No expanded modules on V4');
  assert.equal(await page.locator('.hero a[href*="/resume/"]').count(),0);
  if(process.env.CI)await page.screenshot({path:'dream-hero-'+viewport.width+'-restored.png'});
  await page.goto(base+'studio/');
  assert.equal(await page.locator('#playground').count(),1);
  assert.equal(await page.locator('#flagship-ml .lab').count(),4);
  assert.match(await page.locator('#flagship-ml').innerText(),/34\.1% lower MAE/);
  assert.match(await page.locator('#flagship-ml').innerText(),/309 req\/s/);
  assert.match(await page.locator('#flagship-ml').innerText(),/86\.72% accuracy/);
  assert.match(await page.locator('#flagship-ml').innerText(),/0\.6837 nDCG@10/);
  assert.doesNotMatch(await page.locator('body').textContent(),/asaka\s*bank/i,'bank experience excluded from public portfolio');
  assert.match(await page.locator('#toolkit').innerText(),/LightGBM/);
  assert.equal(await page.locator('a[href*="/resume/"]').count(),0,'CV remains withdrawn');
  for(const [id,count] of [['healthcar-flow',5],['activity-flow',4]]){
   const demo=page.locator('#'+id);
   assert.equal(await demo.locator('.demo-step:visible').count(),1);
   assert(await demo.locator('[data-prev]').isDisabled());
   await demo.locator('[data-next]').click();
   assert.equal(await demo.locator('output').innerText(),'2 / '+count);
   await demo.locator('[data-stage]').last().click();
   assert(await demo.locator('[data-next]').isDisabled());
   assert.equal(await demo.locator('.demo-step:visible').count(),1);
   await demo.locator('[data-stage]').last().focus();
   await page.keyboard.press('Home');
   assert.equal(await demo.locator('output').innerText(),'1 / '+count);
  }
  await page.locator('#dream-search').fill('HDBSCAN');
  assert.equal(await page.locator('.work:visible').count(),1);
  await page.locator('#dream-search').fill('zz-no-project-match');
  assert.equal(await page.locator('.work:visible').count(),0);
  assert(await page.locator('#dream-empty').isVisible());
  await page.locator('#dream-reset').click();
  assert.equal(await page.locator('.work:visible').count(),6);
  for(const [id,outcome,value] of [['0','lower MAE','0.4687 pp'],['1','lower MAE','2.304 Ah'],['2','higher MAE','1.420 V'],['3','higher MAE','0.04732']]){
   await page.locator('#benchmark-select').selectOption(id);
   assert.equal(await page.locator('#benchmark-outcome').innerText(),outcome);
   assert.equal(await page.locator('#candidate-value').innerText(),value);
  }
  await page.locator('#benchmark-select').selectOption('0');
  assert.equal(await page.locator('#benchmark-delta').innerText(),'17.2%');
  assert.equal(await page.locator('#toolkit .toolkit-grid article').count(),4);
  if(process.env.CI){await page.locator('#model-comparison').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-benchmark.png'});}
  await page.waitForFunction(()=>document.querySelector('#km-inertia').textContent!=='—');
  const startInertia=Number(await page.locator('#km-inertia').innerText());
  await page.locator('#km-step').click();
  assert.equal(await page.locator('#km-iteration').innerText(),'1');
  assert(Number(await page.locator('#km-inertia').innerText())<=startInertia);
  await page.locator('#km-run').click();
  assert.equal(await page.locator('#km-status').innerText(),'Converged');
  await page.locator('#km-k').selectOption('4');
  assert.equal(await page.locator('#km-iteration').innerText(),'0');
  await page.locator('#km-data').selectOption('overlap');
  await page.locator('#km-run').click();
  assert.equal(await page.locator('#km-status').innerText(),'Converged');
  await page.locator('#knn-k').selectOption('7');
  assert.equal(Number(await page.locator('#knn-a').innerText())+Number(await page.locator('#knn-b').innerText()),7);
  await page.locator('#knn-x').focus();
  await page.keyboard.press('Home');
  assert.equal(await page.locator('#knn-pred').innerText(),'Class A');
  await page.keyboard.press('End');
  assert.equal(await page.locator('#knn-pred').innerText(),'Class B');
  await page.locator('#knn-reset').click();
  assert.equal(await page.locator('#knn-k').inputValue(),'3');
  if(process.env.CI){await page.locator('#playground').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-playground.png'});}
  await page.waitForFunction(()=>document.querySelector('#nn-loss').textContent!=='—');
  const nnStart=Number(await page.locator('#nn-loss').innerText());
  await page.locator('#nn-step').click();
  assert.equal(await page.locator('#nn-epoch').innerText(),'100');
  assert(Number(await page.locator('#nn-loss').innerText())<nnStart);
  await page.locator('#nn-run').click();
  assert.equal(await page.locator('#nn-epoch').innerText(),'2600');
  assert.equal(await page.locator('#nn-accuracy').innerText(),'4/4');
  assert(Number(await page.locator('#nn-loss').innerText())<.08);
  if(process.env.CI){await page.locator('#neural-lab').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-neural.png'});}
  await page.locator('#nn-width').selectOption('8');
  assert.equal(await page.locator('#nn-epoch').innerText(),'0');
  await page.locator('#nn-activation').selectOption('relu');
  await page.locator('#nn-step').click();
  assert.equal(await page.locator('#nn-epoch').innerText(),'100');
  await page.locator('#nn-reset').click();
  assert.equal(await page.locator('#nn-epoch').innerText(),'0');
  assert.equal(await page.locator('.hero a[href*="/resume/"]').count(),0);
  for(const [kind,count] of [['ev',2],['flight',3],['iot',1],['all',6]]){
   await page.locator('[data-gallery-filter="'+kind+'"]').click();
   assert.equal(await page.locator('.gallery-item:visible').count(),count);
  }
  await page.locator('[data-gallery-open="0"]').click();
  assert(await page.locator('#dream-lightbox').isVisible());
  assert.match(await page.locator('#dream-lightbox-title').innerText(),/NASA/);
  await page.keyboard.press('Escape');
  assert(!(await page.locator('#dream-lightbox').isVisible()));
  if(process.env.CI){await page.locator('#gallery').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-gallery.png'});}
  assert.equal(await page.locator('#research .research-row').count(),3);
  assert.equal(await page.locator('#education .academic-timeline article').count(),2);
  if(process.env.CI){await page.locator('#education').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-education.png'});await page.locator('#healthcar-flow').scrollIntoViewIfNeeded();await page.screenshot({path:'dream-hero-'+viewport.width+'-workflow.png'});}
  await page.locator('.theme').click();
  assert(await page.locator('body').evaluate(el=>el.classList.contains('light')));
  await page.reload();
  assert(await page.locator('body').evaluate(el=>el.classList.contains('light')),'Dream theme persisted');
  await page.locator('.theme').click();
  assert(!(await page.locator('body').evaluate(el=>el.classList.contains('light'))));
  if(viewport.width<=600){
   const menu=page.locator('.navmenu');
   assert.equal(await menu.getAttribute('aria-expanded'),'false');
   await menu.click();
   assert(await page.locator('#dream-navlinks').isVisible());
   await page.keyboard.press('Escape');
   assert.equal(await menu.getAttribute('aria-expanded'),'false');
   assert(!(await page.locator('#dream-navlinks').isVisible()));
   await menu.click();
  }
  await page.locator('.navlinks a[href="#projects"]').click();
  assert.equal(new URL(page.url()).hash,'#projects');
  if(viewport.width<=600)assert.equal(await page.locator('.navmenu').getAttribute('aria-expanded'),'false');
  await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight));
  await page.waitForFunction(()=>!document.querySelector('.back-top').hidden);
  await page.waitForFunction(()=>Math.abs(scrollY-(document.documentElement.scrollHeight-innerHeight))<2 && Number(document.querySelector('.reading-progress').style.transform.match(/scaleX\(([^)]+)\)/)?.[1])>.999);
  await page.locator('.back-top').click();
  await page.waitForFunction(()=>scrollY===0 && document.querySelector('.back-top').hidden && document.querySelector('.reading-progress').style.transform==='scaleX(0)');
  assert.equal(await page.locator('.reveal-ready').count(),0,'Reduced motion disables reveals');
  if(process.env.CI)await page.screenshot({path:'dream-hero-'+viewport.width+'-final.png'});
  await page.goto(base+'legacy/');
  await page.locator('.filter[data-filter="software"]').click();
  const visible=await page.locator('.project:visible').count();
  assert(visible>0&&visible<6,'software filter');
  await page.locator('.filter[data-filter="all"]').click();
  assert.equal(await page.locator('.project:visible').count(),6);
  await page.locator('#project-search').fill('HDBSCAN');
  assert.equal(await page.locator('.project:visible').count(),1);
  await page.locator('#project-search').fill('zz-no-project-match');
  assert.equal(await page.locator('.project:visible').count(),0);
  assert(await page.locator('#empty-results').isVisible());
  await page.locator('#reset-search').click();
  assert.equal(await page.locator('.project:visible').count(),6);
  await page.locator('.project').nth(1).locator('.preview-button').click();
  assert(await page.locator('#visual-dialog').isVisible(),'project preview');
  assert.match(await page.locator('#visual-title').innerText(),/ActivityMap/);
  await page.keyboard.press('Escape');
  assert(!(await page.locator('#visual-dialog').isVisible()),'close preview');
  if(viewport.width>680){
   await page.locator('#list-view').click();
   assert(await page.locator('#project-grid').evaluate(el=>el.classList.contains('list-view')));
   await page.locator('#grid-view').click();
  }
  assert.equal(await page.locator('.recruiter-actions a').count(),4);
   assert.equal(await page.locator('.recruiter-actions a[href="https://healthcar-telemetry.onrender.com/"]').count(),1);
  assert.equal(await page.locator('a[href*="/resume/"]').count(),0);
  await page.locator('[data-copy-contact="portfolio"]').click();
  await page.waitForFunction(()=>document.querySelector('#contact-feedback').textContent.length>0);
  assert.match(await page.locator('#contact-feedback').innerText(),/Portfolio link copied|Copy manually: https:\/\/sayenooo\.github\.io\//);
  await page.locator('[data-copy-contact="email"]').click();
  await page.waitForFunction(()=>/Email copied|Copy manually: dearsayaaa@gmail\.com/.test(document.querySelector('#contact-feedback').textContent));
  await page.locator('.theme-toggle').click();
  assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
  for(const path of ['resume/','resume/Zhansaya_Kenzhalieva_Resume.pdf','resume/Zhansaya_Kenzhalieva_Resume.txt','resume/EVIDENCE.md']){
   const response=await page.request.get(base+path);
   assert.equal(response.status(),404,path+' temporarily withdrawn');
  }
  await page.goto(base+'showcase/');
  await page.locator('#model-task').selectOption('2');
  assert.match(await page.locator('#model-summary').innerText(),/higher/);
  await page.locator('.filter[data-filter="flight"]').click();
  assert.equal(await page.locator('.figure-card:visible').count(),3);
  await page.goto(base+'healthcar/');
  await page.locator('#next').click();
  await page.locator('#prev').click();
  await page.goto(base+'labs/document-assistant/');
  await page.waitForFunction(()=>document.querySelector('#results article'));
  assert.match(await page.locator('#results article').first().innerText(),/Battery research/);
  await page.locator('#query').fill('xylophone zeppelin');
  await page.locator('#query-form button').click();
  assert.match(await page.locator('#results').innerText(),/Abstaining/);
  await page.locator('#files').setInputFiles({name:'local-test.txt',mimeType:'text/plain',buffer:Buffer.from('Quasar calibration fixture.')});
  await page.waitForFunction(()=>document.querySelector('#status').textContent==='Local files indexed.');
  await page.locator('#query').fill('quasar calibration');
  await page.locator('#query-form button').click();
  assert.match(await page.locator('#results article').first().innerText(),/local-test.txt/);
  await page.locator('#reset').click();
  assert.match(await page.locator('#results').innerText(),/Abstaining/);
  await page.goto(base+'quest/');
  assert(await page.locator('#quest').isVisible());
  assert.match(await page.locator('#quest-title').innerText(),/Unlock my portfolio/);
  assert.equal(await page.locator('#quest .chips').count(),0);
  assert.equal(await page.locator('#quest .intro-footer #skip-game').count(),1);
  assert(await page.evaluate(()=>getComputedStyle(document.body).colorScheme==='dark'));
  const scene=await page.locator('#world').boundingBox(),skipBox=await page.locator('#skip-game').boundingBox();
  assert(scene&&skipBox&&skipBox.y>scene.y+scene.height,'skip beneath game');
  assert(scene.width>=Math.min(viewport.width*.65,550),'large game area');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'quest horizontal overflow');
  assert(!(await page.locator('#portfolio').isVisible()));
  await page.locator('#world').focus();
  const go=async x=>{if(Number(await page.locator('#world').getAttribute('data-x'))>=x)return;await page.keyboard.down('ArrowRight');try{await page.waitForFunction(t=>Number(document.querySelector('#world').dataset.x)>=t,x,{timeout:5000});}finally{await page.keyboard.up('ArrowRight');}};
  const ground=async()=>{await page.waitForFunction(()=>document.querySelector('#world').dataset.grounded==='true',null,{timeout:5000});};
  const jump=async()=>{await page.keyboard.press('Space');await page.waitForFunction(()=>document.querySelector('#world').dataset.grounded==='false',null,{timeout:3000});};
  const collect=async n=>{if(Number(await page.locator('#world').getAttribute('data-relics'))<n){await jump();await ground();}assert.equal(Number(await page.locator('#world').getAttribute('data-relics')),n);};
  await page.locator('#world').focus();
  await page.keyboard.down('ArrowRight');
  try{await page.locator('#respawn').waitFor({state:'visible',timeout:5000});}finally{await page.keyboard.up('ArrowRight');}
  assert.equal(await page.locator('#death-count').innerText(),'1');
  assert.equal(await page.locator('#world').getAttribute('data-last-cue'),'fall');
  await page.waitForFunction(()=>document.querySelector('#world').dataset.lastPlayedCue==='fall',null,{timeout:3000});
  await page.locator('#respawn').waitFor({state:'hidden'});
  await page.locator('#sound').click();
  assert.equal(await page.locator('#sound').getAttribute('aria-pressed'),'false');
  await page.locator('#sound').click();
  await page.locator('#reset-game').click();
  assert.equal(await page.locator('#death-count').innerText(),'0');
  const level=questLevels[0];assert.equal(await page.locator('#level-count').innerText(),'1 / 5');
  for(let j=0;j<3;j++){await go(level.gems[j].x-11);await ground();await collect(j+1);if(j<2){await go(level.gaps[j][0]-24);await ground();await jump();await go(level.gaps[j][0]+level.gaps[j][1]+24);await ground();}}
  await go(745);await page.locator('#win').waitFor({state:'visible'});await page.locator('#next-level').click();
  assert.equal(await page.locator('#level-count').innerText(),'2 / 5');
  const queue=[[mazeStart(),[]]],seen=new Set();let route=null;
  while(queue.length){const [s,p]=queue.shift(),key=s.x+','+s.y;if(seen.has(key))continue;seen.add(key);if(s.won){route=p;break;}for(const d of ['up','down','left','right']){const n=mazeMove(s,d);if(n!==s)queue.push([n,[...p,d]]);}}
  assert(route);for(const d of route)await page.locator('#arcade-board [data-action="'+d+'"]').click();
  await page.locator('#win').waitFor({state:'visible'});await page.locator('#next-level').click();
  assert.equal(await page.locator('#level-count').innerText(),'3 / 5');for(const i of [0,2,1,4,3,6,5,7])await page.locator('[data-card="'+i+'"]').click();
  await page.locator('#win').waitFor({state:'visible'});await page.locator('#next-level').click();
  assert.equal(await page.locator('#level-count').innerText(),'4 / 5');for(const i of circuitSolution)await page.locator('[data-cell="'+i+'"]').click();
  await page.locator('#win').waitFor({state:'visible'});await page.locator('#next-level').click();
  assert.equal(await page.locator('#level-count').innerText(),'5 / 5');
  for(let i=0;i<12;i++){if(await page.locator('#win').isVisible())break;const target=await page.locator('#arcade-board').getAttribute('data-target');const before=Number(await page.locator('#arcade-board').getAttribute('data-caught'));await page.locator('#arcade-board [data-action="'+target+'"]').click();await page.waitForFunction(n=>Number(document.querySelector('#arcade-board').dataset.caught)>n||!document.querySelector('#win').hidden,before,{timeout:4000});}
  await page.locator('#win').waitFor({state:'visible'});assert.equal(await page.locator('.confetti-piece').count(),46);await page.waitForFunction(()=>document.querySelector('#world').dataset.lastPlayedCue==='victory',null,{timeout:1500});assert(await page.locator('#enter-now').isVisible());assert(await page.locator('#play-again').isVisible());
  await page.waitForTimeout(2100);
  assert(await page.locator('#win').isVisible(),'final screen remains until choice');
  assert(!(await page.locator('#portfolio').isVisible()));
  await page.locator('#enter-now').click();
  await page.locator('#portfolio').waitFor({state:'visible'});
  assert.match(await page.locator('#entry-label').innerText(),/QUEST COMPLETE \/ PORTFOLIO UNLOCKED/);
  await page.locator('#replay').click();
  assert(await page.locator('#quest').isVisible());
  assert.equal(await page.locator('#level-count').innerText(),'1 / 5');
  await page.locator('[data-dir="jump"]').click();
  await page.locator('#skip-game').click();
  assert(await page.locator('#portfolio').isVisible(),'direct recruiter access');
  assert.equal(await page.locator('.project').count(),4);
  await page.goto(base+'quest/#work');
  assert(await page.locator('#portfolio').isVisible(),'direct project anchor');
  assert.equal(await page.locator('.personal-project').count(),4);
  assert.equal(await page.locator('.case-cover').count(),4);
  assert.match(await page.locator('.studio-hero h2').textContent(),/Zhansaya/);
  assert.equal(await page.locator('.studio-hero-photo img').evaluate(img=>img.complete&&img.naturalWidth>0),true);
  assert.equal(await page.locator('.personal a[href*="/resume/"]').count(),0);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'personal portfolio horizontal overflow');
  await page.locator('[data-project-filter="llm"]').click();
  assert.equal(await page.locator('.personal-project:visible').count(),2);
  await page.locator('[data-project-filter="all"]').click();
  assert.equal(await page.locator('.personal-project:visible').count(),4);
  await page.locator('[data-case="0"]').click();
  assert(await page.locator('#studio-case-dialog').isVisible());
  assert.match(await page.locator('#studio-case-title').innerText(),/HealthCar/);
  await page.locator('#studio-case-content .project-evidence summary').click();
  assert.equal(await page.locator('#studio-case-content .project-evidence').getAttribute('open'),'');
  await page.locator('#studio-case-close').click();
  assert(!(await page.locator('#studio-case-dialog').isVisible()));
  await page.locator('.studio-nav [data-nav="playground"]').click();
  assert(await page.locator('#playground').isVisible());
  assert(!(await page.locator('#work').isVisible()));
  await page.locator('#personal-x').fill('5');await page.locator('#personal-y').fill('10');
  assert.equal(await page.locator('#personal-prediction').innerText(),'Class A');
  await page.locator('#personal-x').fill('95');await page.locator('#personal-y').fill('95');
  assert.equal(await page.locator('#personal-prediction').innerText(),'Class B');
  await page.locator('#personal-reset').click();
  assert.equal(await page.locator('#personal-x').inputValue(),'50');
  assert.equal(await page.locator('#portfolio').getAttribute('data-theme'),'dark');
  assert.equal(await page.locator('.studio-nav a').count(),5);
  await page.locator('.studio-nav [data-nav="about"]').click();
  assert(await page.locator('#about').isVisible());
  assert.doesNotMatch(await page.locator('#portfolio').textContent(),/asaka\s*bank/i,'bank experience excluded from digital studio');
  await page.locator('#experience summary').click();
  assert.equal(await page.locator('#experience').getAttribute('open'),'');
  await page.locator('.studio-nav [data-nav="portfolio"]').click();
  assert(await page.locator('#studio-home').isVisible());
  assert.equal(await page.locator('.studio-destinations a').count(),3);
  assert(await page.evaluate(()=>getComputedStyle(document.querySelector('#portfolio')).backgroundColor==='rgb(13, 22, 40)'));
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'midnight portfolio horizontal overflow');
  assert.deepEqual(errors,[],'Uncaught JavaScript exceptions');
  await context.close();
  console.log('PASS',viewport.width+'px',routes.length+' pages + interaction smoke checks');
 }
} finally {await browser.close();}
