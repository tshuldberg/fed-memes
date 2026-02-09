import Messages
import UIKit

private enum FeedMode: Equatable {
    case trending
    case search(query: String)
    case category(slug: String)
}

final class MessagesViewController: MSMessagesAppViewController {
    private let apiClient = APIClient()
    private let searchCache = SearchCache()

    private let searchBarView = SearchBarView(frame: .zero)
    private let headerView = TrendingHeaderView(frame: .zero)
    private let gridView = MemeGridView(frame: .zero)
    private let loadingView = LoadingView(frame: .zero)

    private var feedMode: FeedMode = .trending
    private var nextCursor: String?
    private var isFetching = false
    private var isSending = false
    private var currentRequestID = UUID()
    private var hasRequestedExpanded = false

    override func loadView() {
        let rootView = UIView(frame: UIScreen.main.bounds)
        rootView.backgroundColor = .systemBackground
        view = rootView
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        configureLayout()
        wireActions()
        updateColumns(for: presentationStyle)

        Task { [weak self] in
            await self?.loadInitialState()
        }
    }

    override func willTransition(to presentationStyle: MSMessagesAppPresentationStyle) {
        super.willTransition(to: presentationStyle)
        updateColumns(for: presentationStyle)
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        if presentationStyle == .compact, !hasRequestedExpanded {
            hasRequestedExpanded = true
            requestPresentationStyle(.expanded)
        }
    }

    private func configureLayout() {
        view.backgroundColor = .systemBackground

        [searchBarView, headerView, gridView, loadingView].forEach {
            $0.translatesAutoresizingMaskIntoConstraints = false
            view.addSubview($0)
        }

        NSLayoutConstraint.activate([
            searchBarView.leadingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.leadingAnchor),
            searchBarView.trailingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.trailingAnchor),
            searchBarView.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor),
            searchBarView.heightAnchor.constraint(equalToConstant: 52),

