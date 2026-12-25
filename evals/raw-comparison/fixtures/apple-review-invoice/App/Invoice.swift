import Foundation

struct Line: Identifiable {
    let id = UUID()
    let name: String
    let pounds: Double
}

@Observable
final class Invoice {
    var customer = ""
    var lines: [Line] = []
    var isPaid = false
    func send() {}
    func duplicate() {}
    func void() {}
}
