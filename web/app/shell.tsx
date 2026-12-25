'use client'
import {useEffect,useState,useRef} from 'react'
import Link from 'next/link'
import {UserRound,LayoutDashboard,Activity as Pulse,HeartPulse,Flag,BookOpen,Settings,Utensils,MessagesSquare,Moon,Sun,Upload,Menu,X,ChevronRight,ChevronLeft,CalendarDays,Watch,ArrowRight,ShieldCheck,CloudOff,FolderUp,LoaderCircle,Check,Route,Timer,Mountain,Monitor,Cloud,Leaf,Database,Info} from 'lucide-react'
import SyncNow from './sync'
import Center from './center'
import DemoStatus from './demo-status'
import Protection from './protection'

import Experience from './experience'
import Coros,{label as corosLabel,type State} from './coros'
import {api,type Overview,type Preferences,type Mode,type Activity} from './api'

const nav=[
 ['','Tổng quan',LayoutDashboard],['training','Tập luyện',Pulse],['coach','Coach',MessagesSquare],
 ['nutrition','Dinh dưỡng',Utensils],['recovery','Cơ thể & Hồi phục',HeartPulse],['race','Thi đấu',Flag],
 ['knowledge','Kho kiến thức',BookOpen],['settings','Cài đặt',Settings],['activity','Hoạt động',Pulse],['profile','Hồ sơ',UserRound]
] as const
const tabs=[['','Hôm nay',LayoutDashboard],['training','Lịch',CalendarDays],['activity','Hoạt động',Pulse],['coach','Coach',MessagesSquare],['profile','Hồ sơ',UserRound]] as const
function Profile(){
 return <section className="card stack"><h2>Hồ sơ trên máy</h2><p>Chưa thiết lập hồ sơ vận động viên hoặc mục tiêu cá nhân.</p>
 <Link className="hub" href="/settings/#sync-center"><Database/>Trung tâm đồng bộ<ChevronRight/></Link>
 {nav.slice(3,8).map(([id,label,Icon])=><Link className="hub" key={id} href={'/'+id+'/'}><Icon/>{label}{id!=='settings'&&<small>Sắp có</small>}<ChevronRight/></Link>)}</section>
}
const modeName={free:'Free Mode',local:'Local AI',cloud:'Cloud AI'}
const features:Record<string,string>={daily:'Phân tích hằng ngày',weekly:'Phân tích chuyên sâu tuần',research:'Nghiên cứu thể thao',discovery:'Tìm cơ hội cải thiện',plan:'Lập giáo án',vision:'Phân tích ảnh bữa ăn',chat:'Trò chuyện với AI Coach'}
const messages:Record<string,string>={coach:'Dữ liệu quan sát trên máy.',nutrition:'Chưa có nhật ký bữa ăn. Tính năng ghi nhận dinh dưỡng đang được phát triển.',recovery:'Chưa có dữ liệu phục hồi. Ứng dụng chưa hỗ trợ đồng bộ giấc ngủ và HRV.',race:'Chưa có giải đấu. Lịch thi đấu và mục tiêu sẽ được bổ sung ở giai đoạn sau.',knowledge:'Chưa có phương pháp được duyệt. Mỗi phương pháp cần được kiểm tra bằng chứng và tính an toàn.'}
function Sidebar({page,mode,close}:{page:string;mode?:Mode;close:()=>void}){
 return <aside><div className="brand"><svg width="36" height="36" viewBox="0 0 36 36" aria-hidden><rect width="36" height="36" rx="11" fill="var(--primary)"/><path d="M5 24 15 9h6L11 24zm9 0 9-14 8 14h-6l-2-5-3 5z" fill="var(--primary-fg)"/></svg>CO<strong>BODI</strong><button className="mobile ml-auto" onClick={close} aria-label="Đóng"><X/></button></div>
 <nav>{nav.map(([id,label,Icon],i)=><div key={id}>{[0,6].includes(i)&&<small>{i?'Thư viện & hệ thống':'Không gian cá nhân'}</small>}<Link href={id?'/'+id+'/':'/'} onClick={close} aria-current={page===id?'page':undefined}><Icon/>{label}</Link></div>)}</nav>
 <div className="asideFoot"><Link href="/settings/" className="flex items-center gap-3"><span className="avatar">CB</span><div><b>Hồ sơ cá nhân</b><p>{mode?modeName[mode]:'Trên máy này'}</p></div><ChevronRight className="ml-auto"/></Link></div></aside>
}
const fmt=(d:Date)=>d.toLocaleDateString('vi-VN',{day:'2-digit',month:'2-digit'})
function Week({rows}:{rows:Activity[]}){
 const [offset,setOffset]=useState(0)
 const now=new Date(),first=new Date(now);first.setDate(now.getDate()-(now.getDay()+6)%7+7*offset);first.setHours(0,0,0,0)
 const days=Array.from({length:7},(_,i)=>{const d=new Date(first);d.setDate(d.getDate()+i);return d})
 const counts=days.map(d=>rows.filter(r=>new Date(r.timestamp*1000).toDateString()===d.toDateString()).length)
 return <section className="card week"><div className="row"><h2><CalendarDays/>Tuần tập luyện</h2><div className="flex items-center gap-2"><button aria-label="Tuần trước" onClick={()=>setOffset(offset-1)}><ChevronLeft/></button><span>{fmt(first)} – {fmt(days[6])}</span><button aria-label="Tuần sau" onClick={()=>setOffset(offset+1)}><ChevronRight/></button></div></div>
 <div className="days">{days.map((d,i)=><div key={i} aria-current={d.toDateString()===now.toDateString()?'date':undefined} className={d.toDateString()===now.toDateString()?'today':''}><span>{['T2','T3','T4','T5','T6','T7','CN'][i]}</span><b>{d.getDate()}</b><span className="sr-only">{counts[i]} buổi tập</span><i className={counts[i]?'filled':''}/></div>)}</div>
 <p className="line">{counts.some(Boolean)?counts.reduce((a,b)=>a+b)+' buổi tập trong tuần':'Chưa có buổi tập nào trong tuần này.'}</p></section>
}
function Connections({open,state}:{open:()=>void;state:State}){
 const [info,setInfo]=useState(false)
 return <section className="card sources"><h2><Database/>Nguồn dữ liệu</h2>
 <button className="source" aria-expanded={info} onClick={()=>setInfo(!info)}><span className="icon"><Watch/></span><span>COROS<span className="sub">{corosLabel(state)}</span></span><ChevronRight className="ml-auto"/></button>
 {info&&<p>Đồng bộ các buổi gần đây. <Link href="/settings/"><u>Quản lý kết nối COROS</u></Link></p>}
 <button className="source" onClick={open}><span className="icon"><FolderUp/></span><span>Nhập tệp<span className="sub">Định dạng FIT, CSV</span></span><ChevronRight className="ml-auto"/></button></section>
}
function History({rows,all=false}:{rows:Activity[],all?:boolean}){
 return <section className="card history"><div className="row"><h2><Pulse/>Hoạt động gần đây</h2>{!all&&<Link href="/training/">Xem tất cả <ArrowRight size={16}/></Link>}</div>
 {!rows.length?<div className="empty"><span className="icon"><Route/></span><div><b>Chưa có tệp đã nhập</b><p>Các buổi tập sẽ xuất hiện ở đây sau khi bạn nhập dữ liệu.</p></div></div>:
 rows.slice(0,all?undefined:4).map((r,i)=><div className="activity" key={i}><b>{r.sport}</b><p>{new Date(r.timestamp*1000).toLocaleString('vi-VN')}</p><span>{r.meters===null?'—':(r.meters/1000).toFixed(2)+' km'}</span><span>{Math.round(r.seconds/60)} phút</span><b>{r.source.toUpperCase()}</b></div>)}</section>
}
function SettingsForm({data,save,refresh}:{refresh:()=>void;data:Overview;save:(p:Preferences)=>void}){
 const [p,set]=useState(data.settings),[msg,status]=useState(''),[busy,wait]=useState(false)
 const free=p.mode==='free'
 const providers=p.mode==='local'?['ollama','local-compatible']:['openai','anthropic','gemini','deepseek','openrouter','compatible']
 function edit(changes:Partial<Preferences>){set({...p,...changes});status('')}
 async function submit(){
 wait(true);try{const s=await api.settings(p);save(s);status('Đã lưu cài đặt trên máy này.')}catch{status('Không thể lưu. Hãy kiểm tra kết nối và tên mô hình.')}finally{wait(false)}
 }
 return <div className="stack"><Coros refresh={refresh}/><Center/><Protection/><section className="card"><h2>Chế độ hoạt động</h2><p>Thiết lập được lưu trên thiết bị này. Không có kết nối AI trực tiếp.</p>
 <div className="modes">{([['free',Leaf,'Không cần API key'],['local',Monitor,'Mô hình trên máy'],['cloud',Cloud,'Nhà cung cấp riêng']] as const).map(([m,I,t])=><button key={m} aria-pressed={m===p.mode} onClick={()=>{if(m!==p.mode)edit({mode:m,enabled:false,...(m==='free'?{}:{provider:m==='local'?'ollama':'openai',model:''})})}}><I/><b>{modeName[m]}</b><p>{t}</p></button>)}</div>
 <label className="source"><span>Bật AI<span className="sub">{free?'Free Mode luôn tắt AI.':'Chỉ lưu lựa chọn. Chưa gọi mô hình thật.'}</span></span><input aria-label="Bật AI" type="checkbox" role="switch" disabled={free} checked={p.enabled} onChange={e=>edit({enabled:e.target.checked})}/></label>
 {!free&&<div className="fields"><label>Nhà cung cấp<select value={p.provider} onChange={e=>edit({provider:e.target.value,model:''})}>{providers.map(v=><option key={v}>{v}</option>)}</select></label><label>Tên mô hình<input value={p.model} placeholder="Không nhập API key" maxLength={80} onChange={e=>edit({model:e.target.value})}/></label></div>}</section>
 <section className="card"><h2>Quyền theo tính năng</h2>{Object.entries(features).map(([id,t])=><label key={id} className="source">{t}<input type="checkbox" disabled={!p.enabled||free} checked={p.features.includes(id)} onChange={e=>edit({features:e.target.checked?[...p.features,id]:p.features.filter(v=>v!==id)})}/></label>)}
 <p>Lượt gọi đã ghi nhận trên máy này: {data.usage_count}</p></section>
 <div className="row"><span role="status">{msg}</span><button className="btn" disabled={busy} onClick={submit}><Check/>{busy?'Đang lưu…':'Lưu cài đặt'}</button></div></div>
}
export default function Shell({page}:{page:string}){
 const [drawer,toggle]=useState(false),[data,update]=useState<Overview>(),[error,fail]=useState(false),[busy,wait]=useState(false),[note,notify]=useState('')
 const dialog=useRef<HTMLDialogElement>(null)
 async function reload(){fail(false);try{update(await api.overview())}catch{fail(true)}}
 useEffect(()=>{
 if(!drawer)return
 const opener=document.querySelector<HTMLButtonElement>('header .mobile')
 document.querySelector<HTMLButtonElement>('aside .mobile')?.focus()
 const escape=(e:KeyboardEvent)=>{if(e.key==='Escape')toggle(false)}
 const wide=matchMedia('(min-width:1001px)')
 const reset=()=>{if(wide.matches)toggle(false)}
 wide.addEventListener('change',reset)
 document.addEventListener('keydown',escape)
 return ()=>{wide.removeEventListener('change',reset);document.removeEventListener('keydown',escape);requestAnimationFrame(()=>opener?.focus())}
 },[drawer])
 useEffect(()=>{localStorage.removeItem('theme');void reload()},[])
 function open(){notify('');dialog.current?.showModal()}
 async function upload(file:File){
 const ext=file.name.split('.').pop()?.toLowerCase()||''
 if(!['fit','csv'].includes(ext)||file.size>16777216){notify('Chọn tệp FIT hoặc CSV tối đa 16 MB.');return}
 wait(true);try{const r=await api.upload(file,ext);notify(r.count?'Đã nhập '+r.count+' buổi tập.':'Tệp này đã được nhập.');await reload()}catch(e){notify(String(e).includes('409')?'Dữ liệu trùng ID hoặc không hợp lệ.':'Không thể nhập. Kiểm tra nội dung tệp và kết nối máy chủ.')}finally{wait(false)}
 }
 const [,title,Icon]=nav.find(n=>n[0]===page)||nav[0],mode=data?.settings.mode
 return <><DemoStatus/><div className={'app '+(drawer?'show':'')}>
 <Sidebar page={page} mode={mode} close={()=>toggle(false)}/>{drawer&&<button className="veil" aria-label="Đóng menu" onClick={()=>toggle(false)}/>}
 <main inert={drawer}><header><div className="top"><button className="mobile" aria-expanded={drawer} aria-label="Menu" onClick={()=>toggle(true)}><Menu/></button><h1>{title}</h1><div className="ml-auto flex items-center gap-4">
 {mode&&<Link className="badge" href="/settings/"><Leaf size={15}/>{modeName[mode]}{mode!=='free'?' · cấu hình':''}</Link>}
 </div></div></header>
 <div className="content stack">{error?<section className="card stack"><h2><CloudOff/>Không kết nối được máy chủ</h2><p>Kiểm tra FastAPI trên máy này và thử lại.</p><button className="btn self-start" onClick={reload}>Thử lại</button></section>:!data?<div className="empty" role="status"><LoaderCircle className="animate-spin"/>Đang tải dữ liệu…</div>:
 page==='profile'?<Profile/>:!page||page==='training'||page==='activity'||page==='coach'?<Experience view={page} training={page==='training'||page==='activity'} upload={open} refresh={data} empty={<><section className="hero"><div className="intro"><div className="eyebrow"><span/>NHẬT KÝ TẬP LUYỆN</div><h2>{data.activities.length?'Tiếp tục hành trình':'Bắt đầu hành trình'}</h2><p>{data.activities.length?'Nhập thêm hoạt động để cập nhật nhật ký tập luyện.':'Nhập buổi tập đầu tiên để theo dõi tiến độ và xây dựng nhật ký của riêng bạn.'}</p><button className="btn heroAction" onClick={open}><Upload/>Nhập dữ liệu</button></div></section>
 <SyncNow/><div className="gridMain"><Week rows={data.activities}/><Connections open={open} state={data.coros}/></div><History rows={data.activities}/></>}/>:
 page==='settings'?<SettingsForm refresh={reload} data={data} save={settings=>update({...data,settings})}/>:<section className="card placeholder"><span className="icon"><Icon/></span><h2>{title}</h2><p>{messages[page]}</p><Link href={page==='coach'?'/settings/':'/'}>{page==='coach'?'Mở cài đặt':'Về tổng quan'} <ArrowRight/></Link></section>}
 </div><div className="dock" role="navigation" aria-label="Điều hướng chính">{tabs.map(([id,name,Icon])=><Link key={id} href={id?'/'+id+'/':'/'} aria-current={(tabs.some(t=>t[0]===page)?page:'profile')===id?'page':undefined}><Icon aria-hidden size={21}/>{name}</Link>)}</div></main>
 <dialog ref={dialog}><div className="stack"><div className="row"><h2>Nhập hoạt động</h2><button aria-label="Đóng" onClick={()=>dialog.current?.close()}><X/></button></div><p>Chọn tệp FIT hoặc CSV tối đa 16 MB. Dữ liệu chỉ được lưu trên máy này.</p><label className="drop"><FolderUp/> {busy?'Đang nhập…':'Chọn tệp từ máy'}<input className="sr-only" disabled={busy} type="file" accept=".csv,.fit" onChange={e=>{const f=e.target.files?.[0];if(f)void upload(f);e.target.value=''}}/></label><a download="cobodi.csv" href="data:text/csv;charset=utf-8,external_id,sport,start_utc,duration_s,distance_m%0A">Tải mẫu CSV</a><p role="status">{note}</p></div></dialog>
 </div></>
}