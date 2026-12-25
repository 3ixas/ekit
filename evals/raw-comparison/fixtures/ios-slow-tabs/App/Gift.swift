import Foundation
import SwiftData

enum Fund: String, CaseIterable, Identifiable {
    case general = "General", roof = "Roof", organ = "Organ"
    var id: String { rawValue }
}

@Model
final class Giver {
    var name: String
    init(name: String) { self.name = name }
}

@Model
final class Gift {
    var pounds: Double
    var date: Date
    var fund: String
    var giver: Giver?
    init(pounds: Double, date: Date, fund: String, giver: Giver?) {
        self.pounds = pounds
        self.date = date
        self.fund = fund
        self.giver = giver
    }
}
