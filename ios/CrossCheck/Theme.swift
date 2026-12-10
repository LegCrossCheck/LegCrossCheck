import SwiftUI

enum Theme {
    static let bgTop = Color(red: 0.06, green: 0.08, blue: 0.14)
    static let bgBottom = Color(red: 0.01, green: 0.015, blue: 0.035)
    static let card = Color.white.opacity(0.055)
    static let stroke = Color.white.opacity(0.08)
    static let secondary = Color.white.opacity(0.58)
    static let tertiary = Color.white.opacity(0.35)

    static let calm = Color(red: 0.30, green: 0.88, blue: 0.76)
    static let crossed = Color(red: 1.00, green: 0.63, blue: 0.27)
    static let bounce = Color(red: 0.68, green: 0.55, blue: 1.00)
    static let waiting = Color(red: 0.55, green: 0.60, blue: 0.70)

    static func color(_ habit: Habit) -> Color { habit == .crossed ? crossed : bounce }

    static func rounded(_ size: CGFloat, _ weight: Font.Weight = .regular) -> Font {
        .system(size: size, weight: weight, design: .rounded)
    }
}

/// A frosted card used for every block on the main screen.
struct Card<Content: View>: View {
    var padding: CGFloat = 18
    var tint: Color? = nil
    @ViewBuilder var content: Content

    var body: some View {
        content
            .padding(padding)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background {
                RoundedRectangle(cornerRadius: 26, style: .continuous)
                    .fill(Theme.card)
                    .overlay {
                        if let tint {
                            RoundedRectangle(cornerRadius: 26, style: .continuous)
                                .fill(LinearGradient(colors: [tint.opacity(0.16), .clear],
                                                     startPoint: .topLeading, endPoint: .bottomTrailing))
                        }
                    }
                    .overlay {
                        RoundedRectangle(cornerRadius: 26, style: .continuous)
                            .strokeBorder(Theme.stroke, lineWidth: 1)
                    }
            }
    }
}

struct SectionTitle: View {
    let text: String
    var trailing: String? = nil

    var body: some View {
        HStack {
            Text(text).font(Theme.rounded(17, .semibold))
            Spacer()
            if let trailing {
                Text(trailing).font(.caption).foregroundStyle(Theme.tertiary)
            }
        }
    }
}

/// Small capsule label with an icon.
struct Chip: View {
    let text: String
    let symbol: String
    var color: Color = Theme.secondary

    var body: some View {
        HStack(spacing: 6) {
            Image(systemName: symbol).font(.system(size: 11, weight: .bold))
            Text(text).font(.footnote.weight(.medium)).monospacedDigit()
        }
        .foregroundStyle(color)
        .padding(.horizontal, 11)
        .padding(.vertical, 7)
        .background(Capsule().fill(color.opacity(0.12)))
        .overlay(Capsule().strokeBorder(color.opacity(0.18), lineWidth: 1))
    }
}

struct AppBackground: View {
    var glow: Color

    var body: some View {
        ZStack {
            LinearGradient(colors: [Theme.bgTop, Theme.bgBottom], startPoint: .top, endPoint: .bottom)
            RadialGradient(colors: [glow.opacity(0.28), .clear], center: .init(x: 0.5, y: 0.22),
                           startRadius: 10, endRadius: 360)
        }
        .ignoresSafeArea()
    }
}
