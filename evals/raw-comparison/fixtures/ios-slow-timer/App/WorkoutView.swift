import SwiftUI

struct WorkoutView: View {
    @State private var model = WorkoutModel()

    var body: some View {
        ZStack {
            TimelineView(.animation) { timeline in
                Canvas { context, size in
                    let time = timeline.date.timeIntervalSinceReferenceDate
                    for index in 0..<60 {
                        let x = size.width * (0.5 + 0.4 * sin(time + Double(index)))
                        let y = size.height * Double(index) / 60
                        context.addFilter(.blur(radius: 12))
                        context.fill(Path(ellipseIn: CGRect(x: x, y: y, width: 60, height: 60)), with: .color(.orange.opacity(0.2)))
                    }
                }
            }
            VStack {
                Text(model.remaining, format: .number.precision(.fractionLength(0))).font(.system(size: 120, weight: .bold))
                Text(model.pace)
            }
        }
        .onAppear { model.start() }
    }
}
