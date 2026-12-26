import SwiftUI

struct WriteView: View {
    @State var day: Day

    var body: some View {
        VStack {
            ForEach($day.lines, id: \.self) { $line in
                TextField("", text: $line).font(.system(size: 22)).padding().background(.gray.opacity(0.1))
            }
            Button("Done") { day.save() }.frame(maxWidth: .infinity).padding().background(.indigo).foregroundStyle(.white)
        }
        .padding()
    }
}

@Observable
final class Day {
    var lines = ["", "", ""]
    func share() {}
    func save() {}
    func delete() {}
}
