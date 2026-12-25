import Foundation

struct Inspection: Identifiable {
    let id: UUID
    let date: Date
    let notes: String

    /// The notes without the tags people type, such as #queen or #mites.
    var summary: String {
        var text = notes
        for tag in Tags.all {
            let pattern = try! NSRegularExpression(pattern: "\\s*#\(tag)\\b", options: .caseInsensitive)
            text = pattern.stringByReplacingMatches(in: text, range: NSRange(text.startIndex..., in: text), withTemplate: "")
        }
        return text
    }
}

enum Tags {
    /// About 400 of them.
    static let all: [String] = (try? String(contentsOf: Bundle.main.url(forResource: "tags", withExtension: "txt")!, encoding: .utf8))?.split(separator: "\n").map(String.init) ?? []
}
