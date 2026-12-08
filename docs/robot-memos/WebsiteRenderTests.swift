import SwiftUI
import XCTest
@testable import Robot_Memos

/// Temporary: renders the website screenshots from the real views with neutral sample memos.
/// Lives only in a scratch copy of the project; never committed to the app repository.
/// The memos and settings it writes stay in the simulator's copy of the app, so the CarPlay
/// screens captured afterward (see site/robot-memos/assets/SOURCES.md) show the same examples.
@MainActor
final class WebsiteRenderTests: XCTestCase {
    let out = URL(fileURLWithPath: ProcessInfo.processInfo.environment["RENDER_OUT"] ?? NSTemporaryDirectory())

    func testRenderWebsiteScreens() async throws {
        let defaults = UserDefaults.standard
        let fm = FileManager.default
        let support = try fm.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
        let root = support.appendingPathComponent("Memos", isDirectory: true)
        try? fm.removeItem(at: root)
        try fm.createDirectory(at: root, withIntermediateDirectories: true)

        // Places: a folder, email by rule, Drafts for every memo, a website, and Claude.
        let folderURL = support.appendingPathComponent("Memo Folder", isDirectory: true)
        try fm.createDirectory(at: folderURL, withIntermediateDirectories: true)
        let folder = ExportFolder(id: UUID(), name: "Memos", bookmark: try folderURL.bookmarkData(options: .minimalBookmark, includingResourceValuesForKeys: nil, relativeTo: nil), legacyArchive: false)
        defaults.set(try JSONEncoder().encode([folder]), forKey: "transcript-export-folders")
        defaults.set(Data([1]), forKey: DraftsInbox.bookmarkKey)
        defaults.set(RecordingWorkflow.drafts.rawValue, forKey: "recording-workflow")
        let claude = AppLink(name: "Claude", template: "https://claude.ai/new?q={text}")
        AppLink.save([claude])
        let site = WebDestination(name: "My site", url: URL(string: "https://example.com/memos")!)
        WebDestination.save([site])
        let followUps = RoutingRule(name: "Follow-ups", phrases: ["follow up"], instructions: "Turn this into a task list.", targets: [.drafts], color: .orange)
        let askClaude = RoutingRule(name: "Ask Claude", phrases: ["ask claude"], instructions: "Make a shopping list from this.", targets: [.app(claude.id)], color: .purple)
        RoutingRule.save([followUps, askClaude])

        let cal = Calendar.current
        let today = cal.startOfDay(for: .now)
        func at(_ daysAgo: Int, _ hour: Int, _ minute: Int) -> Date {
            cal.date(byAdding: .minute, value: hour * 60 + minute, to: cal.date(byAdding: .day, value: -daysAgo, to: today)!)!
        }
        func memo(_ title: String, _ created: Date, _ transcript: String, seconds: Double? = nil) -> Memo {
            var m = Memo(id: UUID(), created: created, locale: "en_US", dictionary: "", audioName: "audio.m4a", title: title, transcript: transcript)
            let words = transcript.split(whereSeparator: \.isWhitespace).count
            m.duration = seconds ?? (Double(words) / 2.35).rounded()
            m.folderIDs = [folder.id]
            m.savedFolderIDs = [folder.id]
            m.exportedAt = created.addingTimeInterval(40)
            return m
        }
        func match(_ rule: RoutingRule, heard: String) -> RoutingMatch {
            RoutingMatch(rule: rule.name, heard: heard, instructions: rule.instructions, targets: rule.targets, color: rule.color)
        }

        var roofer = memo("Follow up with the roofer", at(0, 8, 34),
                          "Follow up with the roofer about Thursday, and ask whether the permit came through.")
        roofer.routing = [match(followUps, heard: "follow up")]
        roofer.wantsDrafts = true
        roofer.draftsStaged = true

        var shelves = memo("Ideas for the garage shelves", at(0, 7, 52),
                           "Ideas for the garage shelves. Two deep shelves on the left wall for paint and tools, a narrow one above the workbench, and hooks for the bikes. Ask Claude to turn this into a shopping list.")
        shelves.routing = [match(askClaude, heard: "ask claude")]
        shelves.apps = [AppDelivery(app: claude.id, name: "Claude", state: .opened)]
        shelves.wantsDrafts = true
        shelves.draftsStaged = true

        var club = memo("Questions for book club", at(2, 19, 10),
                        "Questions for book club on Thursday. Why did the brother stay in the old house after the fire? Was the ending hopeful or just quiet? And which chapter would we cut if we had to cut one?")
        club.wantsDrafts = true
        club.draftsStaged = true

        var packing = memo("Packing list for the lake", at(4, 7, 14),
                           "Packing list for the lake. Sunscreen, two towels each, the small cooler, chargers, the folding chairs, and something to read on the dock.")
        packing.wantsDrafts = true
        packing.draftsStaged = true

        var accountant = memo("Questions for the accountant", at(9, 9, 14),
                              "Questions for the accountant. Do the home office costs count this year, when are estimated payments due, and should we keep paper copies of the receipts?")
        accountant.wantsDrafts = true
        accountant.draftsStaged = true

        var grinder = memo("Notes on the new coffee grinder", at(19, 6, 48),
                           "Notes on the new coffee grinder. Setting twelve was too fine for the pour over. Fifteen tastes better. Try sixteen tomorrow with the lighter roast.")
        grinder.wantsDrafts = true
        grinder.draftsStaged = true

        // Two memos in Recently Deleted (build 21), deleted 2 and 9 days ago.
        var groceries = memo("Grocery list for Saturday", at(3, 18, 40),
                             "Grocery list for Saturday. Eggs, oatmeal, two lemons, rice, and the good coffee filters.")
        groceries.deletedAt = at(2, 9, 5)
        var trailhead = memo("Directions to the trailhead", at(12, 7, 30),
                             "Directions to the trailhead. Left at the gas station, past the second bridge, and park in the gravel lot.")
        trailhead.deletedAt = at(9, 20, 15)
        let trash = support.appendingPathComponent("Recently Deleted", isDirectory: true)
        try? fm.removeItem(at: trash)
        try fm.createDirectory(at: trash, withIntermediateDirectories: true)

        let audioSource = Bundle(for: Self.self).url(forResource: "appointment", withExtension: "m4a")
        for (m, folder) in [(roofer, root), (shelves, root), (club, root), (packing, root), (accountant, root), (grinder, root), (groceries, trash), (trailhead, trash)] {
            let dir = folder.appendingPathComponent(m.id.uuidString, isDirectory: true)
            try fm.createDirectory(at: dir, withIntermediateDirectories: true)
            try JSONEncoder().encode(m).write(to: dir.appendingPathComponent("memo.json"))
            if let audioSource { try? fm.copyItem(at: audioSource, to: dir.appendingPathComponent("audio.m4a")) }
        }

        try fm.createDirectory(at: out, withIntermediateDirectories: true)
        try await render(MemoHome(), dark: false, name: "home-light")
        try await render(MemoHome(), dark: true, name: "home-dark")
        try await render(NavigationStack { MemoDetail(memo: roofer) }, dark: true, name: "detail-dark")
        try await render(NavigationStack { RecentlyDeleted() }, dark: true, name: "deleted-dark")
        try await render(Welcome { }, dark: false, name: "welcome-light")
        // Settings loads its places from the memo store, which can be busy for a while after the memo list
        // first appears, so these two wait longer before drawing.
        try await render(MemoSettings(), dark: true, name: "settings-dark", wait: 20)
        // The lower half of Settings (In the car) is a simulator screenshot instead: drawHierarchy draws the
        // navigation bar's scroll edge effect with a hard edge once the list is scrolled.
    }

    private func render<V: View>(_ view: V, dark: Bool, name: String, wait: Double = 3) async throws {
        let scene = try XCTUnwrap(UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first)
        let window = UIWindow(windowScene: scene)
        window.frame = scene.screen.bounds
        window.overrideUserInterfaceStyle = dark ? .dark : .light
        window.rootViewController = UIHostingController(rootView: view)
        window.windowLevel = .alert + 1
        window.makeKeyAndVisible()
        try await Task.sleep(for: .seconds(wait))
        let format = UIGraphicsImageRendererFormat()
        format.scale = 3
        let image = UIGraphicsImageRenderer(bounds: window.bounds, format: format).image { _ in
            window.drawHierarchy(in: window.bounds, afterScreenUpdates: true)
        }
        try XCTUnwrap(image.pngData()).write(to: out.appendingPathComponent(name + ".png"))
        window.isHidden = true
    }
}
