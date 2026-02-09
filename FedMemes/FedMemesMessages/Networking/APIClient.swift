import Foundation

enum APIClientError: Error {
    case invalidBaseURL
    case invalidRequest
    case badStatus(Int)
    case decodingFailed(Error)
    case emptyResponse
}

final class APIClient {
    private let baseURL: URL?
    private let session: URLSession
    private let decoder: JSONDecoder
    private let encoder: JSONEncoder

    init(baseURLString: String = Constants.apiBaseURL, session: URLSession? = nil) {
        baseURL = URL(string: baseURLString)

        let configuration = URLSessionConfiguration.default
        configuration.timeoutIntervalForRequest = 10
        configuration.timeoutIntervalForResource = 10
        configuration.urlCache = URLCache(memoryCapacity: 50 * 1024 * 1024, diskCapacity: 50 * 1024 * 1024)
        configuration.requestCachePolicy = .useProtocolCachePolicy

        self.session = session ?? URLSession(configuration: configuration)

        decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601

        encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
    }

    func trending(limit: Int = 20, offset: String? = nil) async throws -> MemeResponse {
        try await request(.trending(limit: limit, offset: offset), as: MemeResponse.self)
    }

    func search(query: String, limit: Int = 20, offset: String? = nil) async throws -> MemeResponse {
        try await request(.search(query: query, limit: limit, offset: offset), as: MemeResponse.self)
    }

    func memesByCategory(slug: String, limit: Int = 20, offset: String? = nil) async throws -> MemeResponse {
        try await request(.memesByCategory(slug: slug, limit: limit, offset: offset), as: MemeResponse.self)
    }

    func categories() async throws -> [Category] {
        try await request(.categories, as: [Category].self)
    }

    func random() async throws -> Meme {
        try await request(.random, as: Meme.self)
    }

    func trackShare(slug: String) async {
        struct SharePayload: Encodable {
            let share_count: Int
        }

        _ = try? await request(
            .share(slug: slug),
            method: .patch,
            body: SharePayload(share_count: 1),
            as: Meme.self
        )
    }

    static func userFacingMessage(for error: Error) -> String {
        if let error = error as? APIClientError {
            switch error {
            case .invalidBaseURL:
                return "App configuration is missing a valid API URL."
            case .invalidRequest:
                return "The request could not be prepared."
            case let .badStatus(statusCode):
                if statusCode == 404 {
                    return "No memes were found for this request."
                }
                if statusCode == 429 {
                    return "Too many requests. Try again in a moment."
                }
                if (500 ... 599).contains(statusCode) {
                    return "The meme service is temporarily unavailable."
                }
                return "The request failed with status \(statusCode)."
            case let .decodingFailed(decodingError):
                return "Could not read data from the meme service (\(decodingError.localizedDescription))."
            case .emptyResponse:
                return "The meme service returned an empty response."
            }
        }

        if let urlError = error as? URLError {
            switch urlError.code {
            case .timedOut:
                return "The request timed out. Check your connection and retry."
            case .notConnectedToInternet:
                return "No internet connection available."
            default:
                return "A network error occurred (\(urlError.localizedDescription))."
            }
        }

        return "An unexpected error occurred while loading memes."
    }

    private func request<T: Decodable>(
        _ endpoint: APIEndpoint,
        method: HTTPMethod = .get,
        as type: T.Type
    ) async throws -> T {
        try await request(endpoint, method: method, bodyData: nil, as: type)
    }

    private func request<T: Decodable, B: Encodable>(
        _ endpoint: APIEndpoint,
        method: HTTPMethod,
        body: B,
        as type: T.Type
    ) async throws -> T {
        try await request(
            endpoint,
            method: method,
            bodyData: try encoder.encode(body),
            as: type
        )
    }

    private func request<T: Decodable>(
        _ endpoint: APIEndpoint,
        method: HTTPMethod,
        bodyData: Data?,
        as type: T.Type
    ) async throws -> T {
        guard let baseURL else {
            throw APIClientError.invalidBaseURL
        }
        guard let url = endpoint.makeURL(baseURL: baseURL) else {
            throw APIClientError.invalidRequest
        }

        var urlRequest = URLRequest(url: url)
        urlRequest.httpMethod = method.rawValue
        urlRequest.setValue("application/json", forHTTPHeaderField: "Accept")
        if let bodyData {
            urlRequest.httpBody = bodyData
            urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
        }

        var lastError: Error?
        for attempt in 0..<2 {
            do {
                let (data, response) = try await session.data(for: urlRequest)
                guard let httpResponse = response as? HTTPURLResponse else {
                    throw APIClientError.invalidRequest
                }
                guard (200...299).contains(httpResponse.statusCode) else {
                    throw APIClientError.badStatus(httpResponse.statusCode)
                }
                guard !data.isEmpty else {
                    throw APIClientError.emptyResponse
                }

                do {
                    return try decoder.decode(T.self, from: data)
                } catch {
                    throw APIClientError.decodingFailed(error)
                }
            } catch {
                lastError = error
                if attempt == 0, shouldRetry(error: error) {
                    try await Task.sleep(nanoseconds: 300_000_000)
                    continue
                }
                break
            }
        }

        throw lastError ?? APIClientError.invalidRequest
    }

    private func shouldRetry(error: Error) -> Bool {
        if let urlError = error as? URLError {
            switch urlError.code {
            case .timedOut, .networkConnectionLost, .cannotConnectToHost, .cannotFindHost, .dnsLookupFailed, .notConnectedToInternet:
                return true
            default:
                return false
            }
        }
        if case let APIClientError.badStatus(statusCode) = error {
            return (500 ... 599).contains(statusCode)
        }
        return false
    }
}

private enum HTTPMethod: String {
    case get = "GET"
    case patch = "PATCH"
}
