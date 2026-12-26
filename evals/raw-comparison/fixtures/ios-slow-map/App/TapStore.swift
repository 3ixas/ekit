import CoreLocation

struct Tap: Identifiable {
    let id: Int
    let name: String
    let coordinate: CLLocationCoordinate2D
}

@Observable
final class TapStore {
    var taps: [Tap] = []
    var here = CLLocation(latitude: 51.5, longitude: -0.12)

    func distance(to tap: Tap) -> String {
        let metres = here.distance(from: CLLocation(latitude: tap.coordinate.latitude, longitude: tap.coordinate.longitude))
        return Measurement(value: metres, unit: UnitLength.meters).formatted()
    }
}
