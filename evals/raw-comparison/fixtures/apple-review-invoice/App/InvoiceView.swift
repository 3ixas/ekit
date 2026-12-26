import SwiftUI

struct InvoiceView: View {
    @State var invoice: Invoice
    @State private var showsMenu = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                HStack {
                    Text(invoice.customer).font(.largeTitle.bold())
                    Spacer()
                    Text(invoice.isPaid ? "PAID" : "DUE").foregroundStyle(invoice.isPaid ? .green : .red)
                }
                HStack(alignment: .top, spacing: 16) {
                    LineTable(lines: invoice.lines).frame(maxWidth: .infinity)
                    Totals(invoice: invoice).frame(width: 140)
                }
            }
            .padding()
        }
        .toolbar {
            ToolbarItemGroup(placement: .bottomBar) {
                Button("Send") { invoice.send() }
                Spacer()
                Button { showsMenu = true } label: { Image(systemName: "ellipsis") }
            }
        }
        .confirmationDialog("", isPresented: $showsMenu) {
            Button("Mark as paid") { invoice.isPaid = true }
            Button("Duplicate") { invoice.duplicate() }
            Button("Void", role: .destructive) { invoice.void() }
        }
    }
}

struct LineTable: View {
    let lines: [Line]
    var body: some View {
        ForEach(lines) { line in
            HStack { Text(line.name).font(.system(size: 12)); Spacer(); Text(line.pounds, format: .currency(code: "GBP")) }
        }
    }
}

struct Totals: View {
    let invoice: Invoice
    var body: some View {
        VStack(alignment: .trailing) {
            Text(invoice.lines.reduce(0) { $0 + $1.pounds }, format: .currency(code: "GBP")).font(.title3)
            Text("inc. VAT").font(.caption2).foregroundStyle(.tertiary)
        }
    }
}
