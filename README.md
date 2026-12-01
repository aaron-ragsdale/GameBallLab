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
