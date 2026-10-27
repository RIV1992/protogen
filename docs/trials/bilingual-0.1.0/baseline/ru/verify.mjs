// Run: node verify.mjs. Dependency: playwright and its Chromium browser.
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
let chromium;
try { ({chromium}=require('playwright')); }
catch (error) {
  const runtime=process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  if(!runtime) throw error;
  ({chromium}=require(path.join(runtime,'playwright')));
}
const root=path.dirname(fileURLToPath(import.meta.url));
const browser=await chromium.launch({headless:true,args:['--no-sandbox'],...(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{})});
const page=await browser.newPage({viewport:{width:1120,height:950},deviceScaleFactor:1});
const errors=[], network=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url());});
await page.goto(pathToFileURL(path.join(root,'m.html')).href);
const k=page.locator('#k');
assert.equal(await k.inputValue(),'0.5');
assert.equal(await page.locator('#k-value').innerText(),'0,5');
assert.deepEqual(await page.locator('#values tr').allInnerTexts(),['0\t80,00\t80\t+0,00','1\t48,52\t52\t+3,48','2\t29,43\tпропуск\t—','4\t10,83\t12\t+1,17']);
await page.screenshot({path:path.join(root,'m-html-default.png'),fullPage:true});
await page.keyboard.press('Tab');assert.equal(await k.evaluate(e=>document.activeElement===e),true);
const focus=await k.evaluate(e=>({style:getComputedStyle(e).outlineStyle,width:getComputedStyle(e).outlineWidth}));assert.equal(focus.style,'solid');assert.equal(focus.width,'3px');
const obsBefore=await page.locator('#observations').innerHTML();
const steps=[];await page.keyboard.press('Home');
for(let i=0;i<=10;i++){
 if(i) await page.keyboard.press('ArrowRight');
 const value=Number(await k.inputValue());assert.ok(Math.abs(value-i/10)<1e-12);
 const cells=await page.locator('#values tr:last-child td').allInnerTexts();
 assert.equal(cells[1],(80*Math.exp(-value*4)).toFixed(2).replace('.',','));
 assert.equal(await page.locator('#observations').innerHTML(),obsBefore);
 steps.push({k:value,C4:cells[1]});
}
await page.keyboard.press('Home');assert.equal(await k.inputValue(),'0');assert.match(await page.locator('#state').innerText(),/остаётся равной 80/);
await page.screenshot({path:path.join(root,'m-html-k0.png'),fullPage:true});
await page.keyboard.press('End');assert.equal(await k.inputValue(),'1');
await page.screenshot({path:path.join(root,'m-html-k1.png'),fullPage:true});
await page.keyboard.press('ArrowLeft');assert.equal(await k.inputValue(),'0.9');
await page.keyboard.press('Tab');assert.equal(await page.locator('#reset').evaluate(e=>document.activeElement===e),true);
await page.keyboard.press('Enter');assert.equal(await k.inputValue(),'0.5');
assert.equal(await page.locator('#values tr:nth-child(3) td:nth-child(3)').innerText(),'пропуск');
await page.setViewportSize({width:390,height:844});
await page.screenshot({path:path.join(root,'m-html-mobile.png'),fullPage:true});
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),true);
// Render each editable SVG in a browser at its physical A4 screen size (96 dpi).
await page.setViewportSize({width:1123,height:794});
for(const name of ['q','m']){
 await page.goto(pathToFileURL(path.join(root,`${name}.svg`)).href);
 await page.screenshot({path:path.join(root,`${name}-svg-review.png`)});
 const dimensions=await page.locator('svg').evaluate(e=>({width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,text:e.querySelectorAll('text').length}));
 assert.ok(dimensions.text>20);assert.ok(Math.abs(dimensions.width-1122.52)<1);assert.ok(Math.abs(dimensions.height-793.70)<1);
}
assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
const results={passed:true,initial_k:0.5,keyboard_steps:steps,home_end:true,left_right:true,reset_enter:true,visible_focus:focus,missing_value_preserved:true,no_external_requests:true,no_page_errors:true,mobile_no_horizontal_overflow:true,svg_editable_text:true};
fs.writeFileSync(path.join(root,'interaction-checks.json'),JSON.stringify(results,null,2)+'\n');
await browser.close();console.log(JSON.stringify(results,null,2));
