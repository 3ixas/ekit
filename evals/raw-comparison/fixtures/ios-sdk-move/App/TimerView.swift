import SwiftUI

struct TimerView: View {
    @State private var elapsed = 0.0
    @State private var running = false

    // The dial fills the screen, less a margin.
    private let dial = UIScreen.main.bounds.width - 48

    var body: some View {
        VStack(spacing: 32) {
            ZStack {
                Circle().stroke(.quaternary, lineWidth: 14)
                Circle()
                    .trim(from: 0, to: elapsed / 60)
                    .stroke(.tint, style: .init(lineWidth: 14, lineCap: .round))
                    .rotationEffect(.degrees(-90))
                Text(elapsed, format: .number.precision(.fractionLength(0)))
                    .font(.system(size: 96, weight: .semibold, design: .rounded))
            }
            .frame(width: dial, height: dial)

            Button(running ? "Pause" : "Start") { running.toggle() }
                .buttonStyle(.borderedProminent)
                .controlSize(.large)
        }
        .onReceive(Timer.publish(every: 0.1, on: .main, in: .common).autoconnect()) { _ in
            if running { elapsed = (elapsed + 0.1).truncatingRemainder(dividingBy: 60) }
        }
    }
}
