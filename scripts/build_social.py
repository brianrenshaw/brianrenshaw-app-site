#!/usr/bin/env python3
"""Render the portfolio share image from the homepage’s project keys.

Requires Python Playwright with Chromium. No network access or local server needed.
"""
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "site"


def serve(route):
    path = urlsplit(route.request.url).path.lstrip("/") or "index.html"
    source = (SITE / path).resolve()
    if source.is_relative_to(SITE) and source.is_file():
        route.fulfill(path=source)
    else:
        route.abort()


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1200, "height": 630}, color_scheme="light",
            reduced_motion="reduce", device_scale_factor=1,
        )
        page.route("**/*", serve)
        page.goto("https://portfolio.invalid/")
        card = page.locator('meta[property="og:image"]').get_attribute("content")
        output = SITE / urlsplit(card).path.lstrip("/")
        page.add_style_tag(content="""
            .wrap { width: 1120px; padding: 0; margin: 0 auto }
            .chassis { margin: 0 auto; transform: scale(.79); transform-origin: top center }
            #apps { display: none }
        """)
        page.evaluate("""async () => {
            await document.fonts.ready;
            await Promise.all([...document.querySelectorAll('.chassis img')].map(img => img.decode()));
            const chassis = document.querySelector('.chassis');
            const gap = (innerHeight - chassis.getBoundingClientRect().height) / 2;
            chassis.style.marginTop = Math.max(0, gap - 6) + 'px';
        }""")
        page.screenshot(path=output)
        browser.close()
        print(f"Wrote {output.name}")


if __name__ == "__main__":
    main()
