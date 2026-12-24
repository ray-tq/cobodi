'use client'
import {useEffect,useRef,useState} from 'react'
import {Database,Clock3,Globe2,CalendarRange} from 'lucide-react'
import {sports} from './sports'
import SyncNow from './sync'
type Status={budget_release?:number;history_after?:number;zone:string;enabled:boolean;spent:number;budget:number;connected:boolean;last_success:number;next_ms:number;pending:number;errors:{at:number;http:number;method:string}[]}
type Quality={verified:number;applicable:number;[key:string]:number}
type Coverage={endpoints:Record<string,Record<string,Record<string,number>>>;unknown_codes:Record<string,number>;essential_jobs:Record<string,number>;enrichment:Record<string,Record<string,number>>;coros:{first:string;last:string;count:number};metrics:Record<string,Record<string,Quality>>;history:{last_progress?:number;observations?:number;new_records?:number;empty?:string[][];continuous?:boolean;renew_ms?:number;requested?:string[];state:string;scanned:string[][];todo:string[][];failed:string[][];truncated:string[][];calls:number;cap:number}}
const fields:Record<string,string>={effort:'Effort Pace',load:'Tải tập',calories:'Năng lượng',aerobic:'Aerobic TE',anaerobic:'Anaerobic TE',moving_pace:'Pace di chuyển',adjusted:'Adjusted Pace',seconds:'Thời lượng',hr:'HR buổi',meters:'Cự ly',pace:'Pace',power:'Công suất',gain:'Leo cao',cadence:'Nhịp bước',speed:'Tốc độ',moving:'Di chuyển',elapsed:'Tổng thời gian',swolf:'SWOLF',sets:'Hiệp',lap_duration:'Thời gian vòng'}
const stages:Record<string,string>={scanning:'Đang quét',backfilling:'Đang tải',partial:'Một phần',paused:'Tạm dừng',verified_range:'Đã quét khoảng yêu cầu',potentially_truncated:'Có thể thiếu',not_started:'Chưa bắt đầu',cancelled:'Đã hủy',failed:'Có lỗi'}
const meanings:Record<string,string>={semantics_unverified:'Chưa rõ ý nghĩa',not_enriched:'Chưa bổ sung',missing:'Thiếu',parser_rejected:'Lỗi đọc',adapter_unsupported:'Chưa hỗ trợ đọc',partial:'Một phần',provider_unsupported:'Nguồn chưa hỗ trợ',unit_unverified:'Chưa rõ đơn vị',unknown_applicability:'Chưa rõ áp dụng',not_applicable:'Không áp dụng'}
async function request<T>(path:string,post=false):Promise<T>{
 const r=await fetch('/api/v1/'+path,{method:post?'POST':'GET',headers:{'X-CoachBODI':'1'},cache:'no-store'})
 if(!r.ok)throw Error(String(r.status))
 return r.json()
}
export default function Center(){
 const [s,status]=useState<Status>(),[c,set]=useState<Coverage>(),[zone,edit]=useState<string>(),[sport,pick]=useState('')
 const [first,from]=useState(''),[last,to]=useState(''),[busy,lock]=useState(false),[msg,say]=useState('')
 const [continuous,keep]=useState(false)
 const token=useRef(0)
 async function load(){
  const n=++token.current
  try{
   const [a,b]=await Promise.all([request<Status>('sync/center'),request<Coverage>('activity/coverage')])
   if(n===token.current){status(a);set(b)}
  }catch{if(n===token.current)say('Không đọc được thông tin đồng bộ.')}
 }
 useEffect(()=>{void load();const t=setInterval(()=>{if(!document.hidden)void load()},12000);return()=>{clearInterval(t);token.current++}},[])
 async function send(path:string){
  if(busy)return
  lock(true);say('')
  try{await request(path,true);say('Đã cập nhật.');window.dispatchEvent(new Event('coros-change'));await load()}
  catch(e){say(String(e).includes('409')?'Kiểm tra kết nối, công việc đang chạy hoặc khoảng đã quét.':'Không cập nhật được. Kiểm tra ngày và múi giờ IANA.')}
  finally{lock(false)}
 }
 if(!s||!c)return <section className="card" role="status">{msg||'Đang tải trung tâm đồng bộ…'}</section>
 const h=c.history,running=['scanning','backfilling'].includes(h.state),resumable=['paused','partial'].includes(h.state)
 const historyState=running&&s.budget_release?'Chờ ngân sách nền':
  running&&h.continuous&&h.calls>=h.cap&&h.renew_ms&&h.renew_ms>Date.now()?'Chờ đợt tiếp theo':stages[h.state]||h.state
 const time=(n:number)=>n?new Date(n).toLocaleString('vi-VN',{timeZone:s.zone}):'—'
 const selected=c.metrics[sport]?sport:Object.keys(c.metrics)[0]
 return <div id="sync-center" className="stack centerR"><h2><Database/> Trung tâm đồng bộ</h2><SyncNow settings/>
 <section className="card stack"><div className="row"><h2><Clock3/> Đồng bộ hằng ngày</h2><button className="btn" disabled={busy||!s.connected} onClick={()=>send('sync/options?auto='+!s.enabled)}>{s.enabled?'Tạm dừng tự động':'Bật tự động'}</button></div>
 <p>{s.connected?'Đã kết nối':'Chưa kết nối'} · {s.enabled?'Tự động bật':'Tự động tắt'} · {s.last_success?'Lần thành công cách đây '+Math.max(0,Math.floor((Date.now()-s.last_success)/60000))+' phút':'Chưa đồng bộ thành công'}</p>
 <div className="syncNumbers">{[['Thành công gần nhất',time(s.last_success)],['Mốc kiểm tra hằng ngày',s.enabled&&s.connected?time(Math.max(s.next_ms||0,s.budget_release||0)):'—'],['Lượt đọc nền · 24 giờ',s.spent+' / '+s.budget],['Chờ bổ sung',s.pending??0]].map(([k,v])=><div key={k}><small>{k}</small><b>{v}</b></div>)}</div>
 <p>Giới hạn nội bộ trong 24 giờ trượt. {s.budget_release?'Lượt nền có thể mở từ '+time(s.budget_release)+' · '+s.zone+'.':''}</p>
 <p>Tạm dừng tự động chỉ dừng dò hoạt động mới. Công việc lịch sử và bổ sung đã xếp hàng được quản lý riêng.</p>
 <details><summary>Chẩn đoán nâng cao · Lỗi gần đây · {s.errors.length}</summary>{s.errors.map((e,i)=><p key={i}>{time(e.at)} · {e.method} · {e.http===200?'Phản hồi không lưu được':e.http||'Mất kết nối'}</p>)}</details></section>
 <section className="card stack"><h2><CalendarRange/> Lịch sử COROS</h2>
 <div><b>{c.coros.count} buổi</b> · {c.coros.first||'—'} → {c.coros.last||'—'}<p>{h.scanned.length} khoảng đã quét · {h.todo.length} đang chờ · {h.failed.length+h.truncated.length} chưa giải quyết</p></div>
 <div className="initialSync"><b>Tải ban đầu · {h.requested?.join(' → ')||'Chưa chọn khoảng'}</b>
 <p role="status">{historyState} · {h.calls} lượt quét{running&&h.continuous?' · Tự tiếp tục':''}</p>
 {running&&s.history_after!=null&&s.history_after>Date.now()&&<p>Sớm nhất từ {time(s.history_after)} · {s.zone}. Còn phụ thuộc kết nối và tác vụ ưu tiên.</p>}
 <p>Tiến độ gần nhất trong đợt này · {time(h.last_progress||0)}</p>
 <p>Hoạt động phát hiện qua các lượt quét · {h.observations??(h.calls?'—':0)} · Lưu mới {h.new_records??(h.calls?'—':0)}</p>
 <small>Một buổi có thể xuất hiện trong nhiều lượt. Số khoảng đã quét phía trên gồm cả các đợt trước.</small></div>
 <details><summary>Phạm vi đã kiểm tra và còn thiếu</summary>
 {Object.entries({'Đã quét':h.scanned,'Trống trong đợt này':h.empty||[],'Chờ quét':h.todo,'Lỗi':h.failed,'Có thể bị cắt':h.truncated}).map(([title,windows])=><div key={title}><b>{title}</b>{windows.map((w,i)=><p key={i}>{w.join(' → ')}</p>)}</div>)}
 <p>Ngoài các khoảng đã quét, lịch sử chưa được xác minh.</p></details>
 <label><input type="checkbox" checked={continuous} onChange={e=>keep(e.target.checked)}/> Tự tiếp tục mỗi ngày trong phạm vi đã chọn</label>
 <div className="controlR"><label>Từ ngày<input type="date" value={first} onChange={e=>from(e.target.value)}/></label><label>Đến ngày<input type="date" value={last} onChange={e=>to(e.target.value)}/></label>
 <button className="btn" disabled={busy||!s.connected||running||resumable||!first||!last||first>last} onClick={()=>send('history/start?first='+first+'&last='+last+'&cap=2&continuous='+continuous)}>Tải lịch sử</button></div>
 <p>Mỗi đợt quét tối đa hai khoảng, mỗi khoảng tối đa 7 ngày. Bổ sung dữ liệu dùng chung ngân sách nền. Lượt đang gửi có thể hoàn tất khi dừng.</p>
 <div className="controlR">{[['pause','Tạm dừng tải'],['resume?cap=2','Tiếp tục tải'],['cancel','Hủy tải']].map(([key,label],i)=><button className="btn" key={key} disabled={busy||!s.connected||!(i===0?running:i===1?resumable:running||resumable)} onClick={()=>send('history/'+key)}>{label}</button>)}</div></section>
 <details className="card"><summary>Chẩn đoán nâng cao · Dữ liệu đã nhận</summary>
 <p>Tổng hợp đã lưu · {c.enrichment.summary?.persisted||0}/{c.coros.count}</p>
 {Object.entries({detail:'Chi tiết',laps:'Vòng tập'}).map(([key,name])=>{
  const e=c.endpoints[key]
  return <details key={key}><summary>{name} · Đã lưu {e.retrieval.stored||0}/{c.coros.count}</summary>
   <p>Chưa lấy {e.retrieval.pending||0} · Lỗi lấy hoặc đọc {e.retrieval.failed_or_rejected||0}</p>
   <p>Đã phân tích cấu trúc {e.parsing.parsed||0} · Còn nội dung chưa rõ {(e.parsing.unresolved_content||0)+(e.parsing.omitted||0)}</p>
   {key==='laps'?<p>Đủ thời gian và cự ly theo từng vòng chạy đường bộ · {e.contract.road_paired_complete||0}. Chưa xác nhận loại bước.</p>:<p>Có mẫu nhịp tim sau tập · {e.analytics.recovery_only||0}. Chưa xác minh đủ cấu trúc chi tiết.</p>}
   <p>Đáp ứng một phần · {e.contract.partial||0}. Kiểm tra từng chỉ số trước khi so sánh.</p>
  </details>
 })}
 <p>Đang chờ hoặc thử lại {s.pending||0} · Tác vụ lỗi {c.essential_jobs.failed||0}. Hết hàng đợi vẫn có thể thiếu trường.</p>
 {Object.entries(c.unknown_codes).map(([k,n])=><p key={k}>Mã môn chưa rõ {k} · {n} buổi</p>)}
 <details><summary>Độ đầy đủ theo môn</summary><div className="row"><select aria-label="Môn kiểm tra" value={selected||''} onChange={e=>pick(e.target.value)}>{Object.keys(c.metrics).map(k=><option value={k} key={k}>{sports[k]}</option>)}</select></div>
 <p>Đã xác minh / số buổi có áp dụng · mọi nguồn · loại nghi trùng</p>
 <div className="syncNumbers">{Object.entries(c.metrics[selected]||{}).map(([k,m])=><div key={k}><small>{fields[k]}</small><b>{m.applicable?m.verified+' / '+m.applicable:'—'}</b><small>{Object.entries(m).filter(([key])=>meanings[key]).map(([key,v])=>meanings[key]+' '+v).join(' · ')}</small></div>)}</div></details></details>
 <section className="card stack"><h2><Globe2/> Múi giờ hiển thị</h2><div className="controlR"><label>Tên IANA<input list="zones" aria-label="Múi giờ IANA" value={zone??s.zone} onChange={e=>edit(e.target.value)}/></label><datalist id="zones">{['Asia/Ho_Chi_Minh','Asia/Bangkok','Asia/Tokyo','America/New_York','Europe/Paris','UTC'].map(z=><option key={z}>{z}</option>)}</datalist><button className="btn" disabled={busy||!zone||zone===s.zone} onClick={()=>send('sync/options?zone='+encodeURIComponent(zone!))}>Lưu múi giờ</button></div><p>Đang dùng {s.zone}. Áp dụng ngay, giữ nguyên thời điểm gốc.</p></section>
 <p role="status">{msg}</p></div>
}
