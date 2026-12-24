import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'
const base=process.env.SMOKE_URL
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base||'')) throw Error('Use python -m scripts.smoke with an isolated database')
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||(process.platform==='win32'?'msedge':undefined),headless:true})
try{
 await mkdir('../exports/screens',{recursive:true})
 const p=await browser.newPage({viewport:{width:1440,height:960},locale:'vi-VN'})
 p.setDefaultTimeout(6500)
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto(base)
 await p.getByText('Bắt đầu hành trình').waitFor()
 await p.evaluate(()=>document.fonts.ready)
 await p.waitForLoadState('networkidle')
 const shot=async name=>{
   await p.waitForTimeout(230)
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name)
   await p.screenshot({path:'../exports/screens/aqua-'+name+'.png',fullPage:true})
 }
 async function contrast(){
   const colors=await p.locator('.app').evaluate(el=>{
     const styles=getComputedStyle(el)
     return Object.fromEntries('ink muted subtle link success warning error info bg paper elevated pale primary primary-fg focus control road trail strength core swim recovery nutrition'.split(' ').map(k=>[k,styles.getPropertyValue('--'+k).trim()]))
   })
   const lum=k=>{
     const hex=colors[k]
     assert.match(hex,/^#(?:[a-f0-9]{3}|[a-f0-9]{6})$/i)
     const values=(hex.length===4?hex.slice(1).split('').map(x=>x+x):hex.slice(1).match(/../g)).map(x=>parseInt(x,16)/255).map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4)
     return .2126*values[0]+.7152*values[1]+.0722*values[2]
   }
   const check=(names,bgs,min)=>{
     const ratios=[]
     for(const k of names.split(' '))for(const bg of bgs.split(' ')){
       const a=lum(k),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05)
       assert.ok(ratio>=min,k+' on '+bg+' '+ratio)
       ratios.push(ratio)
     }
     return Math.min(...ratios).toFixed(2)
   }
   console.log('Min contrast text / controls / charts / brand',
     check('ink muted subtle link success warning error info','bg paper',4.5),
     check('focus control','bg paper',3),check('road trail strength core swim recovery nutrition','bg paper',3),
     check('primary-fg','primary',4.5))
 }
 await p.getByText('Đồng bộ hoạt động',{exact:true}).waitFor()
 assert.ok(await p.getByRole('button',{name:'Đồng bộ ngay'}).isDisabled())
 await shot('overview-light')
 await contrast()
 await p.keyboard.press('Tab')
 assert.ok(await p.evaluate(()=>document.activeElement.matches('nav a:focus-visible')&&getComputedStyle(document.activeElement).outlineWidth==='3px'))
 await p.evaluate(()=>localStorage.setItem('theme','dark'))
 await p.reload()
 await p.locator('.app .hero').waitFor()
 assert.equal(await p.locator('.app.dark').count(),0)
 await p.setViewportSize({width:390,height:844})
 await shot('mobile-light')
 await p.getByLabel('Menu',{exact:true}).focus()
 await p.keyboard.press('Enter')
 await p.locator('aside .mobile:focus').waitFor()
 await p.keyboard.press('Escape')
 await p.locator('header .mobile:focus').waitFor()
 await p.getByLabel('Menu').click()
 await p.locator('nav a[href="/settings/"]').click()
 await p.getByText('Chế độ hoạt động').waitFor()
 assert.ok(await p.getByLabel('Bật AI').isDisabled())
 await p.getByRole('button',{name:'Kết nối COROS'}).waitFor()
 await p.setViewportSize({width:1440,height:960})
 await shot('settings-light')
 await p.getByRole('button',{name:'Kết nối COROS'}).click()
 await p.getByText(/Chưa đăng ký client/).waitFor()
 await p.setViewportSize({width:1440,height:960})
 await p.locator('.modes button').nth(1).click()
 await p.getByLabel('Bật AI').check()
 await p.getByLabel('Trò chuyện với AI Coach').check()
 await p.getByPlaceholder('Không nhập API key').fill('local-test')
 await p.getByText('Lưu cài đặt').click()
 await p.getByText(/Đã lưu cài đặt/).waitFor()
 await p.reload()
 await p.getByText('Chế độ hoạt động').waitFor()
 assert.equal(await p.getByLabel('Trò chuyện với AI Coach').isChecked(),true)
 await p.locator('.modes button').first().click()
 await p.getByText('Lưu cài đặt').click()
 await p.getByText(/Đã lưu cài đặt/).waitFor()

 await p.waitForTimeout(350)
 await p.screenshot({path:'../exports/screens/settings-light.png',fullPage:true})
 for(const route of ['training','coach','nutrition','recovery','race','knowledge','settings','']){
   const href=route?'/'+route+'/':'/'
   await p.locator('nav a[href="'+href+'"]').click()
   await p.waitForURL(base+href)
   await p.locator('nav a[aria-current=page][href="'+href+'"]').waitFor()
   await p.locator('.badge').waitFor()
   for(const width of [320,768,1440]){
     await p.setViewportSize({width,height:900})
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),href+width)
   }
 }
 await p.route('**/api/v1/overview',async route=>{
   const res=await route.fetch()
   const body=await res.json()
   await route.fulfill({json:{...body,coros:'connected',settings:{...body.settings,features:[]}}})
 })
 await p.route('**/api/v1/coros/status',route=>route.fulfill({json:{state:'connected',registered:true,error:''}}))
 let syncCalls=0
 await p.route('**/api/v1/sync/**',async route=>{
   const req=route.request()
   if(req.url().endsWith('/center'))return route.continue()
   if(req.url().endsWith('/recent')){
     assert.equal(req.method(),'POST')
     assert.equal(req.headers()['x-coachbodi'],'1')
     syncCalls++
   }
   await route.fulfill({json:{state:req.url().endsWith('/recent')?'syncing':'idle',auto:true,connected:true,found:0,job_id:null}})
 })
 for(const route of ['','training/','settings/']){
   await p.goto(base+'/'+route)
   const button=p.getByRole('button',{name:'Đồng bộ ngay'})
   await button.waitFor()
   await p.getByText('Sẵn sàng',{exact:true}).waitFor()
   await p.evaluate(()=>document.fonts.ready)
   if(route==='training/')await p.setViewportSize({width:390,height:844})
   await shot('sync-'+(route.split('/')[0]||'overview'))
   await button.focus()
   await p.keyboard.press('Enter')
   await p.getByText('Đang đồng bộ',{exact:true}).waitFor()
   assert.ok(await button.isDisabled())
   await p.setViewportSize({width:1440,height:960})
 }
 assert.equal(syncCalls,3)
 await p.unroute('**/api/v1/sync/**')
 await p.unroute('**/api/v1/overview')
 await p.unroute('**/api/v1/coros/status')
 await p.goto(base)
 await p.getByRole('button',{name:'Nhập dữ liệu',exact:true}).click()
 await p.locator('input[type=file]').setInputFiles({name:'test.csv',mimeType:'text/csv',buffer:Buffer.from('external_id,sport,start_utc,duration_s,distance_m\nx,run,2020-01-01T00:00:00Z,600,1000\n')})
 await p.getByText('Đã nhập 1 buổi tập.').waitFor()
 await p.keyboard.press('Escape')
 await p.getByText('1.00 km').first().waitFor()
 await p.route('**/api/v1/overview',r=>r.abort())
 await p.reload()
 await p.getByText('Không kết nối được máy chủ').waitFor()
 await p.unroute('**/api/v1/overview')
 await p.getByRole('button',{name:'Thử lại',exact:true}).click()
 await p.locator('.overviewD .weekR').waitFor()
 await p.locator('.overviewD .sessionR').first().click()
 await p.locator('.detailHead').waitFor()
 const intent=p.getByLabel('Loại buổi tập')
 await intent.selectOption('race')
 await p.locator('.metricHero').getByText('Toàn trình',{exact:true}).waitFor()
 assert.equal(await p.locator('.metricHero').getByText('—',{exact:true}).count(),2)
 await p.reload()
 await p.locator('.metricHero').getByText('Toàn trình',{exact:true}).waitFor()
 assert.equal(await intent.inputValue(),'race')
 await intent.selectOption('')
 await p.locator('.metricHero').getByText('Hoạt động',{exact:true}).waitFor()
 await p.goto(base+'/?preview=0')
 await p.locator('.weekHero').waitFor()
 assert.deepEqual(errors,[])
 console.log('PASS 8 routes, settings reload, theme, mobile, CSV, offline error and retry')
}finally{await browser.close()}