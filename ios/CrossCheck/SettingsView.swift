import SwiftUI

struct SettingsView: View {
    @Environment(AppModel.self) private var model
    @Environment(\.dismiss) private var dismiss
    @State private var confirmClear = false

    var body: some View {
        @Bindable var model = model
        NavigationStack {
            Form {
                Section {
                    Toggle(isOn: $model.demoMode) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Demo mode")
                            Text("Remind after 5 s, repeat every 15 s").font(.caption).foregroundStyle(Theme.tertiary)
                        }
                    }
                    .tint(Theme.bounce)

                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            Text("Remind after")
                            Spacer()
                            Text("\(Int(model.thresholdSeconds)) s").monospacedDigit().foregroundStyle(Theme.secondary)
                        }
                        Slider(value: $model.thresholdSeconds, in: 10...120, step: 5)
                            .tint(Theme.calm)
                    }
                    .disabled(model.demoMode)
                    .opacity(model.demoMode ? 0.4 : 1)

                    Toggle("Notifications", isOn: $model.notificationsOn).tint(Theme.calm)
                    Button("Send a test reminder") { model.testReminder() }
                } header: {
                    Text("Reminders")
                } footer: {
                    Text("Short breaks of up to 3 s don't reset the timer.")
                }

                Section {
                    Picker("Infrared link", selection: $model.irMinRate) {
                        Text("Sensitive").tag(1)
                        Text("Normal").tag(3)
                        Text("Strict").tag(6)
                    }
                    Picker("Bounce", selection: $model.bounceSensitivity) {
                        Text("Low").tag(0)
                        Text("Normal").tag(1)
                        Text("High").tag(2)
                    }
                } header: {
                    Text("Detection")
                } footer: {
                    Text("Crossed: the two ankles see each other's infrared at least \(model.irMinRate) pulses per second. Bouncing: strong rhythmic motion between 2.5 and 9 Hz on either ankle.")
                }

                Section("Sensors") {
                    ForEach(Side.allCases) { side in
                        SensorRow(node: model.node(side))
                    }
                }

                Section {
                    Toggle("Simulated sensors", isOn: $model.simulated).tint(Theme.bounce)
                } header: {
                    Text("Developer")
                } footer: {
                    Text("Fake data for testing the screens without the hardware. Turn it off before recording the demo.")
                }

                Section {
                    Button("Clear history", role: .destructive) { confirmClear = true }
                } footer: {
                    Text("CrossCheck · CS 437 · Yuhao Cheng, Tong Li, Kaijia Chen")
                        .frame(maxWidth: .infinity)
                        .padding(.top, 16)
                }
            }
            .scrollContentBackground(.hidden)
            .background(AppBackground(glow: Theme.calm.opacity(0.4)))
            .navigationTitle("Settings")
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") { dismiss() }.fontWeight(.semibold)
                }
            }
            .confirmationDialog("Clear all logged episodes?", isPresented: $confirmClear, titleVisibility: .visible) {
                Button("Clear history", role: .destructive) { model.clearHistory() }
            }
        }
        .preferredColorScheme(.dark)
    }
}

private struct SensorRow: View {
    let node: NodeLive

    var body: some View {
        let live = node.isLive
        HStack(spacing: 12) {
            Circle()
                .fill(live ? Theme.calm : (node.connected ? Theme.crossed : Theme.waiting))
                .frame(width: 9, height: 9)
            VStack(alignment: .leading, spacing: 2) {
                Text("\(node.side.title) · \(node.side.deviceName)")
                Text(detail).font(.caption).foregroundStyle(Theme.tertiary).monospacedDigit()
            }
        }
    }

    private var detail: String {
        guard node.isLive else { return node.connected ? "Connected, waiting for data" : "Not connected" }
        var parts = ["IMU \(node.samplesPerSecond) Hz", "IR \(node.irRate)/s"]
        if let b = node.battery { parts.append("Battery \(Int(b.rounded()))%") }
        return parts.joined(separator: " · ")
    }
}
