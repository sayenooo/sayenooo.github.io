import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch();
try{
 for(const viewport of [{width:1280,height:800},{width:390,height:844}]){
  const page=await browser.newPage({viewport});const errors=[];page.on('pageerror',x=>errors.push(x.message));
  await page.goto('http://127.0.0.1:8767/');
  const png=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=c.height=28;const x=c.getContext('2d');x.fillStyle='black';x.fillRect(0,0,28,28);x.fillStyle='white';x.fillRect(8,4,12,20);return c.toDataURL('image/png').split(',')[1]});
  await page.locator('#file').setInputFiles({name:'synthetic.png',mimeType:'image/png',buffer:Buffer.from(png,'base64')});
  await page.waitForFunction(()=>!document.querySelector('#predict').disabled);
  for(const mode of ['cnn','linear']){
   await page.locator('#model').selectOption(mode);await page.locator('#predict').click();
   await page.waitForFunction(()=>document.querySelectorAll('#scores li').length===10);
   assert.equal(await page.locator('#scores li').count(),10);
  }
  await page.locator('#invert').check();assert.equal(await page.locator('#scores li').count(),0);
  const r=await page.request.post('http://127.0.0.1:8767/predict',{data:{pixels:[0],model:'cnn'}});assert.equal(r.status(),400);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(errors,[]);console.log('PASS '+viewport.width+'px upload, preprocessing, both models, validation and layout');await page.close();
 }
}finally{await browser.close()}
