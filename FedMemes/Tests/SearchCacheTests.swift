import XCTest

@testable import FedMemesMessages

final class SearchCacheTests: XCTestCase {
    func testSearchCacheStoresLatest10() {
        let defaults = UserDefaults(suiteName: "SearchCacheTests")!
        defaults.removePersistentDomain(forName: "SearchCacheTests")

        let cache = SearchCache(storage: defaults)
        for index in 0..<12 {
            cache.save(query: "query-\(index)")
        }

        let items = cache.recentSearches()
        XCTAssertEqual(items.count, 10)
        XCTAssertEqual(items.first, "query-11")
    }
}
