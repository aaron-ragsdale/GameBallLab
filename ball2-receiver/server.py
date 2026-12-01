import asyncio, json, socket, webbrowser, argparse
from pathlib import Path
from aiohttp import web, WSMsgType
ROOT=Path(__file__).resolve().parent
clients=set()
sources=set()
last={}
async def page(request):
    return web.FileResponse(ROOT/"dashboard.html")
async def info(request):
    return web.json_response({"sources":len(sources),"balls":list(last),"address":f"ws://{ip()}:{request.app['port']}/stream"})
async def dashboard(request):
    ws=web.WebSocketResponse(heartbeat=20)
    await ws.prepare(request)
    clients.add(ws)
    try:
        await ws.send_json({"receiverStatus":True,"sources":len(sources)})
        async for msg in ws:
            if msg.type==WSMsgType.ERROR: break
    finally: clients.discard(ws)
    return ws
async def broadcast(payload):
    if clients:
        await asyncio.gather(*(c.send_str(payload) for c in list(clients) if not c.closed),return_exceptions=True)
async def source(request):
    ws=web.WebSocketResponse(heartbeat=20,max_msg_size=8*1024*1024)
    await ws.prepare(request)
    sources.add(ws)
    print("Ball app connected",request.remote,flush=True)
    await broadcast(json.dumps({"receiverStatus":True,"sources":len(sources)}))
    try:
        async for msg in ws:
            if msg.type==WSMsgType.TEXT:
                try: d=json.loads(msg.data)
                except ValueError: continue
                if isinstance(d,dict) and isinstance(d.get("ballId"),str) and isinstance(d.get("eventType"),str):
                    last[d["ballId"]]=d["eventType"]
                    await broadcast(msg.data)
            elif msg.type==WSMsgType.ERROR: break
    finally:
        sources.discard(ws)
        await broadcast(json.dumps({"receiverStatus":True,"sources":len(sources)}))
        print("Ball app disconnected",flush=True)
    return ws
async def root(request):
    if request.headers.get("Upgrade","").lower()=="websocket": return await source(request)
    return await page(request)
def ip():
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1",80))
            return s.getsockname()[0]
    except OSError: return "YOUR_MAC_IP"
async def main():
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--no-browser",action="store_true")
    args=p.parse_args()
    app=web.Application()
    app["port"]=args.port
    app.router.add_get("/",root)
    app.router.add_get("/stream",source)
    app.router.add_get("/dashboard",dashboard)
    app.router.add_get("/info",info)
    runner=web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner,"0.0.0.0",args.port).start()
    print(f"Dashboard: http://localhost:{args.port}\nBall 2 app: ws://{ip()}:{args.port}/stream\nUse the same trusted Wi-Fi network. Ctrl+C stops receiver.",flush=True)
    if not args.no_browser: webbrowser.open(f"http://localhost:{args.port}")
    try: await asyncio.Event().wait()
    finally:
        for ws in list(clients|sources): await ws.close()
        await runner.cleanup()
if __name__=="__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
