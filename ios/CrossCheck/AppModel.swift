import CoreBluetooth
import Foundation
import Observation

/// Live state of one ankle node, for the UI.
@Observable
final class NodeLive {
    let side: Side
    var connected = false
    var lastData: Date?
    var battery: Double?          // percent
    var irSeen = false            // the other node's IR reached this one in the last 300 ms
    var irRate = 0                // valid IR pulses per second from the other node
    var lastIR: Date?             // last status line that showed a solid IR link
    var samplesPerSecond = 0
    var trace: [Double] = []
    var features: BounceFeatures?
    var bouncing = false

    let signal = NodeSignal()
    fileprivate var sampleCount = 0
    fileprivate var sampleWindowStart = Date()

    init(side: Side) { self.side = side }

    var isLive: Bool {
        guard connected, let t = lastData else { return false }
        return Date().timeIntervalSince(t) < 3
    }
}

enum SimScenario: String, CaseIterable, Identifiable {
    case normal = "Normal", crossed = "Crossed", bouncing = "Bouncing"
    var id: String { rawValue }
}

/// Everything the app knows: connections, detection, timers, reminders, history, settings.
///
/// Detection:
/// - Crossed: the two nodes see each other's infrared (either direction).
/// - Bouncing: either ankle's IMU shows a strong rhythmic 2.5-9 Hz motion (see NodeSignal).
@Observable
final class AppModel {
    // MARK: Nodes
    let left = NodeLive(side: .left)
    let right = NodeLive(side: .right)
    func node(_ s: Side) -> NodeLive { s == .left ? left : right }
    var bluetoothState: CBManagerState = .unknown

    // MARK: Detection
    var crossedNow = false
    var bouncingNow = false

    struct Active { var start: Date; var lastSeen: Date; var reminders: Int; var lastReminder: Date? }
    var active: [Habit: Active] = [:]
    var banner: (habit: Habit, seconds: TimeInterval)?
    /// Updated 5 times a second so timers on screen tick.
    var now = Date()

    // MARK: Data
    var history: [Episode] { didSet { save(history, "history") } }

    // MARK: Settings
    var thresholdSeconds: Double { didSet { defaults.set(thresholdSeconds, forKey: "thresholdSec") } }
    var demoMode: Bool { didSet { defaults.set(demoMode, forKey: "demoMode") } }
    var irMinRate: Int { didSet { defaults.set(irMinRate, forKey: "irMinRate") } }          // pulses per second
    var bounceSensitivity: Int { didSet { defaults.set(bounceSensitivity, forKey: "bounceSensitivity") } }  // 0 low, 1 normal, 2 high
    var notificationsOn: Bool { didSet { defaults.set(notificationsOn, forKey: "notifications") } }
    var simulated: Bool {
        didSet {
            defaults.set(simulated, forKey: "simulated")
            applySource()
        }
    }
    var simScenario: SimScenario = .normal { didSet { sim.scenario = simScenario } }

    // MARK: Private
    private let defaults = UserDefaults.standard
    private let hub = BLEHub()
    private let sim = SimFeed()
    private let alerts = Alerts()
    private var timer: Timer?
    private static let grace: TimeInterval = 3          // gaps shorter than this don't end an episode
    private static let irHold: TimeInterval = 1.5       // IR link counts as present this long after the last hit
    private static let minLogged: TimeInterval = 5

    var threshold: TimeInterval { demoMode ? 5 : thresholdSeconds }
    var repeatEvery: TimeInterval { demoMode ? 15 : max(30, thresholdSeconds * 2) }
    var rmsThreshold: Double { [180, 120, 80][max(0, min(2, bounceSensitivity))] }
    var connectedCount: Int { [left, right].filter { $0.connected }.count }

