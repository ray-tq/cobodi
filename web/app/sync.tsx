'use client'
import {useEffect,useRef,useState} from 'react'
import {RefreshCw,CloudOff,Watch} from 'lucide-react'
import Link from 'next/link'

const labels={
 idle:'Sẵn sàng',checking:'Đang kiểm tra',syncing:'Đang đồng bộ',
 completed:'Đã đồng bộ',no_new:'Không có hoạt động mới',partial:'Đồng bộ một phần',
 rate_limited:'COROS đang giới hạn yêu cầu',offline:'Mất kết nối mạng',
 auth:'Cần xác thực lại',disconnected:'Chưa kết nối',failed:'Đồng bộ thất bại'
}
type Status={state:keyof typeof labels;job_id:string|null;connected:boolean;auto:boolean;found:number;
 last_success?:number;next_ms?:number;reason?:string;pending?:number}
const messages:Record<string,string>={
 truncated:'Đã chạm giới hạn kết quả. Có thể còn hoạt động chưa tải.',
 enrichment_pending:'Đã lưu hoạt động cơ bản. Đang bổ sung chi tiết.',
 enrichment_failed:'Một số chi tiết chưa tải được. Dữ liệu đã lưu vẫn được giữ.',
 failed:'Kiểm tra kết nối COROS rồi thử lại.',offline:'Kiểm tra mạng. Ứng dụng sẽ tự thử lại.',
 budget:'Đã hoãn đồng bộ nền.',rate_limited:'Vui lòng chờ đến lần thử tiếp theo.'
}
const clock=(ms?:number)=>ms?new Date(ms).toLocaleString('vi-VN',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'Chưa có'
export default function SyncNow({settings=false}:{settings?:boolean}){
 const [s,set]=useState<Status>(),[loading,busy]=useState(false)
 const generation=useRef(0),seen=useRef('')
 async function read(path='status'){
  const id=++generation.current
  const manual=path==='recent'
  if(manual)busy(true)
  try{
   const res=await fetch('/api/v1/sync/'+path,{method:path==='status'?'GET':'POST',headers:{'X-CoachBODI':'1'},cache:'no-store',signal:AbortSignal.timeout(8000)})
   if(!res.ok)throw Error()
   const status:Status=await res.json()
   if(id===generation.current){
    set(status)
    if(status.job_id && status.found>0 && seen.current!==status.job_id && document.visibilityState==='visible'){
     seen.current=status.job_id
     requestAnimationFrame(()=>requestAnimationFrame(()=>void fetch('/api/v1/sync/visible?job_id='+encodeURIComponent(status.job_id!),{method:'POST',headers:{'X-CoachBODI':'1'}}).catch(()=>{})))
    }
   }
  }catch{
   if(id===generation.current)set(old=>({job_id:null,connected:false,auto:false,found:0,state:'offline',last_success:old?.last_success,reason:'offline'}))
  }finally{if(manual)busy(false)}
 }
 useEffect(()=>{
  const resume=()=>{if(!document.hidden)void read('foreground')}
  const online=()=>void read('foreground?online=true')
  resume()
  const timer=setInterval(()=>{if(!document.hidden)void read('foreground')},60000)
  document.addEventListener('visibilitychange',resume)
  window.addEventListener('online',online)
  window.addEventListener('coros-change',resume)
  return ()=>{generation.current++;clearInterval(timer);document.removeEventListener('visibilitychange',resume);window.removeEventListener('online',online);window.removeEventListener('coros-change',resume)}
 },[])
 const state=loading?'checking':s?.state??'checking'
 const running=state==='syncing'||state==='checking'
 useEffect(()=>{
  const t=setInterval(()=>{if(!document.hidden&&!loading)void read()},running||s?.pending?1500:12000)
  return ()=>clearInterval(t)
 },[running,s?.pending,loading])
 const auth=state==='auth'||state==='disconnected'
 const retry=state==='rate_limited'||state==='offline'||state==='failed'
 return <section className="card syncPanel" aria-label="Đồng bộ COROS">
  <div className="syncHeading"><span className="icon">{retry?<CloudOff/>:<Watch/>}</span>
   <div><b>COROS</b><div className="sub">{!s?'Đang kiểm tra':s.connected?'Đã kết nối':labels[state]} · Tự động {s?s.auto?'bật':'tạm dừng':'…'}</div></div>
  </div>
  <div className="syncInfo" role="status" aria-live="polite">
   <b>{auth?'Đồng bộ hoạt động':labels[state]}{s?.found?' · '+s.found+' buổi mới':''}</b>
   <p className="sub">{auth?'Kết nối tài khoản để nhận buổi tập mới.':'Lần thành công gần nhất · '+clock(s?.last_success)}</p>
   {s?.reason&&messages[s.reason]&&<p className="sub">{messages[s.reason]}</p>}
   {retry&&s?.next_ms&&<p className="sub">Thử lại từ {clock(s.next_ms)}</p>}
   {auth&&!settings&&<Link className="sub underline" href="/settings/">Quản lý kết nối</Link>}
  </div>
  
   <button className="btn" aria-label="Đồng bộ ngay" aria-busy={running} disabled={auth||running||state==='rate_limited'} onClick={()=>void read('recent')}>
    <RefreshCw className={running?'animate-spin':''}/>{running?'Đang xử lý':'Đồng bộ ngay'}</button>
 </section>
}
