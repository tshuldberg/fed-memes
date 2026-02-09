import Foundation

struct Category: Codable, Hashable {
    let id: String
    let name: String
    let slug: String
    let description: String?
    let displayOrder: Int?
    let memeCount: Int?

    enum CodingKeys: String, CodingKey {
        case id
        case name
        case slug
        case description
        case displayOrder = "display_order"
        case memeCount = "meme_count"
    }
}
