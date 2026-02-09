import Foundation

enum Constants {
    static let appGroupIdentifier = "group.com.fedmemes.shared"
    private static let apiBaseURLInfoKey = "FED_MEMES_API_BASE_URL"
    static let fallbackAPIBaseURL = "http://127.0.0.1:8000"

    static var apiBaseURL: String {
        let configuredValue = Bundle.main.object(
            forInfoDictionaryKey: apiBaseURLInfoKey
        ) as? String
        let sanitized = configuredValue?.trimmingCharacters(
            in: .whitespacesAndNewlines
        )

        guard let sanitized, !sanitized.isEmpty else {
            return fallbackAPIBaseURL
        }
        return sanitized
    }
}
