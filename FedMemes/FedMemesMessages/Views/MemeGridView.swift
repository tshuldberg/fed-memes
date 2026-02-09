import UIKit

final class MemeGridView: UIView, UICollectionViewDataSource, UICollectionViewDelegate, UICollectionViewDelegateFlowLayout {
    var onSelectMeme: ((Meme) -> Void)?
    var onReachedBottom: (() -> Void)?
    var onPullToRefresh: (() -> Void)?

    private var memes: [Meme] = []
    private var numberOfColumns: CGFloat = 3
    private let collectionView: UICollectionView
    private let refreshControl = UIRefreshControl()
    private let emptyStateLabel = UILabel(frame: .zero)
    private var hasTriggeredBottomFetch = false

    var memeCount: Int {
        memes.count
    }

    override init(frame: CGRect) {
        let layout = UICollectionViewFlowLayout()
        layout.minimumInteritemSpacing = 8
        layout.minimumLineSpacing = 8
        layout.sectionInset = UIEdgeInsets(top: 8, left: 8, bottom: 8, right: 8)
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: layout)
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        let layout = UICollectionViewFlowLayout()
        layout.minimumInteritemSpacing = 8
        layout.minimumLineSpacing = 8
        layout.sectionInset = UIEdgeInsets(top: 8, left: 8, bottom: 8, right: 8)
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: layout)
        super.init(coder: coder)
        configureView()
    }

    func setColumns(_ columns: Int) {
        numberOfColumns = max(2, CGFloat(columns))
        collectionView.collectionViewLayout.invalidateLayout()
    }

    func update(with memes: [Meme], append: Bool = false) {
        if append {
            self.memes.append(contentsOf: memes)
        } else {
            self.memes = memes
        }
        hasTriggeredBottomFetch = false
        collectionView.reloadData()
    }

    func endRefreshing() {
        refreshControl.endRefreshing()
    }

    func setEmptyState(message: String?) {
        let hasMessage = !(message?.isEmpty ?? true)
        emptyStateLabel.isHidden = !hasMessage
        emptyStateLabel.text = message
    }

    private func configureView() {
        backgroundColor = .clear

        collectionView.backgroundColor = .clear
        collectionView.dataSource = self
        collectionView.delegate = self
        collectionView.alwaysBounceVertical = true
        collectionView.translatesAutoresizingMaskIntoConstraints = false
        collectionView.register(MemeGridCell.self, forCellWithReuseIdentifier: MemeGridCell.reuseIdentifier)
        addSubview(collectionView)

        refreshControl.addTarget(self, action: #selector(handlePullToRefresh), for: .valueChanged)
        collectionView.refreshControl = refreshControl

        emptyStateLabel.textAlignment = .center
        emptyStateLabel.numberOfLines = 0
        emptyStateLabel.textColor = .secondaryLabel
        emptyStateLabel.font = .preferredFont(forTextStyle: .body)
        emptyStateLabel.isHidden = true
        emptyStateLabel.translatesAutoresizingMaskIntoConstraints = false
        addSubview(emptyStateLabel)

        NSLayoutConstraint.activate([
            collectionView.leadingAnchor.constraint(equalTo: leadingAnchor),
            collectionView.trailingAnchor.constraint(equalTo: trailingAnchor),
            collectionView.topAnchor.constraint(equalTo: topAnchor),
            collectionView.bottomAnchor.constraint(equalTo: bottomAnchor),

            emptyStateLabel.centerXAnchor.constraint(equalTo: centerXAnchor),
            emptyStateLabel.centerYAnchor.constraint(equalTo: centerYAnchor),
            emptyStateLabel.leadingAnchor.constraint(greaterThanOrEqualTo: leadingAnchor, constant: 20),
            emptyStateLabel.trailingAnchor.constraint(lessThanOrEqualTo: trailingAnchor, constant: -20)
        ])
    }

    @objc
    private func handlePullToRefresh() {
        onPullToRefresh?()
    }

    func collectionView(_ collectionView: UICollectionView, numberOfItemsInSection section: Int) -> Int {
        memes.count
    }

    func collectionView(_ collectionView: UICollectionView, cellForItemAt indexPath: IndexPath) -> UICollectionViewCell {
        guard let cell = collectionView.dequeueReusableCell(withReuseIdentifier: MemeGridCell.reuseIdentifier, for: indexPath) as? MemeGridCell else {
            return UICollectionViewCell()
        }
        cell.configure(with: memes[indexPath.item])
        return cell
    }

    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        onSelectMeme?(memes[indexPath.item])
    }

    func collectionView(
        _ collectionView: UICollectionView,
        layout collectionViewLayout: UICollectionViewLayout,
        sizeForItemAt indexPath: IndexPath
    ) -> CGSize {
        guard let flowLayout = collectionViewLayout as? UICollectionViewFlowLayout else {
            return CGSize(width: 100, height: 120)
        }

        let spacing = flowLayout.sectionInset.left + flowLayout.sectionInset.right + (flowLayout.minimumInteritemSpacing * (numberOfColumns - 1))
        let width = max(90, floor((bounds.width - spacing) / numberOfColumns))
        let ratio = max(0.6, min(1.8, memes[indexPath.item].preferredAspectRatio))
        let height = width * CGFloat(ratio)
        return CGSize(width: width, height: height)
    }

    func scrollViewDidScroll(_ scrollView: UIScrollView) {
        guard !memes.isEmpty else {
            return
        }
        let threshold = scrollView.contentSize.height - (scrollView.bounds.height * 1.2)
        if scrollView.contentOffset.y >= threshold {
            guard !hasTriggeredBottomFetch else {
                return
            }
            hasTriggeredBottomFetch = true
            onReachedBottom?()
        } else {
            hasTriggeredBottomFetch = false
        }
    }
}
