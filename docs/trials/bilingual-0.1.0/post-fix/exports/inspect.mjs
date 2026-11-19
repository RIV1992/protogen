// Native-size rendering check of recorded export repairs; not a screen-reader test.
// Run: node docs/trials/bilingual-0.1.0/post-fix/exports/inspect.mjs
// Optional CHROMIUM_EXECUTABLE selects an installed Chromium/headless shell.
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
let playwright;
try{playwright=require('playwright');}
catch{playwright=require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));}
const dir=path.dirname(fileURLToPath(import.meta.url));
fs.mkdirSync(path.join(dir,'qa'),{recursive:true});
const browser=await playwright.chromium.launch({headless:true,
 ...(process.env.CHROMIUM_EXECUTABLE?{executablePath:process.env.CHROMIUM_EXECUTABLE}:{})});
const page=await browser.newPage({viewport:{width:1123,height:794},deviceScaleFactor:1});
const log={method:'Native-size Chromium rendering of recorded export repairs; not fresh LLM validation or screen-reader conformance.',cases:[]};
for(const language of ['en','ru'])for(const figure of ['q','m']){
 const result={language,figure};
 for(const version of ['baseline','repaired']){
  const url=new URL(version==='baseline'?`../../baseline/${language}/${figure}.svg`:`./${language}/${figure}.svg`,import.meta.url);
  await page.goto(url.href);
  await page.screenshot({path:path.join(dir,'qa',`${language}-${figure}-${version}.png`)});
  if(language==='en'&&figure==='m'){
   result[version+'Legend']=await page.locator('text').filter({hasText:'Lines: exact model calculations'}).evaluate(e=>({text:e.textContent,length:e.getComputedTextLength(),space:e.getAttribute('xml:space')}));
  }
  if(version==='repaired'){
   result.svg=await page.locator('svg').evaluate(e=>({width:e.width.baseVal.value,height:e.height.baseVal.value,role:e.getAttribute('role'),title:document.getElementById(e.getAttribute('aria-labelledby'))?.textContent,description:document.getElementById(e.getAttribute('aria-describedby'))?.textContent}));
   assert.equal(result.svg.role,'img');assert.ok(result.svg.title);assert.ok(result.svg.description);
  }
 }
 if(language==='en'&&figure==='m'){
  assert.equal(result.baselineLegend.text,result.repairedLegend.text);
  assert.equal(result.repairedLegend.space,'preserve');
  assert.ok(result.repairedLegend.length>result.baselineLegend.length);
 }
 log.cases.push(result);
}
await browser.close();
fs.writeFileSync(path.join(dir,'render-checks.json'),JSON.stringify(log,null,2)+'\n');
console.log('Captured all 4 repaired SVGs and matching baselines at native A4 CSS size; descriptions resolve and preserved legend spacing increases rendered length.');
