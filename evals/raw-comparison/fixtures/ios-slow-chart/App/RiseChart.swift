import Charts
import SwiftUI

struct RiseChart: View {
    let readings: [Reading]
    @State private var picked: Date?

    var body: some View {
        VStack {
            Chart {
                ForEach(readings) { reading in
                    LineMark(x: .value("Time", reading.time), y: .value("Height", reading.height))
                        .interpolationMethod(.catmullRom)
                }
                if let picked, let near = nearest(to: picked) {
                    RuleMark(x: .value("Time", near.time))
                    PointMark(x: .value("Time", near.time), y: .value("Height", near.height))
                }
            }
            .chartXSelection(value: $picked)
            if let picked, let near = nearest(to: picked) {
                Text("\(near.height, format: .number.precision(.fractionLength(1))) mm at \(near.time, format: .dateTime.hour().minute())")
            }
            Text("Peak: \(readings.sorted { $0.height > $1.height }.first?.height ?? 0, format: .number) mm")
        }
    }

    private func nearest(to date: Date) -> Reading? {
        readings.min { abs($0.time.timeIntervalSince(date)) < abs($1.time.timeIntervalSince(date)) }
    }
}

struct Reading: Identifiable {
    let id = UUID()
    let time: Date
    let height: Double
}
