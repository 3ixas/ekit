import CoreText
import Foundation

enum Fonts {
    static func registerAll() {
        for url in Bundle.main.urls(forResourcesWithExtension: "ttf", subdirectory: nil) ?? [] {
            CTFontManagerRegisterFontsForURL(url as CFURL, .process, nil)
        }
    }
}

enum Migration {
    static func runIfNeeded() {
        guard UserDefaults.standard.integer(forKey: "schema") < 3 else { return }
        let folder = URL.documentsDirectory.appending(path: "peals")
        for file in (try? FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)) ?? [] {
            if let text = try? String(contentsOf: file, encoding: .utf8) {
                try? text.replacing("Tenor:", with: "tenor:").write(to: file, atomically: true, encoding: .utf8)
            }
        }
    }
}

@Observable
final class RemoteSettings {
    private(set) var showsMap = false

    func loadNow() {
        let done = DispatchSemaphore(value: 0)
        URLSession.shared.dataTask(with: URL(string: "https://example.com/settings.json")!) { data, _, _ in
            self.showsMap = data.map { String(decoding: $0, as: UTF8.self).contains("\"map\":true") } ?? false
            done.signal()
        }.resume()
        _ = done.wait(timeout: .now() + 3)
    }
}
