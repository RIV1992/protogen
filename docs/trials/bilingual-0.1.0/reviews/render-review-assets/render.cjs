const path=require('node:path');
const {pathToFileURL}=require('node:url');
let playwright;
try {playwright=require('playwright');}
catch {playwright=require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));}
const {chromium}=playwright;
const trial=path.resolve(__dirname,'../..');
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_EXECUTABLE?{executablePath:process.env.CHROMIUM_EXECUTABLE}:{})});
 const cases=[['en','q'],['en','m'],['ru','q'],['ru','m'],['en-document','document'],['ru-document','document']];
 for(const [f,n] of cases){
  const page=await browser.newPage({viewport:{width:n==='document'?794:1123,height:n==='document'?1123:794},deviceScaleFactor:1});
  await page.goto(pathToFileURL(path.join(trial,'baseline',f,n+'.svg')).href);
  await page.screenshot({path:path.join(__dirname,f+'-'+n+'-svg.png')});
  console.log(f,n,await page.evaluate(()=>({textCount:document.querySelectorAll('text').length, svgBounds:document.querySelector('svg').getBoundingClientRect().toJSON()})));
  await page.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
