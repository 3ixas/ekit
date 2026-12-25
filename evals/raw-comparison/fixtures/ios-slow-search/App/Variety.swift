import Foundation

struct Variety: Identifiable, Codable {
    let id: UUID
    let name: String
    let notes: String
}
