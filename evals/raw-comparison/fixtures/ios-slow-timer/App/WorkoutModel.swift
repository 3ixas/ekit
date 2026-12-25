import CoreLocation
import SwiftUI

@Observable
final class WorkoutModel {
    var remaining = 45.0
    var pace = ""
    private let location = CLLocationManager()
    private var timer: Timer?

    func start() {
        location.desiredAccuracy = kCLLocationAccuracyBestForNavigation
        location.startUpdatingLocation()
        UIApplication.shared.isIdleTimerDisabled = true
        timer = Timer.scheduledTimer(withTimeInterval: 0.01, repeats: true) { [self] _ in
            remaining = remaining <= 0 ? 45 : remaining - 0.01
            pace = location.location.map { "\(($0.speed * 3.6).formatted()) km/h" } ?? ""
        }
    }
}
