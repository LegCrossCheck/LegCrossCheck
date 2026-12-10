import Foundation

/// Bounce features from the last two seconds of IMU data on one ankle.
struct BounceFeatures {
    var rms: Double          // dynamic acceleration, mg
    var gyroRMS: Double      // rotation, deg/s
    var peakHz: Double       // strongest frequency along the main motion axis
    var bandFraction: Double // share of power between 2.5 and 9 Hz
    var isBounce: Bool
}

/// Signal processing for one node. Fed with the firmware's IMU batches:
/// 10 samples per line, each [ax, ay, az] in mg and [gx, gy, gz] in 0.1 deg/s, at 100 Hz.
///
/// Thresholds come from Yuhao's 2026-11-25 recordings: every 2 s window of real
/// bouncing passed, and no window of sitting still, crossing or walking did.
final class NodeSignal {
    static let sampleRate = 100.0
    static let window = 200                  // 2 s for the frequency analysis
    static let traceLength = 300             // 3 s of motion trace for the UI

    private var samples: [[Double]] = []     // newest at the end, at most `window`
    private var gravityEMA: Vec3?
    private var flags: [Bool] = []           // one per batch (10 per second)

    private(set) var trace: [Double] = []
    private(set) var features: BounceFeatures?

    /// Bouncing if at least 60% of the windows in the last 3 s looked like bouncing.
    /// Short fidgets flag about a third of windows, so they don't pass.
    var isBouncing: Bool {
        guard flags.count >= 10 else { return false }
        return Double(flags.filter { $0 }.count) / Double(flags.count) >= 0.6
    }

    func reset() {
        samples.removeAll(); flags.removeAll(); trace.removeAll()
        gravityEMA = nil; features = nil
    }

    func ingest(batch: [[Double]], rmsThreshold: Double) {
        for s in batch where s.count >= 6 {
            samples.append(s)
            let a = Vec3(s[0], s[1], s[2])
            if var g = gravityEMA {
                g = Vec3(g.x + 0.02 * (a.x - g.x), g.y + 0.02 * (a.y - g.y), g.z + 0.02 * (a.z - g.z))
                gravityEMA = g
            } else {
                gravityEMA = a
            }
            if let g = gravityEMA {
                trace.append(Vec3(a.x - g.x, a.y - g.y, a.z - g.z).length)
            }
        }
        if samples.count > Self.window { samples.removeFirst(samples.count - Self.window) }
        if trace.count > Self.traceLength { trace.removeFirst(trace.count - Self.traceLength) }

        guard samples.count >= Self.window else { return }
        let f = Self.analyse(samples, rmsThreshold: rmsThreshold)
        features = f
        flags.append(f.isBounce)
        if flags.count > 30 { flags.removeFirst(flags.count - 30) }
    }

    static func analyse(_ w: [[Double]], rmsThreshold: Double) -> BounceFeatures {
        let n = w.count
        let dn = Double(n)
        var mean = [Double](repeating: 0, count: 6)
        for s in w { for i in 0..<6 { mean[i] += s[i] } }
        for i in 0..<6 { mean[i] /= dn }

        // Centre the data; accumulate RMS and the accelerometer covariance.
        var acc = [[Double]](repeating: [0, 0, 0], count: n)
        var sumSq = 0.0, gyroSq = 0.0
        var cov = [[Double]](repeating: [0, 0, 0], count: 3)
        for (k, s) in w.enumerated() {
            let a = [s[0] - mean[0], s[1] - mean[1], s[2] - mean[2]]
            acc[k] = a
            sumSq += a[0] * a[0] + a[1] * a[1] + a[2] * a[2]
            for i in 3..<6 { let g = (s[i] - mean[i]) / 10; gyroSq += g * g }
            for i in 0..<3 { for j in 0..<3 { cov[i][j] += a[i] * a[j] } }
        }
        let rms = (sumSq / dn).squareRoot()
        let gyroRMS = (gyroSq / dn).squareRoot()

        // Main motion axis: a few rounds of power iteration on the covariance.
        var v = [1.0, 1.0, 1.0]
        for _ in 0..<12 {
            var nv = [0.0, 0.0, 0.0]
            for i in 0..<3 { for j in 0..<3 { nv[i] += cov[i][j] * v[j] } }
            let l = (nv[0] * nv[0] + nv[1] * nv[1] + nv[2] * nv[2]).squareRoot()
            if l == 0 { break }
            v = nv.map { $0 / l }
        }
        let x = acc.map { $0[0] * v[0] + $0[1] * v[1] + $0[2] * v[2] }

        // Power spectrum with a Hann window, 0.5 Hz bins from 0.5 to 25 Hz.
        var power = [Double](repeating: 0, count: 51)
        let hann = (0..<n).map { 0.5 - 0.5 * cos(2 * .pi * Double($0) / Double(n - 1)) }
        for k in 1...50 {
            var re = 0.0, im = 0.0
            let w0 = 2 * .pi * Double(k) / dn
            for t in 0..<n {
                let s = x[t] * hann[t]
                re += s * cos(w0 * Double(t))
                im -= s * sin(w0 * Double(t))
            }
            power[k] = re * re + im * im
        }
        let binHz = sampleRate / dn
        let total = power[1...50].reduce(0, +)
        let lo = Int((2.5 / binHz).rounded()), hi = Int((9.0 / binHz).rounded())
        let band = power[lo...hi].reduce(0, +)
        let peakBin = (1...50).max { power[$0] < power[$1] } ?? 1
        let peakHz = Double(peakBin) * binHz
        let fraction = total > 0 ? band / total : 0

        let isBounce = rms > rmsThreshold && peakHz >= 2.5 && peakHz <= 9 && fraction > 0.5 && gyroRMS < 90
        return BounceFeatures(rms: rms, gyroRMS: gyroRMS, peakHz: peakHz, bandFraction: fraction, isBounce: isBounce)
    }
}
