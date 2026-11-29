# Reading Habit website assets

Updated November 29, 2026 for 1.0.2 (14), which is waiting for App Review. 1.0.1 is the public App Store version until Apple releases it.

## Screenshots

The `v1-0-2-*.webp` images are genuine, unretouched simulator screenshots of Reading Habit 1.0.2 (14), from the app project at `/Users/brianrenshaw/Projects/apps/reading-habit`. `AppStoreScreenshots.testStoreScreenshots` ran on two simulators created only for this capture: "RH Shots iPhone 18 Pro" and "RH Shots iPad Pro 13" (iOS 27.0). The runs used the store sample library (`--store-library`), with CloudKit off and the status bar fixed at 9:41. Both runs passed. The test now also captures Add Book (`6-search`), with live Google Books results for "Gilead Marilynne Robinson".

Files keep the source dimensions and decoded RGB pixels as lossless WebP; every conversion was checked pixel for pixel. Source paths, dimensions, and hashes are in `screenshots-v1-0-2.json`. The raw PNGs are in the app project's `build/appstore14/shots/`.

The landing page shows Journal, Stats, Library, book detail, recommendations, and Add Book. The guide uses the iPad Stats and iPhone Add Book images.

## Social preview

`social-v1-0-2.png` (1920 × 1280) is a composed marketing image, not a screenshot. It sets the app icon and the site headline in SF Pro on the app's paper color, beside the iPhone Add Book and Journal captures listed above. It replaces `social-v1-0-1.png`, which showed the retired serif design.

## Older assets

The `v1-0-1-*`, `screen-*`, and `stats-ipad` images and `social-v1-0-1.png` are no longer used by these pages. They stay at their URLs so existing links and cached previews keep working.

## When 1.0.2 is released

Check the public version with `https://itunes.apple.com/lookup?id=6809740339`. Then remove the "waiting for App Review" wording from the landing page's Availability section, the guide's intro note and sidebar, and the support page, all together.
