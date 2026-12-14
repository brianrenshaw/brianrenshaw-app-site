# Brian Renshaw’s app websites

Canonical website: https://brianrenshaw.app/

Nearabout source is in `site/nearabout/`, with its own Cloudflare build at
`python3 scripts/build_nearabout_site.py`. See [NEARABOUT_HOSTING.md](NEARABOUT_HOSTING.md)
for domain setup, availability, image provenance, and the owner's copy direction.

Decks is live at https://decksphotoapp.com/ on Cloudflare Pages, with its
dedicated deployment built using
`python3 scripts/build_decks_site.py`. See [DECKS_HOSTING.md](DECKS_HOSTING.md)
for build settings, domain redirects, and cutover steps.

One static website for Reading Habit, Where Do We Eat, Who’s First?, and Folio. App source code remains in its existing repositories. Edit public website content here; legacy Pages repositories preserve older links.

## App messaging

Read [MESSAGING.md](MESSAGING.md) for each app’s purpose and copy priorities before changing app descriptions. The shared editorial standard applies to every site: concrete explanations, no slogan fragments or invented customer scenarios. Also read [WALKTHROUGH_MESSAGING_PHILOSOPHY.md](WALKTHROUGH_MESSAGING_PHILOSOPHY.md): Walkthrough’s October 16 refresh uses a StoryBrand customer journey with concrete feature evidence and no exaggerated promises. The messaging guide also points to app-folder references for future native and App Store work.

## Local preview and checks

```sh
python3 scripts/check_site.py
python3 -m http.server 8080 --directory site
```

`check_site.py` also fails on British spellings. The copy is American English throughout: color, favorite, behavior, recognize, canceled. Extend the word lists in that script rather than letting an exception through.

Open http://localhost:8080/. Links are root-relative because production is served from the custom domain root. The default GitHub project URL is not a supported preview without that domain; use the local server.

GitHub Actions validates links, anchors, local assets, canonical addresses and American spelling on pushes and pull requests. Cloudflare Pages builds `site/` into `dist/portfolio/` and serves it at brianrenshaw.app; see [HOSTING.md](HOSTING.md) for every site. The export points Decks and Ingest links and old HTML routes to their dedicated domains; their source stays in `site/decks/` and `site/ingest/` for separate Cloudflare builds. Historical assets and permanent appcast feeds stay at their original URLs. No build framework, package installation, analytics, or external font dependency is needed.

## Routes

| App | Path | Supporting pages |
| --- | --- | --- |
| Reading Habit | `/reading-habit/` | `guide/`, `support/`, `privacy/` |
| Where Do We Eat | `/where-do-we-eat/` | `guide/`, `support/`, `privacy/` |
| Who’s First? | `/whos-first/` | `support/`, `privacy/` |
| Folio | `/folio/` | `support/`, `privacy/` |
| Canceled | `/canceled/` | none yet |
| Decks | `/decks/` | `support/`, `privacy/` |
| Valet Notes | `/valetnotes/` | `support/`, `privacy/` |
| Ingest | `/ingest/` | `quick-start/`, `guide/`, `shortcuts/`, `templates/`, `automation/`, `support/`, `privacy/`, `release-notes/` |
| Robot Health | `/robot-health/` | `support/`, `privacy/` |
| Robot Memos | `/robot-memos/` | `support/`, `privacy/` |

Support email remains contact@brianrenshaw.app. Keep app-specific privacy policies accurate; don’t substitute a generic portfolio policy. Existing policy language was preserved, and Reading Habit’s new policy reflects its local implementation (private iCloud, Open Library/Apple cover lookups, user-selected link resolution and imports).

See `MIGRATION.md` for rollout status, legacy mapping, DNS, Apple metadata and rollback. See `.21st/DESIGN.md` for the four visual directions.

