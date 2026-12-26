import SwiftUI

struct BoardView: View {
    @Environment(\.scenePhase) private var phase
    @State private var departures: [Departure] = []
    let service: BusService

    var body: some View {
        List(departures) { departure in
            LabeledContent(departure.route, value: departure.due, format: .dateTime.hour().minute())
        }
        .onChange(of: phase) {
            if phase == .active { departures = service.current() }
        }
    }
}
