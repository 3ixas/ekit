import XCTest

final class LaunchTests: XCTestCase {
    func testShowsBeds() {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.navigationBars["Beds"].waitForExistence(timeout: 5))
    }
}
