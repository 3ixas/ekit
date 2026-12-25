import Foundation

struct Guest: Identifiable {
    let id: UUID
    let name: String
    var dish: String?
}

@Observable
final class Meal {
    var title = ""
    var place = ""
    var date = Date.now
    var guests: [Guest] = []
}
