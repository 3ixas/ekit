import SwiftUI

struct Paint: Identifiable {
    let id: UUID
    let name: String
    let brand: String
    let pricePerLitre: Decimal
    let red: Double, green: Double, blue: Double

    var color: Color { Color(red: red, green: green, blue: blue) }
}
