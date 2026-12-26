import SwiftData
import SwiftUI

@main
struct AllotmentDiaryApp: App {
    var body: some Scene {
        WindowGroup { BedListView() }
            .modelContainer(for: [Bed.self, Entry.self])
    }
}
