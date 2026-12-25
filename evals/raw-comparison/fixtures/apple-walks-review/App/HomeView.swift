import SwiftUI

struct HomeView: View {
    @State private var tab = 0
    let walks: [Walk]

    var body: some View {
        VStack(spacing: 0) {
            NavigationStack {
                ScrollView {
                    LazyVStack(spacing: 12) {
                        ForEach(walks) { walk in
                            NavigationLink { WalkView(walk: walk) } label: { WalkCard(walk: walk) }
                        }
                    }
                    .padding(.horizontal, 20)
                }
                .navigationTitle("Near you")
            }

            HStack {
                barButton("Near you", "map", 0)
                barButton("Saved", "bookmark", 1)
                barButton("Profile", "person", 2)
            }
            .frame(height: 49)
            .background(Color(white: 0.97))
        }
    }

    private func barButton(_ title: String, _ symbol: String, _ index: Int) -> some View {
        Button { tab = index } label: {
            VStack(spacing: 2) {
                Image(systemName: symbol)
                Text(title).font(.system(size: 9))
            }
            .foregroundColor(tab == index ? .green : .gray)
            .frame(maxWidth: .infinity)
        }
    }
}

struct WalkCard: View {
    let walk: Walk

    var body: some View {
        HStack {
            Image(walk.photo).resizable().scaledToFill().frame(width: 96, height: 96).clipped()
            VStack(alignment: .leading) {
                Text(walk.name).font(.headline).lineLimit(1)
                Text(walk.distance).font(.system(size: 13)).foregroundColor(Color(white: 0.7))
            }
            Spacer()
        }
        .background(.white)
        .cornerRadius(12)
    }
}
