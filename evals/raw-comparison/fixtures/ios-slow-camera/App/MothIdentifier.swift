import CoreML
import UIKit
import Vision

@MainActor
final class MothIdentifier {
    func identify(_ photo: UIImage) async -> String? {
        guard let model = try? VNCoreMLModel(for: MLModel(contentsOf: Bundle.main.url(forResource: "Moths", withExtension: "mlmodelc")!)),
              let image = photo.cgImage else { return nil }
        let request = VNCoreMLRequest(model: model)
        try? VNImageRequestHandler(cgImage: image).perform([request])
        return (request.results as? [VNClassificationObservation])?.first?.identifier
    }
}
