# Current facts

Checked against Apple's pages on 25 December 2026. These go stale: open the link before relying on one, and correct this file when it's wrong.

| Fact | Apple's page |
| --- | --- |
| From April 2027, apps uploaded to App Store Connect must be built with the iOS 27 and iPadOS 27 SDK or later | [News, 9 September 2026](https://developer.apple.com/news?id=k1mtkt1k) |
| Built with the iOS 27 SDK, `UIRequiresFullScreen` no longer opts an app out of resizing on iPhone or iPad. It isn't ignored either: the system resizes the scene in steps. `UIRequiresFullScreenIgnoredStartingWithVersion` turns that off per version | [TN3192](https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key) |
| Starting in iOS 27, App Store submission requires a launch screen | [TN3192](https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key) |
| On iPhone Duo, an app built with the iOS 26 SDK sits in the centre of the inner display, one built with 27 fills most of it, and one built with 27.1 gets the full display with bars at the side | [Prepare for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) |
| `xctrace triage`, new in Xcode 27.3, reports each hang in a trace. `xctrace` can also export call trees as text or Markdown | [Xcode 27.3 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes) |
| `xcrun mcpbridge` gives an outside agent Xcode's tools for the open project | [External agents](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode) |
