import MapKit
import SwiftUI

struct TapMap: View {
    @State private var camera: MapCameraPosition = .automatic
    @State private var region: MKCoordinateRegion?
    let store: TapStore

    var body: some View {
        Map(position: $camera) {
            ForEach(store.taps) { tap in
                Annotation(tap.name, coordinate: tap.coordinate) {
                    TapPin(tap: tap, distance: store.distance(to: tap))
                }
            }
        }
        .onMapCameraChange(frequency: .continuous) { region = $0.region }
        .overlay(alignment: .bottom) {
            Text("\(store.taps.filter { inside($0) }.count) taps here").padding().background(.regularMaterial)
        }
    }

    private func inside(_ tap: Tap) -> Bool {
        guard let region else { return false }
        return abs(tap.coordinate.latitude - region.center.latitude) < region.span.latitudeDelta / 2
            && abs(tap.coordinate.longitude - region.center.longitude) < region.span.longitudeDelta / 2
    }
}

struct TapPin: View {
    let tap: Tap
    let distance: String

    var body: some View {
        VStack(spacing: 2) {
            Image(systemName: "drop.fill").padding(6).background(.blue.gradient, in: .circle).shadow(radius: 4)
            Text(distance).font(.caption2)
        }
    }
}
