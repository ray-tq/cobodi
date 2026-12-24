export type Finish={meters:number;seconds:number;basis:'elapsed'|'moving'|'activity'}
export type Prediction=Finish & {source:string;asOf:string;kind:'fitness'|'forecast'}
export type Goal=Finish & {name:string;date:string;sub?:boolean;prediction?:Prediction}

function valid(value:number){return Number.isFinite(value)&&value>0}
function day(value:string){
 const ms=Date.parse(value+'T00:00:00Z')
 return Number.isFinite(ms)&&new Date(ms).toISOString().slice(0,10)===value?ms:NaN
}
// Both dates are calendar labels. The server resolves today in the profile's IANA zone.
export function compareTarget(goal:Goal,today:string){
 const left=(day(goal.date)-day(today))/86400000
 const prediction=goal.prediction
 const usable=valid(goal.meters)&&valid(goal.seconds)&&goal.basis==='elapsed'
 const match=usable&&prediction&&prediction.kind==='fitness'&&prediction.basis===goal.basis
  &&prediction.meters===goal.meters&&valid(prediction.seconds)&&prediction.source.trim()
  &&day(prediction.asOf)<=day(today)?prediction:null
 return {days:Number.isFinite(left)?left:null,pace:usable?1000*goal.seconds/goal.meters:null,
  prediction:match,gap:match?match.seconds-goal.seconds:null,index:match?goal.seconds/match.seconds*100:null}
}
