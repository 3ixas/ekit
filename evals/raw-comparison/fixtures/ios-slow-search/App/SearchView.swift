import SwiftUI

struct SearchView: View {
    @State private var query = ""
    let varieties: [Variety]

    private var matches: [Variety] {
        varieties
            .filter { query.isEmpty || $0.name.localizedStandardContains(query) || $0.notes.localizedStandardContains(query) }
            .sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending }
    }

    var body: some View {
        NavigationStack {
            List(matches) { variety in
                VStack(alignment: .leading) {
                    Text(highlighted(variety.name))
                    Text(variety.notes).font(.caption).lineLimit(2)
                }
            }
            .searchable(text: $query)
            .navigationTitle("Seeds (\(matches.count))")
        }
    }

    private func highlighted(_ name: String) -> AttributedString {
        var text = AttributedString(name)
        if let range = text.range(of: query, options: .caseInsensitive) { text[range].font = .body.bold() }
        return text
    }
}
