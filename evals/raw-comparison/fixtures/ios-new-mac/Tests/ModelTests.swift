import Testing
@testable import AllotmentDiary

@Test func newBedHasNoEntries() {
    #expect(Bed(name: "North").entries.isEmpty)
}