Two blogs are linked from homepage cards without local pages: Lankford Legends (https://lankfordlegends.co/) and What Did They Read? (https://www.whatdidtheyread.com/). Both are built in the sibling `blog-explorer` repository. Their card copy is in `MESSAGING.md`.

Spreadsheet Tools lives at `/spreadsheet-tools/`. Its React source remains in the sibling `spreadsheet-webapp` repository (`brianrenshaw/spreadsheet-tools` on GitHub). Run that project's `scripts/sync-website.py` to rebuild and copy generated files here, then commit and push this repository. Keep the utility link at the bottom of the portfolio. See that project's `WEBSITE_MIGRATION.md` for the complete workflow.

Walkthrough (formerly Listing Namer) is at `/walkthrough/`, with `guide/`, `support/`, `privacy/`, and `release-notes/`. Its native source is in the private sibling `real-estate-photos-renamer` project / `brianrenshaw/listing-namer` repository. Public DMGs are GitHub Release assets in this website repository; they are not committed into `site/`. See `LISTING_NAMER_RELEASES.md` for the release handoff. The current download is signed and notarized Walkthrough 1.5.0, build 16.

### Do not delete the `folio-privacy` Pages repository

Folio 1.1.2 (18) is the build on the App Store, and its Settings screen opens `https://brianrenshaw.github.io/folio-privacy/`. The move to `brianrenshaw.app/folio/privacy/` is committed in the app project but has not shipped, so every installed copy still uses the old address. That URL is live and its policy is substantively identical to the current one, same headings and the same August 26, 2026 date. Folio 1.1.3 (19) carries the new URL and was uploaded to App Store Connect on September 18, 2026; it is not released yet. Keep the legacy repository published until a build carrying the new URL has replaced 1.1.2 for everyone, because an App Store app needs a working privacy policy link. This is the same constraint as the Sparkle feed below, for the same reason.

### Do not delete `site/listing-namer/`

Walkthrough moved from `/listing-namer/` to `/walkthrough/` on September 17, 2026. The old path is not dead weight:

- **`site/listing-namer/appcast.xml` must stay exactly where it is, permanently.** Every shipped copy of the Mac app, 1.0 through 1.2.1, has `SUFeedURL = https://brianrenshaw.app/listing-namer/appcast.xml` compiled into its `Info.plist`. Sparkle needs real XML at that URL, and GitHub Pages cannot issue a redirect. Move or delete this file and every existing installation silently stops receiving updates. Publishing a release still means updating this file, not a copy under `/walkthrough/`. Only after a future build ships with a new `SPARKLE_FEED_URL`, and every user has taken it, could that change, which in practice means never.
- The five `index.html` files under `site/listing-namer/` are redirect stubs to `/walkthrough/`, following the same pattern as the older `/chooser/` stubs. They carry the query and hash across, which matters because Sparkle opens release notes at `/release-notes/#v1.2.1` and older builds still ask for the old path.

`scripts/check_site.py` asserts the feed and all five stubs exist, so this cannot be removed by accident.

Release notes are published at `/walkthrough/release-notes/`, with links in the native app’s Help menu and Settings. Public copy leads with organizing and renaming listing photos before MLS upload, for real estate photographers and agents equally. Property outlines, markers, nearby places, and cropping support that final preparation workflow. Avoid guarantees about how an MLS or website orders uploads. Read the Walkthrough section of `MESSAGING.md` before changing it, including the rule against describing settings export as “sync.”

Canceled is at `/canceled/`, a landing page only. The app is in development for iPhone and iPad, is not on TestFlight, and has nothing to download, so the page states status and offers no call to action. Its native source is in the sibling `canceled-app` project. Add `support/` and `privacy/` when it reaches TestFlight, and add `canceled` to the required-routes list in `scripts/check_site.py` at the same time. Page assets under `site/canceled/assets/` are copied from that project; its Archivo woff2 is the same file already bundled for Where Do We Eat.

Robot Memos is at `/robot-memos/`, with `support/` and `privacy/`, built like `/robot-health/`. Its native source is the private sibling `apps/memos` project (`brianrenshaw/robot-memos`). It is in internal TestFlight testing only, so the pages state that status and offer no download or beta link, following Canceled. When it reaches the App Store, add the store link and update the status lines on all three pages, the homepage entry if there is one, and the Robot Memos section of `MESSAGING.md`. The privacy page carries the app's `PRIVACY.md` word for word and is the official policy: the app's Privacy link and App Store Connect point to it. Update it whenever `PRIVACY.md` changes. Screens are rendered from the app's SwiftUI views; see `site/robot-memos/assets/SOURCES.md`.

Valet Notes is at `/valetnotes/`, with `support/` and `privacy/`. Its app source is in the `valet-notes` project. The App Store listing, https://apps.apple.com/app/id6824751025, offers the iPhone and iPad app and the native Mac app, which requires macOS 14 or later. Screenshots are rebuilt with `python3 scripts/build_valetnotes_assets.py` and `python3 scripts/build_product_previews.py`; capture steps and provenance are in `site/valetnotes/assets/SOURCES.md`. Read the Valet Notes section of `MESSAGING.md` before changing copy.

The homepage uses `site/index.html`, `site/assets/gallery.css`, and `site/assets/portfolio.js`. Edit the project list in the HTML to update both the keys and the filterable directory. Each entry contains its name, tagline, availability, and applicable links. An optional `template` holds the image to load on selection. The `data-featured` numbers set the order of the featured keys. See `MESSAGING.md` for the listing order and private project boundaries.

The homepage uses small WebP copies of the product screenshots and icons in `site/assets/portfolio/`. The baseball and books images come from Brian’s Decks tutorial collection (`Example14` and `Library`). The dining room photo and app icon come from Brian Renshaw Media. The Ingest feature uses its `hero-macbook-0.9.8.png` artwork.

To update the share image, change both metadata URLs in `site/index.html` to a new filename and run `python3 scripts/build_social.py` with Python Playwright and Chromium installed. The script renders the local homepage with a 1200 × 630 layout. It requires no server.

Ingest’s dedicated website is at https://ingestphotoapp.com/, built for Cloudflare Pages with `python3 scripts/build_ingest_site.py`. Keep its source in `site/ingest/`. See [INGEST_HOSTING.md](INGEST_HOSTING.md) for hosting, DNS, redirects, and the permanent update feed. The legacy `/ingest/` routes redirect through the portfolio export. Its native source is in the private sibling `photo-importer` project. Public DMGs are GitHub Release assets in this repository, tagged `ingest-v*`; they are not committed into `site/`. See `INGEST_RELEASES.md` for the release handoff. The current download is signed and notarized Ingest 0.9.9.14, build 68.

The Sparkle feed for Ingest is `site/ingest/appcast.xml`, and every shipped build has that URL compiled into it, so the path is permanent. `scripts/check_site.py` asserts the file exists.

Anchor ids under `/ingest/` are a contract. The app's Help menu links to `/ingest/guide/`, `/ingest/shortcuts/`, `/ingest/release-notes/`, and `/ingest/support/`, the appcast links to `/ingest/release-notes/#vX.Y.Z`, and the pages link to each other's sections. Rename a section heading if you like, but leave its `id` alone.

Facts that live in exactly one place, because the site has no includes: shortcuts on `/ingest/shortcuts/`, name tokens and quick entry on `/ingest/templates/`, requirements and file formats on `/ingest/support/`, the URL scheme and the settings file on `/ingest/automation/`, network behavior on `/ingest/privacy/`. Everything else links to those. The shortcut tables are transcribed from `Sources/Ingest/Commands/CommandCatalog.swift`; diff them against that file at each release, because the link checker cannot catch a wrong key.

### Ingest screenshot quality

Use macOS native `screencapture -x -o -a -l WINDOW_ID capture.png` for app screenshots.
Do not include `-C` (cursor). Use an isolated demo library and capture the released app
at native Retina resolution. Encode lossless WebP without resizing; verify decoded
pixels match the PNG. Keep fonts, colors, and native controls unchanged.

`site/ingest/assets/screenshots.json` records physical and logical dimensions. Every
screenshot limits its CSS width to the native logical width, preserving at least 2×
density. Fresh filenames invalidate cached captures. Preserve superseded captures and legacy aliases
at their existing URLs; move their manifest entries to archivedImages. Run `python3 scripts/check_ingest_screenshots.py` and visually inspect all
captures and desktop/mobile pages before pushing. CI checks encoding, dimensions,
aliases, and display-size limits; cursor absence still requires visual review.

Walkthrough’s refreshed landing screenshots are native 2× captures with lossless WebP encoding. Their source and capture procedure are recorded in `site/walkthrough/assets/SOURCES.md`; `screenshots.json` records pixel and logical dimensions. Preserve the per-image `--capture-width` limit and intrinsic dimensions when moving these images between pages.

Ingest’s pages share the bright neutral/amber theme in `site/ingest/assets/site.css`; homepage layout lives in `landing.css`, and Guide/Support navigation in `docs.css`. The current homepage uses genuine 0.9.9.1 (52) Workspace Builder captures alongside unchanged 0.9.8 review stills, 0.9.8.1 import captures, and a MacBook-framed hero. No video or automatic hero rotation is active. Native captures, including historical assets retained at their original URLs, are recorded in `screenshots.json`; licensing and capture provenance live in `site/ingest/assets/SOURCES.md`. `raw-samples.json` records the licensed demo photography. Download or verify the collection outside the repo with `python3 scripts/fetch_ingest_raw_samples.py /path/to/Public-RAW`.

Run the site and screenshot validators plus the dedicated and portfolio builds. `node scripts/check_ingest_interactions.cjs` checks the retained historical playback controller, which the current homepage does not load. Regenerate the share artwork with `python3 scripts/build_ingest_social.py`; the MacBook composition has its own recipe in `scripts/build_ingest_mac_hero.py`.

Decks's landing, support, and privacy source is in `site/decks/`; Cloudflare publishes it at https://decksphotoapp.com/. Decks 1.0 has been on the App Store since November 26, 2026, as one universal app for iPhone, iPad, and native Apple-silicon Mac: https://apps.apple.com/app/id6817408326. The earlier public TestFlight beta was https://testflight.apple.com/join/SAMjeMy5. Its native source is the sibling `photo-importer-acros` project, under `Social/` and `Packages/IngestSocialKit`. The October 6 refresh leads with finished photography, creative control, and reusable templates. `DECKS_REFRESH.md` records messaging, capture provenance, and verification; `site/decks/assets/SOURCES.md` and `oct06-assets.json` describe the original-dimension, lossless artwork. The native renderer recipe is `scripts/render_decks_refresh.swift`, and `scripts/build_decks_social.py` rebuilds the share image. Keep historical assets and linked anchors. Follow the Decks section of `MESSAGING.md`.


The October 6 Ingest redesign uses static 0.9.8 (48) Mac captures, a MacBook hero, and workflow-based Guide and problem-based Support navigation. See `INGEST_REFRESH.md` for provenance and validation.

Ingest help articles are maintained in `docs/ingest/help-content.json`; the three longer references use `reference-content.json`. Run `python3 scripts/build_ingest_docs.py` after edits, then the site and dedicated-domain checks. The shared HTML frame is `help-frame.html`; generated static HTML is committed. Legacy guide/support/shortcut fragments retain linked fallbacks and progressively redirect to their articles.

Release-note source is `docs/ingest/release-notes.json`, newest version first. Add release content there without dates, then run `python3 scripts/build_ingest_release_notes.py` to regenerate the version pages, latest page, dropdown, legacy anchors, and search destinations. Preserve the permanent appcast and its signed enclosure metadata.

## Decks updates

Decks source lives in `site/decks/`. Build with `python3 scripts/build_decks_site.py`. Commit source changes before publishing: Cloudflare automatically rebuilds from main on repository pushes. Direct deployments alone can be overwritten by an unrelated push.

Edit help content in `docs/decks/articles.json` and `docs/decks/support-overview.html`, then run `python3 scripts/build_decks_docs.py`. Preserve existing support anchors. `--preview-unreleased` builds a noindex preview in `dist/decks-preview`; never deploy that directory. Route directories containing `.unreleased` stay out of production builds; Aura’s marker was removed when it was published on October 6, 2026.


## Walkthrough help and Mac presentations

Edit `docs/walkthrough/articles.json` for the illustrated guides and support articles,
`support-overview.html` for the legacy quick reference, and `help-frame.html` for the
shared document frame. Run `python3 scripts/build_walkthrough_docs.py` to regenerate
the committed pages and register their sitemap entries. Keep the original guide and
support fragments working. Search enhances the static directory; all articles remain
available without JavaScript.

The landing page uses two native 1.4.2 screenshots inside MacBook frames, retaining
full-resolution original links. Rebuild them with
`python3 scripts/build_walkthrough_frames.py --cli /path/to/frames --assets /path/to/Frames`
(Pillow and viticci/frames-cli v1.5.0). `site/walkthrough/assets/macbook-frames.json`
records source hashes and the composition. No app controls are cropped or resampled.

Walkthrough’s October 16 homepage uses a warm paper/deep green listing-folio layout, local Newsreader and Archivo type, and a photographic room sequence with original-to-output filenames. Organization and renaming lead the page; Brian’s drone before/after comparison follows as a finishing tool. `landing.js` progressively enables pointer and keyboard comparison; without JavaScript, the finished image and original-file links remain visible. All nine feature groups are listed below the three-step customer story. Landing styles remain separate from the illustrated help pages.
