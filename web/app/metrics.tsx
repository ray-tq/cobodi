import {Route,Timer,Gauge,Footprints,Mountain,HeartPulse,Zap,Repeat,TrendingUp,Flame,ChartNoAxesCombined,Bike,Layers,Dumbbell,Weight,Activity} from 'lucide-react'

type N=number|null|undefined
export type Context={workout_type?:string|null;local_time?:string;display:{basis:string;seconds:N;pace:N};sport:string;meters:N;hr:N;speed:N;gain:N;adjusted?:N;load?:N;calories?:N;aerobic?:N;anaerobic?:N;moving_pace?:N}
export const workouts:Record<string,string>={easy:'Easy Run',recovery:'Recovery Run',long:'Long Run',tempo:'Tempo',interval:'Interval',hill:'Hill Repeats',simulation:'Race Simulation',race:'Race',other:'Other'}
export function time(n:N,precise=false){
 if(n==null||!Number.isFinite(n)||n<0)return '—'
 const ticks=precise?Math.round(n*100):100*Math.round(n)
 const s=Math.floor(ticks/100)
 const pad=(v:number)=>String(v).padStart(2,'0')
 return (s>=3600?Math.floor(s/3600)+':':'')+pad(Math.floor(s/60)%60)+':'+pad(s%60)+(ticks%100?'.'+pad(ticks%100):'')
}
export const number=(v:N,unit='',digits=0)=>v==null||!Number.isFinite(v)||v<0?'—':v.toFixed(digits)+unit
export const km=(v:N)=>v==null?'—':number(v/1000,' km',2)
export const pace=(v:N)=>v&&v>0?time(v).replace(/^0(?=\d:)/,'')+'/km':'—'
const icons={distance:Route,time:Timer,pace:Gauge,moving:Footprints,adjusted:Mountain,hr:HeartPulse,power:Zap,cadence:Repeat,gain:TrendingUp,calories:Flame,load:ChartNoAxesCombined,speed:Bike,laps:Layers,sets:Dumbbell,weight:Weight,recovery:Activity}
export type Metric=[string,string,keyof typeof icons]
export function Readings({items}:{items:Metric[]}){
 return <div className="readings">{items.map(([label,value,k])=>{
  const Icon=icons[k]
  return <div key={label}><small><Icon size={16} aria-hidden/>{label}</small><b>{value}</b></div>
 })}</div>
}
export function primary(a:Context):Metric[]{
 const d=a.display, race=d.basis==='elapsed',moving=d.basis==='moving'
 const values:Metric[]=[]
 if(!['strength','core','yoga','cardio','other'].includes(a.sport))values.push(['Cự ly',km(a.meters),'distance'])
 if(['road','trail'].includes(a.sport))values.push([race?'Pace toàn trình':moving?'Pace di chuyển':'Pace trung bình',pace(d.pace),moving?'moving':'pace'])
 if(a.sport==='cycling')values.push(['Tốc độ TB',number(a.speed==null?null:a.speed*3.6,' km/h',1),'speed'])
 if(a.sport==='swim')values.push(['Tính trên 100 m',a.meters&&d.seconds?time(100*d.seconds/a.meters)+'/100 m':'—','pace'])
 values.push([race?'Toàn trình':moving?'Di chuyển':'Hoạt động',time(d.seconds),'time'])
 if(['strength','core'].includes(a.sport))values.push(['Hiệp · lần','—','sets'],['Tạ','—','weight'])
 return values
}
