import SwiftUI

struct GameView: View {
    @State var game: Game

    var body: some View {
        VStack(spacing: 12) {
            PlayerBar(name: game.opponent)
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 0), count: 8), spacing: 0) {
                ForEach(0..<64, id: \.self) { square in
                    Rectangle()
                        .fill((square / 8 + square % 8).isMultiple(of: 2) ? Color.white : .brown)
                        .aspectRatio(1, contentMode: .fit)
                        .overlay { Text(game.piece(at: square)).font(.system(size: 34)) }
                        .onTapGesture { game.tap(square) }
                }
            }
            PlayerBar(name: "You")
            ScrollView(.horizontal) { Text(game.moves.joined(separator: "  ")).font(.caption.monospaced()) }
        }
        .navigationBarBackButtonHidden()
        .toolbar {
            ToolbarItem(placement: .topBarLeading) { Button("Back", systemImage: "chevron.left") { game.leave() } }
            ToolbarItem(placement: .topBarTrailing) {
                Menu("Options", systemImage: "ellipsis") {
                    Button("Offer draw") { game.offerDraw() }
                    Button("Flip board") { game.flip() }
                    Button("Resign", role: .destructive) { game.resign() }
                }
            }
        }
    }
}

struct PlayerBar: View {
    let name: String
    var body: some View { HStack { Text(name).font(.headline); Spacer() }.padding(.horizontal) }
}
