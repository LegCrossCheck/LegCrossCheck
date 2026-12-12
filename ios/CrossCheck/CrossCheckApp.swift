import SwiftUI

@main
struct CrossCheckApp: App {
    @State private var model = AppModel()

    var body: some Scene {
        WindowGroup {
            DeviceFrame { ContentView() }
                .environment(model)
                .preferredColorScheme(.dark)
        }
    }
}
