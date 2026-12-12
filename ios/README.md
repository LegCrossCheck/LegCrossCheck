# CrossCheck iOS app

SwiftUI app (iOS 17+). It connects to both ankle nodes over Bluetooth LE (Nordic UART service,
`CrossCheck-A` / `CrossCheck-B`), detects crossing and bouncing, and reminds you on the phone
(notification, sound, vibration). The node firmware does not need any change.

## Run it on your iPhone

1. Install Xcode 16 or newer from the App Store.
2. Open `ios/CrossCheck.xcodeproj`.
3. Select the **CrossCheck** target → **Signing & Capabilities** → pick your Team (a free Apple ID works).
   If Xcode says the bundle id is taken, change `edu.illinois.cs437.crosscheck` to something unique.
4. Plug in the iPhone, pick it as the run destination, press **Run**.
5. On the phone: Settings → General → VPN & Device Management → trust your developer certificate.
   With a free Apple ID the install stays valid for 7 days, then run it from Xcode again.
6. Allow Bluetooth and notifications when the app asks.

Bluetooth does not work in the iOS Simulator. To look at the screens without hardware, turn on
**Settings → Developer → Simulated sensors**. Turn it off again before recording the demo.

## How detection works

| Habit | Signal | Rule |
|---|---|---|
| Crossed | IR status lines (`seen`, `rx`) | Either node receives the other's IR at ≥ 3 pulses/s (adjustable); holds 1.5 s after the last hit |
| Bouncing | IMU batches, 100 Hz | Per 2 s window: dynamic acceleration RMS > 120 mg, peak frequency 2.5–9 Hz, > 50% of power in that band, gyro RMS < 90 °/s. Bouncing when ≥ 60% of the windows in the last 3 s pass |

A reminder fires once the habit has lasted the threshold (5 s by default, adjustable from 3 to 60 s, fixed at 5 s in Demo mode) and
repeats while it continues. Breaks of up to 3 s don't reset the timer. Episodes of 5 s or longer
go into today's history.

For the one-wearer evaluation, see the [report](../output/acm/main.pdf). Earlier logs affected by a hardware fault are excluded from the results.

## Files

| File | Contents |
|---|---|
| `BLEHub.swift` | Scanning, connecting, reconnecting, rebuilding JSON lines from BLE packets |
| `NodeSignal.swift` | Per-ankle bounce features (RMS, spectrum) and motion trace |
| `AppModel.swift` | Detection, timers, reminders, history, settings |
| `Alerts.swift` | Notifications and vibration |
| `SimFeed.swift` | Fake sensor data in the firmware's line format |
| `ContentView.swift`, `SettingsView.swift`, `Theme.swift` | Screens |
