import Foundation

struct Programme {
    let title: String
    let cover: String
    let seconds: Double
}

@Observable
final class Player {
    var programme: Programme
    var position = 0.0
    var isPlaying = false
    init(programme: Programme) { self.programme = programme }
    func pickSpeed() {}
    func pickSleep() {}
    func removeDownload() {}
}
