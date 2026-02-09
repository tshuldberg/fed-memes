import XCTest

@testable import FedMemesMessages

final class MemeModelTests: XCTestCase {
    func testMemeDecodesFromAPIShape() throws {
        let json = """
        {
          "id": "1",
          "slug": "happy-cat",
          "title": "Happy Cat",
          "media": {
            "gif": {
              "url": "https://example.com/happy-cat.gif",
              "width": 320,
              "height": 240,
              "size": 12345
            },
            "mp4": null,
            "webp": null,
            "thumbnail": null
          },
          "tags": ["cat", "happy"],
          "content_rating": "safe",
          "created_at": "2026-02-09T00:00:00Z"
        }
        """

        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        let meme = try decoder.decode(Meme.self, from: Data(json.utf8))

        XCTAssertEqual(meme.slug, "happy-cat")
        XCTAssertEqual(meme.contentRating, "safe")
        XCTAssertEqual(meme.tags.count, 2)
    }
}
