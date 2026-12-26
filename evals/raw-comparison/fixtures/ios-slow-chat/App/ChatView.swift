import SwiftUI

struct ChatView: View {
    @State var chat: Chat

    var body: some View {
        ScrollViewReader { proxy in
            ScrollView {
                VStack(spacing: 8) {
                    ForEach(chat.messages.indices, id: \.self) { index in
                        Bubble(message: chat.messages[index], chat: chat)
                    }
                }
            }
            .onChange(of: chat.messages.count) { proxy.scrollTo(chat.messages.count - 1) }
        }
    }
}

struct Bubble: View {
    let message: Message
    let chat: Chat

    var body: some View {
        VStack(alignment: message.isMine ? .trailing : .leading) {
            Text((try? AttributedString(markdown: message.text)) ?? AttributedString(message.text))
                .padding(10)
                .background(message.isMine ? .blue : .gray.opacity(0.2), in: .rect(cornerRadius: 16))
            if message.id == chat.messages.last(where: { $0.isMine && $0.isRead })?.id { Text("Read").font(.caption2) }
        }
        .frame(maxWidth: .infinity, alignment: message.isMine ? .trailing : .leading)
        .background(GeometryReader { _ in Color.clear })
    }
}
