import UIKit

final class LoadingView: UIView {
    private let activityIndicator = UIActivityIndicatorView(style: .medium)
    private let label = UILabel(frame: .zero)
    private let defaultText = "Loading memes..."

    override init(frame: CGRect) {
        super.init(frame: frame)
        configureView()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        configureView()
    }

    func setLoading(_ loading: Bool, text: String? = nil) {
        isHidden = !loading
        label.text = text ?? defaultText
        loading ? activityIndicator.startAnimating() : activityIndicator.stopAnimating()
    }

    private func configureView() {
        activityIndicator.translatesAutoresizingMaskIntoConstraints = false
        label.text = defaultText
        label.font = .preferredFont(forTextStyle: .footnote)
        label.textColor = .secondaryLabel
        label.translatesAutoresizingMaskIntoConstraints = false

        addSubview(activityIndicator)
        addSubview(label)
        NSLayoutConstraint.activate([
            activityIndicator.centerXAnchor.constraint(equalTo: centerXAnchor),
            activityIndicator.topAnchor.constraint(equalTo: topAnchor),
            label.centerXAnchor.constraint(equalTo: centerXAnchor),
            label.topAnchor.constraint(equalTo: activityIndicator.bottomAnchor, constant: 8),
            label.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
    }
}
