"""Ephemeral demo only. No real profile, OAuth transport, worker or write routes."""
import argparse
import asyncio
from contextlib import asynccontextmanager
import getpass
import ipaddress
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
import time

from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import Response,HTMLResponse
import uvicorn

from backend.app import create_app,ROOT
from backend.private_access import BrowserSession
from scripts.activity_fixture import seed


def private_ip(value):
    ip=ipaddress.IPv4Address(value)
    if not any(ip in ipaddress.ip_network(n) for n in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")):
        raise ValueError("private Wi-Fi only")
    return str(ip)


class Demo(BrowserSession):
    cookie="__Host-cobodi-demo"

    def __init__(self,host,peer,port,secret):
        if not re.fullmatch("[a-zA-Z0-9_-]{16,48}",secret):
            raise ValueError("use 16-48 random letters, digits, underscore or hyphen")
        if host=="127.0.0.1" and peer==host:
            self.host=f"localhost:{port}"
            self.scheme="http"
        else:
            self.host=f"{private_ip(host)}:{port}"
            private_ip(peer)
            if host==peer:
                raise ValueError("distinct device required")
            self.scheme="https"
        self.peer,self.secret=peer,secret
        self.clock=time.monotonic
        self.session=None
        self.attempts=self.block=self.until=0
        self.instance=secrets.token_hex(8)

    async def handle(self,r,call):
        h=r.headers
        origin=self.scheme+"://"+self.host
        path=r.url.path
        if (not r.client or r.client.host!=self.peer or r.scope["scheme"]!=self.scheme
                or h.getlist("host")!=[self.host] or h.getlist("origin") not in ([],[origin])
                or h.get("sec-fetch-site")=="cross-site" and r.method!="GET"):
            return Response(status_code=403)
        if path.startswith("/fixture"):
            return Response(status_code=403)
        if r.method=="GET":
            if path in ("/demo.webmanifest","/demo-192.png","/demo-512.png","/demo-180.png"):
                return await call(r)
            if path=="/login":
                return HTMLResponse("""<!doctype html><html lang=vi><meta name=viewport content="width=device-width,initial-scale=1">
<title>COBODI · Demo</title><style>body{font:17px system-ui;color:#163c50;background:#f1f9fa;padding:8vw}form{max-width:26rem;margin:auto}input,button{display:block;box-sizing:border-box;width:100%;padding:14px;font:inherit;border:1px solid #287a98;border-radius:14px;margin:12px 0}button{background:#85ced1;color:#143b50}</style>
<form method=post action=/login autocomplete=off><h1>COBODI</h1><b>DEMO · Dữ liệu giả lập</b><p>Chỉ đọc · Không kết nối COROS</p><label>Mã phiên trên Mac<input type=password name=key autocomplete=off required></label><button>Đăng nhập</button></form></html>""")
        response=await self.authorize(r,call,origin)
        if response.status_code==401 and r.method=="GET" and h.get("sec-fetch-mode")=="navigate":
            from starlette.responses import RedirectResponse
            return RedirectResponse("/login",303)
        if response.status_code==200 and response.headers.get("content-type","").startswith("text/html"):
            body=b"".join([part async for part in response.body_iterator])
            tags=(b'<meta name="cobodi-preview" content="demo"><link rel="manifest" href="/demo.webmanifest">'
                  b'<meta name="theme-color" content="#85CED1"><link rel="apple-touch-icon" href="/demo-180.png">')
            return HTMLResponse(body.replace(b"</head>",tags+b"</head>",1))
        if path=="/api/v1/health" and response.status_code==200:
            response.headers["X-Cobodi-Demo"]=self.instance
        return response


@asynccontextmanager
async def idle(app):
    yield


def preview(folder,access):
    app=create_app(folder/"demo.db")
    app.router.lifespan_context=idle
    for middleware in app.user_middleware:
        if middleware.cls is TrustedHostMiddleware:
            middleware.kwargs["allowed_hosts"]=[access.host.split(":")[0]]
    seed(app)
    app.router.routes[:]=[rt for rt in app.router.routes if not getattr(rt,"path","").startswith("/fixture")]
    @app.middleware("http")
    async def only_demo(r,call):
        try:
            response=await access.handle(r,call)
        except Exception:
            response=Response(status_code=503)
        response.headers.update({"cache-control":"no-store","referrer-policy":"same-origin",
            "x-content-type-options":"nosniff","x-frame-options":"DENY",
            "content-security-policy":"frame-ancestors 'none'; object-src 'none'; form-action 'self'; base-uri 'none'; connect-src 'self'"})
        return response
    return app


async def serve(app,host,tls):
    server=uvicorn.Server(uvicorn.Config(app,host=host,port=8843,proxy_headers=False,
                          access_log=False,log_level="error",**tls))
    async def deadline():
        await asyncio.sleep(3600)
        server.should_exit=True
    timer=asyncio.create_task(deadline())
    try:
        await server.serve()
    finally:
        timer.cancel()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--wifi",nargs=4,metavar=("MAC","PHONE","CERT","KEY"))
    args=parser.parse_args()
    if not (ROOT/"web/out/demo.webmanifest").is_file():
        raise SystemExit("Build web first")
    host=peer="127.0.0.1"
    tls={}
    if args.wifi:
        host,peer,cert,key=args.wifi
        tls=dict(ssl_certfile=cert,ssl_keyfile=key)
    access=Demo(host,peer,8843,getpass.getpass("New disposable demo code: "))
    with TemporaryDirectory() as tmp:
        asyncio.run(serve(preview(Path(tmp),access),host,tls))
