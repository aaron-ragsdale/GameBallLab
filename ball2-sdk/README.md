# Ball 2 SDK — direct Bluetooth research

Primary goal: browser-native sensor streaming with no mobile app or relay. Ball 1 is independent and must remain unchanged.

## Evidence from the Ball 2-AFE hardware report

Service: `e4755024-39d9-40ce-b56b-9f1edb6eb6a0`. Characteristics: `daad3d52-237c-90a7-b54b-8854a134d801`, `c0ef558a-2058-fabf-a140-8d5acde50b39`, `1d1f4039-23f5-33b2-c24e-704351f20585`. All three report notify, write and write-without-response. No packets were captured; link dropped during subscriptions. No activation bytes are yet validated.

## Native code evidence

Source: user-provided Ball 2 Game Maker 1.0.103 XAPK, armeabi-v7a split. `libhaversinesatellitelibrary.so` is Thumb ARM; use llvm-objdump with `--triple=thumbv7-linux-gnueabi`. Symbol values have the Thumb bit set; subtract one for disassembly addresses.

- `_handleConnectionEstablished` at 0x13350 checks state 1, sets state 2, creates two controllers via PLT calls at 0x133a8 and 0x133ce, then invokes routine 0x13530 at 0x133e8.
- Routine 0x13530 handles a queued operation if present (0x13568–0x1358a). Otherwise it sets state 3 and invokes routines 0x14804, 0x14780 and potentially 0x14810. These need further tracing before concluding there is a mandatory wire-level handshake.
- `TelestoController_create` 0x20a64, `TelestoController_addOperation` 0x1fd3c, `TelestoController_receiveCtrlBytes` 0x206fc, `TelestoController_receiveDataBytes` 0x20824.
- `HaversineSensorStreamOperation_create` 0x1c21c allocates an operation object (0x2660 bytes), sets four callback pointers, and initializes configuration/parser-related state. This alone does not expose a verified on-wire sensor command.

## Next verification gates

1. Trace queued startup operation and transport write callbacks to identify exact framing and initialization payloads.
2. Reconstruct sensor stream request and control acknowledgments. Do not use guessed commands or firmware/update operations.
3. Capture real notifications and verify FIFO decoder and calibration using stationary and controlled motion trials.
4. Expose a reusable JavaScript driver and clearly distinguish raw measurements from derived motion estimates.

The current Ball 2 page remains a raw Bluetooth diagnostic tool. It is not yet a functioning sensor decoder. The previous relay page is archived at `ball2-websocket.html`; the receiver folders and deployment configuration are retained but not required.

## First experimental cache query

Disassembly of `HaversineUpdateCacheOperation_create` callback at 0x1f384: case zero loads a 20-byte constant at 0xdeec (PC-relative load at 0x1f41a–0x1f41e) and calls the operation constructor at 0x1f43e. Its first 13 bytes are `03 0e 00 03 40 00 00 00 00 0a 00 00 00`. The Telesto controller copies 13 bytes at 0x20baa–0x20bb8 and calls the control transport callback at 0x20350–0x20358. The response accumulator at 0x20778–0x207f0 requires exactly 12 bytes. The page now tests this single cache query after subscribing to control/data, with GATT acknowledgment and RX logging. This is an APK-derived experimental request, not a verified keep-alive, not a confirmed actual first request of the app, and not sensor activation. Hardware confirmation pending. No repeated writes.
