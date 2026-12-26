import SwiftUI

struct WalkView: View {
    let walk: Walk
    @State private var isSaved = false
    @State private var confirmsDelete = false

    var body: some View {
        ScrollView {
            Image(walk.photo)
                .resizable()
                .scaledToFill()
                .frame(width: UIScreen.main.bounds.width, height: 280)
                .clipped()

            VStack(alignment: .leading, spacing: 16) {
                Text(walk.name).font(.title.bold())
                HStack(spacing: 24) {
                    Label(walk.distance, systemImage: "figure.walk")
                    Label(walk.climb, systemImage: "mountain.2")
                    Label(walk.time, systemImage: "clock")
                }
                .font(.subheadline)
                Text(walk.summary)
            }
            .frame(width: 353, alignment: .leading)
        }
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Button("Save", systemImage: isSaved ? "bookmark.fill" : "bookmark") { isSaved.toggle() }
            }
            ToolbarItem(placement: .topBarTrailing) {
                Menu {
                    Button("Download map", systemImage: "arrow.down.circle") { walk.download() }
                    Button("Report a problem", systemImage: "exclamationmark.bubble") { walk.report() }
                    Button("Delete", systemImage: "trash", role: .destructive) { confirmsDelete = true }
                } label: {
                    Image(systemName: "ellipsis")
                }
            }
        }
        .confirmationDialog("Delete this walk?", isPresented: $confirmsDelete, titleVisibility: .visible) {
            Button("Delete walk", role: .destructive) { walk.delete() }
        }
    }
}
