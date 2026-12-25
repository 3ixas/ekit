import SwiftData
import SwiftUI

struct BedListView: View {
    @Query(sort: \Bed.name) private var beds: [Bed]
    @Environment(\.modelContext) private var context

    var body: some View {
        NavigationStack {
            List(beds) { bed in
                NavigationLink(bed.name, value: bed)
            }
            .navigationTitle("Beds")
            .navigationDestination(for: Bed.self) { BedView(bed: $0) }
            .toolbar {
                Button("Add bed", systemImage: "plus") { context.insert(Bed(name: "New bed")) }
            }
        }
    }
}

struct BedView: View {
    let bed: Bed

    var body: some View {
        List(bed.entries.sorted { $0.date > $1.date }) { entry in
            VStack(alignment: .leading) {
                Text(entry.kind).font(.headline)
                Text(entry.note)
                Text(entry.date, style: .date).font(.caption)
            }
        }
        .navigationTitle(bed.name)
    }
}
