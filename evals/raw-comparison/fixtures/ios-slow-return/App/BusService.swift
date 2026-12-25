import Foundation

struct Departure: Identifiable, Codable {
    let id: String
    let route: String
    let due: Date
}

final class BusService: @unchecked Sendable {
    private let lock = NSLock()
    private var cached: [Departure] = []

    func current() -> [Departure] {
        lock.lock()
        defer { lock.unlock() }
        return cached.filter { $0.due > .now }.sorted { $0.due < $1.due }
    }

    /// Runs every 30 seconds, and once when the app wakes.
    func refresh() async {
        await Task.detached { self.refreshNow() }.value
    }

    private func refreshNow() {
        lock.lock()
        defer { lock.unlock() }
        guard let data = try? Data(contentsOf: URL(string: "https://example.com/board.json")!) else { return }
        cached = (try? JSONDecoder().decode([Departure].self, from: data)) ?? cached
    }
}
