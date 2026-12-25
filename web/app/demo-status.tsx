'use client'
import {useEffect,useState,useRef} from 'react'

type State='connected'|'offline'|'retry'|'expired'|'missing'
const label={connected:'Đã kết nối',offline:'Mất kết nối với Mac',retry:'Đang kết nối lại…',expired:'Phiên đã hết hạn',missing:'Dữ liệu không khả dụng'}

export default function DemoStatus(){
 const [state,set]=useState<State|null>(null)
 const stale=useRef(false)
 const [attempt,retry]=useState(0)
 useEffect(()=>{
  if(!document.querySelector('meta[name="cobodi-preview"]'))return
  let alive=true,seq=0
  const check=async()=>{
   const id=++seq
   let result:State
   try{
    const r=await fetch('/api/v1/health',{cache:'no-store',signal:AbortSignal.timeout(4000)})
    result=r.status===401?'expired':!r.ok||!r.headers.has('X-Cobodi-Demo')?'missing':'connected'
   }catch{result='offline'}
   if(!alive||seq!==id)return
   if(result==='connected'&&stale.current){location.reload();return}
   stale.current=result!=='connected'
   set(result)
  }
  const offline=()=>{seq++;stale.current=true;set('offline')}
  const resume=()=>{set('retry');void check()}
  const visible=()=>{if(!document.hidden)resume()}
  const pageshow=(e:PageTransitionEvent)=>{if(e.persisted)resume()}
  const timer=setInterval(()=>{if(!document.hidden)void check()},10000)
  addEventListener('offline',offline);addEventListener('online',resume)
  addEventListener('pageshow',pageshow);document.addEventListener('visibilitychange',visible)
  void check()
  return ()=>{alive=false;clearInterval(timer)
   removeEventListener('offline',offline);removeEventListener('online',resume)
   removeEventListener('pageshow',pageshow);document.removeEventListener('visibilitychange',visible)}
 },[attempt])
 useEffect(()=>{
  if(!state||state==='connected')return
  document.querySelectorAll('dialog[open]').forEach(d=>(d as HTMLDialogElement).close())
  document.body.classList.add('demoLocked')
  return ()=>document.body.classList.remove('demoLocked')
 },[state])
 if(!state)return null
 if(state==='connected')return <div className="demoBar"><b>DEMO · {label[state]} · Chỉ đọc</b><form method="post" action="/logout"><button>Đăng xuất</button></form></div>
 return <section className="demoCover"><div className="card stack"><b>COBODI · DEMO</b><h2 role="status">{label[state]}</h2>
 {state==='expired'?<a className="btn" href="/login">Đăng nhập lại</a>:<><p>Đã ẩn dữ liệu. Kiểm tra Mac và kết nối của bạn.</p><button className="btn" onClick={()=>{set('retry');retry(n=>n+1)}}>Thử lại</button></>}</div></section>
}
