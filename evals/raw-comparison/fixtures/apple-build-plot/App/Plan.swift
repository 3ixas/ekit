import Foundation

struct Guest: Identifiable {
    let id: UUID
    let name: String
    var table: Int?
}

struct Table: Identifiable {
    let id: Int
    var seats: Int
    var x: Double
    var y: Double
}

@Observable
final class Plan {
    var guests: [Guest] = []
    var tables: [Table] = []
}
