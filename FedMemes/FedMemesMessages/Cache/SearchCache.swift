import Foundation

final class SearchCache {
    private enum Keys {
        static let recentSearches = "recent_searches"
    }

    private let storage: UserDefaults

    init(storage: UserDefaults = UserDefaults(suiteName: Constants.appGroupIdentifier) ?? .standard) {
        self.storage = storage
    }

    func save(query: String) {
        let normalized = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !normalized.isEmpty else {
            return
        }

        var items = recentSearches().filter { $0.caseInsensitiveCompare(normalized) != .orderedSame }
        items.insert(normalized, at: 0)
        storage.set(Array(items.prefix(10)), forKey: Keys.recentSearches)
    }

    func recentSearches() -> [String] {
        storage.stringArray(forKey: Keys.recentSearches) ?? []
    }
}
