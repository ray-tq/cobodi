import {chromium} from 'playwright'
import assert from 'node:assert/strict'

const base=process.env.SMOKE_URL
assert.match(base,/^http:\/\/127\.0\.0\.1:\d+$/)
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||(process.platform==='win32'?'msedge':undefined)})
try{
 const page=await browser.newPage()
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.setDefaultTimeout(10000)
 const dock=page.locator('.dock')
 async function capture(name){
  await page.evaluate(()=>document.fonts.ready)
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  assert.ok(overflow<=0,name+' overflow '+overflow)
  await page.screenshot({path:'../exports/screens/f-'+name+'.png'})
 }
 for(const [width,height] of [[320,680],[375,812],[390,844],[430,932],[768,1024],[844,390],[1024,768],[1440,960]]){
  await page.setViewportSize({width,height})
  await page.goto(base+'/')
  await page.locator('.overviewD .sessionR').first().waitFor()
  const mobile=width<=1000
  assert.equal(await dock.isVisible(),mobile)
  if(mobile){
   assert.equal(await dock.locator('a').count(),5)
   assert.ok(await dock.locator('a').evaluateAll(items=>items.every(a=>a.offsetHeight>=44&&a.offsetWidth>=44&&a.getBoundingClientRect().bottom<=innerHeight)))
  }
  await capture(width+'-today')
  assert.match(await page.locator('.focusGoal').innerText(),/94\.1%/)
  assert.match(await page.locator('.focusGoal').innerText(),/\+15 phút/)
  assert.ok(await page.locator('.smallRecent .sessionR').count()<=3)
  if(width<=430)assert.ok(await page.locator('.todayWorkout').evaluate(el=>el.getBoundingClientRect().bottom<=2*innerHeight),'P0 '+width)
  await page.locator('.demoStrip a[href="/?demo=B"]').click()
  await page.locator('.demoStrip [aria-current="page"][href="/?demo=B"]').waitFor()
  assert.equal(await page.locator('.signal,.goalStats,.fitnessRows,.workTitle').count(),0)
  assert.match(await page.locator('.focusGoal').innerText(),/Chưa có dự đoán/)
  assert.match(await page.locator('.todayWorkout').innerText(),/Chưa có bài tập/)
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  for(const [route,sel] of [['training','.calendarR .daysD button'],['activity','.filters'],['coach','.trends'],['profile','.hub'],['settings','.centerR']]){
   await page.locator((mobile&&route!=='settings'?'.dock':mobile?'.hub:not([href*="#"])':'aside nav')+(mobile&&route==='settings'?'':' a')+'[href="/'+route+'/"]').click()
   await page.locator(sel).first().waitFor()
   await page.waitForURL(base+"/"+route+"/")
   if(route==="activity")await page.locator(".sportCard").first().waitFor()
   if(route==="settings")await page.locator("#sync-center .initialSync").waitFor()
   await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}))
   await capture(width+'-'+route)
   if(route==='training'&&width===390){
    await page.locator('.daysD button').first().click()
    await page.locator('.daysD button[aria-pressed=true]').waitFor()
    const hidden=page.getByLabel('Ẩn ngày và lịch hoạt động')
    await hidden.check()
    const pending=page.waitForEvent('download')
    await page.getByRole('button',{name:'Tải PNG'}).click()
    const file=await pending
    assert.equal(file.suggestedFilename(),'COBODI-recap.png')
    await file.delete()
   }
   if(route==='activity'){
    await page.locator('.filters select').selectOption('road')
    await page.locator('.sportCard').filter({has:page.getByText('Chạy',{exact:true})}).first().focus()
    await page.keyboard.press('Enter')
    await page.locator('.detailHead h2:focus').waitFor()
    await capture(width+'-detail')
    assert.equal(await page.locator('.jump button').count(),6)
    await page.locator('.jump button').nth(2).click()
    await page.locator('#block2:focus').waitFor()
    await capture(width+'-splits')
    if(width===390){
     const bar=page.locator('.inspect button').first()
     await bar.click()
     assert.equal(await bar.getAttribute('aria-pressed'),'true')
     await page.locator('#block4 [role=status]').waitFor()
    }
    await page.reload()
    await page.locator('.detailHead').waitFor()
    await page.goBack()
    await page.locator('.filters').waitFor()
   }
  }
  console.log('PASS navigation, keyboard, deep link, back, viewport',width,height)
 }
 await page.setViewportSize({width:375,height:812})
 await page.goto(base+'/activity/')
 await page.locator('.sportCard').first().waitFor()
 await page.addStyleTag({content:'html{font-size:125%}'})
 await capture('text125')
 assert.deepEqual(errors,[])
}finally{await browser.close()}
