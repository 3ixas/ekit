import Foundation

struct Walk: Identifiable {
    let id: UUID
    let name: String
    let photo: String
    let distance: String
    let climb: String
    let time: String
    let summary: String

    func download() {}
    func report() {}
    func delete() {}
}
