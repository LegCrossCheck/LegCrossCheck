import CoreBluetooth
import SwiftUI

// MARK: - What the big ring shows

enum Mood: Equatable {
    case waiting, calm, habit(Habit), both

    var color: Color {
        switch self {
        case .waiting: return Theme.waiting
        case .calm: return Theme.calm
        case .habit(let h): return Theme.color(h)
        case .both: return Theme.crossed
        }
    }
}

extension AppModel {
    var mood: Mood {
        if !(left.isLive || right.isLive) { return .waiting }
        let c = crossedNow, b = bouncingNow
        if c && b { return .both }
        if c { return .habit(.crossed) }
        if b { return .habit(.bouncing) }
        return .calm
    }

    /// The habit that is closest to (or past) its reminder.
    var leadingHabit: Habit? {
        let on = Habit.allCases.filter { isOn($0) }
        return on.max { elapsed($0) < elapsed($1) }
    }
}

// MARK: - Main screen

struct ContentView: View {
    @Environment(AppModel.self) private var model
    @State private var showSettings = false

    var body: some View {
        ZStack(alignment: .top) {
            AppBackground(glow: model.mood.color)
                .animation(.easeInOut(duration: 0.8), value: model.mood)

            ScrollView(showsIndicators: false) {
                VStack(spacing: 14) {
                    Header(showSettings: $showSettings)
                    if model.bluetoothState == .poweredOff && !model.simulated {
                        NoticeCard(symbol: "antenna.radiowaves.left.and.right.slash",
                                   title: "Bluetooth is off",
                                   text: "Turn on Bluetooth in Control Center to connect to your ankle sensors.")
                    } else if model.bluetoothState == .unauthorized && !model.simulated {
                        NoticeCard(symbol: "lock.fill", title: "Bluetooth access needed",
                                   text: "Allow CrossCheck to use Bluetooth in Settings › Privacy & Security › Bluetooth.")
                    }
                    if model.simulated { SimControl() }
                    StatusCard()
                    HStack(spacing: 12) {
                        AnkleCard(node: model.left)
                        AnkleCard(node: model.right)
                    }
                    TodayCard()
                    RecentCard()
                }
                .padding(.horizontal, 18)
                .padding(.bottom, 32)
            }

            if let b = model.banner {
                ReminderBanner(habit: b.habit, seconds: b.seconds)
                    .padding(.horizontal, 14)
                    .padding(.top, 4)
                    .transition(.move(edge: .top).combined(with: .opacity))
                    .zIndex(1)
            }
        }
        .animation(.spring(response: 0.45, dampingFraction: 0.82), value: model.banner?.habit)
        .sheet(isPresented: $showSettings) {
            SettingsView()
                .environment(model)
        }
    }
}

// MARK: - Header

private struct Header: View {
    @Environment(AppModel.self) private var model
    @Binding var showSettings: Bool

