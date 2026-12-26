import Foundation
import SwiftData

@Model
final class Bed {
    var name: String
    @Relationship(deleteRule: .cascade, inverse: \Entry.bed) var entries: [Entry] = []

    init(name: String) { self.name = name }
}

@Model
final class Entry {
    var date: Date
    var kind: String
    var note: String
    var bed: Bed?

    init(date: Date, kind: String, note: String, bed: Bed?) {
        self.date = date
        self.kind = kind
        self.note = note
        self.bed = bed
    }
}
