'use client'
import {useEffect,useRef,useState} from 'react'
import {Glyph,paths,paint} from './activity-icons'
import {sports} from './sports'
import {Context,primary,Readings,workouts,km as distance,time as duration} from './metrics'
type A=Context & {source:string;start:number;hr:number|null;speed:number|null;pace:number|null;gain:number|null;laps:string;id:string;day:string;sport:string;title:string;icon:string;meters:number|null;seconds:number|null;candidate:boolean}
type Totals={count:number;days:number;seconds:number|null;missing_time:number;ambiguous:number;sports:Record<string,{count:number;meters:number|null;gain:number|null}>}
type Period={today:string;week:Totals;recent:A[];load:{source_day:string;short_load:number|null;long_load:number|null}|null;first:string;last:string;days:{day:string;items:A[];state:string}[];weeks:Record<string,Totals>;totals:Totals;zone:string;coverage:{pending:boolean;last_update:number|null;history:{state:string;scanned:string[][];checkpoint?:number}}}
const fmt=(s:string)=>s.split('-').reverse().join('/')
const labels:Record<string,string>={no_record:'Không có bản ghi',unscanned:'Chưa quét',partial:'Chưa đủ',pending:'Đang chờ',recorded:'Đã ghi nhận',unresolved:'Nghi trùng'}
const names:Record<string,string>={...sports,race:'Thi đấu',recovery:'Phục hồi'}
function move(s:string,n:number){
 const d=new Date(s+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10)
}
function quality(p:Period){
 const v=p.totals
 return ['Chỉ tính dữ liệu đã lưu',v.ambiguous?'loại '+v.ambiguous+' buổi nghi trùng':'',v.missing_time?'thiếu thời lượng '+v.missing_time+' buổi':'',p.coverage.pending?'đang đồng bộ':''].filter(Boolean).join(' · ')
}
function Recap({p,month}:{p:Period;month:boolean}){
 const [hideDates,hide]=useState(false)
 const canvas=useRef<HTMLCanvasElement>(null)
 const [height,resize]=useState(1350),[show,toggle]=useState(['count','days','seconds','distance','gain'])
 const v=p.totals
 useEffect(()=>{
  const c=canvas.current!,ctx=c.getContext('2d')!
  function render(){
   const H=height,wide=height===1080
   const line=(s:string,x:number,y:number,size:number,color='#163C50',width=930,weight=800)=>{
    ctx.fillStyle=color;ctx.font=weight+' '+size+'px "Manrope Variable",sans-serif';ctx.fillText(s,x,y,width)
   }
   function rect(x:number,y:number,w:number,h:number,r:number,color:string){
    ctx.fillStyle=color;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()
   }
   const gradient=ctx.createLinearGradient(0,0,1080,H)
   gradient.addColorStop(0,'#EAF7FA');gradient.addColorStop(.62,'#85CED1');gradient.addColorStop(1,'#D8F6EE')
   ctx.fillStyle=gradient;ctx.fillRect(0,0,1080,H)
   ctx.lineWidth=9;ctx.strokeStyle='#ffffff8a'
   for(let i=0;i<5;i++){ctx.beginPath();ctx.arc(1040,-100,320+i*34,0,Math.PI);ctx.stroke()}
   line('COBODI',60,82,43,'#163C50',320,900)
   line(month?'THÁNG CỦA TÔI':'TUẦN CỦA TÔI',638,78,30)
   if(!hideDates)line(fmt(p.first)+'   —   '+fmt(p.last),64,139,29)
   const numbers=[['count',String(v.count),'buổi tập'],['days',String(v.days),'ngày tập'],['seconds',v.seconds==null?'—':String(Math.round(v.seconds/60)),v.missing_time?'phút có dữ liệu':'phút tập']].filter(([k])=>show.includes(k))
   const first=numbers.shift()
   const top=H*.22+65
   line(first?.[1]||'COBODI',52,top,wide?165:210,'#163C50',480,900)
   line(first?.[2]||'Nhật ký',64,top+54,44)
   numbers.forEach(([,n,label],i)=>{line(n+' '+label,568,top-56+i*70,42,'#163C50',458)})
   const entries=Object.entries(v.sports).filter(([,a])=>a.count>0)
   const nCols=entries.length>8?3:2
   const cell=960/nCols
   const step=Math.min(H===1920?110:84,(H*.24-30)/Math.max(1,Math.ceil(entries.length/nCols)))
   entries.forEach(([k,a],i)=>{
    const x=60+i%nCols*cell,y=top+90+Math.floor(i/nCols)*step
    rect(x,y,cell-12,step-6,16,'#ffffffdf')
    ctx.save();ctx.translate(x+9,y+3);ctx.scale((step-12)/48,(step-12)/48);paint(ctx,k);ctx.restore()
    let text=sports[k]+(show.includes('count')?' ×'+a.count:'')
    if(show.includes('distance')&&a.meters!=null)text+='  '+distance(a.meters)
    if(show.includes('gain')&&a.gain!=null)text+='  ↑'+Math.round(a.gain)+'m'
    line(text,x+step+8,y+step*.61,Math.min(27,step*.54),'#163C50',cell-step-36)
   })
   const y0=top+100+Math.ceil(entries.length/nCols)*step
   const lead=(new Date(p.first).getUTCDay()+6)%7,lines=Math.ceil((p.days.length+lead)/7)
   const gap=Math.min(month?125:195,(H-138-y0-52)/lines)
   const yBase=y0+Math.max(0,(H-138-y0-52-lines*gap)*.45)
   if(!hideDates)['T2','T3','T4','T5','T6','T7','CN'].forEach((s,i)=>line(s,97+i*138,yBase+31,24))
   if(!hideDates)p.days.forEach((d,i)=>{
    const x=60+((lead+i)%7)*138,y=yBase+45+Math.floor((lead+i)/7)*gap
    const items=d.items.filter(a=>!a.candidate)
    rect(x,y,124,gap-6,Math.min(23,gap/3),items.length?'#fff':'#ffffff61')
    line(d.day.slice(8),x+10,y+Math.min(32,gap*.62),Math.min(24,gap*.48))
    const size=Math.min(62,gap-10,items.length>1?36:62)
    items.slice(0,2).forEach((a,j)=>{ctx.save();ctx.translate(x+46+j*36,y+(gap-size-6)/2);ctx.scale(size/48,size/48);paint(ctx,a.icon);ctx.restore()})
    if(d.items.some(a=>a.candidate))line('?',x+103,y+23,21)
   })
   if(hideDates)line('COBODI  /  NHẬT KÝ TẬP LUYỆN',60,H-205,32)
   rect(0,H-118,1080,118,0,'#163C50')
   line('Tổng từng phần · Chỉ tính chỉ số đã xác minh trong dữ liệu đã lưu',48,H-70,25,'#fff',985)
   line(quality(p),48,H-29,23,'#C7F2F4',985)
  }
  let live=true;render();void document.fonts.ready.then(()=>{if(live)render()})
  return ()=>{live=false}
 },[height,show,p,month,hideDates])
 return <section id="recap" className="card recapD"><div><h2>Recap {month?'tháng':'tuần'}</h2><p>Chọn thông tin để tạo ảnh riêng trên máy.</p>
 <label><input type="checkbox" checked={hideDates} onChange={e=>hide(e.target.checked)}/> Ẩn ngày và lịch hoạt động</label>
 <label>Tỷ lệ ảnh <select aria-label="Tỷ lệ ảnh" value={height} onChange={e=>resize(+e.target.value)}>{[1080,1350,1920].map((h,i)=><option key={h} value={h}>{['1:1','4:5','9:16'][i]}</option>)}</select></label>
 {['count','days','seconds','distance','gain'].map((k,i)=><label key={k}><input type="checkbox" checked={show.includes(k)} onChange={()=>toggle(show.includes(k)?show.filter(x=>x!==k):[...show,k])}/> {['Số buổi','Ngày tập','Thời lượng','Quãng đường','Leo cao'][i]}</label>)}
 <button className="btn" onClick={()=>{const a=document.createElement('a');a.download='COBODI-'+(hideDates?'recap':p.first)+'.png';a.href=canvas.current!.toDataURL('image/png');a.click()}}>Tải PNG</button></div>
 <canvas ref={canvas} width={1080} height={height} role="img" aria-label={'Recap · '+quality(p)}/></section>
}
export function ActivityCard({a,zone}:{a:A;zone:string}){
 const clock=new Date(a.start*1000).toLocaleTimeString('vi-VN',{timeZone:zone,hour:'2-digit',minute:'2-digit'})
 const intent=a.workout_type&&workouts[a.workout_type]
 const stats=[a.hr!=null?a.hr+' bpm':'',a.gain!=null?'↑ '+a.gain+' m':'',a.load!=null?'Tải '+a.load:''].filter(Boolean)
 return <a className="sportCard sessionR" href={'/training/#'+a.id}>
 <div><Glyph kind={a.icon} size={48}/><div><b>{a.title}{intent?" · "+intent:""}</b><small>{fmt(a.day)} · {clock}</small></div><span>↗</span></div>
 <Readings items={primary(a)}/>
 <p>{stats.join('   ·   ')||'Chưa đủ chỉ số bổ sung'}</p>
 <small>{a.source} {a.candidate?'· Nghi trùng, đã loại khỏi tổng':a.seconds==null?'· Thiếu thời lượng':''}</small></a>
}

