import SwiftUI

struct HiveView: View {
    let inspections: [Inspection]

    var body: some View {
        List(inspections) { inspection in
            VStack(alignment: .leading) {
                Text(inspection.summary)
                Text(day(inspection.date)).font(.caption)
            }
        }
    }

    private func day(_ date: Date) -> String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        return formatter.string(from: date)
    }
}
