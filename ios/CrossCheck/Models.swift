import Foundation

/// Which ankle a node is worn on. Node A (Case A) is the left ankle, Node B the right.
enum Side: String, Codable, CaseIterable, Identifiable {
    case left = "A"
    case right = "B"

    var id: String { rawValue }
    var title: String { self == .left ? "Left ankle" : "Right ankle" }
    var letter: String { self == .left ? "L" : "R" }
    var deviceName: String { "CrossCheck-\(rawValue)" }
}

/// The two habits CrossCheck watches for.
enum Habit: String, Codable, CaseIterable, Identifiable {
    case crossed
    case bouncing

    var id: String { rawValue }
    var title: String { self == .crossed ? "Legs crossed" : "Bouncing" }
    var symbol: String { self == .crossed ? "arrow.triangle.swap" : "waveform.path" }

    func alertTitle(after seconds: TimeInterval) -> String {
        switch self {
        case .crossed:  return "Legs crossed for \(Format.duration(seconds))"
        case .bouncing: return "Leg bouncing for \(Format.duration(seconds))"
        }
    }

    var alertBody: String {
        switch self {
        case .crossed:  return "Time to uncross and put both feet down."
        case .bouncing: return "Take a breath and let your leg rest."
        }
    }
}

/// A 3-axis vector (accelerometer units don't matter once normalised).
struct Vec3: Codable, Equatable {
    var x: Double, y: Double, z: Double

    init(_ x: Double, _ y: Double, _ z: Double) { self.x = x; self.y = y; self.z = z }

    var length: Double { (x * x + y * y + z * z).squareRoot() }
    var normalized: Vec3 {
        let l = length
        return l > 0 ? Vec3(x / l, y / l, z / l) : self
    }
    func dot(_ o: Vec3) -> Double { x * o.x + y * o.y + z * o.z }

    /// Angle between two directions, in degrees.
    func angle(to o: Vec3) -> Double {
        let c = normalized.dot(o.normalized)
        return acos(max(-1, min(1, c))) * 180 / .pi
    }
}

/// One stretch of time spent crossed or bouncing.
struct Episode: Codable, Identifiable {
    var id = UUID()
    var habit: Habit
    var start: Date
    var duration: TimeInterval
    var reminded: Bool
}

enum Format {
    static func duration(_ s: TimeInterval) -> String {
        let t = Int(s.rounded())
        if t < 60 { return "\(t) s" }
        if t < 3600 { return t % 60 == 0 ? "\(t / 60) min" : "\(t / 60) min \(t % 60) s" }
        return "\(t / 3600) h \((t % 3600) / 60) min"
    }

    static func clock(_ s: TimeInterval) -> String {
        let t = max(0, Int(s))
        return String(format: "%d:%02d", t / 60, t % 60)
    }
}
