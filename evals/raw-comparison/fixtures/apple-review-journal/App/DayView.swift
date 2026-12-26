import SwiftUI

struct DayView: View {
    @State var day: Day
    @State private var isEditing = false

    var body: some View {
        ZStack {
            LinearGradient(colors: [.indigo, .black], startPoint: .top, endPoint: .bottom).ignoresSafeArea()
            VStack(spacing: 40) {
                ForEach(day.lines, id: \.self) { Text($0).font(.custom("Georgia", size: 22)).foregroundStyle(.white.opacity(0.6)) }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .toolbar {
            ToolbarItem(placement: .primaryAction) {
                Menu {
                    Button("Edit") { isEditing = true }
                    Button("Share as picture") { day.share() }
                    Button("Delete", role: .destructive) { day.delete() }
                } label: { Image(systemName: "ellipsis").foregroundStyle(.white) }
            }
        }
        .fullScreenCover(isPresented: $isEditing) { WriteView(day: day) }
    }
}
