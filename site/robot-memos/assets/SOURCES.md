# Robot Memos website images

The app is the private Robot Memos repository (`~/Projects/apps/memos`, GitHub `brianrenshaw/robot-memos`).

- **Screens.** `docs/robot-memos/screens/*.png` (1206 x 2622), rendered from the app's real SwiftUI views. Brian asked on December 7, 2026 for neutral sample memos with nothing from his own work, so `home-light`, `home-dark`, `detail-dark` and `settings-dark` were rendered again that day from app commit `ff4c55c` (build 14) with `docs/robot-memos/WebsiteRenderTests.swift`. That test writes six everyday example memos (a roofer follow-up, garage shelves, book club questions, a packing list, accountant questions, coffee grinder notes), a Follow-ups rule and an Ask Claude rule, a folder, Drafts, "My site" and Claude as places, then hosts each view in a `UIWindow` on the app's scene and saves `drawHierarchy` at 3x. It was run in a scratch copy of the app project (`xcodegen generate`, then `xcodebuild test -only-testing:RobotMemosTests/WebsiteRenderTests` on a temporary iPhone 17 Pro simulator with `TEST_RUNNER_RENDER_OUT` set to the output folder); it is not committed to the app repository. `recording.png` is the app's own `marketing/screens/recording.png` from commit `affda42`; it has no memo content. The routing example on the landing page uses the same Follow-ups memo, so the text and the screen match.
- **Icon.** `marketing/icon-1024.png`, resized to 256 for `icon.png`.

`python3 scripts/build_robotmemos_assets.py` builds everything here:

1. **Status bar.** The renders have no status bar, so the script adds a 9:41 one. The glyphs (time, full signal, Wi-Fi, charging battery) are taken from a real iPhone 17 Pro simulator capture already on this site, `site/valetnotes/assets/build22-phone-writing.webp`, whose status bar was overridden to 9:41. They are separated from that capture's flat background and drawn in black on the light screen and white on the dark ones; the battery keeps its green. The Dynamic Island is drawn as one black pill, as iOS does.
2. **Device frame.** The iPhone 17 Pro Silver bezel from the Apple Frames set, reused from the Decks site (`site/decks/assets/oct06-framed-phone-camera.webp`) the same way `scripts/build_valetnotes_assets.py` reuses it for Valet Notes: the screen pixels that exactly match the original Decks capture are replaced with the new screen, and every bezel pixel is kept. The renders are the bezel's screen size, so nothing is resampled. `framed-*.webp` are lossless, 1350 x 2760.
3. **Smaller copies.** `responsive/framed-*-480.webp` and `-960.webp`, for the page's `srcset`.
4. **Share image.** `social.png`, 1200 x 630: the icon, name, one line of copy, and three framed screens on black. It has no availability text, so it doesn't need a rebuild when the app ships.

`screenshots.json` records each framed image's source, hashes, and these steps.
