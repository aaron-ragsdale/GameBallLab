# GameBallLab

OpenSportSense browser-based smart ball sensor explorer. No build step.

## Setup
Enable GitHub Pages under Settings > Pages > Deploy from a branch > main > / (root). Use Chrome or Edge on a Web Bluetooth supported platform over HTTPS or localhost.

## Modes
- Simulation: synthetic examples for all dashboard channels.
- Bluetooth: charge and wake ball, close companion app, enter known custom service UUIDs and select the ball. Reads accessible characteristics and subscribes to notifications without sending commands. Export raw packets for decoder development. Without custom UUIDs only standard battery and device information services are requested. Use nRF Connect to discover custom UUIDs. Only standard battery level is decoded; physical ball protocol remains unverified.
- JSON stream: custom WebSocket relay sending normalized JSON objects or arrays. Example: `{"accel":{"x":0,"y":0,"z":9.81},"spin":20,"event":"Toss"}`. Vector fields: accel, highAccel (m/s²), gyro (degrees/s), mag (µT), orientation (degrees). Scalar fields: pressure (hPa), altitude (m), spin (RPM), speed (m/s), airtime (s), impact (peak acceleration in m/s²), battery (%). This is not the official Ball 2 protocol. Dashboard channels are not a claim of physical hardware availability. Original Play Impossible Gameball and Sperry Labs Ball 2 are different products.

## Recording
Start/stop, mark events and export CSV or JSON. Timestamps are browser receipt times, not hardware timestamps. Raw packet export includes UUIDs and bytes. Limits: 30,000 graph rows, 100,000 packets, 500,000 recorded samples. Refresh clears data. No hardware validation has been performed.

## Ball profiles and first hardware test
Choose Play Impossible Ball 1 (default), Play Impossible Ball 2 or Automatic / unknown ball. Each profile saves its own custom service UUID list locally. Automatic mode opens general discovery; it does not verify hardware revision. These profiles do not yet implement proprietary decoders. Connect a charged, awake ball with its companion app closed. If only standard services are visible, use nRF Connect to identify the custom service UUIDs, enter those under Bluetooth service configuration, and reconnect. Mark Stationary, Rotate slowly, Roll, Gentle toss / catch, and Stop movement before each trial. Export diagnostics + events to capture device name, service and characteristic metadata, errors, timestamped packets and motion labels. No unknown control commands are sent. If no notifications arrive, the ball may require a device-specific startup command that remains to be identified.
