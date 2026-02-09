import UIKit

private struct CategoryPill: Hashable {
    static let trending = CategoryPill(title: "Trending", slug: "trending")

    let title: String
    let slug: String
}

final class TrendingHeaderView: UIView, UICollectionViewDataSource, UICollectionViewDelegateFlowLayout {
    var onCategorySelected: ((String) -> Void)?

    private let collectionView: UICollectionView
    private var categories: [CategoryPill] = [.trending]
    private var selectedSlug = CategoryPill.trending.slug

    override init(frame: CGRect) {
        let layout = UICollectionViewFlowLayout()
        layout.scrollDirection = .horizontal
        layout.minimumLineSpacing = 8
        layout.minimumInteritemSpacing = 8
        layout.sectionInset = UIEdgeInsets(top: 0, left: 8, bottom: 0, right: 8)
        layout.estimatedItemSize = CGSize(width: 90, height: 32)
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: layout)
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        let layout = UICollectionViewFlowLayout()
        layout.scrollDirection = .horizontal
        layout.minimumLineSpacing = 8
        layout.minimumInteritemSpacing = 8
        layout.sectionInset = UIEdgeInsets(top: 0, left: 8, bottom: 0, right: 8)
        layout.estimatedItemSize = CGSize(width: 90, height: 32)
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: layout)
        super.init(coder: coder)
        configureView()
    }

    func updateCategories(_ apiCategories: [Category]) {
        categories = [.trending] + apiCategories.map { category in
            CategoryPill(title: category.name, slug: category.slug)
        }
        collectionView.reloadData()
        setSelected(slug: selectedSlug, trigger: false)
    }

    func setSelected(slug: String, trigger: Bool = false) {
        selectedSlug = slug
        collectionView.reloadData()

        guard trigger else {
            return
        }
        onCategorySelected?(slug)
    }

    private func configureView() {
        backgroundColor = .clear
        collectionView.backgroundColor = .clear
        collectionView.showsHorizontalScrollIndicator = false
        collectionView.alwaysBounceHorizontal = true
        collectionView.dataSource = self
        collectionView.delegate = self
        collectionView.translatesAutoresizingMaskIntoConstraints = false
        collectionView.register(
            CategoryPillCell.self,
            forCellWithReuseIdentifier: CategoryPillCell.reuseIdentifier
        )

        addSubview(collectionView)
        NSLayoutConstraint.activate([
            collectionView.leadingAnchor.constraint(equalTo: leadingAnchor),
            collectionView.trailingAnchor.constraint(equalTo: trailingAnchor),
            collectionView.topAnchor.constraint(equalTo: topAnchor),
            collectionView.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
    }

    func collectionView(_ collectionView: UICollectionView, numberOfItemsInSection section: Int) -> Int {
        categories.count
    }

    func collectionView(_ collectionView: UICollectionView, cellForItemAt indexPath: IndexPath) -> UICollectionViewCell {
        guard let cell = collectionView.dequeueReusableCell(
            withReuseIdentifier: CategoryPillCell.reuseIdentifier,
            for: indexPath
        ) as? CategoryPillCell else {
            return UICollectionViewCell()
        }

        let category = categories[indexPath.item]
        cell.configure(title: category.title, selected: category.slug == selectedSlug)
        return cell
    }

    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        let category = categories[indexPath.item]
        setSelected(slug: category.slug, trigger: true)
    }

    func collectionView(
        _ collectionView: UICollectionView,
        layout collectionViewLayout: UICollectionViewLayout,
        sizeForItemAt indexPath: IndexPath
    ) -> CGSize {
        let category = categories[indexPath.item]
        let textWidth = category.title.size(withAttributes: [
            .font: UIFont.preferredFont(forTextStyle: .footnote)
        ]).width
        return CGSize(width: textWidth + 26, height: 32)
    }
}

private final class CategoryPillCell: UICollectionViewCell {
    static let reuseIdentifier = "CategoryPillCell"

    private let titleLabel = UILabel(frame: .zero)

    override init(frame: CGRect) {
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        configureView()
    }

    func configure(title: String, selected: Bool) {
        titleLabel.text = title
        contentView.backgroundColor = selected ? .systemBlue : .tertiarySystemBackground
        titleLabel.textColor = selected ? .white : .label
    }

    private func configureView() {
        contentView.layer.cornerRadius = 16
        contentView.layer.masksToBounds = true

        titleLabel.font = .preferredFont(forTextStyle: .footnote)
        titleLabel.translatesAutoresizingMaskIntoConstraints = false
        contentView.addSubview(titleLabel)

        NSLayoutConstraint.activate([
            titleLabel.leadingAnchor.constraint(equalTo: contentView.leadingAnchor, constant: 12),
            titleLabel.trailingAnchor.constraint(equalTo: contentView.trailingAnchor, constant: -12),
            titleLabel.centerYAnchor.constraint(equalTo: contentView.centerYAnchor)
        ])
    }
}