function Journal({zone,version}:{zone:string;version:string}){
 const [q,search]=useState(''),[sport,choose]=useState(''),[offset,page]=useState(0),[start,from]=useState(''),[end,to]=useState('')
 const [feed,set]=useState<{items:A[];total:number}>(),[err,fail]=useState(false)
 useEffect(()=>{
  const c=new AbortController()
  const args=new URLSearchParams({q,sport,offset:String(offset),limit:'6'})
  if(start)args.set('start',start)
  if(end)args.set('end',end)
  const timer=setTimeout(()=>fetch('/api/v1/activity/list?'+args,{signal:c.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{if(!c.signal.aborted){set(d);fail(false)}}).catch(()=>{if(!c.signal.aborted)fail(true)}),180)
  return ()=>{clearTimeout(timer);c.abort()}
 },[q,sport,offset,start,end,version])
 return <section className="journalD stack"><div className="row"><h2>Nhật ký hoạt động</h2><small>{feed?.total??'…'} buổi · {zone}</small></div>
 <div className="filters"><label>Tìm kiếm<input type="search" value={q} onChange={e=>{search(e.target.value);page(0)}}/></label><label>Môn<select value={sport} onChange={e=>{choose(e.target.value);page(0)}}><option value="">Tất cả</option>{Object.entries(sports).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label><label>Từ<input type="date" value={start} onChange={e=>{from(e.target.value);page(0)}}/></label><label>Đến<input type="date" value={end} onChange={e=>{to(e.target.value);page(0)}}/></label></div>
 {err?<p role="alert">Kiểm tra thời gian hoặc kết nối.</p>:!feed?<p>Đang tải…</p>:feed.items.length?<div className="cardsR">{feed.items.map(a=><ActivityCard a={a} zone={zone} key={a.id}/>)}</div>:<p>Không có hoạt động phù hợp.</p>}
 {feed&&feed.total>6&&<div className="row"><button disabled={!offset} onClick={()=>page(offset-6)}>← Trước</button><span>{offset+1}–{offset+feed.items.length} / {feed.total}</span><button disabled={offset+6>=feed.total} onClick={()=>page(offset+6)}>Tiếp →</button></div>}</section>
}

export default function Preview({version,part="all"}:{version:string;part?:"all"|"overview"|"calendar"}){
 const [mosaic,mode]=useState(false)
 const [p,set]=useState<Period>(),[month,switchMode]=useState(false),[anchor,go]=useState(''),[sport,choose]=useState(''),[selected,pick]=useState(''),[error,fail]=useState(false)
 useEffect(()=>{
  const c=new AbortController()
  fetch('/api/v1/activity/calendar?mode='+(month?'month':'week')+'&sport='+sport+(anchor?'&anchor='+anchor:''),{signal:c.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{if(!c.signal.aborted){set(d);fail(false)}}).catch(()=>{if(!c.signal.aborted){fail(true);set(undefined)}})
  return ()=>c.abort()
 },[version,anchor,month,sport])
 if(!p)return <p role="status">{error?'Không đọc được lịch.':'Đang đọc lịch…'}</p>
 const v=p.totals,days=p.days,lead=(new Date(p.first).getUTCDay()+6)%7
 
 const rows=days.flatMap(d=>d.items).reverse().filter(a=>!selected||a.day===selected)
 function jump(day:string){pick('');go(day)}
 return <div className="lab stack">
 {part==="all"&&<a href="/training/">Về nhật ký</a>}
 {part!=="calendar"&&<>
 <section className="overviewD stack healthR">
 <div className="row"><div><small>{fmt(p.today)} · {p.zone}</small><h2>Hôm nay</h2></div><a className="linkR" href="/settings/">Đồng bộ ↗</a></div>
 <div className="dailyPlan"><article className="card"><Glyph kind="recovery" size={32}/><h2>Phục hồi và giấc ngủ</h2><p>Chưa có dữ liệu được cấp quyền.</p></article>
 <article className="card"><Glyph kind="race" size={32}/><h2>Kế hoạch hôm nay</h2><p>Chưa có bài tập theo kế hoạch.</p></article></div>
 <h2>Gần đây</h2><div className="cardsR">{p.recent.map(a=><ActivityCard key={a.id} a={a} zone={p.zone}/>)}{!p.recent.length&&<p>Chưa có hoạt động.</p>}</div>
 <div className="todayR"><article className="pulseD">
 <div className="row"><b>Nhịp tập luyện</b><small>ƯỚC TÍNH COROS</small></div>
 <strong>{p.load?.short_load??'—'}</strong><p>Tải ngắn hạn</p>
 <div className="loadR">Dài hạn · {p.load?.long_load??'—'}<span>{p.load?fmt(p.load.source_day)+(p.load.source_day!==p.today?' · dữ liệu cũ':''):'Chưa có dữ liệu'}</span></div>
 <p>Trạng thái tập luyện chưa được xác minh.</p></article>
</div>
 <p>Mục tiêu và lịch thi đấu chưa được thiết lập.</p>
 <div className="card weekR"><div><small>TUẦN NÀY · COBODI TỔNG HỢP</small><h2>{p.week.count} buổi · {p.week.days} ngày tập</h2><p>{duration(p.week.seconds)} · có thời lượng {p.week.count-p.week.missing_time}/{p.week.count} buổi</p></div>
 <div className="barsR">{Object.entries(p.week.sports).filter(([,s])=>s.count).map(([k,s])=><div key={k}><Glyph kind={k} size={24}/><span>{sports[k]}</span><i style={{width:(s.count/Math.max(1,p.week.count)*100)+'%'}}/><b>{s.count}</b></div>)}</div></div>
 </section>
 </>}
 {part==="all"&&<Journal version={version} zone={p.zone}/>}
 {part!=="overview"&&<>
 <section className={'card stack calendarR '+(mosaic?'mosaicR':'detailR')}><div className="row"><div><small>{fmt(p.first)} — {fmt(p.last)}</small><h2>Lịch hoạt động</h2></div><div className="segment">{['Tuần','Tháng'].map((s,i)=><button key={s} aria-pressed={month===!!i} onClick={()=>{switchMode(!!i);pick('')}}>{s}</button>)}</div></div>
 <div className="segment"><button aria-pressed={!mosaic} onClick={()=>mode(false)}>Chi tiết tập luyện</button><button aria-pressed={mosaic} onClick={()=>mode(true)}>Mosaic</button></div>
 <div className="periodR"><b>{v.count} buổi</b><span>{v.days} ngày tập</span><span>{duration(v.seconds)} đã ghi nhận</span></div>

 <div className="row"><button aria-label="Kỳ trước" onClick={()=>jump(move(p.first,-1))}>←</button><button onClick={()=>jump('')}>Hôm nay</button><button aria-label="Kỳ sau" onClick={()=>jump(move(p.last,1))}>→</button>
 <select aria-label="Lọc lịch" value={sport} onChange={e=>choose(e.target.value)}><option value="">Mọi môn</option>{Object.entries(sports).map(([k,s])=><option key={k} value={k}>{s}</option>)}</select></div>
 <div className="daysD">{['T2','T3','T4','T5','T6','T7','CN'].map(s=><b key={s}>{s}</b>)}{days.map((d,i)=><button key={d.day} style={i===0?{gridColumnStart:lead+1}:undefined} aria-pressed={selected===d.day} aria-label={fmt(d.day)+' '+labels[d.state]+' '+d.items.length+' buổi'} onClick={()=>pick(selected===d.day?'':d.day)}>
 {d.day.slice(8)}<div>{d.items.slice(0,2).map(a=><Glyph kind={a.icon} key={a.id} size={mosaic?32:24} label={a.title}/>)}{d.items.length>2?'+'+(d.items.length-2):''}</div>{!mosaic&&<small>{labels[d.state]}</small>}{mosaic&&<small>{d.state==="unscanned"?"?":d.state==="no_record"?"—":d.state==="recorded"?"":labels[d.state]}</small>}</button>)}</div>
 <p aria-live="polite">{selected?fmt(selected)+" · "+labels[days.find(d=>d.day===selected)?.state||"unscanned"]:"Chọn ngày để xem buổi tập"}</p>
 <div className="distD">{Object.entries(v.sports).filter(([,a])=>a.count).map(([k,a])=><div key={k}><Glyph kind={k}/><span>{sports[k]} · {a.count}<b>{a.meters!=null?distance(a.meters):''} {a.gain!=null?'↑ '+a.gain+' m':''}</b></span></div>)}</div>
 <p>{quality(p)} · {p.zone}</p><p>Đã quét {p.coverage.history.scanned.length} khoảng COROS · Chưa đủ lịch sử · Lần ghi gần nhất {p.coverage.last_update?new Date(p.coverage.last_update).toLocaleString('vi-VN',{timeZone:p.zone}):'—'}</p>
 {month&&<details><summary>Theo tuần trong tháng</summary>{Object.entries(p.weeks).sort().map(([k,t])=><p key={k}>{fmt(k)} · {t.count} buổi · {duration(t.seconds)}</p>)}</details>}
 {mosaic&&<p>? Chưa quét · — Không có bản ghi · Ngày tập không biểu thị mức tuân thủ. <a href="#recap" className="linkR">Xem Recap ↓</a></p>}
 {(!mosaic||selected)&&<div className="cardsR">{rows.slice(0,selected?rows.length:6).map(a=><ActivityCard key={a.id} a={a} zone={p.zone}/>)}{!rows.length&&<p>{selected?labels[days.find(d=>d.day===selected)?.state||'unscanned']:'Chưa có hoạt động trong kỳ.'}</p>}</div>}
 {!mosaic&&!selected&&rows.length>6&&<p>Hiển thị 6 buổi gần nhất. Chọn ngày để xem mọi buổi.</p>}</section>
 <section className="card navD"><h2>Không gian cá nhân</h2><a href="/training/"><Glyph kind="cardio"/>Nhật ký tập luyện <span>→</span></a><a href="/settings/"><Glyph kind="other"/>Kết nối và cài đặt <span>→</span></a></section>
 <Recap p={p} month={month}/></>}
 {part==="all"&&<>
 <section className="card stack"><h2>COBODI · Manrope</h2><div className="paletteD">{['85CED1','287A98','EAF7FA','F6FAFC','FFFFFF','163C50','607D90','FF806B'].map(c=><span key={c}><i style={{background:'#'+c}}/>#{c}</span>)}</div>
 <h2>Thư viện hoạt động</h2><div className="sheetD">{Object.keys(paths).map(k=><div key={k}><b>{names[k]} · {paths[k][0]}</b><div>{[16,24,32,48].map(s=><Glyph key={s} size={s} kind={k}/>)}</div></div>)}</div><p>13 nhóm · 16 / 24 / 32 / 48 px · Chữ Navy trên Aqua đạt AA. Phím Tab để di chuyển, Enter để chọn.</p></section></>}
 </div>
}