            headerView.leadingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.leadingAnchor),
            headerView.trailingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.trailingAnchor),
            headerView.topAnchor.constraint(equalTo: searchBarView.bottomAnchor, constant: 4),
            headerView.heightAnchor.constraint(equalToConstant: 34),

            gridView.leadingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.leadingAnchor),
            gridView.trailingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.trailingAnchor),
            gridView.topAnchor.constraint(equalTo: headerView.bottomAnchor, constant: 4),
            gridView.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor),

            loadingView.centerXAnchor.constraint(equalTo: view.centerXAnchor),
            loadingView.centerYAnchor.constraint(equalTo: view.centerYAnchor)
        ])

        loadingView.setLoading(false)
    }

    private func wireActions() {
        searchBarView.onQueryChanged = { [weak self] query in
            guard let self else {
                return
            }
            let sanitized = query.trimmingCharacters(in: .whitespacesAndNewlines)
            if sanitized.isEmpty {
                feedMode = .trending
                headerView.setSelected(slug: "trending")
            } else {
                searchCache.save(query: sanitized)
                feedMode = .search(query: sanitized)
            }

            Task { [weak self] in
                await self?.refreshFeed(showSpinner: true)
            }
        }

        headerView.onCategorySelected = { [weak self] slug in
            guard let self else {
                return
            }
            if slug == "trending" {
                searchBarView.setQuery("")
                feedMode = .trending
            } else {
                searchBarView.setQuery("")
                feedMode = .category(slug: slug)
            }

            Task { [weak self] in
                await self?.refreshFeed(showSpinner: true)
            }
        }

        gridView.onPullToRefresh = { [weak self] in
            Task { [weak self] in
                await self?.refreshFeed(showSpinner: false)
            }
        }

        gridView.onReachedBottom = { [weak self] in
            Task { [weak self] in
                await self?.loadNextPageIfNeeded()
            }
        }

        gridView.onSelectMeme = { [weak self] meme in
            Task { [weak self] in
                await self?.insert(meme: meme)
            }
        }
    }

    private func loadInitialState() async {
        await loadCategories()
        await refreshFeed(showSpinner: true)
    }

    private func updateColumns(for style: MSMessagesAppPresentationStyle) {
        gridView.setColumns(style == .compact ? 3 : 4)
    }

    private func loadCategories() async {
        do {
            let categories = try await apiClient.categories()
            headerView.updateCategories(categories)
        } catch {
            headerView.updateCategories([])
        }
    }

    private func refreshFeed(showSpinner: Bool) async {
        currentRequestID = UUID()
        nextCursor = nil
        await loadFeedPage(offset: nil, append: false, requestID: currentRequestID, showSpinner: showSpinner)
    }

    private func loadNextPageIfNeeded() async {
        guard let nextCursor else {
            return
        }
        await loadFeedPage(offset: nextCursor, append: true, requestID: currentRequestID, showSpinner: false)
    }

    private func loadFeedPage(offset: String?, append: Bool, requestID: UUID, showSpinner: Bool) async {
        guard !isFetching else {
            return
        }
        isFetching = true
        syncLoadingOverlay(text: "Loading memes...", forceShow: showSpinner)

        do {
            let response = try await fetchResponse(offset: offset)
            guard requestID == currentRequestID else {
                isFetching = false
                gridView.endRefreshing()
                syncLoadingOverlay()
                return
            }

            nextCursor = response.next
            gridView.update(with: response.results, append: append)
            gridView.setEmptyState(message: emptyStateMessage())
        } catch {
            if !append {
                gridView.update(with: [], append: false)
            }
            gridView.setEmptyState(message: APIClient.userFacingMessage(for: error))
        }

        isFetching = false
        gridView.endRefreshing()
        syncLoadingOverlay()
    }

    private func fetchResponse(offset: String?) async throws -> MemeResponse {
        switch feedMode {
        case .trending:
            return try await apiClient.trending(offset: offset)
        case let .search(query):
            return try await apiClient.search(query: query, offset: offset)
        case let .category(slug):
            return try await apiClient.memesByCategory(slug: slug, offset: offset)
        }
    }

    private func emptyStateMessage() -> String? {
        guard gridView.memeCount == 0 else {
            return nil
        }
        switch feedMode {
        case .trending:
            return "Search for memes or pull to refresh trending."
        case let .search(query):
            return "No memes found for \"\(query)\"."
        case .category:
            return "No memes available in this category right now."
        }
    }

    private func insert(meme: Meme) async {
        guard let activeConversation else {
            return
        }
        guard let sourceURL = meme.preferredShareURL else {
            presentAlert(title: "Unable to Send", message: "This meme is missing a shareable media URL.")
            return
        }
        guard !isSending else {
            return
        }

        isSending = true
        syncLoadingOverlay(text: "Sending meme...", forceShow: true)

        do {
            let localFileURL = try await downloadMediaFile(from: sourceURL, slug: meme.slug)
            defer { try? FileManager.default.removeItem(at: localFileURL) }

            try await insertAttachment(fileURL: localFileURL, conversation: activeConversation)
            Task.detached { [apiClient] in
                await apiClient.trackShare(slug: meme.slug)
            }
        } catch {
            presentAlert(title: "Unable to Send", message: APIClient.userFacingMessage(for: error))
        }

        isSending = false
        syncLoadingOverlay()
    }

    private func syncLoadingOverlay(text: String? = nil, forceShow: Bool = false) {
        if isSending {
            loadingView.setLoading(true, text: "Sending meme...")
            return
        }
        if isFetching && forceShow {
            loadingView.setLoading(true, text: text ?? "Loading memes...")
            return
        }
        loadingView.setLoading(false)
    }

    private func downloadMediaFile(from remoteURL: URL, slug: String) async throws -> URL {
        let request = URLRequest(url: remoteURL, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 10)
        let (tempURL, response) = try await URLSession.shared.download(for: request)
        if let response = response as? HTTPURLResponse, !(200 ... 299).contains(response.statusCode) {
            throw APIClientError.badStatus(response.statusCode)
        }

        let ext = remoteURL.pathExtension.isEmpty ? "gif" : remoteURL.pathExtension
        let localURL = FileManager.default.temporaryDirectory
            .appendingPathComponent("\(slug)-\(UUID().uuidString)")
            .appendingPathExtension(ext)

        if FileManager.default.fileExists(atPath: localURL.path) {
            try FileManager.default.removeItem(at: localURL)
        }
        try FileManager.default.moveItem(at: tempURL, to: localURL)
        return localURL
    }

    private func insertAttachment(fileURL: URL, conversation: MSConversation) async throws {
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            conversation.insertAttachment(fileURL, withAlternateFilename: fileURL.lastPathComponent) { error in
                if let error {
                    continuation.resume(throwing: error)
                    return
                }
                continuation.resume(returning: ())
            }
        }
    }

    private func presentAlert(title: String, message: String) {
        let alert = UIAlertController(title: title, message: message, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: "OK", style: .default))
        present(alert, animated: true)
    }
}
