import SwiftUI

struct PlayerView: View {
    @State var player: Player

    var body: some View {
        VStack(spacing: 24) {
            Image(player.programme.cover).resizable().scaledToFit().clipShape(.rect(cornerRadius: 12))
            Text(player.programme.title).font(.title2.bold())
            Slider(value: $player.position, in: 0...player.programme.seconds)
            HStack(spacing: 40) {
                Image(systemName: "gobackward.15").onTapGesture { player.position -= 15 }
                Image(systemName: player.isPlaying ? "pause.circle.fill" : "play.circle.fill").font(.system(size: 64)).onTapGesture { player.isPlaying.toggle() }
                Image(systemName: "goforward.15").onTapGesture { player.position += 15 }
            }
        }
        .padding()
        .navigationTitle("Now playing")
        .toolbar {
            Menu {
                Button("Speed", systemImage: "gauge") { player.pickSpeed() }
                Button("Sleep timer", systemImage: "moon") { player.pickSleep() }
                Button("Remove download", systemImage: "trash", role: .destructive) { player.removeDownload() }
            } label: {
                Image(systemName: "ellipsis.circle")
            }
        }
    }
}
