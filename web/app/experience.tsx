'use client'
import {useEffect,useRef,useState} from 'react'
import {Activity,Mountain,Waves,Dumbbell,Timer,ChevronRight,ArrowLeft,Upload,HeartPulse,CalendarDays,ChartNoAxesCombined,Info,Search,Footprints,Target} from 'lucide-react'
import Link from 'next/link'
import SyncNow from './sync'

type N=number|null
type Row={start:number;id:string;title:string;sport:string;day:string;source:string;seconds:N;meters:N;pace:N;hr:N;power:N;cadence:N;gain:N;speed:N;moving:N;elapsed:N;candidate:boolean;quality:string;summary:string;detail:string;laps:string;revision:number;provenance:string[];persisted_ms?:number;enriched_ms?:number}
type Stat={count:number;meters:N;pace:N;hr:N;gain:N;longest:N}
type Period={start:string;count:number;days:number;seconds:N;sports:Record<string,Stat>;missing_time:number;ambiguous:number}
type Home={recent:Row[];coverage:{coros:{count:number};history:{state:string;scanned:string[][];todo:string[][]};count:number;first:string;last:string;truncated:boolean;gaps:string[];candidates:number};analytics:{weeks:Period[];months:Period[];calculated_ms:number;comparisons:{sport:string;delta_pace:number;delta_hr:number}[]};indicators:{load:{short_load:N;long_load:N;load_ratio:N;source_day:string;created_ms:number}|null;records:{distance_m:number;duration_s:number;achieved_day:string;created_ms:number}[]}}
type Lap={lap_no:number;group_no:number;source_distance:N;source_time:N;source_hr:N;source_pace:N}
type Detail={activity:Row;laps:Lap[];recovery:{offset_s:number;bpm:N}[]}
type Feed={items:Row[];total:number}
import {sports} from './sports'
import Preview from './preview'
const icon:Record<string,typeof Activity>={road:Footprints,trail:Mountain,swim:Waves,strength:Dumbbell,core:Target,other:Activity}
const date=(day:string)=>day?.split('-').reverse().join('/')||'—'
const moment=(v?:number)=>v?new Date(v).toLocaleString('vi-VN'):'—'
const number=(v:N,unit='',digits=0)=>v==null?'—':v.toFixed(digits)+unit
const km=(v:N)=>v==null?'—':number(v/1000,' km',2)
function time(v:N){
 if(v==null)return '—'
 const s=Math.round(v)
 return (s>=3600?Math.floor(s/3600)+':':'')+String(Math.floor(s/60)%60).padStart(2,'0')+':'+String(s%60).padStart(2,'0')
}
const get=async<T,>(part:string,signal?:AbortSignal):Promise<T>=>{
 const r=await fetch('/api/v1/activity/'+part,{cache:'no-store',signal})
 if(!r.ok)throw Error()
 return r.json()
}
function Badge({sport}:{sport:string}){
 const Icon=icon[sport]||Activity
 return <span className="icon" style={{color:'var(--'+sport+',var(--link))'}}><Icon/></span>
}
function metrics(a:Row){
 const base=[['Thời lượng',time(a.seconds)]]
 if(a.sport==='core'||a.sport==='strength')base.push(['Bài tập','—'],[a.sport==='core'?'Giữ tư thế':'Hiệp · lần · kg','—'])
 else base.push(['Quãng đường',km(a.meters)])
 if(a.sport==='road'||a.sport==='trail')base.push(['Pace',a.pace?time(a.pace)+' /km':'—'])
 if(a.sport==='trail')base.push(['Leo cao',number(a.gain,' m')],['Xuống dốc','—'],['Pace di chuyển',a.moving&&a.meters?time(a.moving*1000/a.meters)+' /km':'—'])
 if(a.sport==='swim')base.push(['Pace /100 m (tính cả buổi)',a.meters&&a.seconds?time(a.seconds*100/a.meters):'—'],['Kiểu bơi · SWOLF','—'])
 base.push(['HR trung bình',number(a.hr,' bpm')])
 if(a.power!=null)base.push(['Công suất',number(a.power,' W')])
 return base
}
function Cards({rows,open}:{rows:Row[];open:(id:string)=>void}){
 return <div>{rows.map(a=><button className="sportCard" key={a.id} onClick={()=>open(a.id)}>
 <span className="sportName"><Badge sport={a.sport}/><span><b>{a.title}</b><small>{date(a.day)} · {a.provenance.join(' + ')}</small></span></span>
 <span className="measures">{metrics(a).map(([k,v])=><span key={k}><small>{k}</small><b>{v}</b></span>)}</span>
 <span className="stage">{a.candidate?'Có thể trùng':a.summary==='import'?'Đã nhập':a.summary==='failed'?'Thiếu tổng hợp':a.summary==='persisted'?'Có tổng hợp':'Dữ liệu cơ bản'}{a.sport==='swim'&&a.laps==='partial'?' · Có lap':''}</span><ChevronRight/>
 </button>)}</div>
}
function Coverage({home}:{home:Home}){
 const c=home.coverage
 return <div className="coverage"><Info/><div><b>{c.count} buổi đã lưu</b> {c.count>0&&<>· {date(c.first)} – {date(c.last)}</>}
 <p>COROS · {c.coros.count} buổi · {c.history.scanned.length} khoảng đã quét · {c.history.todo.length} khoảng chờ</p><p>Chưa tải toàn bộ lịch sử. {c.truncated?'Có khoảng chạm giới hạn trả về.':'Chưa xác minh các khoảng trống.'} {c.candidates>0&&c.candidates+' buổi có thể trùng, đã loại khỏi tổng xác minh.'}</p>
 {c.gaps.filter(k=>k.startsWith('split/')).map(k=><small key={k}>{k.split('/').slice(1).map(date).join(' – ')}</small>)}</div></div>
}
function Trends({home}:{home:Home}){
 const [period,set]=useState<'weeks'|'months'>('weeks'),[sport,choose]=useState('road')
 const data=home.analytics[period]
 const top=Math.max(1,...data.map(d=>d.sports[sport].meters||0))
 return <section className="card trends"><div className="row"><h2><ChartNoAxesCombined/>Xu hướng</h2>
 <div className="segment">{(['weeks','months'] as const).map(p=><button key={p} aria-pressed={period===p} onClick={()=>set(p)}>{p==='weeks'?'Tuần':'Tháng'}</button>)}</div></div>
 <select aria-label="Môn phân tích" value={sport} onChange={e=>choose(e.target.value)}>{['road','trail','swim'].map(k=><option key={k} value={k}>{sports[k]}</option>)}</select>
 <div className="chartBars">{data.map(d=>{
 const m=d.sports[sport].meters
 return <div key={d.start}><b>{m==null?'—':(m/1000).toFixed(1)}</b><div style={{height:m==null?0:(m/top*92),background:'var(--'+sport+')'}}/><small>{date(d.start).slice(0,5)}</small></div>
 })}</div><small>Quãng đường (km) · Ngày đầu kỳ · — chưa có dữ liệu</small>
 <details><summary>So sánh từng kỳ</summary><div className="dataTable"><table><thead><tr>{['Từ','Buổi','Km','Dài nhất','Pace','HR','D+'].map(x=><th key={x}>{x}</th>)}</tr></thead>
 <tbody>{data.map(d=>{const a=d.sports[sport];return <tr key={d.start}><td>{date(d.start)}</td><td>{a.count}</td><td>{km(a.meters)}</td><td>{km(a.longest)}</td><td>{time(a.pace)}</td><td>{number(a.hr)}</td><td>{number(a.gain,' m')}</td></tr>})}</tbody></table></div>
 <p className="sub">Pace phút/km · HR bpm · D+ mét. Không so pace chạy với bơi.</p>
 {home.analytics.comparisons.filter(c=>c.sport===sport).map(c=><p key={c.sport}>Hai buổi gần tương đồng · chênh lệch {c.delta_pace} giây/km và {c.delta_hr} bpm. Chưa kết luận thay đổi thể lực.</p>)}
 {!home.analytics.comparisons.some(c=>c.sport===sport)&&<p>Chưa đủ buổi tương đồng để so pace và HR.</p>}</details></section>
}
function Indicators({home}:{home:Home}){
 const {load,records}=home.indicators
 return <section className="card fitness"><h2><HeartPulse/>Chỉ số thể lực</h2>
 {load?<><p className="sub">Ước tính COROS · {date(load.source_day)} · cập nhật {moment(load.created_ms)}</p><div className="measureGrid">{[['Tải ngắn hạn',load.short_load],['Tải dài hạn',load.long_load],['Tỷ lệ tải',load.load_ratio]].map(([k,v])=><div key={k}><small>{k}</small><b>{v??'—'}</b></div>)}</div></>:<p>Chưa có đánh giá tải tập.</p>}
 <details><summary>Kỷ lục chạy bộ · {records.length}</summary>{records.map(r=><div className="row record" key={r.distance_m}><b>{+(r.distance_m/1000).toFixed(4)} km</b><span>{time(r.duration_s)}</span><small>{date(r.achieved_day)}</small></div>)}
 <p className="sub">Thành tích do COROS ghi nhận · cập nhật {moment(records[0]?.created_ms)}</p></details>
 <p className="sub">Chưa có dữ liệu xác minh cho VO₂ Max, Running Level, pace và HR ngưỡng, phục hồi hoặc dự đoán thành tích.</p></section>
}
function Dashboard({home,open,upload}:{home:Home;open:(id:string)=>void;upload:()=>void}){
 const w=home.analytics.weeks[5]
 return <>
 <section className="weekHero"><div className="eyebrow">TUẦN TẬP LUYỆN · TỪ {date(w.start)}</div>
 <h2>{w.count} buổi <span>·</span> {w.days} ngày tập</h2>
 <p><Timer size={17}/> {time(w.seconds)} tổng thời lượng {w.missing_time>0?'· Thiếu thời lượng một số buổi':''}</p>
 <div className="sportPills">{Object.entries(w.sports).filter(([,v])=>v.count).map(([k,v])=><span key={k}>{sports[k]} · {v.count}</span>)}</div></section>
 <div className="distanceTiles">{['road','trail','swim'].map(k=><section key={k} className="card"><Badge sport={k}/><div><small>{sports[k]}</small><b>{km(w.sports[k].meters)}</b></div></section>)}</div>
 <SyncNow/><Coverage home={home}/>
 <section className="card"><div className="row"><h2>Hoạt động gần đây</h2><Link className="seeAll" href="/training/">Xem tất cả →</Link></div><Cards rows={home.recent} open={open}/></section>
 <div className="gridMain"><Trends home={home}/><Indicators home={home}/></div>
 <section className="card row"><div><h2><Target/>Mục tiêu và lịch tập</h2><p>Chưa thiết lập mục tiêu, giai đoạn hoặc bài tập hôm nay.</p></div><button className="btn" onClick={upload}><Upload/>Nhập dữ liệu</button></section>
 </>
}
function DetailView({data,close}:{data:Detail;close:()=>void}){
 const a=data.activity
 const [history,set]=useState<Row[]>([])
 const [metric,pick]=useState(['road','trail'].includes(a.sport)?'pace':'hr')
 const heading=useRef<HTMLHeadingElement>(null)
 useEffect(()=>{heading.current?.focus()},[a.id])
 useEffect(()=>{const controller=new AbortController()
 get<Feed>('list?sport='+a.sport+'&end='+a.day+'&limit=10',controller.signal).then(f=>set(f.items.filter(v=>v.start<=a.start).slice(0,6).reverse())).catch(()=>{})
 return ()=>controller.abort()},[a.id,a.sport,a.day,a.start,data])
 const values:Record<string,[string,(r:Row)=>N,string]>={pace:['Pace',r=>r.pace,'/km'],hr:['HR',r=>r.hr,'bpm'],power:['Công suất',r=>r.power,'W'],cadence:['Nhịp bước',r=>r.cadence,'spm'],gain:['Leo cao',r=>r.gain,'m']}
 const [,read,unit]=values[metric]
 const max=Math.max(1,...history.map(r=>read(r)||0))
 const bpm=data.recovery.filter(r=>r.bpm!=null)
 const maxOffset=Math.max(1,...data.recovery.map(x=>x.offset_s))
 const high=Math.max(1,...bpm.map(p=>p.bpm!)),low=Math.min(high,...bpm.map(p=>p.bpm!))
 const isExercise=['strength','core'].includes(a.sport)
 return <>
 <button className="backBtn" onClick={close}><ArrowLeft/>Quay lại</button>
 <section className="card detailHead"><div className="sportName"><Badge sport={a.sport}/><div><h2 tabIndex={-1} ref={heading}>{a.title}</h2>
 <p>{date(a.day)} · {a.provenance.join(' + ')} · #{a.id.slice(0,8)}</p></div></div>
 <div className="measureGrid">{[...metrics(a),['Di chuyển',time(a.moving)],['Tổng thời gian',time(a.elapsed)],['Nhịp bước',number(a.cadence,' spm')],['Tốc độ',number(a.speed,' m/s',2)]].map(([k,v])=><div key={k}><small>{k}</small><b>{v}</b></div>)}</div>
 <p className="sub">{a.source==='COROS'?('Tổng hợp '+stage(a.summary)+' · Chi tiết '+stage(a.detail)+' · Lap '+stage(a.laps)):'Tệp nhập · pace chạy tính từ thời lượng và quãng đường'} · — chưa có giá trị xác minh.</p>
 {a.candidate&&<p className="coverage">Có thể trùng với một nguồn khác. Hai bản ghi vẫn được giữ riêng.</p>}</section>
 <section className="card trends"><h2><Activity/>Hiệu suất theo buổi</h2>
 <p className="sub">Tổng hợp từng buổi cùng môn · {unit} · không phải chuỗi cảm biến</p>
 <div className="segment metricTabs">{Object.entries(values).map(([k,[title]])=><button key={k} aria-pressed={metric===k} onClick={()=>pick(k)}>{title}</button>)}</div>
 {history.some(r=>read(r)!=null)?<div className="chartBars">{history.map(r=><div key={r.id}><b>{metric==='pace'?time(read(r)):number(read(r))}</b><div style={{height:(read(r)??0)/max*95}}/><small>{date(r.day).slice(0,5)}</small></div>)}</div>:<p>Chưa đủ dữ liệu cho chỉ số này.</p>}</section>
 <section className="card"><h2>{isExercise?'Bài tập và hiệp':'Các vòng tập'}</h2>
 {data.laps.length?<><p className="sub">Giá trị gốc COROS · chưa xác minh đơn vị. Tách theo nhóm, không cộng các hàng tổng.</p>
 {[...new Set(data.laps.map(l=>l.group_no))].map(g=><div className="dataTable" key={g}><table><caption>Nhóm {g+1}</caption><thead><tr>{['Lap','Distance','Time','Avg HR','Avg Pace'].map(k=><th key={k}>{k}</th>)}</tr></thead>
 <tbody>{data.laps.filter(l=>l.group_no===g).map(l=><tr key={l.lap_no}>{[l.lap_no,l.source_distance,l.source_time,l.source_hr,l.source_pace].map((v,i)=><td key={i}>{v??'—'}</td>)}</tr>)}</tbody></table></div>)}</>:<p>{isExercise?'Chưa xác minh bài, hiệp, số lần, tải hoặc thời gian giữ.':'Chưa có lap được lưu.'}</p>}</section>
 <section className="card"><h2><HeartPulse/>Nhịp tim sau khi dừng</h2>
 {bpm.length?<><p className="sub">COROS · {bpm.length}/{data.recovery.length} mẫu hợp lệ · {low}–{high} bpm · chấm rời theo giây</p>
 <svg className="recoveryChart" viewBox="0 0 600 135" role="img" aria-label="Nhịp tim phục hồi sau tập, bpm theo giây">
 {[15,65,115].map(y=><line key={y} x1={8} y1={y} x2={592} y2={y} stroke="var(--stroke)"/>)}
 {bpm.map(r=><circle key={r.offset_s} cx={8+r.offset_s/maxOffset*584} cy={115-(r.bpm!-low)/Math.max(1,high-low)*100} r="2.7" fill="var(--link)"><title>{r.offset_s}s · {r.bpm} bpm</title></circle>)}</svg>
 <div className="row"><small>0 s</small><small>{maxOffset} s</small></div><details><summary>Xem mẫu theo giây</summary><p>{data.recovery.map(r=>r.offset_s+'s · '+(r.bpm??'—')).join(' / ')}</p></details></>:<p>Chưa có mẫu phục hồi hợp lệ. Phần này tách riêng HR trong buổi.</p>}</section>
 </>
}
const stage=(s:string)=>({detected:'đang chờ',persisted:'đã lưu',partial:'một phần',pending:'đang chờ',complete:'đầy đủ',failed:'lỗi',unsupported:'chưa hỗ trợ'}[s]||'—')
export default function Experience({training,upload,empty,refresh}:{training:boolean;upload:()=>void;empty:React.ReactNode;refresh:unknown}){
 const [preview,previewMode]=useState(false)
 const [home,setHome]=useState<Home>(),[feed,setFeed]=useState<Feed>(),[detail,setDetail]=useState<Detail>()
 const [uid,setId]=useState(''),[version,change]=useState(''),[fail,error]=useState(false)
 const [sport,choose]=useState(''),[q,search]=useState(''),[start,from]=useState(''),[end,to]=useState(''),[offset,page]=useState(0)
 useEffect(()=>{
  previewMode(new URLSearchParams(location.search).get("preview")==="1")
  const route=()=>{setDetail(undefined);setId(location.hash.slice(1));window.scrollTo(0,0)}
  route();window.addEventListener('hashchange',route)
  let live=true,checking=false
  async function check(){if(document.hidden||checking)return;checking=true;try{const v=await get<{version:string}>('version');if(live)change(v.version)}catch{if(live){error(true);change('')}}finally{checking=false}}
  void check()
  const id=setInterval(check,6000)
  document.addEventListener('visibilitychange',check)
  return ()=>{live=false;clearInterval(id);window.removeEventListener('hashchange',route);document.removeEventListener('visibilitychange',check)}
 },[])
 useEffect(()=>{
  if(preview||!version&&!fail)return
  const c=new AbortController()
  async function load(){
   if(start&&end&&start>end){error(true);return}
   const params=new URLSearchParams({q,sport,offset:String(offset)})
   if(start)params.set('start',start)
   if(end)params.set('end',end)
   try{
    const [h,f,d]=await Promise.all([get<Home>('overview',c.signal),training?get<Feed>('list?'+params,c.signal):null,uid?get<Detail>('item/'+encodeURIComponent(uid),c.signal):null])
    if(c.signal.aborted)return
    setHome(h);if(f)setFeed(f);if(d)setDetail(d);error(false)
    const ids=(d?[d.activity]:f?f.items:h.recent).filter(r=>r.source==='COROS').map(r=>r.id)
    if(ids.length)requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(!c.signal.aborted&&!document.hidden)void fetch('/api/v1/activity/rendered?calculated_ms='+h.analytics.calculated_ms,{method:'POST',headers:{'Content-Type':'application/json','X-CoachBODI':'1'},body:JSON.stringify(ids)}).catch(()=>{})
    }))
   }catch{if(!c.signal.aborted){error(true);setDetail(undefined)}}
  }
  void load()
  return ()=>c.abort()
 },[preview,version,refresh,training,uid,q,sport,start,end,offset])
 const open=(id:string)=>{location.hash=id}
 const close=()=>{location.hash=''}
 if(preview)return <Preview version={version}/>
 if(uid)return detail&&detail.activity.id===uid?<DetailView key={uid} data={detail} close={close}/>:<section className="card"><button onClick={close}>Quay lại</button><p>{fail?'Không thể mở hoạt động này.':'Đang tải chi tiết…'}</p></section>
 if(!home||fail&&!training)return <section className="card" role="status">{fail?'Không thể đọc dữ liệu.':'Đang đọc dữ liệu…'}{fail&&<button className="btn" onClick={()=>change(String(Date.now()))}>Tải lại</button>}</section>
 if(!training)return home.coverage.count?<Dashboard home={home} open={open} upload={upload}/>:empty
 return <><SyncNow/><Coverage home={home}/><section className="card">
 <div className="row"><h2>Nhật ký hoạt động</h2><button className="btn" onClick={upload}><Upload/>Nhập dữ liệu</button></div>
 <div className="filters"><label><Search size={14}/>Tìm kiếm<input type="search" placeholder="Môn, nguồn, ngày…" value={q} onChange={e=>{search(e.target.value);page(0)}}/></label>
 <label>Môn thể thao<select value={sport} onChange={e=>{choose(e.target.value);page(0)}}><option value="">Tất cả</option>{Object.entries(sports).map(([key,val])=><option key={key} value={key}>{val}</option>)}</select></label>
 <label>Từ ngày<input type="date" value={start} onChange={e=>{from(e.target.value);page(0)}}/></label>
 <label>Đến ngày<input type="date" value={end} onChange={e=>{to(e.target.value);page(0)}}/></label></div>
 {fail?<p role="alert">{start&&end&&start>end?'Ngày kết thúc phải sau hoặc bằng ngày bắt đầu.':'Không đọc được nhật ký. Hãy tải lại.'}</p>:feed?.items.length?<Cards rows={feed.items} open={open}/>:<p>Không có hoạt động phù hợp.</p>}
 {feed&&feed.total>12&&<div className="row paging"><button disabled={!offset} onClick={()=>page(offset-12)}>← Trước</button><span>{offset+1}–{offset+feed.items.length} / {feed.total}</span><button disabled={offset+12>=feed.total} onClick={()=>page(offset+12)}>Tiếp →</button></div>}</section>
 <details className="card"><summary>Thông tin nguồn và dữ liệu thiếu</summary>— là chỉ số chưa có hoặc chưa xác minh đơn vị. Tệp nhập giữ riêng khi chưa thể đối chiếu chắc chắn.</details></>
}
