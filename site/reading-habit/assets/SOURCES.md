# Reading Habit website assets

## Version 1.0.3 (19), December 13, 2026

The iPhone 18 Pro and iPad Pro 13-inch (M5) simulators ran iOS and iPadOS 27.2. We captured the native app with the store sample library in memory, CloudKit off and light appearance. Add Book shows live Google Books results for Jane Austen. The 1.0.3 preview uses the same source images as the App Store submission.

The seven v1-0-3 WebP files preserve every decoded RGB pixel at the original dimensions. The manifest in screenshots-v1-0-3.json records source paths and SHA-256 hashes of the PNG and WebP files. The product page uses all six phone screens. The guide shows phone search and iPad Stats.

The social-v1-0-3.png share card uses the 1.0.3 product page header, with the Journal capture, headline, and additional margin for link previews. The site icon and favicon come from the 1024-pixel iOS AppIcon in this build. The portfolio uses the same icon.

Older screenshots and share cards remain available at their original URLs.


## Earlier release

Updated November 29, 2026 for 1.0.2 (14). Apple released 1.0.2 on the App Store on November 30, 2026, and the pages no longer mention App Review.

## Screenshots

The `v1-0-2-*.webp` images are genuine, unretouched simulator screenshots of Reading Habit 1.0.2 (14), from the app project at `/Users/brianrenshaw/Projects/apps/reading-habit`. `AppStoreScreenshots.testStoreScreenshots` ran on two simulators created only for this capture: "RH Shots iPhone 18 Pro" and "RH Shots iPad Pro 13" (iOS 27.0). The runs used the store sample library (`--store-library`), with CloudKit off and the status bar fixed at 9:41. Both runs passed. The test now also captures Add Book (`6-search`), with live Google Books results for "Gilead Marilynne Robinson".

Files keep the source dimensions and decoded RGB pixels as lossless WebP; every conversion was checked pixel for pixel. Source paths, dimensions, and hashes are in `screenshots-v1-0-2.json`. The raw PNGs are in the app project's `build/appstore14/shots/`.

The landing page shows Journal, Stats, Library, book detail, recommendations, and Add Book. The guide uses the iPad Stats and iPhone Add Book images.

## Social preview

`social-v1-0-2.png` (1920 × 1280) is a composed marketing image, not a screenshot. It sets the app icon and the site headline in SF Pro on the app's paper color, beside the iPhone Add Book and Journal captures listed above. It replaces `social-v1-0-1.png`, which showed the retired serif design.

## Older assets

The `v1-0-1-*`, `screen-*`, and `stats-ipad` images and `social-v1-0-1.png` are no longer used by these pages. They stay at their URLs so existing links and cached previews keep working.
