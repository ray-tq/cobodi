from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse
from .coros import Failure, REDIRECT


def attach(app, connection):
    prefix = "/api/v1/coros"
    app.state.coros = connection

    @app.get(prefix+"/status")
    def status():
        return connection.status()

    @app.post(prefix+"/connect")
    def connect(request: Request):
        try:
            url, binding = connection.begin()
        except Failure as exc:
            return JSONResponse({"error":str(exc)}, status_code=409)
        except Exception:
            return JSONResponse({"error":"configuration"},status_code=503)
        if str(request.base_url) != REDIRECT.split("api/")[0]:
            return JSONResponse({"error":"loopback_required"},status_code=409)
        response = JSONResponse({"url":url})
        response.set_cookie("cb_oauth",binding,max_age=600,httponly=True,samesite="lax",path=prefix+"/callback")
        return response

    @app.get(prefix+"/callback")
    def callback(request: Request):
        try:
            if str(request.url).split("?")[0] != REDIRECT:
                raise Failure("invalid_callback")
            connection.finish(request.query_params,request.cookies.get("cb_oauth"))
        except Failure as exc:
            connection.error = str(exc)
        except Exception:
            connection.error = "connection_failed"
        app.state.sync.bind()
        response = RedirectResponse("/settings/",303,headers={"Referrer-Policy":"no-referrer"})
        response.delete_cookie("cb_oauth",path=prefix+"/callback")
        return response

    @app.post(prefix+"/{operation}")
    def action(operation: str):
        try:
            if operation == "verify":
                connection.verify()
                app.state.sync.bind()
            elif operation == "refresh":
                connection.refresh_only()
            elif operation == "disconnect":
                app.state.sync.paused=True
                try:
                    connection.disconnect()
                finally:
                    app.state.sync.bind()
                    app.state.sync.paused=False
            else:
                return JSONResponse({"error":"unsupported"},status_code=404)
        except Failure as exc:
            connection.error = str(exc)
        except Exception:
            connection.error = "connection_failed"
        return connection.status()