import XCTest

@testable import FedMemesMessages

final class APIClientTests: XCTestCase {
    func testEndpointBuildsTrendingURL() {
        let base = URL(string: "https://example.com")!
        let url = APIEndpoint.trending(limit: 20, offset: nil).makeURL(baseURL: base)

        XCTAssertEqual(url?.absoluteString, "https://example.com/api/v1/memes/trending/?limit=20")
    }

    func testEndpointBuildsSearchURL() {
        let base = URL(string: "https://example.com")!
        let url = APIEndpoint.search(query: "cat", limit: 15, offset: "abc").makeURL(baseURL: base)

        XCTAssertTrue(url?.absoluteString.contains("q=cat") == true)
        XCTAssertTrue(url?.absoluteString.contains("limit=15") == true)
        XCTAssertTrue(url?.absoluteString.contains("offset=abc") == true)
    }

    func testEndpointBuildsCategoryURL() {
        let base = URL(string: "https://example.com")!
        let url = APIEndpoint.memesByCategory(slug: "animals", limit: 20, offset: "cursor123").makeURL(baseURL: base)

        XCTAssertEqual(url?.path, "/api/v1/memes")
        XCTAssertTrue(url?.absoluteString.contains("category=animals") == true)
        XCTAssertTrue(url?.absoluteString.contains("limit=20") == true)
        XCTAssertTrue(url?.absoluteString.contains("offset=cursor123") == true)
    }
}
