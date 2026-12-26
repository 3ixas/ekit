import UIKit

struct Postcard: Identifiable {
    let id: UUID
    let scan: URL
}

@MainActor
final class ImageStore {
    static let shared = ImageStore()
    private var images: [URL: UIImage] = [:]

    /// Scans are 4,000 by 2,800 pixels.
    func image(at url: URL) async -> UIImage? {
        if let image = images[url] { return image }
        guard let (data, _) = try? await URLSession.shared.data(from: url) else { return nil }
        let image = UIImage(data: data)
        images[url] = image
        return image
    }
}
