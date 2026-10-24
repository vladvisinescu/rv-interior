const {chromium}=require('/Users/visinescu/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'});
 const page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('file:///private/tmp/nomad-inline-preview.html');const frame=page.frameLocator('iframe');await frame.locator('#nomad-layout button').first().waitFor({state:'attached'});
 const all=await frame.locator('#nomad-layout button').evaluateAll(xs=>xs.map(x=>x.dataset.choice));let minimum=100;
 for(const theme of ['dark','light']){
  await page.emulateMedia({colorScheme:theme});
  await frame.locator('#nomad-room-catalog').evaluate((el,theme)=>{
   document.documentElement.dataset.theme=theme;
   // Deliberately reproduce incorrect host text tokens against each real background.
   document.documentElement.style.setProperty('--foreground',theme==='dark'?'#000':'#fff');
   document.documentElement.style.backgroundColor=theme==='dark'?'#000':'#fff';
  },theme);
  await frame.locator('#nomad-room-catalog').evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  for(const id of all){
   await frame.locator('#nomad-layout button[data-choice="'+id+'"]').evaluate(el=>el.click());
   const result=await frame.locator('#nomad-room-catalog').evaluate(el=>{
    const canvas=document.createElement('canvas');canvas.width=canvas.height=1;const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const rgba=value=>{ctx.clearRect(0,0,1,1);ctx.fillStyle=value;ctx.fillRect(0,0,1,1);return [...ctx.getImageData(0,0,1,1).data]};
    const luminance=c=>c.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((sum,x,i)=>sum+x*[.2126,.7152,.0722][i],0);
    const contrast=(a,b)=>{const x=luminance(a),y=luminance(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
    const cells=[...el.querySelectorAll('.room-cell')].map(c=>{const s=getComputedStyle(c);return{ratio:contrast(rgba(s.color),rgba(s.backgroundColor)),alpha:rgba(s.backgroundColor)[3]}});
    const heading=el.querySelector('#nomad-selected h3'),bg=getComputedStyle(document.documentElement).backgroundColor;
    return {scheme:getComputedStyle(el).colorScheme,min:Math.min(...cells.map(c=>c.ratio)),opaque:cells.every(c=>c.alpha===255),heading:contrast(rgba(getComputedStyle(heading).color),rgba(bg)),width:el.clientWidth,scroll:el.scrollWidth};
   });
   minimum=Math.min(minimum,result.min,result.heading);
   if(result.scheme!==theme||result.min<7||result.heading<7||!result.opaque||result.scroll>result.width+1)throw Error(theme+' '+id+' '+JSON.stringify(result));
  }
  await frame.locator('#nomad-layout button[data-choice="L001"]').evaluate(el=>el.click());
  await frame.locator('#nomad-room-catalog').screenshot({path:'/private/tmp/nomad-contrast-'+theme+'.png'});
 }
 // The diagram must also follow an explicitly dark host when OS preference is light.
 await page.emulateMedia({colorScheme:'light'});
 await frame.locator('#nomad-room-catalog').evaluate(()=>{document.documentElement.dataset.theme='dark';document.documentElement.style.backgroundColor='#000'});
 await frame.locator('#nomad-room-catalog').evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const scheme=await frame.locator('#nomad-room-catalog').evaluate(el=>getComputedStyle(el).colorScheme);if(scheme!=='dark')throw Error('Host theme override failed');
 if(errors.length)throw Error(errors.join('; '));
 console.log(JSON.stringify({layoutsChecked:all.length,themes:['dark','light'],incorrectHostTextTokens:'handled',minimumTextContrast:minimum,opaqueCellBackgrounds:true,hostThemeOverride:'pass',consoleErrors:errors}));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
