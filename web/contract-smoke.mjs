import assert from 'node:assert/strict'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {createRequire} from 'node:module'

const require=createRequire(import.meta.url)
const dir=mkdtempSync('./node_modules/.contracts-')
try{
 execFileSync(process.execPath,[require.resolve('typescript/bin/tsc'),'--target','es2022','--module','commonjs','--jsx','react-jsx','--skipLibCheck','--outDir',dir,'app/target.ts','app/activity-icons.tsx'])
 const {compareTarget}=require(dir+'/target.js')
 const goal={meters:42195,seconds:14400,basis:'elapsed',date:'2027-01-17'}
 const estimate={...goal,seconds:15300,kind:'fitness',source:'Fixture',asOf:'2026-12-24'}
 const check=(prediction,changes={})=>compareTarget({...goal,...changes,prediction},'2026-12-24')
 const result=check(estimate)
 assert.equal(result.days,24)
 assert.equal(result.gap,900)
 assert.equal(result.index.toFixed(1),'94.1')
 assert.equal(Math.round(result.pace),341)
 assert.ok(check({...estimate,seconds:13000}).index>100)
 assert.equal(compareTarget({...goal,date:'2026-03-09'},'2026-03-07').days,2)
 assert.equal(check(undefined).index,null)
 assert.equal(check(estimate,{seconds:0}).index,null)
 for(const invalid of [{seconds:0},{seconds:Infinity},{seconds:-1},{meters:5000},{basis:'moving'},{kind:'forecast'},{source:''},{asOf:'2026-02-30'},{asOf:'2026-12-25'}]){
  const comparison=check({...estimate,...invalid})
  assert.equal(comparison.index,null)
  assert.equal(comparison.gap,null)
 }
 const {Glyph,paint,paths,asset}=require(dir+'/activity-icons.js')
 const rows=readFileSync('../docs/ICONOGRAPHY.md','utf8').split(/\r?\n/).filter(line=>line.startsWith('|')&&line.includes('|#')).map(line=>line.split('|'))
 assert.equal(rows.length,13)
 assert.deepEqual(rows.map(row=>row[3]).sort(),Object.keys(paths).sort())
 assert.equal(asset('core'),asset('strength'))
 globalThis.Path2D=class{constructor(d){this.d=d}}
 for(const [,,,kind,fill,stroke] of rows){
  const svg=Glyph({kind}).props.children.filter(Boolean).map(layer=>layer.props)
  const strokes=[],fills=[]
  paint({stroke(path){strokes.push([path.d,this.strokeStyle,this.lineWidth])},fill(path){fills.push([path.d,this.fillStyle])}},kind)
  assert.ok(svg.length)
  assert.deepEqual(strokes,svg.map(p=>[p.d,stroke,p.strokeWidth]))
  assert.deepEqual(fills,svg.filter(p=>p.fill!=='none').map(p=>[p.d,fill]))
  assert.ok(svg.every(p=>p.stroke===stroke&&(p.fill===fill||p.fill==='none')))
 }
 console.log('Target comparisons and 13 SVG/Canvas groups passed')
}finally{rmSync(dir,{recursive:true,force:true})}
