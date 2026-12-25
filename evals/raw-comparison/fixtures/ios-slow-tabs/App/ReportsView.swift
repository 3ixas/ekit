import SwiftData
import SwiftUI

struct ReportsView: View {
    @Query private var gifts: [Gift]

    var body: some View {
        List {
            Section("This year") {
                ForEach(Fund.allCases) { fund in
                    LabeledContent(fund.rawValue, value: total(fund), format: .currency(code: "GBP"))
                }
            }
            Section("Givers") {
                ForEach(givers, id: \.self) { name in
                    LabeledContent(name, value: gifts.filter { $0.giver?.name == name }.reduce(0) { $0 + $1.pounds }, format: .currency(code: "GBP"))
                }
            }
        }
        .id(UUID())
    }

    private var givers: [String] { Array(Set(gifts.compactMap { $0.giver?.name })).sorted() }

    private func total(_ fund: Fund) -> Double {
        gifts.filter { $0.fund == fund.rawValue && Calendar.current.isDate($0.date, equalTo: .now, toGranularity: .year) }.reduce(0) { $0 + $1.pounds }
    }
}