    var body: some View {
        HStack(alignment: .center) {
            VStack(alignment: .leading, spacing: 2) {
                Text(model.now, format: .dateTime.weekday(.wide).month(.abbreviated).day())
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(Theme.tertiary)
                    .textCase(.uppercase)
                Text("CrossCheck")
                    .font(Theme.rounded(32, .bold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.7)
            }
            Spacer()
            ConnectionPill(count: model.connectedCount, simulated: model.simulated)
            Button { showSettings = true } label: {
                Image(systemName: "slider.horizontal.3")
                    .font(.system(size: 16, weight: .semibold))
                    .frame(width: 40, height: 40)
                    .background(Circle().fill(Theme.card))
                    .overlay(Circle().strokeBorder(Theme.stroke))
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Settings")
        }
        .padding(.top, 8)
    }
}

private struct ConnectionPill: View {
    let count: Int
    let simulated: Bool

    var body: some View {
        let color = count == 2 ? Theme.calm : (count == 1 ? Theme.crossed : Theme.waiting)
        HStack(spacing: 6) {
            Circle().fill(color).frame(width: 7, height: 7)
                .shadow(color: color, radius: 4)
            Text(simulated ? "Simulated" : "\(count)/2 sensors")
                .font(.footnote.weight(.semibold))
                .monospacedDigit()
        }
        .padding(.horizontal, 12)
        .frame(height: 40)
        .background(Capsule().fill(Theme.card))
        .overlay(Capsule().strokeBorder(Theme.stroke))
    }
}

// MARK: - Big status ring

private struct StatusCard: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        let mood = model.mood
        let color = mood.color
        let habit = model.leadingHabit
        let progress: Double = {
            switch mood {
            case .waiting: return 0
            case .calm: return 1
            default: return habit.map { model.progress($0) } ?? 0
            }
        }()

        Card(padding: 22, tint: color) {
            VStack(spacing: 20) {
                ZStack {
                    Circle()
                        .stroke(Color.white.opacity(0.06), lineWidth: 18)
                    Circle()
                        .trim(from: 0, to: progress)
                        .stroke(color, style: StrokeStyle(lineWidth: 18, lineCap: .round))
                        .rotationEffect(.degrees(-90))
                        .shadow(color: color.opacity(0.55), radius: 14)
                        .opacity(mood == .calm ? 0.55 : 1)
                    Circle()
                        .fill(RadialGradient(colors: [color.opacity(0.22), .clear], center: .center,
                                             startRadius: 4, endRadius: 100))
                        .padding(26)

                    VStack(spacing: 6) {
                        Image(systemName: symbol(mood))
                            .font(.system(size: 32, weight: .semibold))
                            .foregroundStyle(color)
                            .symbolEffect(.pulse, options: .repeating, isActive: mood != .calm && mood != .waiting)
                            .contentTransition(.symbolEffect(.replace))
                        Text(title(mood))
                            .font(Theme.rounded(25, .bold))
                            .multilineTextAlignment(.center)
                            .contentTransition(.opacity)
                        Text(subtitle(mood, habit))
                            .font(.subheadline.weight(.medium))
                            .monospacedDigit()
                            .foregroundStyle(Theme.secondary)
                            .multilineTextAlignment(.center)
                    }
                    .padding(.horizontal, 34)
                }
                .frame(width: 236, height: 236)
                .animation(.easeInOut(duration: 0.35), value: progress)
                .animation(.easeInOut(duration: 0.35), value: mood)
                .frame(maxWidth: .infinity)

                HStack(spacing: 8) {
                    Chip(text: irText, symbol: "dot.radiowaves.left.and.right",
                         color: model.crossedNow ? Theme.crossed : Theme.secondary)
                    Chip(text: model.demoMode ? "Demo · 5 s" : "Remind after \(Int(model.thresholdSeconds)) s",
                         symbol: model.demoMode ? "bolt.fill" : "bell.fill",
                         color: model.demoMode ? Theme.bounce : Theme.secondary)
                }
            }
        }
    }

    private var irText: String {
        let rate = max(model.left.isLive ? model.left.irRate : 0, model.right.isLive ? model.right.irRate : 0)
        return model.crossedNow ? "IR linked · \(rate)/s" : "No IR link"
    }

    private func symbol(_ m: Mood) -> String {
        switch m {
        case .waiting: return "antenna.radiowaves.left.and.right"
        case .calm: return "checkmark.seal.fill"
        case .habit(let h): return h.symbol
        case .both: return "exclamationmark.2"
        }
    }

    private func title(_ m: Mood) -> String {
        switch m {
        case .waiting: return "Looking for sensors"
        case .calm: return "All good"
        case .habit(let h): return h.title
        case .both: return "Crossed & bouncing"
        }
    }

    private func subtitle(_ m: Mood, _ habit: Habit?) -> String {
        switch m {
        case .waiting:
            return "Turn on both ankle nodes"
        case .calm:
            return "Feet down, legs relaxed"
        default:
            guard let h = habit else { return "" }
            let e = model.elapsed(h)
            if model.active[h]?.reminders ?? 0 > 0 { return "\(Format.clock(e)) · reminded" }
            return "\(Format.clock(e)) of \(Format.clock(model.threshold))"
        }
    }
}

// MARK: - Ankle cards

private struct AnkleCard: View {
    @Environment(AppModel.self) private var model
    let node: NodeLive

    var body: some View {
        let live = node.isLive
        let color: Color = node.bouncing ? Theme.bounce
            : (live && node.irSeen && node.irRate >= model.irMinRate ? Theme.crossed : (live ? Theme.calm : Theme.waiting))

        Card(padding: 14) {
            VStack(alignment: .leading, spacing: 12) {
                HStack(spacing: 9) {
                    Text(node.side.letter)
                        .font(Theme.rounded(15, .bold))
                        .frame(width: 30, height: 30)
                        .background(Circle().fill(color.opacity(0.18)))
                        .foregroundStyle(color)
                    VStack(alignment: .leading, spacing: 1) {
                        Text(node.side.title).font(.subheadline.weight(.semibold))
                        Text(status).font(.caption2).foregroundStyle(Theme.tertiary)
                    }
                    Spacer(minLength: 0)
                }

                Sparkline(values: node.trace, color: color)
                    .frame(height: 52)
                    .opacity(live ? 1 : 0.3)

                HStack {
                    Label(irLabel, systemImage: "dot.radiowaves.left.and.right")
                    Spacer(minLength: 4)
                    BatteryLabel(percent: live ? node.battery : nil)
                }
                .font(.caption2.weight(.semibold))
                .foregroundStyle(Theme.secondary)
                .labelStyle(CompactLabel())

                Text(motion)
                    .font(.caption.weight(.semibold))
                    .monospacedDigit()
                    .foregroundStyle(node.bouncing ? Theme.bounce : Theme.secondary)
            }
        }
    }

