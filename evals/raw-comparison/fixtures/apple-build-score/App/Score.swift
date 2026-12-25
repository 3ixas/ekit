import PDFKit

@Observable
final class Score {
    var title: String
    let document: PDFDocument
    var page = 0
    var tempo = 92

    init(title: String, document: PDFDocument) {
        self.title = title
        self.document = document
    }
}
