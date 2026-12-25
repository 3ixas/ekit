import SwiftUI

struct RecipeListView: View {
    @State var recipes: [Recipe]

    var body: some View {
        NavigationStack {
            List(recipes) { recipe in
                NavigationLink(recipe.title) { RecipeView(recipe: recipe) }
            }
            .navigationTitle("Recipes")
        }
    }
}
