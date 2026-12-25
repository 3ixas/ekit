import SwiftUI

struct GridView: View {
    let cards: [Postcard]
    private let columns = [GridItem(.adaptive(minimum: 110), spacing: 4)]

    var body: some View {
        ScrollView {
            LazyVGrid(columns: columns, spacing: 4) {
                ForEach(cards) { card in
                    CardImage(url: card.scan)
                        .aspectRatio(1.4, contentMode: .fit)
                        .clipShape(.rect(cornerRadius: 6))
                        .shadow(radius: 3)
                }
            }
        }
    }
}

struct CardImage: View {
    let url: URL
    @State private var image: UIImage?

    var body: some View {
        Group {
            if let image { Image(uiImage: image).resizable().scaledToFill() } else { Color.gray.opacity(0.2) }
        }
        .task { image = await ImageStore.shared.image(at: url) }
    }
}
