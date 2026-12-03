# GameBallLab

**Move. Measure. Explore.**

GameBallLab is a browser-based smart ball sensor laboratory from OpenSportSense. It brings the original Play Impossible Gameball and Ball 2 into an interactive environment for exploring movement, collecting data, and learning about physics, sports technology and computing.

[Launch GameBallLab](https://aaron-ragsdale.github.io/GameBallLab/) · [Ball 1](https://aaron-ragsdale.github.io/GameBallLab/ball1.html) · [Ball 2](https://aaron-ragsdale.github.io/GameBallLab/ball2.html)

## Choose your ball

| Feature | Original Impossible Game Ball (Ball 1) | Ball 2 (Hyperion) |
| --- | --- | --- |
| Connection | Direct Web Bluetooth | Direct Web Bluetooth |
| Acceleration | XYZ, channel A | XYZ, compressed Hyperion v3 stream |
| Rotation | Experimental estimate from acceleration | XYZ gyroscope and estimated spin (RPM) |
| Movement analysis | Toss, catch, bounce, roll, rotation and strong-release candidates | Toss, catch, bounce and impact candidates |
| Flight analysis | Estimated airtime, vertical launch speed and height | Estimated airtime and height |
| Power | Voltage and configurable charge estimate | Not established in the Hyperion dashboard |
| Recording | CSV, JSON and raw diagnostics | Timed experiments, CSV, JSON and raw diagnostics |

The two hardware generations use different Bluetooth protocols and have separate drivers. The main browser dashboards require no companion app, local relay or build step.

## Getting started

1. Open the [laboratory](https://aaron-ragsdale.github.io/GameBallLab/) in Chrome or Edge on a platform supporting Web Bluetooth.
2. Charge and wake the ball. Close its official companion app and other applications connected to it.
3. Select the correct hardware generation.
4. Click **Connect Bluetooth** (Ball 1) or **Connect Ball 2**, then select the device in the browser chooser.
5. Keep the ball still initially, then move it and observe the live graphs. On Ball 2, use **Calibrate while stationary** to estimate the gravity scale and gyro zero.
6. Record an experiment, stop recording, and export CSV or JSON before refreshing, reconnecting or switching pages.
7. Use the dashboard's disconnect button before leaving. Do not connect multiple applications to the same ball simultaneously.

Web Bluetooth requires a secure context (HTTPS or localhost), user permission, and a supported browser/operating system. Safari and Firefox should not be assumed to support this workflow.

## Ball 1: Original Play Impossible Gameball

[Open Ball 1 Lab](https://aaron-ragsdale.github.io/GameBallLab/ball1.html)

- Established accelerometer A streaming, selectable sensor plots and recording.
- Raw and reconstructed device timestamps, power/voltage diagnostics and configurable charge estimation.
- Experimental Movement Lab with adjustable detection thresholds, event timeline, airtime, estimated vertical launch speed and height, rolling and periodic-rotation estimates.
- Simulation mode for exploring the interface without hardware.
- Advanced Bluetooth packet capture, sensor configuration inspection and raw diagnostic export.

Only channel A is established for physical motion streaming. Channel B, combined sensor mode and magnetometer are experimental and are not confirmed working sensors. Other simulation channels must not be interpreted as physical measurements. The accelerometer scale and reconstructed timing are provisional; the tested ball has roughly 41 ms sensor resolution. Spin is inferred from periodic acceleration, not measured by a gyroscope.

## Ball 2: Hyperion (default)

[Open Ball 2 Lab](https://aaron-ragsdale.github.io/GameBallLab/ball2.html)

The current default driver reconstructs Hyperion v3 compressed sensor samples directly in JavaScript. It uses five startup queries, continuous streaming and graceful cancellation. The decoder handles partial samples across notification boundaries. The Hyperion implementation has been tested on one Ball 2 unit; compatibility across hardware and firmware revisions remains unverified.

- Live acceleration and gyroscope XYZ graphs, raw counts or estimated physical units.
- Adjustable graph windows and optional 60 Hz display smoothing with peak envelopes; smoothing does not change the recorded samples.
- Stationary calibration, spin estimates, movement candidate counters, airtime, height and impact acceleration.
- Named, timed recordings from 10 seconds to 5 minutes; CSV and JSON exports.
- Connection health, throughput, notification gaps and raw diagnostic export.
- Offline replay of compatible Hyperion diagnostic JSON, without a live Bluetooth connection.

The nominal sampling rate is derived from recognized configuration data when available; the motion module defaults to 833 Hz. Observed throughput and received sample rate can differ. Sample times are reconstructed from the nominal rate and are not verified hardware-clock timestamps. Factory calibration bytes are retained but not yet interpreted. Hyperion currently uses manual reconnection, not automatic reconnect, periodic stream renewal or automatic ST fallback.

## Alternative Ball 2 tools

| Tool | Purpose |
| --- | --- |
| [ST FIFO fallback](ball2-st-fifo.html) | Legacy direct Bluetooth path, raw FIFO decoding, calibration, experiments, orientation visualization and stream recovery diagnostics. |
| [Hyperion standalone page](ball2-hyperion.html) | Alternate entry point for the Hyperion dashboard. |
| [BLE explorer](ball2-ble.html) | Experimental Bluetooth protocol exploration. |
| [WebSocket dashboard](ball2-websocket.html) | Alternative relay-based live dashboard. |
| [Stream recovery utility](ball2-recovery.html) | Explicit, single-command attempt to exit streaming; not a factory reset or firmware repair. |

The legacy ST FIFO path can attempt stream recovery after data stalls; successful recovery is not guaranteed. The Hyperion path is preferred for normal Ball 2 experiments. If troubleshooting, export diagnostics before retrying, use graceful disconnect, and make sure other apps are closed.

## Experiment ideas

| Activity | What to investigate |
| --- | --- |
| Hold the ball still | Gravity, noise, sensor bias and calibration |
| Rotate slowly | Acceleration axes, orientation and angular velocity where available |
| Roll across a surface | Periodic motion and changes in acceleration |
| Gentle toss and catch | Free fall, airtime and landing acceleration |
| Compare bounce trials | Rebound patterns and experimental event detection |

Use repeated, labeled trials and compare observations with the recorded data. For quantitative studies, validate against a reference measurement first.

## Data and interpretation

Data is held in the browser tab until exported. Save recordings and diagnostics before refreshing. CSV is useful for spreadsheets and Python analysis; JSON retains structured samples, events or protocol diagnostics depending on the selected export.

Acceleration includes gravity when stationary. Impact peaks are acceleration, not force. Flight height and vertical launch speed estimates rely on ballistic assumptions, including equal launch and landing elevations. Movement counters are heuristic candidates, not validated manufacturer classifications. Sensor calibration, timestamp reconstruction, Bluetooth gaps and hardware variation can affect results. Avoid treating missing data as zero movement.

## Repository structure

| Path | Role |
| --- | --- |
| [index.html](index.html) | Hardware selection |
| [ball1.html](ball1.html) | Original Gameball dashboard |
| [ball2.html](ball2.html) | Default Hyperion dashboard |
| [hyperion-decoder.js](hyperion-decoder.js) | Compressed raw sensor decoder |
| [hyperion-motion.js](hyperion-motion.js) | Calibration and movement heuristics |
| [ball2-lab.css](ball2-lab.css) | Shared Ball 2 dashboard styling |
| [ball2-st-fifo.html](ball2-st-fifo.html) | Legacy FIFO driver and dashboard |
| [ball2_scanner.py](ball2_scanner.py) | Python Bluetooth diagnostic scanner |
| [ball2-relay/](ball2-relay/) | Optional relay and setup instructions |
| [ball2-receiver/](ball2-receiver/) | Optional receiver and dashboard |
| [ball2-sdk/](ball2-sdk/) | SDK-related documentation |

## Run locally or deploy

The main lab is static HTML, CSS and JavaScript. Clone the repository and serve its root:

```sh
git clone https://github.com/aaron-ragsdale/GameBallLab.git
cd GameBallLab
python3 -m http.server 8000
```

Open http://localhost:8000 in a compatible browser. For GitHub Pages, configure **Settings > Pages > Deploy from a branch > main > / (root)**.

Optional Python or WebSocket utilities have separate requirements and are not needed for direct Bluetooth use.

## Project status

GameBallLab is an evolving educational and research prototype, not an official manufacturer application. Direct hardware streaming is established for Ball 1 channel A and the tested Ball 2 Hyperion path, but broader compatibility, physical-unit accuracy, long-session stability and movement classification still require validation. Contributions and reproducible diagnostic reports are welcome; remove device identifiers or other personal information before sharing logs publicly.
