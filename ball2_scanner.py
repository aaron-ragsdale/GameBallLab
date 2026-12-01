import asyncio, json, time
from pathlib import Path
from datetime import datetime
from bleak import BleakClient, BleakScanner

async def main():
    start = time.monotonic()
    report = dict(created_at=datetime.now().isoformat(), device={}, services=[], packets=[], events=[], errors=[])
    def stamp(): return round(time.monotonic()-start, 6)
    def packet(kind, service, char, data):
        b = bytes(data)
        report["packets"].append(dict(time=stamp(), kind=kind, service=service, characteristic=char, hex=b.hex(" "), bytes=list(b)))
    try:
        print("Scanning for Ball 2 for 15 seconds...")
        found = await BleakScanner.discover(timeout=15, return_adv=True)
        balls = [(d,a) for d,a in found.values() if (a.local_name or d.name or "").lower().startswith("ball 2")]
        for i,(d,a) in enumerate(balls): print(i, a.local_name or d.name, d.address)
        if not balls:
            print("No Ball 2 found. Disconnect the official app and wake the ball.")
            return
        matches = [i for i,(d,a) in enumerate(balls) if (a.local_name or d.name or "").lower().endswith("afe") or d.address.replace(":","").lower() == "dcdc9c07cafe"]
        idx = matches[0] if len(matches)==1 else 0 if len(balls)==1 else int(await asyncio.to_thread(input,"Select device number: "))
        if not 0 <= idx < len(balls):
            raise ValueError("Device selection out of range")
        d,a = balls[idx]
        print("Selected:", a.local_name or d.name, d.address)
        report["device"] = dict(name=a.local_name or d.name, address=d.address, advertised_services=a.service_uuids, manufacturer_data={str(k):v.hex(" ") for k,v in a.manufacturer_data.items()}, service_data={k:v.hex(" ") for k,v in a.service_data.items()})
        print("Expected official app identifier: AFE (DCDC9C07CAFE). macOS may hide the MAC address.")
        async with BleakClient(d, timeout=25) as client:
            subscribed=[]
            for s in client.services:
                entry=dict(uuid=s.uuid, description=s.description, characteristics=[])
                report["services"].append(entry)
                print("Service", s.uuid)
                for c in s.characteristics:
                    props=list(c.properties)
                    entry["characteristics"].append(dict(uuid=c.uuid, handle=c.handle, properties=props, description=c.description))
                    print(" ",c.uuid, props)
                    if "read" in props:
                        try: packet("read",s.uuid,c.uuid,await asyncio.wait_for(client.read_gatt_char(c),5))
                        except Exception as e: report["errors"].append(dict(characteristic=c.uuid,operation="read",error=str(e)))
                    if "notify" in props or "indicate" in props:
                        def callback(sender,data,svc=s.uuid,ch=c.uuid): packet("notification",svc,ch,data)
                        try:
                            await asyncio.wait_for(client.start_notify(c,callback),5)
                            subscribed.append(c)
                        except Exception as e: report["errors"].append(dict(characteristic=c.uuid,operation="subscribe",error=str(e)))
            for label,duration in [("Stationary",5),("Rotate slowly",10),("Roll",10),("Gentle toss and catch",10),("Stationary again",5)]:
                await asyncio.to_thread(input,f"Press Enter when ready: {label} ({duration}s) ")
                report["events"].append(dict(time=stamp(),event=label))
                before=len(report["packets"])
                await asyncio.sleep(duration)
                print("Packets received:",len(report["packets"])-before)
            for c in subscribed:
                try: await asyncio.wait_for(client.stop_notify(c),5)
                except Exception as e: report["errors"].append(dict(characteristic=c.uuid,operation="stop_notify",error=str(e)))
    except Exception as e:
        report["errors"].append(dict(error=repr(e)))
        print("Error:",e)
    finally:
        Path("ball2_diagnostics.json").write_text(json.dumps(report,indent=2))
        print("Saved ball2_diagnostics.json")
if __name__=="__main__":
    asyncio.run(main())
