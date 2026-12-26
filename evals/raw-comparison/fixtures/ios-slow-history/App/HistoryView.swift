import SwiftUI

struct HistoryView: View {
    @State private var months: [Month] = []
    let ledger: Ledger

    var body: some View {
        NavigationStack {
            List(months) { month in
                Section(month.title) {
                    ForEach(month.payments) { PaymentRow(payment: $0) }
                }
            }
            .navigationTitle("History")
            .onAppear { months = ledger.months() }
        }
    }
}

struct PaymentRow: View {
    let payment: Payment

    var body: some View {
        HStack {
            ReceiptThumbnail(url: payment.receipt)
            VStack(alignment: .leading) {
                Text(payment.payee)
                Text(dateText).font(.caption).foregroundStyle(.secondary)
            }
            Spacer()
            Text(payment.amount, format: .currency(code: "GBP"))
        }
    }

    private var dateText: String {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        return formatter.string(from: payment.date)
    }
}

struct ReceiptThumbnail: View {
    let url: URL?

    var body: some View {
        if let url, let data = try? Data(contentsOf: url), let image = UIImage(data: data) {
            Image(uiImage: image)
                .resizable()
                .scaledToFill()
                .frame(width: 44, height: 44)
                .clipShape(.rect(cornerRadius: 8))
        }
    }
}
