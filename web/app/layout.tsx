import './preview.css';
import '@fontsource-variable/manrope';
import './style.css';
import './today.css';
export const viewport={width:'device-width',initialScale:1,viewportFit:'cover'}
export const metadata={title:'COBODI · Nhật ký tập luyện',description:'Không gian tập luyện cá nhân'};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="vi"><body>{children}</body></html>}