import SwiftData
import SwiftUI

struct NewFiringSheet: View {
    @Environment(\.modelContext) private var context
    @Environment(\.dismiss) private var dismiss
    @Query private var firings: [Firing]
    @State private var cone = "6"
    @State private var photos: [UIImage] = []

    var body: some View {
        NavigationStack {
            Form { TextField("Cone", text: $cone) }
                .toolbar {
                    ToolbarItem(placement: .confirmationAction) { Button("Save", action: save) }
                }
        }
    }

    private func save() {
        let firing = Firing(cone: cone, date: .now)
        firing.photos = photos.compactMap { $0.pngData() }
        context.insert(firing)
        for (index, one) in firings.sorted(by: { $0.date < $1.date }).enumerated() { one.number = index + 1 }
        try? context.save()
        Backup.write(firings)
        dismiss()
    }
}
