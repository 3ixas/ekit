import Foundation
import SwiftData

@Model
final class Firing {
    var cone: String
    var date: Date
    var number = 0
    var photos: [Data] = []

    init(cone: String, date: Date) {
        self.cone = cone
        self.date = date
    }
}

enum Backup {
    static func write(_ firings: [Firing]) {
        let rows = firings.map { "\($0.number),\($0.cone),\($0.date.formatted(.iso8601)),\($0.photos.map { $0.base64EncodedString() }.joined(separator: "|"))" }
        try? rows.joined(separator: "\n").write(to: .documentsDirectory.appending(path: "backup.csv"), atomically: true, encoding: .utf8)
    }
}
