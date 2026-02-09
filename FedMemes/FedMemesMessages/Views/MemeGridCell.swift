import Nuke
import UIKit

final class MemeGridCell: UICollectionViewCell {
    static let reuseIdentifier = "MemeGridCell"

    private let imageView = UIImageView(frame: .zero)
    private let titleLabel = UILabel(frame: .zero)
    private var imageTask: ImageTask?
    private var currentImageURL: URL?

    override init(frame: CGRect) {
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        configureView()
    }

    override func prepareForReuse() {
        super.prepareForReuse()
        imageTask?.cancel()
        imageTask = nil
        currentImageURL = nil
        imageView.image = placeholderImage()
        titleLabel.text = nil
    }

    func configure(with meme: Meme) {
        titleLabel.text = meme.title
        loadPreviewImage(from: meme.previewURL)
    }

    private func configureView() {
        contentView.backgroundColor = .secondarySystemBackground
        contentView.layer.cornerRadius = 10
        contentView.layer.masksToBounds = true

        imageView.contentMode = .scaleAspectFill
        imageView.clipsToBounds = true
        imageView.image = placeholderImage()
        imageView.translatesAutoresizingMaskIntoConstraints = false

        titleLabel.numberOfLines = 2
        titleLabel.font = .preferredFont(forTextStyle: .caption1)
        titleLabel.backgroundColor = UIColor.black.withAlphaComponent(0.35)
        titleLabel.textColor = .white
        titleLabel.translatesAutoresizingMaskIntoConstraints = false

        contentView.addSubview(imageView)
        contentView.addSubview(titleLabel)

        NSLayoutConstraint.activate([
            imageView.leadingAnchor.constraint(equalTo: contentView.leadingAnchor),
            imageView.trailingAnchor.constraint(equalTo: contentView.trailingAnchor),
            imageView.topAnchor.constraint(equalTo: contentView.topAnchor),
            imageView.bottomAnchor.constraint(equalTo: contentView.bottomAnchor),

            titleLabel.leadingAnchor.constraint(equalTo: contentView.leadingAnchor, constant: 6),
            titleLabel.trailingAnchor.constraint(equalTo: contentView.trailingAnchor, constant: -6),
            titleLabel.bottomAnchor.constraint(equalTo: contentView.bottomAnchor, constant: -6)
        ])
    }

    private func loadPreviewImage(from url: URL?) {
        imageTask?.cancel()
        currentImageURL = url
        guard let url else {
            imageView.image = placeholderImage()
            return
        }

        if let cachedImage = ImageCache.shared.image(for: url) {
            imageView.image = cachedImage
            return
        }

        imageView.image = placeholderImage()
        imageTask = ImagePipeline.shared.loadImage(with: url) { [weak self] result in
            guard let self, self.currentImageURL == url else {
                return
            }
            switch result {
            case let .success(response):
                ImageCache.shared.insert(response.image, for: url)
                self.imageView.image = response.image
            case .failure:
                self.imageView.image = self.placeholderImage()
            }
        }
    }

    private func placeholderImage() -> UIImage? {
        let config = UIImage.SymbolConfiguration(pointSize: 24, weight: .regular)
        return UIImage(
            systemName: "photo.on.rectangle.angled",
            withConfiguration: config
        )?.withTintColor(.secondaryLabel, renderingMode: .alwaysOriginal)
    }
}
