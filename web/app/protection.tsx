'use client'
import {useEffect,useState,useRef} from 'react'
import {ShieldCheck} from 'lucide-react'
type Item={name:string;timestamp:string;size:number;schema:number;kind:string;expired:boolean}
type Config={folder:string;auto:boolean;daily:number;weekly:number;items:Item[];failed:boolean;version:string}
export default function Protection(){
 const [data,set]=useState<Config>(),[message,say]=useState(''),[busy,lock]=useState(false)
 const password=useRef<HTMLInputElement>(null), choice=useRef<HTMLSelectElement>(null)
 async function load(){
  const r=await fetch('/api/v1/protection',{cache:'no-store'})
  if(!r.ok)throw Error()
  set(await r.json())
 }
 useEffect(()=>{load().catch(()=>say('Không đọc được trạng thái bảo vệ.'))},[])
 const expired=data?.items.filter(i=>i.expired).map(i=>i.name)||[]
 async function run(action:string){
  if(busy||!data)return
  const secret=password.current!.value
  const name=choice.current?.value
  if((action!=='configure'||data.auto)&&action!=='cleanup'&&secret.length<12){say('Cần mật khẩu từ 12 ký tự.');return}
  if(action==='cleanup'&&!confirm('Xóa '+expired.length+' bản tự động hết hạn?'))return
  lock(true);say('Đang xử lý…')
  async function post(path:string,body:object){
   const r=await fetch('/api/v1/protection/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-CoachBODI':'1'},body:JSON.stringify(body)})
   if(!r.ok)throw Error()
   return r.json()
  }
  try{
   if(action==='restore'){
    const info=await post('verify',{name,password:secret})
    if(!confirm(name+' · v'+info.schema+' · '+info.count+' hoạt động COROS. Thay toàn bộ dữ liệu và cài đặt hiện tại? Bản an toàn sẽ được mã hóa bằng mật khẩu vừa nhập. Có thể cần kết nối lại COROS.')){say('Đã hủy.');return}
    await post(action,{name,password:secret,confirm:true})
    alert('Khôi phục thành công. Đã lưu bản an toàn.');location.reload();return
   }
   const {folder,daily,weekly,auto}=data
   await post(action,action==='configure'?{folder,daily,weekly,auto,password:auto?secret:''}:action==='cleanup'?{names:expired,confirm:true}:{name,password:secret})
   await load()
   say(action==='verify'?'Đã xác thực và kiểm tra toàn vẹn.':'Đã hoàn tất.')
  }catch{say('Không thể hoàn tất. Kiểm tra mật khẩu, tài khoản, phiên bản và thử lại khi đồng bộ rảnh.')}
  finally{if(password.current)password.current.value='';lock(false)}
 }
 const last=data?.items[0]
 return <section className="card stack centerR protect"><h2><ShieldCheck/> Bảo vệ dữ liệu</h2>
 {data&&<><div className="syncNumbers"><div><small>Bản gần nhất</small><b>{last?new Date(last.timestamp).toLocaleString('vi-VN'):'Chưa sao lưu'}</b></div>
 <div><small>Mã hóa</small><b>AES-256-GCM</b></div><div><small>Tự động · UTC</small><b>{data.failed?'Lỗi sao lưu':data.auto?'Hằng ngày':'Đang tắt'}</b></div></div>
 <p>Thư mục dữ liệu ứng dụng / protection / {data.folder} · {data.version}</p>
 <label>Mật khẩu khôi phục<input type="password" ref={password} autoComplete="new-password" maxLength={256} placeholder="Tối thiểu 12 ký tự"/></label>
 <p>Giữ mật khẩu riêng ở nơi an toàn. Mất mật khẩu có thể khiến bản sao không thể khôi phục.</p>
 <div><button className="btn" disabled={busy} onClick={()=>run('backup')}>Sao lưu ngay</button></div>
 <details><summary>Cấu hình sao lưu</summary><div className="controlR">
 <label>Thư mục con<input value={data.folder} onChange={e=>set({...data,folder:e.target.value})}/></label>
 {(['daily','weekly'] as const).map(k=><label key={k}>{k==='daily'?'Giữ theo ngày':'Giữ theo tuần'}<input type="number" value={data[k]} onChange={e=>set({...data,[k]:Number(e.target.value)})}/></label>)}
 <label><input style={{width:20}} type="checkbox" checked={data.auto} onChange={e=>set({...data,auto:e.target.checked})}/> Tự động khi ứng dụng chạy · DPAPI / Keychain</label>
 <button className="btn" disabled={busy} onClick={()=>run('configure')}>Lưu cấu hình</button></div></details>
 <label>Lịch sử sao lưu<select style={{width:'100%'}} ref={choice} disabled={!last}>{!last&&<option>Chưa có bản sao</option>}{data.items.map(i=><option value={i.name} key={i.name}>{new Date(i.timestamp).toLocaleString('vi-VN')} · v{i.schema} · {i.kind} · {Math.ceil(i.size/1024)} KB {i.expired?'· Hết hạn':''}</option>)}</select></label>
 <div className="controlR"><button className="btn" disabled={busy||!last} onClick={()=>run('verify')}>Xác minh bản sao</button><button className="btn" disabled={busy||!last} onClick={()=>run('restore')}>Khôi phục bản sao</button>
 {!!expired.length&&<button className="btn" disabled={busy} onClick={()=>run('cleanup')}>Xóa bản hết hạn ({expired.length})</button>}</div></>}
 <p role="status">{message}</p></section>
}