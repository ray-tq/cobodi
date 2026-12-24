import {Activity,ArrowUpRight,ChevronRight,HeartPulse,Moon,Target,Timer,TrendingUp,Watch} from 'lucide-react'
import {Glyph} from './activity-icons'
import {compareTarget,type Goal} from './target'
import {km,pace,primary,time,workouts} from './metrics'
import type {Period} from './preview'

type Workout={kind:'planned'|'suggested';name:string;sport:string;objective:string;seconds:number;meters:number;pace:number;heart:string;structure:string;note:string}|{kind:'rest'}
export type Daily={
 health?:{recovery:number;status:string;sleep:number;quality:string;hrv:number;rest:number}
 fitness?:{vo2:number;level:number;threshold:number;hr:number;trend:string}
 source?:string;asOf?:string;goal?:Goal;workout?:Workout
}
const date=(day:string)=>day.split('-').reverse().join('/')
export function TargetCard({goal,today}:{goal?:Goal;today:string}){
 if(!goal)return <article className="focusGoal"><h2><Target/>Mục tiêu</h2><p>Chưa có cự ly và thời gian đích để đối chiếu.</p></article>
 const c=compareTarget(goal,today)
 return <article className="focusGoal">
  <div className="goalMeta"><span>MỤC TIÊU · {date(goal.date)}</span><b>{c.days==null?'—':c.days<0?'Đã qua':c.days===0?'Hôm nay':'Còn '+c.days+' ngày'}</b></div>
  <h2><Glyph kind="race" size={32}/>{goal.name}</h2>
  <p>{goal.meters/1000} km · {goal.sub?'Dưới ':''}{time(goal.seconds)} · {pace(c.pace)}</p>
  {c.prediction&&c.gap!=null&&c.index!=null?<><div className="goalStats">
   <div><small>Thể lực hiện tại</small><strong>{time(c.prediction.seconds)}</strong></div>
   <div><small>Chênh lệch</small><strong>{c.gap>0?'+':c.gap<0?'−':''}{Math.abs(c.gap)%60===0?Math.abs(c.gap)/60+' phút':time(Math.abs(c.gap))}</strong></div>
   <div><small>Chỉ số mục tiêu</small><strong>{c.index.toFixed(1)}%</strong></div>
  </div>
  <small>{c.prediction.source} · {date(c.prediction.asOf)} · Ước tính theo thể lực, không dự báo ngày đua.</small>
  <details><summary>Cách tính chỉ số</summary>Thời gian mục tiêu chia cho thời gian ước tính, nhân 100. Có thể vượt 100%. Không biểu thị xác suất đạt mục tiêu.</details></>:<p>Chưa có dự đoán tương thích. Chưa thể tính chênh lệch và chỉ số mục tiêu.</p>}
  <small>Tuân thủ và tính khả thi · Chưa đánh giá</small>
 </article>
}
function Session({workout:w}:{workout?:Workout}){
 return <article className="todayWorkout"><h2><Watch/>Bài tập hôm nay</h2>
 {!w?<p>Chưa có bài tập được lên lịch. Ngày trống chưa xác nhận là ngày nghỉ.</p>:w.kind==='rest'?<p>Nghỉ theo kế hoạch</p>:<>
 <div className="workTitle"><Glyph kind={w.sport} size={38}/><div><small>{w.kind==='planned'?'Theo lịch':'Gợi ý'} · Minh họa</small><h3>{w.name}</h3></div></div>
 <p>{w.objective} · {time(w.seconds)} · {km(w.meters)}</p>
 <details><summary>Xem chi tiết bài tập</summary><p>{pace(w.pace)} · {w.heart} bpm</p><p>{w.structure}</p><p>{w.note}</p></details></>}
 </article>
}
export function Today({p}:{p:Period}){
 const demo=p.demoProfiles
 const key=demo&&new URLSearchParams(location.search).get('demo')==='B'?'B':'A'
 const data:Daily=demo?.[key]??{}
 const {health:h,fitness:f,goal,workout}=data
 const load=demo&&key==='B'?null:p.load
 const source=data.source&&data.asOf?data.source+' · '+date(data.asOf):null
 return <section className="overviewD dailyCoach">
 <div className="dateLine"><h2>Hôm nay</h2><small>{date(p.today)} · {p.zone}</small></div>
 {demo&&<div className="demoStrip"><b>MINH HỌA · DỮ LIỆU GIẢ LẬP</b><a href="/?demo=A" aria-current={key==='A'?'page':undefined}>A · Đầy đủ</a><a href="/?demo=B" aria-current={key==='B'?'page':undefined}>B · Thiếu</a></div>}
 <div className="priorityGrid">
 <article className="bodySignal"><h2><HeartPulse/>Sức khỏe &amp; phục hồi</h2>
 {h?<><div className="signal"><strong>{h.recovery}%</strong><div><b>{h.status}</b><small>Phục hồi từ nguồn</small></div></div>
 <div className="signalGrid"><div><small><Moon/>Ngủ · {h.quality}</small><b>{time(h.sleep)}</b></div><div><small>HRV</small><b>{h.hrv} ms</b></div><div><small>Nhịp nghỉ</small><b>{h.rest} bpm</b></div></div><small>{source}</small></>:<p>Chưa có dữ liệu phục hồi, giấc ngủ, HRV hay nhịp tim nghỉ đã xác minh.</p>}</article>
 <article className="fitnessNow"><h2><TrendingUp/>Thể lực hiện tại</h2>
 {f?<><div className="fitnessRows"><div><small>VO₂ Max</small><b>{f.vo2} ml/kg/min</b></div><div><small>Running Level</small><b>{f.level}</b></div><div><small>Pace ngưỡng</small><b>{pace(f.threshold)}</b></div><div><small>Nhịp tim ngưỡng</small><b>{f.hr} bpm</b></div></div><small>{f.trend} · {source}</small></>:<p>Chưa xác minh VO₂ Max, Running Level, ngưỡng chạy và xu hướng.</p>}</article>
 <TargetCard goal={goal} today={p.today}/>
 <article className="coachNote"><h2><Activity/>Góc nhìn Coach</h2>
 {demo&&key==='A'?<><b>Ví dụ minh họa · Không phải chỉ định</b><p>Ước tính còn cách mốc 4 giờ khoảng 15 phút. Bài chạy nhẹ trong lịch mẫu ưu tiên nền sức bền. Chưa có đánh giá an toàn cá nhân.</p></>:<p>Thiếu dữ liệu phục hồi và dự đoán tương thích. Chưa đủ cơ sở để đề xuất cường độ hoặc đánh giá mục tiêu.</p>}</article>
 <Session workout={workout}/>
 </div>
 <article className="weekR"><h2><Timer/>Tải tập &amp; tiến độ tuần</h2>
 {load?<><div className="signalGrid"><div><small>Ngắn hạn</small><b>{load.short_load??'—'}</b></div><div><small>Dài hạn</small><b>{load.long_load??'—'}</b></div><div><small>Tỷ lệ tải</small><b>{load.load_ratio??'—'}</b></div></div><small>{demo?'Giả lập':'COROS'} · {date(load.source_day)}{load.source_day!==p.today?' · dữ liệu khác ngày':''}</small></>:<p>Chưa có chỉ số tải tập.</p>}
 <p><b>{p.week.count} buổi · {p.week.days} ngày tập</b> · {time(p.week.seconds)} đã ghi nhận</p>
 <small>Chỉ tính dữ liệu đã lưu · {p.week.count-p.week.missing_time}/{p.week.count} buổi có thời lượng</small></article>
 <article className="smallRecent"><div className="row"><h2>Gần đây</h2><a href="/activity/">Tất cả <ArrowUpRight size={16}/></a></div>
 {p.recent.slice(0,3).map(a=><a key={a.id} className="sessionR miniSession" href={'/activity/#'+a.id}><Glyph kind={a.icon} size={32}/><div><b>{a.title}{a.workout_type?' · '+workouts[a.workout_type]:''}</b><small>{date(a.day)}{a.candidate?' · Nghi trùng':''}</small></div><div>{primary(a).filter(([,v])=>v!=='—').slice(0,2).map(([name,v])=><small key={name}>{name} <b>{v}</b></small>)}</div><ChevronRight size={16}/></a>)}
 {!p.recent.length&&<p>Chưa có hoạt động đã lưu.</p>}</article>
 </section>
}
