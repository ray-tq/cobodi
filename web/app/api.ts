export type Mode='free'|'local'|'cloud'
export type Preferences={mode:Mode;enabled:boolean;provider:string;model:string;features:string[]}
export type Activity={sport:string;timestamp:number;seconds:number;meters:number|null;source:string}
export type Overview={settings:Preferences;activities:Activity[];coros:import('./coros').State;usage_count:number}
async function request<T>(path:string,init?:RequestInit):Promise<T>{
 const r=await fetch('/api/v1/'+path,{cache:'no-store',signal:AbortSignal.timeout(15000),...init})
 if(!r.ok)throw new Error(String(r.status))
 return r.json()
}
export const api={
 overview:()=>request<Overview>('overview'),
 settings:(value:Preferences)=>request<Preferences>('settings',{method:'PUT',headers:{'Content-Type':'application/json','X-CoachBODI':'1'},body:JSON.stringify(value)}),
 upload:(file:File,format:string)=>request<{count:number}>('imports/'+format,{method:'POST',headers:{'X-CoachBODI':'1'},body:file})
}