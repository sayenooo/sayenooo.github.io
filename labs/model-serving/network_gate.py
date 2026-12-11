"""Authenticated single-process network candidate; terminate TLS at a trusted proxy."""
import asyncio
import hmac
import os
from starlette.responses import JSONResponse
from app import create_app, LIMIT

class NetworkGate:
    def __init__(self, app, token, capacity=8, body_timeout=3):
        if len(token)<32 or not token.isascii() or any(c.isspace() for c in token):
            raise ValueError("ML_API_TOKEN must be at least 32 ASCII non-space characters")
        if capacity<1 or body_timeout<=0:
            raise ValueError("invalid network gate settings")
        self.app=app
        self.auth=("Bearer "+token).encode("ascii")
        self.capacity=capacity
        self.body_timeout=body_timeout
        self.active=0

    async def __call__(self, scope, receive, send):
        if scope["type"]!="http":
            return await self.app(scope, receive, send)
        path, method=scope["path"],scope["method"]
        async def reject(status, message):
            await JSONResponse({"detail":message},status_code=status)(scope,receive,send)
        if (path,method)==("/health","GET"):
            return await self.app(scope,receive,send)
        if (path,method) not in {("/ready","GET"),("/metrics","GET"),("/prometheus","GET"),("/predict","POST")}:
            return await reject(404,"not found")
        auth=[v for k,v in scope["headers"] if k==b"authorization"]
        if len(auth)!=1 or not hmac.compare_digest(auth[0],self.auth):
            return await reject(401,"unauthorized")
        if self.active>=self.capacity:
            return await reject(503,"network admission full")
        self.active+=1
        try:
            if method=="POST":
                body=bytearray()
                try:
                    async with asyncio.timeout(self.body_timeout):
                        while True:
                            event=await receive()
                            if event["type"]=="http.disconnect":
                                return
                            chunk=event.get("body",b"")
                            if len(body)+len(chunk)>LIMIT:
                                return await reject(413,"body too large")
                            body.extend(chunk)
                            if not event.get("more_body",False):
                                break
                except TimeoutError:
                    return await reject(408,"body deadline")
                delivered=False
                async def replay():
                    nonlocal delivered
                    if not delivered:
                        delivered=True
                        return {"type":"http.request","body":bytes(body),"more_body":False}
                    return await receive()
                return await self.app(scope,replay,send)
            return await self.app(scope,receive,send)
        finally:
            self.active-=1

def network_app(model,token,infer=None):
    return NetworkGate(create_app(path=model,max_batch=1,wait_ms=0,capacity=8,timeout=2,infer=infer),token)

def main():
    import uvicorn
    model=os.environ["ML_MODEL_PATH"]
    token=os.environ["ML_API_TOKEN"]
    uvicorn.run(network_app(model,token),host="0.0.0.0",port=int(os.environ.get("PORT","8768")),
                workers=1,access_log=False,limit_concurrency=32,timeout_keep_alive=5)

if __name__=="__main__":
    main()
