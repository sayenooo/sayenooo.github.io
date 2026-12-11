import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({headless:true});
try{
 for(const viewport of [{width:1280,height:800},{width:390,height:844}]){
  const page=await browser.newPage({viewport});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:8765/');
  await page.locator('#catalog .film').first().waitFor();
  await page.locator('#query').fill('Toy Story');
  await page.locator('#search').click();
  await page.locator('#catalog .film').filter({hasText:'Toy Story'}).first().waitFor();
  const film=page.locator('#catalog .film').filter({hasText:'Toy Story'}).first();
  const title=await film.locator('span').textContent();
  await film.getByRole('button',{name:'Add',exact:true}).click();
  assert((await page.locator('#seeds').textContent()).includes(title));
  for(const method of ['popularity','item_cf','svd32','hybrid']){
   await page.locator('#method').selectOption(method);
   await page.locator('#recommend').click();
   await page.waitForFunction(()=>document.querySelectorAll('#results li').length===10);
   assert.equal(await page.locator('#results li').count(),10);
   assert(!(await page.locator('#results li').allTextContents()).some(x=>x.startsWith(title+' ·')));
  }
  await page.locator('#seeds button').first().click();
  await page.locator('#method').selectOption('hybrid');
  await page.locator('#recommend').click();
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Select at least one'));
  const bad=await page.request.post('http://127.0.0.1:8765/api/recommend',{data:{seeds:[-1],method:'hybrid'}});
  assert.equal(bad.status(),400);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  assert.deepEqual(errors,[]);
  console.log('PASS '+viewport.width+'px: search, seed selection/removal, four methods, exclusion, invalid API input, layout');
  await page.close();
 }
}finally{await browser.close();}
