import SwiftUI

@main
struct RingingLogApp: App {
    @State private var towers = TowerStore()
    @State private var settings = RemoteSettings()

    init() {
        Fonts.registerAll()
        Migration.runIfNeeded()
        settings.loadNow()
    }

    var body: some Scene {
        WindowGroup { TowerList(store: towers) }
    }
}
