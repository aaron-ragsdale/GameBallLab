import asyncio, json, re
from aiohttp import web, WSMsgType
rooms={}
TOKEN=re.compile(r"^[a-f0-9]{32}$")
async def health(request): return web.json_response({"ok":True})
async def socket_handler(request):
    token=request.match_info["token"]
    role=request.match_info["role"]
    if not TOKEN.fullmatch(token) or role not in ("publish","listen"): raise web.HTTPNotFound()
    if role=="listen" and request.headers.get("Origin") not in ("https://aaron-ragsdale.github.io",): raise web.HTTPForbidden()
    if token not in rooms and len(rooms)>=100: raise web.HTTPServiceUnavailable()
    room=rooms.setdefault(token,{"publish":set(),"listen":set()})
    if len(room[role])>=8: raise web.HTTPServiceUnavailable()
    ws=web.WebSocketResponse(heartbeat=25,max_msg_size=1024*1024)
    room[role].add(ws)
    async def send(target,payload):
        try: await asyncio.wait_for(target.send_str(payload),2)
        except Exception: await target.close()
    async def status():
        data=json.dumps({"receiverStatus":True,"sources":len(room["publish"])})
        await asyncio.gather(*(send(c,data) for c in list(room["listen"]) if not c.closed))
    try:
        await ws.prepare(request)
        await status()
        async for msg in ws:
            if msg.type==WSMsgType.ERROR: break
            if role!="publish" or msg.type!=WSMsgType.TEXT: continue
            try: d=json.loads(msg.data)
            except ValueError: continue
            if not isinstance(d,dict) or not isinstance(d.get("ballId"),str) or not isinstance(d.get("eventType"),str): continue
            await asyncio.gather(*(send(c,msg.data) for c in list(room["listen"]) if not c.closed))
    finally:
        room[role].discard(ws)
        if not room["publish"] and not room["listen"]: rooms.pop(token,None)
        else: await status()
    return ws
app=web.Application()
app.router.add_get("/",health)
app.router.add_get("/health",health)
app.router.add_get("/{role}/{token}",socket_handler)
if __name__=="__main__":
    import os
    web.run_app(app,host="0.0.0.0",port=int(os.environ.get("PORT","8080")),access_log=None)
