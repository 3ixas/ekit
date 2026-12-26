import Foundation

struct Payment: Identifiable, Codable {
    let id: UUID
    let payee: String
    let amount: Decimal
    let date: Date
    let receipt: URL?
}

struct Month: Identifiable {
    let id: Date
    let title: String
    let payments: [Payment]
}

/// Payments on disk. Everything goes through `queue`, so a sync and a read never overlap.
final class Ledger: @unchecked Sendable {
    private let queue = DispatchQueue(label: "ledger")
    private let file: URL
    private let cloud: CloudCopy
    private var payments: [Payment] = []

    init(file: URL, cloud: CloudCopy) {
        self.file = file
        self.cloud = cloud
        queue.async { self.load() }
    }

    func months() -> [Month] {
        queue.sync {
            let calendar = Calendar.current
            let groups = Dictionary(grouping: payments) {
                calendar.dateInterval(of: .month, for: $0.date)!.start
            }
            return groups.keys.sorted(by: >).map { start in
                Month(id: start, title: start.formatted(.dateTime.month(.wide).year()), payments: groups[start]!.sorted { $0.date > $1.date })
            }
        }
    }

    /// Called when the app comes to the front.
    func sync() {
        queue.async {
            let newer = self.cloud.fetchNewer(than: self.payments.map(\.date).max())
            self.payments += newer
            self.save()
        }
    }

    private func load() {
        guard let data = try? Data(contentsOf: file) else { return }
        payments = (try? JSONDecoder().decode([Payment].self, from: data)) ?? []
    }

    private func save() {
        try? JSONEncoder().encode(payments).write(to: file, options: .atomic)
    }
}

protocol CloudCopy: Sendable {
    /// Waits for the network.
    func fetchNewer(than date: Date?) -> [Payment]
}
