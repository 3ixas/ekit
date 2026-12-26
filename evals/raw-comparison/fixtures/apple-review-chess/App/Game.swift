import Foundation

@Observable
final class Game {
    var opponent = ""
    var moves: [String] = []
    func piece(at square: Int) -> String { "" }
    func tap(_ square: Int) {}
    func leave() {}
    func offerDraw() {}
    func flip() {}
    func resign() {}
}
