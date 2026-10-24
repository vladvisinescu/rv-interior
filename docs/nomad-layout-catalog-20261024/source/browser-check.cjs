const {chromium}=require('/Users/visinescu/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'});
 const page=await browser.newPage({viewport:{width:320,height:844},isMobile:true,hasTouch:true}),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto('file:///private/tmp/nomad-inline-preview.html');
 const frame=page.frameLocator('iframe');await frame.locator('#nomad-layout button').first().waitFor({state:'attached'});
 if(await frame.locator('select').count())throw Error('Dropdown remains');
 const all=await frame.locator('#nomad-layout button').evaluateAll(xs=>xs.map(x=>x.dataset.choice));
 if(all.length!==143)throw Error('Missing templates: '+all.length);
 for(const width of [320,390,736]){
  await page.setViewportSize({width,height:844});
  for(const id of all){
   await frame.locator('#nomad-layout button[data-choice="'+id+'"]').evaluate(el=>el.click());
   const result=await frame.locator('#nomad-room-catalog').evaluate((el,id)=>{
    const data=JSON.parse(document.getElementById('nomad-data').textContent),u=data.layouts.find(x=>x.id===id);
    return {width:el.clientWidth,scroll:el.scrollWidth,count:el.querySelectorAll('.room-cell').length,expected:u.area};
   },id);
   if(result.scroll>result.width+1||result.count!==result.expected)throw Error(id+' '+width+' '+JSON.stringify(result));
  }
  for(const id of ['nomad-pool-picker']){
   await frame.locator('#'+id).evaluate(el=>el.open=true);
   const size=await frame.locator('#nomad-room-catalog').evaluate(el=>({width:el.clientWidth,scroll:el.scrollWidth}));
   if(size.scroll>size.width+1)throw Error('Picker overflows '+width+' '+id);
   await frame.locator('#'+id).evaluate(el=>el.open=false);
  }
 }
 await frame.locator('#nomad-area button[data-choice="48"]').click();
 if(await frame.locator('#nomad-layout button').count()!==4)throw Error('Floor button failed');
 await frame.locator('#nomad-layout button[data-choice="L140"]').evaluate(el=>el.click());
 await frame.locator('#nomad-next').click();
 if(!(await frame.locator('#nomad-selected').innerText()).includes('L141'))throw Error('Next failed');
 await frame.locator('#nomad-previous').click();
 if(!(await frame.locator('#nomad-selected').innerText()).includes('L140'))throw Error('Previous failed');
 await frame.locator('#nomad-pool-picker').evaluate(el=>el.open=true);
 await frame.locator('#nomad-pool button[data-choice="P39"]').evaluate(el=>el.click());
 if(!(await frame.locator('#nomad-selected').innerText()).includes('L106'))throw Error('Pool button failed');
 const labels=await frame.locator('#nomad-area button').evaluateAll(xs=>xs.map(el=>({text:el.textContent,color:getComputedStyle(el).color,opacity:getComputedStyle(el).opacity})));
 if(labels.some(x=>!x.text.trim()||x.opacity==='0'||x.color==='rgba(0, 0, 0, 0)'))throw Error('Invisible labels');
 await page.setViewportSize({width:390,height:844});
 await frame.locator('#nomad-area button[data-choice="4"]').click();
 if(await frame.locator('#nomad-layout button:visible').count()!==3)throw Error('Interior buttons must be visible');
 await frame.locator('#nomad-layout button[data-choice="L002"]').click();
 if(!(await frame.locator('#nomad-selected').innerText()).includes('L002'))throw Error('Interior button tap failed');
 await frame.locator('#nomad-room-catalog').screenshot({path:'/private/tmp/nomad-mobile-buttons.png'});
 if(errors.length)throw Error(errors.join('; '));
 console.log(JSON.stringify({layoutsChecked:143,viewportWidths:[320,390,736],nativeDropdowns:0,horizontalOverflow:false,correctCellCounts:true,buttonsAndNavigation:'pass',visibleButtonLabels:true,consoleErrors:errors}));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
