import Foundation

/// Fake data in the firmware's exact line format, for trying the app without the nodes.
/// Only for development: the demo video must use the real nodes.
final class SimFeed {
    var onLine: ((Side, [String: Any]) -> Void)?
    var scenario: SimScenario = .normal

    private var timer: Timer?
    private var t = 0          // sample counter, 100 per second
    private var tick = 0

    func start() {
        stop()
        let t = Timer(timeInterval: 0.1, repeats: true) { [weak self] _ in self?.step() }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    func stop() {
        timer?.invalidate()
        timer = nil
    }

    // Gravity in each node's frame while sitting normally, from our recordings.
    private func gravity(_ side: Side) -> Vec3 {
        side == .left ? Vec3(0.987, 0.149, -0.057) : Vec3(0.921, 0.037, -0.388)
    }

    private func step() {
        tick += 1
        for side in Side.allCases {
            let g = gravity(side)
            var rows: [[Int]] = []
            for k in 0..<10 {
                let time = Double(t + k) / 100
                var a = [g.x * 1000, g.y * 1000, g.z * 1000].map { $0 + Double.random(in: -4...4) }
                var gyro = [0.0, 0.0, 0.0].map { $0 + Double.random(in: -5...5) }
                if scenario == .bouncing && side == .right {
                    let s = sin(2 * .pi * 5.5 * time)
                    a[0] += 900 * s; a[2] += 350 * s
                    gyro[1] += 300 * cos(2 * .pi * 5.5 * time)
                }
                rows.append((a + gyro).map { Int($0.rounded()) })
            }
            onLine?(side, ["t": t * 10, "s": rows])
            if tick % 2 == 0 {
                let crossed = scenario == .crossed
                onLine?(side, ["node": side.rawValue, "seen": crossed ? 1 : 0,
                               "rx": crossed ? Int.random(in: 14...19) : 0, "bat": 1,
                               "pct": side == .left ? 82.0 : 76.0])
            }
        }
        t += 10
    }
}
