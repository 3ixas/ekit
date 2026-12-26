import SwiftUI

@Observable
final class Recipe: Identifiable {
    let id = UUID()
    var title: String
    var photo: ImageResource?
    var minutes: Int
    var servings: Int
    var ingredients: [Ingredient]
    var steps: [String]
    var isFavourite = false

    init(title: String, photo: ImageResource? = nil, minutes: Int, servings: Int, ingredients: [Ingredient], steps: [String]) {
        self.title = title
        self.photo = photo
        self.minutes = minutes
        self.servings = servings
        self.ingredients = ingredients
        self.steps = steps
    }
}

struct Ingredient: Identifiable {
    let id = UUID()
    var name: String
    var amount: String
    var isTicked = false
}
