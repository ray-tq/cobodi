'use client'
import {useState,useEffect} from 'react'
import {Watch} from 'lucide-react'

const states={connected:'Đã kiểm tra kết nối',disconnected:'Chưa kết nối',expired:'Token đã hết hạn',unverified:'Chưa xác minh MCP',error:'Cần kiểm tra kết nối'}
export type State=keyof typeof states
export const label=(state:State)=>states[state]
type Status={state:State;registered:boolean;error:string;verified_at?:number;protocol?:string;tools_seen?:number}
const errors:Record<string,string>={
 registration_pending:'Đã gửi yêu cầu đăng ký. Chưa có client ID hợp lệ trên máy. Không đăng ký lại.',
 registration_required:'Chưa đăng ký client. Cần xác nhận của Product Owner trước khi đăng ký và dùng scope mcp.tools.',
 loopback_required:'Mở http://127.0.0.1:8765/settings/ để kết nối.',
 timeout:'Phiên xác thực đã hết hạn.',invalid_state:'Không xác minh được phiên. Hãy kết nối lại.',
 invalid_callback:'Đã hủy hoặc phản hồi OAuth không hợp lệ.',reauthorize:'Bạn cần cấp quyền lại.',
 unauthorized:'COROS từ chối xác thực.',forbidden:'Tài khoản không có quyền đọc.',rate_limit:'COROS đang giới hạn lượt gọi. Hãy thử lại sau.',
 tool_missing:'Không thấy công cụ đọc hoạt động.',revoke_unconfirmed:'Đã xóa thông tin cục bộ. Hãy kiểm tra thu hồi quyền tại COROS.',
 no_parseable_activity:'Chưa xác minh được bản ghi hoạt động. Không đồng bộ lịch sử.',invalid_scope:'Không xác định được quyền đã cấp.',insufficient_scope:'Thiếu quyền mcp.tools.',
 unexpected_scope:'COROS trả về quyền ngoài phạm vi đã yêu cầu.',vault:'Không mở được kho bảo mật Windows.'}
export default function Coros({refresh}:{refresh:()=>void}){
 const [s,set]=useState<Status>(),[busy,wait]=useState(false),[message,note]=useState('')
 async function run(action:string){
  wait(true);note('')
  try{
   const resp=await fetch('/api/v1/coros/'+action,{method:action==='status'?'GET':'POST',headers:{'X-CoachBODI':'1'},cache:'no-store'})
   const body=await resp.json()
   if(!resp.ok){note(errors[body.error]||'Chưa thể kết nối COROS.');return}
   if(action==='connect'){window.location.assign(body.url);return}
   set(body)
   if(action!=='status'){refresh();window.dispatchEvent(new Event('coros-change'))}
  }catch{note('Không đọc được trạng thái COROS.')}finally{wait(false)}
 }
 useEffect(()=>{void run('status')},[])
 return <section className="card stack"><div className="row"><h2><Watch/>COROS</h2><b>{s?label(s.state):'Đang kiểm tra…'}</b></div>
 <p>COBODI tự đồng bộ hoạt động gần đây khi máy chủ đang chạy. COROS chưa công bố scope chỉ đọc riêng. mcp.tools có thể rộng hơn quyền đọc. offline_access dùng để làm mới phiên. openid không dùng để đăng nhập COBODI.</p>
 {s?.verified_at&&<p>Lần kiểm tra thành công gần nhất: {new Date(s.verified_at*1000).toLocaleString('vi-VN')} · MCP {s.protocol} · {s.tools_seen} công cụ đã thấy</p>}
 <div className="flex flex-wrap gap-3">
 {s?.state!=='connected'&&<button className="btn" disabled={busy} onClick={()=>run('connect')}>Kết nối COROS</button>}
 {s&&s.state!=='disconnected'&&<><button className="btn" disabled={busy} onClick={()=>run('verify')}>Kiểm tra lại</button><button disabled={busy} onClick={()=>run('disconnect')}>Ngắt kết nối</button></>}
 </div>
 <p role="status">{message||(s?.error?(errors[s.error]||'Chưa xác minh được COROS. Có thể tiếp tục nhập FIT/CSV.'):s&&!s.registered?errors.registration_required:'')}</p></section>
}