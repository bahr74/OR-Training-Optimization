// Document renderer: npm install --no-save playwright, use installed Chrome/Edge.
const fs=require('fs'), path=require('path');
const {createRequire}=require('module');
const req=process.env.RUNTIME_NODE_MODULES?createRequire(path.join(process.env.RUNTIME_NODE_MODULES,'_loader.cjs')):require;
const {chromium}=req('playwright');
const root=path.resolve(__dirname,'..'), out=path.join(root,'tmp/final_delivery/slides');
const exe=process.env.BROWSER_PATH||[path.join(process.env['PROGRAMFILES(X86)']||'', 'Microsoft/Edge/Application/msedge.exe'),path.join(process.env.PROGRAMFILES||'','Google/Chrome/Application/chrome.exe')].find(p=>fs.existsSync(p));
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--disable-gpu']});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const page=await context.newPage(); const errors=[]; page.on('pageerror',e=>errors.push(String(e)));
 if(process.argv.includes('--dashboard')){
  await page.setViewportSize({width:1920,height:1900});
  await page.goto('http://127.0.0.1:8507');
  await page.getByRole('button',{name:'Run analysis',exact:true}).click();
  await page.getByText('602.878',{exact:true}).waitFor({timeout:60000});
  await page.locator('img').first().waitFor();
  await page.screenshot({path:path.join(root,'results/figures/final_delivery/dashboard_full.png'),fullPage:true});
  const main=page.locator('[data-testid="stMainBlockContainer"]');
  await main.screenshot({path:path.join(root,'results/figures/final_delivery/dashboard.png')});
  console.log('Actual dashboard captured'); await browser.close();return;
 }
 await context.setOffline(true);
 await page.goto('file:///'+path.join(root,'report/exports/Presentation.html').replaceAll('\\','/')+'?export=1');
 await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(250);
 const n=await page.evaluate(()=>window.deckMainCount); const overflow=[];
 for(let i=0;i<n;i++){
  await page.evaluate(i=>window.deckGoto(i,true),i);await page.waitForTimeout(100);
  await page.screenshot({path:path.join(out,String(i+1).padStart(2,'0')+'.png')});
  const bad=await page.evaluate(()=>{let b=document.querySelector('.slide.active .body').getBoundingClientRect();return Array.from(document.querySelectorAll('.slide.active .body p,.slide.active .body img,.slide.active .body table,.slide.active .body .band,.slide.active .body .panel')).filter(e=>{let r=e.getBoundingClientRect();return r.bottom>b.bottom+3||r.right>b.right+3}).map(e=>e.textContent.slice(0,70));});
  if(bad.length)overflow.push({slide:i+1,elements:bad});
 }
 // Appendix images are exported for optional PPTX backups and separately checked.
 await page.keyboard.press('a');
 for(let i=n;i<n+2;i++){await page.evaluate(i=>window.deckGoto(i,true),i);await page.waitForTimeout(100);await page.screenshot({path:path.join(out,String(i+1).padStart(2,'0')+'.png')});}
 await page.keyboard.press('a');await page.keyboard.press('Home');
 await page.keyboard.press('ArrowRight');await page.waitForTimeout(350); const arrow=await page.locator('#count').innerText();
 await page.keyboard.press('n');await page.waitForTimeout(350);const notes=await page.locator('#notes').getAttribute('class');await page.keyboard.press('n');
 await page.keyboard.press('o');const overview=await page.locator('#ovg button').count();await page.keyboard.press('Escape');
 await page.keyboard.press('t');const dark=await page.locator('html').getAttribute('data-theme');await page.keyboard.press('t');
 await page.keyboard.press('f');await page.waitForTimeout(200);const fullscreen=await page.evaluate(()=>!!document.fullscreenElement);if(fullscreen)await page.keyboard.press('f');
 await page.evaluate(()=>window.deckGoto(0,true));
 await page.pdf({path:path.join(root,'report/exports/Presentation.pdf'),printBackground:true,preferCSSPageSize:true});
 const report={main_slides:n,appendix_slides:2,resolution:[1920,1080],offline:true,page_errors:errors,overflow,keyboard_navigation:arrow,notes_open:notes,overview_buttons:overview,dark_theme:dark,fullscreen};
 fs.writeFileSync(path.join(root,'tmp/final_delivery/deck_qa.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));
 await browser.close();
})();
