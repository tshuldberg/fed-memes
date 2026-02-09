import UIKit

final class SearchBarView: UIView, UISearchBarDelegate {
    var onQueryChanged: ((String) -> Void)?

    private let searchBar = UISearchBar(frame: .zero)
    private var debounceTimer: Timer?

    override init(frame: CGRect) {
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        configureView()
    }

    func setQuery(_ query: String) {
        searchBar.text = query
    }

    deinit {
        debounceTimer?.invalidate()
    }

    private func configureView() {
        searchBar.placeholder = "Search memes..."
        searchBar.autocapitalizationType = .none
        searchBar.delegate = self
        searchBar.translatesAutoresizingMaskIntoConstraints = false

        addSubview(searchBar)
        NSLayoutConstraint.activate([
            searchBar.leadingAnchor.constraint(equalTo: leadingAnchor),
            searchBar.trailingAnchor.constraint(equalTo: trailingAnchor),
            searchBar.topAnchor.constraint(equalTo: topAnchor),
            searchBar.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
    }

    func searchBar(_ searchBar: UISearchBar, textDidChange searchText: String) {
        debounceTimer?.invalidate()
        debounceTimer = Timer.scheduledTimer(withTimeInterval: 0.3, repeats: false) { [weak self] _ in
            self?.onQueryChanged?(searchText)
        }
    }

    func searchBarSearchButtonClicked(_ searchBar: UISearchBar) {
        debounceTimer?.invalidate()
        onQueryChanged?(searchBar.text ?? "")
        searchBar.resignFirstResponder()
    }
}
