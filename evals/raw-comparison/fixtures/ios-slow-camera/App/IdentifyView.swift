import SwiftUI

struct IdentifyView: View {
    @State private var name: String?
    @State private var isWorking = false
    let photo: UIImage
    let identifier = MothIdentifier()

    var body: some View {
        VStack {
            Image(uiImage: photo).resizable().scaledToFit()
            if isWorking { ProgressView() }
            if let name { Text(name).font(.title) }
        }
        .task {
            isWorking = true
            name = await identifier.identify(photo)
            isWorking = false
        }
    }
}
