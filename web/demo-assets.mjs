// Reuse the sidebar brand mark. Generated assets live only in the static build.
import sharp from 'sharp'
import {writeFile} from 'node:fs/promises'
const sizes=[180,192,512]
const icons=[]
for(const size of sizes){
 const src='/demo-'+size+'.png'
 const mark='<svg xmlns="http://www.w3.org/2000/svg" width="'+size+'" height="'+size+'" viewBox="0 0 36 36"><rect width="36" height="36" rx="11" fill="#85CED1"/><path d="M5 24 15 9h6L11 24zm9 0 9-14 8 14h-6l-2-5-3 5z" fill="#163C50"/></svg>'
 await sharp(Buffer.from(mark)).png().toFile('out'+src)
 if(size>=192)icons.push({src,sizes:size+'x'+size,type:'image/png'})
}
await writeFile('out/demo.webmanifest',JSON.stringify({id:'/',name:'COBODI Demo',short_name:'COBODI Demo',start_url:'/',scope:'/',display:'standalone',theme_color:'#85CED1',background_color:'#F1F9FA',icons}))
