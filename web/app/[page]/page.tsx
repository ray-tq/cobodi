import Shell from '../shell'
export function generateStaticParams(){return ['training','activity','profile','coach','nutrition','recovery','race','knowledge','settings'].map(page=>({page}))}
export default async function Page({params}:{params:Promise<{page:string}>}){return <Shell page={(await params).page}/>}