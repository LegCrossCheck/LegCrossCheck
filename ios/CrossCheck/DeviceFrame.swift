import SwiftUI

/// When the iPhone app runs on a Mac ("Designed for iPhone"), draw an iPhone around it,
/// like the Simulator does, so a screen capture of the window looks like a phone.
/// On a real iPhone it does nothing.
struct DeviceFrame<Content: View>: View {
    @ViewBuilder var content: Content

    // CROSSCHECK_FRAME=1 shows the frame in the Simulator too, for checking the layout.
    private let onMac = ProcessInfo.processInfo.isiOSAppOnMac
        || ProcessInfo.processInfo.environment["CROSSCHECK_FRAME"] == "1"
    private let outer: CGFloat = 60      // corner radius of the phone body
    private let bezel: CGFloat = 11      // black border between body edge and screen
    private let margin: CGFloat = 8      // room around the body for the side buttons

    var body: some View {
        if onMac { framed } else { content }
    }

    /// The phone is laid out at a real iPhone's size (393 x 852 pt screen) and then scaled to fit
    /// the window, so it keeps the right proportions and the app's layout matches a real phone.
    private let screen = CGSize(width: 393, height: 852)

    private var framed: some View {
        let body = CGSize(width: screen.width + 2 * bezel, height: screen.height + 2 * bezel)
        let total = CGSize(width: body.width + 2 * margin, height: body.height + 2 * margin)
        return GeometryReader { g in
            let scale = min(g.size.width / total.width, g.size.height / total.height)
            phone
                .frame(width: body.width, height: body.height)
                .padding(margin)
                .scaleEffect(scale)
                .frame(width: g.size.width, height: g.size.height)
        }
        .background(Color.black)
        .ignoresSafeArea()
    }

    private var phone: some View {
        ZStack {
            // Body: titanium edge with a black bezel inside it.
            RoundedRectangle(cornerRadius: outer, style: .continuous)
                .fill(LinearGradient(colors: [Color(white: 0.55), Color(white: 0.22), Color(white: 0.45)],
                                     startPoint: .topLeading, endPoint: .bottomTrailing))
            RoundedRectangle(cornerRadius: outer - 3, style: .continuous)
                .fill(Color.black)
                .padding(3)

            // Screen.
            content
                .safeAreaInset(edge: .top, spacing: 0) { Color.clear.frame(height: 50) }
                .safeAreaInset(edge: .bottom, spacing: 0) { Color.clear.frame(height: 16) }
                .overlay(alignment: .top) { StatusBar() }
                .overlay(alignment: .bottom) {
                    Capsule().fill(.white.opacity(0.75)).frame(width: 130, height: 5).padding(.bottom, 7)
                }
                .frame(width: screen.width, height: screen.height)
                .clipShape(RoundedRectangle(cornerRadius: outer - bezel, style: .continuous))
        }
        .background(alignment: .leading) { sideButtons(leading: true) }
        .background(alignment: .trailing) { sideButtons(leading: false) }
    }

    /// Volume and action buttons on the left, the side button on the right.
    private func sideButtons(leading: Bool) -> some View {
        GeometryReader { g in
            let h = g.size.height
            let button = { (y: CGFloat, len: CGFloat) in
                RoundedRectangle(cornerRadius: 2)
                    .fill(Color(white: 0.4))
                    .frame(width: 4, height: len)
                    .position(x: leading ? 0 : g.size.width, y: h * y)
            }
            if leading {
                button(0.19, 28)
                button(0.27, 52)
                button(0.35, 52)
            } else {
                button(0.30, 80)
            }
        }
    }
}

/// Time on the left, Dynamic Island in the middle, signal / Wi-Fi / battery on the right.
private struct StatusBar: View {
    var body: some View {
        TimelineView(.everyMinute) { ctx in
            HStack {
                Text(ctx.date, format: .dateTime.hour(.defaultDigits(amPM: .omitted)).minute())
                    .font(.system(size: 16, weight: .semibold))
                    .frame(maxWidth: .infinity)
                Capsule().fill(Color.black).frame(width: 118, height: 34)
                HStack(spacing: 6) {
                    Image(systemName: "cellularbars")
                    Image(systemName: "wifi")
                    Image(systemName: "battery.100")
                        .font(.system(size: 17))
                }
                .font(.system(size: 14, weight: .semibold))
                .frame(maxWidth: .infinity)
            }
            .foregroundStyle(.white)
            .padding(.top, 9)
            .padding(.horizontal, 10)
        }
    }
}
