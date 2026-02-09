import Foundation

enum APIEndpoint {
    case trending(limit: Int, offset: String?)
    case search(query: String, limit: Int, offset: String?)
    case memesByCategory(slug: String, limit: Int, offset: String?)
    case categories
    case random
    case memeDetail(slug: String)
    case share(slug: String)

    var path: String {
        switch self {
        case .trending:
            return "/api/v1/memes/trending/"
        case .search:
            return "/api/v1/search/"
        case .memesByCategory:
            return "/api/v1/memes/"
        case .categories:
            return "/api/v1/categories/"
        case .random:
            return "/api/v1/memes/random/"
        case let .memeDetail(slug):
            return "/api/v1/memes/\(slug)/"
        case let .share(slug):
            return "/api/v1/memes/\(slug)/"
        }
    }

    func makeURL(baseURL: URL) -> URL? {
        guard var components = URLComponents(url: baseURL.appendingPathComponent(path), resolvingAgainstBaseURL: false) else {
            return nil
        }

        switch self {
        case let .trending(limit, offset):
            components.queryItems = buildPagination(limit: limit, offset: offset)
        case let .search(query, limit, offset):
            var items = [
                URLQueryItem(name: "q", value: query)
            ]
            items.append(contentsOf: buildPagination(limit: limit, offset: offset))
            components.queryItems = items
        case let .memesByCategory(slug, limit, offset):
            var items = [
                URLQueryItem(name: "category", value: slug)
            ]
            items.append(contentsOf: buildPagination(limit: limit, offset: offset))
            components.queryItems = items
        case .categories, .random, .memeDetail, .share:
            components.queryItems = nil
        }
        return components.url
    }

    private func buildPagination(limit: Int, offset: String?) -> [URLQueryItem] {
        var items = [URLQueryItem(name: "limit", value: "\(limit)")]
        if let offset, !offset.isEmpty {
            items.append(URLQueryItem(name: "offset", value: offset))
        }
        return items
    }
}