    private var status: String {
        if node.isLive { return node.side.deviceName }
        return node.connected ? "Connected, no data" : "Searching…"
    }

    private var irLabel: String {
        guard node.isLive else { return "—" }
        return node.irSeen ? "\(node.irRate)/s" : "No IR"
    }

    private var motion: String {
        guard node.isLive, let f = node.features else { return node.isLive ? "Warming up…" : "Offline" }
        if node.bouncing { return String(format: "Bouncing · %.1f Hz", f.peakHz) }
        if f.rms > 60 { return "Moving" }
        return "Still"
    }
}

private struct CompactLabel: LabelStyle {
    func makeBody(configuration: Configuration) -> some View {
        HStack(spacing: 4) { configuration.icon; configuration.title }
    }
}

private struct BatteryLabel: View {
    let percent: Double?

    var body: some View {
        if let p = percent {
            let symbol = p > 85 ? "battery.100" : p > 60 ? "battery.75" : p > 35 ? "battery.50" : p > 12 ? "battery.25" : "battery.0"
            HStack(spacing: 4) {
                Image(systemName: symbol)
                Text("\(Int(p.rounded()))%").monospacedDigit()
            }
            .foregroundStyle(p <= 12 ? Theme.crossed : Theme.secondary)
        } else {
            Image(systemName: "battery.0").foregroundStyle(Theme.tertiary)
        }
    }
}

/// Motion trace: how far each sample is from the slow-moving gravity estimate.
private struct Sparkline: View {
    let values: [Double]
    let color: Color

    var body: some View {
        Canvas { ctx, size in
            let mid = size.height - 2
            var base = Path()
            base.move(to: CGPoint(x: 0, y: mid))
            base.addLine(to: CGPoint(x: size.width, y: mid))
            ctx.stroke(base, with: .color(.white.opacity(0.08)), lineWidth: 1)

            guard values.count > 2 else { return }
            let step = max(1, values.count / 120)
            let pts = stride(from: 0, to: values.count, by: step).map { values[$0] }
            let top = max(250, pts.max() ?? 0)          // fixed floor so a still leg looks flat
            let n = NodeSignal.traceLength / step
            let dx = size.width / CGFloat(max(1, n - 1))
            let x0 = size.width - dx * CGFloat(pts.count - 1)

            var line = Path()
            for (i, v) in pts.enumerated() {
                let p = CGPoint(x: x0 + CGFloat(i) * dx, y: mid - CGFloat(v / top) * (size.height - 6))
                if i == 0 { line.move(to: p) } else { line.addLine(to: p) }
            }
            var fill = line
            fill.addLine(to: CGPoint(x: size.width, y: mid))
            fill.addLine(to: CGPoint(x: x0, y: mid))
            fill.closeSubpath()
            ctx.fill(fill, with: .linearGradient(Gradient(colors: [color.opacity(0.35), color.opacity(0)]),
                                                 startPoint: .zero, endPoint: CGPoint(x: 0, y: size.height)))
            ctx.stroke(line, with: .color(color), style: StrokeStyle(lineWidth: 1.6, lineCap: .round, lineJoin: .round))
        }
    }
}

// MARK: - Today

private struct TodayCard: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        Card {
            VStack(alignment: .leading, spacing: 14) {
                SectionTitle(text: "Today")
                HStack(spacing: 12) {
                    ForEach(Habit.allCases) { h in
                        let t = model.todayTotal(h)
                        VStack(alignment: .leading, spacing: 8) {
                            HStack(spacing: 6) {
                                Image(systemName: h.symbol).font(.system(size: 12, weight: .bold))
                                Text(h.title).font(.caption.weight(.semibold))
                            }
                            .foregroundStyle(Theme.color(h))
                            HStack(alignment: .firstTextBaseline, spacing: 4) {
                                Text("\(t.count)")
                                    .font(Theme.rounded(30, .bold))
                                    .monospacedDigit()
                                    .contentTransition(.numericText())
                                Text(t.count == 1 ? "time" : "times")
                                    .font(.footnote.weight(.medium))
                                    .foregroundStyle(Theme.secondary)
                            }
                            Text(t.seconds > 0 ? Format.duration(t.seconds) + " total" : "None yet")
                                .font(.caption)
                                .monospacedDigit()
                                .foregroundStyle(Theme.tertiary)
                        }
                        .padding(14)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(RoundedRectangle(cornerRadius: 18, style: .continuous)
                            .fill(Theme.color(h).opacity(0.08)))
                    }
                }
            }
        }
    }
}

