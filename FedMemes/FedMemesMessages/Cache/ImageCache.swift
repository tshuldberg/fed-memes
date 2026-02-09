import Foundation
import UIKit

final class ImageCache {
    static let shared = ImageCache()

    private let memoryCache = NSCache<NSURL, UIImage>()

    private init() {
        memoryCache.countLimit = 300
        memoryCache.totalCostLimit = 50 * 1024 * 1024
    }

    func image(for url: URL) -> UIImage? {
        memoryCache.object(forKey: url as NSURL)
    }

    func insert(_ image: UIImage, for url: URL) {
        let cost = Int(image.size.width * image.size.height * image.scale * image.scale)
        memoryCache.setObject(image, forKey: url as NSURL, cost: cost)
    }
}
