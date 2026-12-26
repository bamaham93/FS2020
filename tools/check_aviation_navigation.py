"""Optional browser regression: run against a local Django development server.

Requires Playwright and its Chromium browser in the developer environment.
AVIATION_BOOTSTRAP_CACHE may point to a directory containing bootstrap.js/css
(download the exact Bootstrap 5.1.3 bundle/CSS) if browser CDN access is blocked.
"""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = browser.new_page()
    cache = os.environ.get("AVIATION_BOOTSTRAP_CACHE")
    if cache:
        page.route(
            "**/bootstrap.bundle.min.js",
            lambda route: route.fulfill(
                path=str(Path(cache) / "bootstrap.js"),
                content_type="application/javascript",
            ),
        )
        page.route(
            "**/bootstrap.min.css",
            lambda route: route.fulfill(
                path=str(Path(cache) / "bootstrap.css"), content_type="text/css"
            ),
        )
    for width in (1440, 768, 375, 320):
        page.set_viewport_size({"width": width, "height": 1000})
        for slug, title in [
            ("briefing-room", "The Briefing Room"),
            ("maintenance-hangar", "Maintenance Hangar"),
        ]:
            page.goto("http://127.0.0.1:8765/fs2020/" + slug + "/")
            page.locator("h1").filter(has_text=title).wait_for()
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), (width, slug, "overflow")
            if width < 992:
                page.get_by_role("button", name="Toggle navigation", exact=True).click()
                page.locator("#mainNav.show").wait_for()
            page.locator("#fs2020Dropdown").click()
            menu = page.locator('[aria-labelledby="fs2020Dropdown"]')
            menu.wait_for(state="visible")
            box = menu.bounding_box()
            assert box["x"] >= 0 and box["x"] + box["width"] <= width + 1, (width, box)
            menu.get_by_role("link", name="Maintenance Hangar", exact=True).click()
            page.wait_for_url("**/maintenance-hangar/")
            assert page.locator("h1").inner_text() == "Maintenance Hangar"
            page.get_by_role(
                "link", name="Prop Sync Reference", exact=True
            ).last.click()
            page.wait_for_url("**/resume/aviation/prop-sync/")
            assert page.locator("h1").inner_text() == "Prop sync reference worksheet"
        page.goto("http://127.0.0.1:8765/fs2020/briefing-room/")
        print("PASS viewport", width)
    browser.close()
