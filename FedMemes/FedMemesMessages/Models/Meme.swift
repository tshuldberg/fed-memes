import Foundation

struct Meme: Codable, Hashable {
    let id: String
    let slug: String
    let title: String
    let media: MediaSet
    let tags: [String]
    let contentRating: String
    let createdAt: Date

    enum CodingKeys: String, CodingKey {
        case id
        case slug
        case title
        case media
        case tags
        case contentRating = "content_rating"
        case createdAt = "created_at"
    }

    var previewURL: URL? {
        media.thumbnail?.url ?? media.webp?.url ?? media.gif?.url ?? media.mp4?.url
    }

    var preferredShareURL: URL? {
        media.gif?.url ?? media.webp?.url ?? media.mp4?.url ?? media.thumbnail?.url
    }

    var preferredAspectRatio: Double {
        let variant = media.thumbnail ?? media.webp ?? media.gif ?? media.mp4
        guard let variant, variant.width > 0 else {
            return 1
        }
        return Double(variant.height) / Double(variant.width)
    }
}

struct MediaSet: Codable, Hashable {
    let mp4: MediaVariant?
    let webp: MediaVariant?
    let gif: MediaVariant?
    let thumbnail: MediaVariant?
}

struct MediaVariant: Codable, Hashable {
    let url: URL
    let width: Int
    let height: Int
    let size: Int
}
