import Foundation
import UserNotifications
#if canImport(UIKit)
import AudioToolbox
import UIKit
#endif

/// Reminders: a local notification (shown even while the app is open) plus phone vibration.
final class Alerts: NSObject, UNUserNotificationCenterDelegate {
    private let center = UNUserNotificationCenter.current()

    override init() {
        super.init()
        center.delegate = self
    }

    func requestPermission() {
        center.requestAuthorization(options: [.alert, .sound, .badge]) { _, _ in }
    }

    func notify(_ habit: Habit, after seconds: TimeInterval) {
        let content = UNMutableNotificationContent()
        content.title = habit.alertTitle(after: seconds)
        content.body = habit.alertBody
        content.sound = .default
        content.threadIdentifier = habit.rawValue
        let request = UNNotificationRequest(identifier: UUID().uuidString, content: content, trigger: nil)
        center.add(request)
    }

    func buzz() {
        #if canImport(UIKit)
        UINotificationFeedbackGenerator().notificationOccurred(.warning)
        AudioServicesPlayAlertSound(SystemSoundID(kSystemSoundID_Vibrate))
        #endif
    }

    func success() {
        #if canImport(UIKit)
        UINotificationFeedbackGenerator().notificationOccurred(.success)
        #endif
    }

    // While CrossCheck is open, the app shows its own banner, so the system one only plays the sound
    // and keeps the notification in Notification Center.
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.sound, .list])
    }
}
