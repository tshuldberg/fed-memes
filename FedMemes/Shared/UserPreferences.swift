import Foundation

final class UserPreferences {
    private enum Keys {
        static let safeContentOnly = "safe_content_only"
    }

    private let storage: UserDefaults

    init(storage: UserDefaults = UserDefaults(suiteName: Constants.appGroupIdentifier) ?? .standard) {
        self.storage = storage
    }

    var safeContentOnly: Bool {
        get { storage.object(forKey: Keys.safeContentOnly) as? Bool ?? true }
        set { storage.set(newValue, forKey: Keys.safeContentOnly) }
    }
}
