// Run: node check.mjs. Requires Playwright and an installed Chromium browser.
// The bundled runtime may provide Playwright through CODEX_PRIMARY_RUNTIME_NODE_MODULES.
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
let playwright;
try {playwright=require('playwright');}
catch {playwright=require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));}
const dir=path.dirname(fileURLToPath(import.meta.url));
fs.mkdirSync(path.join(dir,'qa'),{recursive:true});
const browser=await playwright.chromium.launch({headless:true,
    ...(process.env.CHROMIUM_EXECUTABLE ? {executablePath:process.env.CHROMIUM_EXECUTABLE} : {})});
const page=await browser.newPage({viewport:{width:1100,height:950},deviceScaleFactor:1});
const errors=[]; page.on('pageerror',e=>errors.push(e.message));
await page.goto(new URL('./m.html',import.meta.url).href);
const slider=page.locator('#rate');
assert.equal(await slider.inputValue(),'0.5');
assert.equal(await page.locator('#observations circle').count(),3);
assert.equal(await page.locator('#values tr').nth(2).innerText(),'2\tmissing\t29.43\tmissing');
assert.equal(await page.locator('#values tr').nth(3).innerText(),'4\t12\t10.83\t+1.17');
await page.screenshot({path:path.join(dir,'qa/m-html-default.png'),fullPage:true});
await page.keyboard.press('Tab');
assert.equal(await page.locator(':focus').getAttribute('id'),'rate');
assert.notEqual(await slider.evaluate(e=>getComputedStyle(e).outlineStyle),'none');
const oldPath=await page.locator('#model').getAttribute('d');
await page.keyboard.press('ArrowRight');
assert.equal(await slider.inputValue(),'0.6');
assert.match(await page.locator('#summary').innerText(),/7.26/);
assert.notEqual(await page.locator('#model').getAttribute('d'),oldPath);
await page.keyboard.press('Home');
assert.equal(await slider.inputValue(),'0');
assert.match(await page.locator('#summary').innerText(),/stays at 80.00/);
await page.keyboard.press('ArrowLeft');assert.equal(await slider.inputValue(),'0');
const flat=await page.locator('#model').getAttribute('d');
assert.equal(new Set(flat.match(/,([\d.]+)/g)).size,1);
await page.keyboard.press('End');assert.equal(await slider.inputValue(),'1');
assert.match(await page.locator('#summary').innerText(),/1.47/);
await page.keyboard.press('ArrowRight');assert.equal(await slider.inputValue(),'1');
await page.keyboard.press('ArrowLeft');assert.equal(await slider.inputValue(),'0.9');
await page.keyboard.press('Tab');assert.equal(await page.locator(':focus').getAttribute('id'),'reset');
await page.keyboard.press('Enter');assert.equal(await slider.inputValue(),'0.5');
await slider.focus();await page.keyboard.press('Home');
for(let i=0;i<=10;i++){
 const k=i/10; assert.equal(Number(await slider.inputValue()),k);
 const cells=await page.locator('#values tr').allTextContents();
 for(let j=0;j<4;j++){
  const t=[0,1,2,4][j];
  assert.ok(cells[j].includes((80*Math.exp(-k*t)).toFixed(2)));
 }
 assert.equal(await page.locator('#observations circle').count(),3);
 assert.equal(await page.locator('#values .missing').count(),2);
 if(i<10)await page.keyboard.press('ArrowRight');
}
await page.locator('#reset').click();
await page.setViewportSize({width:390,height:844});
await page.screenshot({path:path.join(dir,'qa/m-html-mobile.png'),fullPage:true});
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),true);
// Inspect editable SVG in a browser at approximately its A4 landscape CSS reading size.
await page.setViewportSize({width:1123,height:794});
for(const name of ['q','m']){
 await page.goto(new URL(`./${name}.svg`,import.meta.url).href);
 await page.screenshot({path:path.join(dir,`qa/${name}-svg.png`)});
}
assert.deepEqual(errors,[]);
await browser.close();
const log='PASS: Chromium keyboard Tab, visible focus, ArrowRight, ArrowLeft, Home, End, bounds, reset by Enter, all 11 parameter states; numeric table updates, SVG path updates, three fixed observation marks, missing values preserved, no page errors; mobile width 390px has no horizontal overflow. Screenshots saved for separate visual inspection.\n';
fs.writeFileSync(path.join(dir,'interaction-checks.txt'),log);console.log(log);