    init() {
        let d = UserDefaults.standard
        thresholdSeconds = d.object(forKey: "thresholdSec") as? Double ?? 5
        demoMode = d.bool(forKey: "demoMode")
        irMinRate = d.object(forKey: "irMinRate") as? Int ?? 3
        bounceSensitivity = d.object(forKey: "bounceSensitivity") as? Int ?? 1
        notificationsOn = d.object(forKey: "notifications") as? Bool ?? true
        simulated = d.bool(forKey: "simulated")
        history = Self.load([Episode].self, "history") ?? []

        hub.onState = { [weak self] in self?.bluetoothState = $0 }
        hub.onConnection = { [weak self] side, up in self?.setConnected(side, up) }
        hub.onLine = { [weak self] side, obj in self?.handle(side, obj) }
        sim.onLine = { [weak self] side, obj in self?.handle(side, obj) }

        alerts.requestPermission()
        applySource()
        // .common mode keeps it running while the user scrolls.
        let t = Timer(timeInterval: 0.2, repeats: true) { [weak self] _ in self?.evaluate() }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    // MARK: Sources

    private func applySource() {
        for n in [left, right] { setConnected(n.side, false) }
        if simulated {
            hub.stop()
            sim.scenario = simScenario
            sim.start()
            setConnected(.left, true); setConnected(.right, true)
        } else {
            sim.stop()
            hub.start()
        }
    }

    private func setConnected(_ side: Side, _ up: Bool) {
        let n = node(side)
        n.connected = up
        if !up {
            n.signal.reset(); n.trace = []; n.features = nil; n.bouncing = false
            n.irSeen = false; n.irRate = 0; n.lastIR = nil; n.lastData = nil
        }
    }

    // MARK: Incoming data

    private func handle(_ side: Side, _ obj: [String: Any]) {
        let n = node(side)
        let now = Date()
        n.lastData = now
        if let s = obj["s"] as? [[Any]] {
            // IMU batch: {"t":ms,"s":[[ax,ay,az,gx,gy,gz], ...]}
            let batch = s.map { row in row.compactMap { ($0 as? NSNumber)?.doubleValue } }
            n.signal.ingest(batch: batch, rmsThreshold: rmsThreshold)
            n.trace = n.signal.trace
            n.features = n.signal.features
            n.bouncing = n.signal.isBouncing
            n.sampleCount += batch.count
            let dt = now.timeIntervalSince(n.sampleWindowStart)
            if dt >= 1 {
                n.samplesPerSecond = Int((Double(n.sampleCount) / dt).rounded())
                n.sampleCount = 0
                n.sampleWindowStart = now
            }
        } else if obj["node"] != nil {
            // Status line: IR counts and battery.
            n.irSeen = (obj["seen"] as? NSNumber)?.intValue == 1
            n.irRate = (obj["rx"] as? NSNumber)?.intValue ?? 0
            if n.irSeen && n.irRate >= irMinRate { n.lastIR = now }
            if (obj["bat"] as? NSNumber)?.intValue == 1, let p = (obj["pct"] as? NSNumber)?.doubleValue {
                n.battery = min(100, max(0, p))
            }
        }
    }

    // MARK: Detection and reminders

    private func evaluate() {
        let now = Date()
        self.now = now
        crossedNow = [left, right].contains { n in
            n.isLive && n.lastIR.map { now.timeIntervalSince($0) < Self.irHold } == true
        }
        bouncingNow = [left, right].contains { $0.isLive && $0.bouncing }

        update(.crossed, on: crossedNow, now: now)
        update(.bouncing, on: bouncingNow, now: now)
    }

    private func update(_ habit: Habit, on: Bool, now: Date) {
        if on {
            var a = active[habit] ?? Active(start: now, lastSeen: now, reminders: 0, lastReminder: nil)
            a.lastSeen = now
            let elapsed = now.timeIntervalSince(a.start)
            let due = a.lastReminder.map { now.timeIntervalSince($0) >= repeatEvery } ?? (elapsed >= threshold)
            if due {
                a.reminders += 1
                a.lastReminder = now
                remind(habit, after: elapsed)
            }
            active[habit] = a
        } else if let a = active[habit] {
            // Legs back to normal: drop the banner at once, but keep the episode open for a short
            // grace period so a brief gap doesn't split it in two. No reminders fire while off.
            if banner?.habit == habit { banner = nil }
            guard now.timeIntervalSince(a.lastSeen) > Self.grace else { return }
            let length = a.lastSeen.timeIntervalSince(a.start)
            if length >= Self.minLogged {
                history.append(Episode(habit: habit, start: a.start, duration: length, reminded: a.reminders > 0))
                if history.count > 500 { history.removeFirst(history.count - 500) }
            }
            active[habit] = nil
        }
    }

    /// True while the habit is happening right now (not just inside the grace period).
    func isOn(_ habit: Habit) -> Bool { habit == .crossed ? crossedNow : bouncingNow }

    /// How far the current episode is toward its first reminder, 0...1.
    func progress(_ habit: Habit) -> Double {
        min(1, elapsed(habit) / threshold)
    }

    /// Length of the current episode; stops counting the moment the habit ends.
    func elapsed(_ habit: Habit) -> TimeInterval {
        guard let a = active[habit] else { return 0 }
        return (isOn(habit) ? now : a.lastSeen).timeIntervalSince(a.start)
    }

    private func remind(_ habit: Habit, after seconds: TimeInterval) {
        banner = (habit, seconds)
        alerts.buzz()
        if notificationsOn { alerts.notify(habit, after: seconds) }
        DispatchQueue.main.asyncAfter(deadline: .now() + 4) { [weak self] in
            if self?.banner?.habit == habit { self?.banner = nil }
        }
    }

    func testReminder() { remind(.crossed, after: threshold) }
    func clearHistory() { history = [] }

    // MARK: Today

    var today: [Episode] {
        let start = Calendar.current.startOfDay(for: now)
        return history.filter { $0.start >= start }.sorted { $0.start > $1.start }
    }

    func todayTotal(_ habit: Habit) -> (count: Int, seconds: TimeInterval) {
        let e = today.filter { $0.habit == habit }
        var secs = e.reduce(0) { $0 + $1.duration }
        var count = e.count
        if active[habit] != nil { secs += elapsed(habit); count += 1 }
        return (count, secs)
    }

    // MARK: Persistence

    private func save<T: Encodable>(_ value: T, _ key: String) {
        if let d = try? JSONEncoder().encode(value) { defaults.set(d, forKey: key) }
    }

    private static func load<T: Decodable>(_ type: T.Type, _ key: String) -> T? {
        guard let d = UserDefaults.standard.data(forKey: key) else { return nil }
        return try? JSONDecoder().decode(type, from: d)
    }
}