// MARK: - Recent episodes

private struct RecentCard: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        let items = Array(model.today.prefix(8))
        Card {
            VStack(alignment: .leading, spacing: 12) {
                SectionTitle(text: "Recent", trailing: items.isEmpty ? nil : "Last \(items.count)")
                if items.isEmpty {
                    HStack(spacing: 10) {
                        Image(systemName: "leaf.fill").foregroundStyle(Theme.calm)
                        Text("Nothing logged today. Nice sitting!")
                            .font(.subheadline)
                            .foregroundStyle(Theme.secondary)
                    }
                    .padding(.vertical, 6)
                } else {
                    VStack(spacing: 0) {
                        ForEach(Array(items.enumerated()), id: \.element.id) { i, e in
                            EpisodeRow(episode: e)
                            if i < items.count - 1 {
                                Divider().overlay(Theme.stroke).padding(.leading, 46)
                            }
                        }
                    }
                }
            }
        }
    }
}

private struct EpisodeRow: View {
    let episode: Episode

    var body: some View {
        let c = Theme.color(episode.habit)
        HStack(spacing: 12) {
            Image(systemName: episode.habit.symbol)
                .font(.system(size: 13, weight: .bold))
                .foregroundStyle(c)
                .frame(width: 34, height: 34)
                .background(Circle().fill(c.opacity(0.15)))
            VStack(alignment: .leading, spacing: 2) {
                Text(episode.habit.title).font(.subheadline.weight(.semibold))
                Text(episode.start, format: .dateTime.hour().minute())
                    .font(.caption)
                    .foregroundStyle(Theme.tertiary)
            }
            Spacer()
            if episode.reminded {
                Image(systemName: "bell.fill").font(.caption2).foregroundStyle(Theme.tertiary)
            }
            Text(Format.duration(episode.duration))
                .font(.subheadline.weight(.medium))
                .monospacedDigit()
                .foregroundStyle(Theme.secondary)
        }
        .padding(.vertical, 8)
    }
}

// MARK: - Reminder banner and notices

private struct ReminderBanner: View {
    let habit: Habit
    let seconds: TimeInterval

    var body: some View {
        let c = Theme.color(habit)
        HStack(spacing: 14) {
            Image(systemName: "bell.badge.fill")
                .font(.system(size: 20, weight: .semibold))
                .symbolEffect(.bounce, options: .repeat(2), value: seconds)
                .foregroundStyle(c)
                .frame(width: 46, height: 46)
                .background(Circle().fill(c.opacity(0.18)))
            VStack(alignment: .leading, spacing: 3) {
                Text(habit.alertTitle(after: seconds)).font(.subheadline.weight(.bold))
                Text(habit.alertBody).font(.footnote).foregroundStyle(Theme.secondary)
            }
            Spacer(minLength: 0)
        }
        .padding(14)
        .background {
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .fill(.ultraThinMaterial)
                .overlay(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(c.opacity(0.10)))
                .overlay(RoundedRectangle(cornerRadius: 24, style: .continuous).strokeBorder(c.opacity(0.35)))
                .shadow(color: c.opacity(0.35), radius: 24, y: 8)
        }
    }
}

private struct NoticeCard: View {
    let symbol: String
    let title: String
    let text: String

    var body: some View {
        Card(padding: 16, tint: Theme.crossed) {
            HStack(alignment: .top, spacing: 12) {
                Image(systemName: symbol).font(.title3).foregroundStyle(Theme.crossed)
                VStack(alignment: .leading, spacing: 3) {
                    Text(title).font(.subheadline.weight(.semibold))
                    Text(text).font(.footnote).foregroundStyle(Theme.secondary)
                }
            }
        }
    }
}

private struct SimControl: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        @Bindable var model = model
        Card(padding: 14, tint: Theme.bounce) {
            VStack(alignment: .leading, spacing: 10) {
                Label("Simulated data, not real sensors", systemImage: "testtube.2")
                    .font(.footnote.weight(.semibold))
                    .foregroundStyle(Theme.bounce)
                Picker("Scenario", selection: $model.simScenario) {
                    ForEach(SimScenario.allCases) { Text($0.rawValue).tag($0) }
                }
                .pickerStyle(.segmented)
            }
        }
    }
}
