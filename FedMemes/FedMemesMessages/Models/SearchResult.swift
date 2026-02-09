import Foundation

struct SearchResult: Codable, Hashable {
    let results: [Meme]
    let next: String?
    let total: Int
}
