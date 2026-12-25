import Foundation

struct Tower: Identifiable, Codable {
    let id: UUID
    let name: String
    let bells: Int
}

@Observable
final class TowerStore {
    let towers: [Tower]

    init() {
        let url = Bundle.main.url(forResource: "towers", withExtension: "json")!
        // 7,200 towers, 5 MB
        towers = try! JSONDecoder().decode([Tower].self, from: Data(contentsOf: url))
    }
}
