import {taxonomy} from './sports'
// English name, fill, outline, back plane, front plane, linework. 48-unit optical grid.
export const paths:Record<string,string[]>={
 "road": [
  "Running",
  "#FFBD56",
  "#85410A",
  "M13 14Q18 18 23 11L26 10 33 17Q36 19 42 19Q46 20 45 26L22 26 11 22Z",
  "M5 24Q9 31 17 23L20 21 29 29Q31 31 38 32Q44 33 43 40H7Q3 40 3 35Z",
  "M4 35Q19 39 42 35M20 25L17 29M25 28L22 32M9 29L12 34M30 15L27 18"
 ],
 "trail": [
  "Trail Running",
  "#85D6A4",
  "#206346",
  "M18 38L32 12Q33 10 35 13L46 38Z",
  "M2 38L16 9Q17 6 19 9L33 38Z",
  "M11 20L16 23 21 18 25 21M30 20L35 23 38 20"
 ],
 "swim": [
  "Swimming",
  "#79C9FD",
  "#145C98",
  "M4 12Q9 6 14 12T24 12T34 12T44 12V17Q39 23 34 17T24 17T14 17T4 17Z",
  "M4 29Q9 23 14 29T24 29T34 29T44 29V34Q39 40 34 34T24 34T14 34T4 34Z",
  ""
 ],
 "strength": [
  "Strength / Core",
  "#C49AFB",
  "#613098",
  "M3 21H45V27H3Z",
  "M8 12Q8 10 10 10H15V38H10Q8 38 8 36ZM33 10H38Q40 10 40 12V36Q40 38 38 38H33Z",
  "M3 18V30M45 18V30"
 ],
 "recovery": [
  "Recovery",
  "#A1CAFB",
  "#385F9D",
  "M32 36A18 18 0 0 1 12 7A19 19 0 0 0 32 36Z",
  "",
  "M20 12H29L20 22H29M34 5H42L34 14H42"
 ],
 "race": [
  "Race",
  "#FFD35C",
  "#815213",
  "M14 11H5Q5 24 17 24M34 11H43Q43 24 31 24",
  "M12 6H36V16Q36 29 24 31Q12 29 12 16ZM16 38H32V42H16Z",
  "M24 31V38M20 14L24 18 29 12"
 ],
 "cycling": [
  "Cycling / Ride",
  "#FF9B85",
  "#983F32",
  "M19 31A8 8 0 1 1 3 31A8 8 0 1 1 19 31M45 31A8 8 0 1 1 29 31A8 8 0 1 1 45 31",
  "",
  "M11 31L18 17 24 31H11L18 17H32L24 31M37 31L30 10H37M14 12H21"
 ],
 "walking": [
  "Walking",
  "#7DD9E5",
  "#09677D",
  "M7 22C1 10 10 1 16 6Q22 10 17 23ZM8 28L17 29Q17 38 11 36Q7 35 8 28Z",
  "M30 30Q23 14 31 12Q43 9 41 27ZM31 36L40 33Q42 42 36 43Q32 44 31 36Z",
  ""
 ],
 "cardio": [
  "General Workout",
  "#FF93B2",
  "#9C2859",
  "M26 4L8 27H21L18 44 40 18H27L31 4Z",
  "",
  "M7 9L12 14M37 34L42 39"
 ],
 "yoga": [
  "Yoga / Mobility",
  "#D6BCFF",
  "#674493",
  "M30 9A6 6 0 1 1 18 9A6 6 0 1 1 30 9",
  "M15 34L18 22Q24 15 30 22L33 34Q43 28 44 35Q45 41 24 42Q3 41 4 35Q5 28 15 34Z",
  "M18 22L10 27 4 21M30 22L38 27 44 21M15 34L29 40M33 34L24 38"
 ],
 "other": [
  "Other",
  "#B9C8D6",
  "#415971",
  "M30 9A5 5 0 1 1 20 9A5 5 0 1 1 30 9",
  "M17 17Q24 21 31 17L41 11Q46 11 43 16L31 26 29 32 38 41H30L23 34 14 42H6L17 28 5 19Q1 13 8 14Z",
  ""
 ],
 "hiking": [
  "Hiking",
  "#98CD8D",
  "#375B29",
  "M21 4H27V44H21Z",
  "M4 8H36L44 14 36 20H4ZM44 25H12L4 31 12 37H44Z",
  "M11 14H27M21 31H37"
 ],
 "trekking": [
  "Trekking",
  "#EBA976",
  "#784117",
  "M17 10V6Q24 1 31 6V10M7 25H41V39H7Z",
  "M11 41V17Q11 8 24 8T37 17V41Q24 45 11 41Z",
  "M12 16Q24 23 36 16M17 38V29Q24 25 31 29V38M20 32H28M24 17V23"
 ]
}
const outline=2.6
export function asset(kind:string){return paths[taxonomy[kind]?.icon||kind]||paths.other}
export function Glyph({kind,size=28,label}:{kind:string,size?:number,label?:string}){
 const [,fill,stroke,...layers]=asset(kind)
 return <svg data-activity={taxonomy[kind]?.icon||kind} role={label?'img':undefined} aria-label={label} aria-hidden={!label} width={size} height={size} viewBox="0 0 48 48" style={{flexShrink:0}}>
 {layers.map((d,i)=>d&&<path key={i} d={d} fill={i===2?'none':fill} stroke={stroke} strokeWidth={outline} strokeLinecap="round" strokeLinejoin="round"/>)}</svg>
}
export function paint(ctx:CanvasRenderingContext2D,kind:string){
 const [,fill,stroke,...layers]=asset(kind)
 ctx.fillStyle=fill;ctx.strokeStyle=stroke;ctx.lineWidth=outline;ctx.lineJoin='round';ctx.lineCap='round'
 layers.forEach((d,i)=>{if(d){const path=new Path2D(d);if(i!==2)ctx.fill(path);ctx.stroke(path)}})
}
