# CrossCheck

CS 437 final project · Kevin Chen, Yuhao Cheng, Tong Li · Fall 2026

Two ankle nodes stream infrared and motion measurements to an iOS app. It tracks leg crossing and bouncing independently, reminds the wearer when a habit persists and records episodes locally.

[Report (PDF)](output/acm/main.pdf) · [LaTeX and vector figures](output/acm/) · [Video production notes](video/README.md) · [iOS setup](ios/README.md)

## Run the system

1. Build and flash [node A](firmware/node_a/node_a.ino) for the left ankle and [node B](firmware/node_b/node_b.ino) for the right. See the [firmware guide](firmware/README.md) and [enclosures](hardware/enclosure/README.md).
2. Open the [Xcode project](ios/CrossCheck.xcodeproj), select your signing team and run on an iPhone. Allow Bluetooth and notifications. Leave simulated sensors off for real hardware.
3. Strap the nodes to the outside of the ankles. Verify that both devices connect, then check the infrared link in both crossing directions. Set the reminder delay in Settings. The default is five seconds.
4. For debugging or recording trials, open [the monitor](monitor/crosscheck_monitor.html) in a compatible desktop browser. Use USB serial or BLE. The app can also run with simulated sensors for UI testing.

## Signal path

| Stage | Implementation |
| --- | --- |
| Optical link | Both nodes emit 38 kHz bursts every 50–70 ms. A sends 20 cycles (0.53 ms), B sends 40 (1.05 ms). Each filters for its peer and ignores local transmission plus 1.5 ms. |
| Motion | Each Feather reads acceleration and angular velocity at 100 Hz and sends ten samples per JSON line over BLE Nordic UART. |
| Crossing | A recent peer hit and at least three pulses/s on either live node qualify at normal sensitivity. The app holds the link for 1.5 s. |
| Bouncing | The app tests 2 s windows every 100 ms. Normal sensitivity requires acceleration RMS above 120 mg, gyro RMS below 90 degrees/s, a peak in 2.5–9 Hz and over half the analyzed power in that band. At least 60% of the last 10–30 decisions must pass. |
| Feedback | Separate timers trigger phone notifications and haptic feedback. A three-second grace period keeps brief interruptions in one episode. |

## Evaluation

The [reported results](output/acm/video_results.csv) come from Kevin's evaluation in the final video. One wearer performed three rounds of 16 prompted activities, ten seconds each. All reported crossing and bouncing windows were detected. About 30% of fidget windows triggered the motion rule. A positive window does not by itself trigger a reminder. The earlier hardware-fault logs are excluded. The five-hour battery figure is an estimate.

The [November handoff](docs/HANDOFF.md), proposal, breadboard KiCad files and week-one experiments document earlier designs. The final app performs classification on the phone. See Figures 2–4 in the report for assembly, wiring and timing.
