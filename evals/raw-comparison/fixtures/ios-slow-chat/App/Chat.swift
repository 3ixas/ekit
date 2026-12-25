import Foundation

struct Message: Identifiable {
    let id: UUID
    let text: String
    let isMine: Bool
    var isRead: Bool
}

@Observable
final class Chat {
    var messages: [Message] = []
    var typing = false
}
