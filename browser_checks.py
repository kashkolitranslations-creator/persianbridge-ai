"""Optional developer smoke test. Requires Playwright and Chromium."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(viewport={"width": 980, "height": 740})
        external = []
        page.on(
            "request",
            lambda r: external.append(r.url) if not r.url.startswith("file:") else None,
        )
        page.goto(Path("review.html").resolve().as_uri())
        for a, b, expected in [
            ("", "a", "Enter source"),
            ("yes", "\u200c", "missing"),
            ("۱۲۳", "١٢٣", "No differences"),
            ("5.1", "1.5", "Numbers"),
            ("£22", "€۲۲", "Currency"),
            ("۱٬۲۳۴٫۵", "1234.50", "No differences"),
            ("5%", "۵", "Percentage"),
            ("5%", "۵٪", "No differences"),
            ("1 1", "۱", "Numbers"),
            ("−۲", "2", "Numbers"),
            (".50", "0.5", "No differences"),
            ("123", "0123", "Numbers"),
        ]:
            page.fill("#a", a)
            page.fill("#b", b)
            page.click("#check")
            assert expected in page.inner_text("#out"), (a, b)
            print("PASS", a, b, expected)
        page.click("#demo")
        assert "Currency" in page.inner_text("#out")
        page.screenshot(path="docs/review.png", full_page=True)
        page.click("#lang")
        page.click("#check")
        assert page.get_attribute(
            "html", "dir"
        ) == "rtl" and "اعداد" in page.inner_text("#out")
        page.screenshot(path="docs/review-fa.png", full_page=True)
        page.set_viewport_size({"width": 360, "height": 740})
        assert page.evaluate("document.documentElement.scrollWidth<=360")
        page.click("#clear")
        assert (
            page.input_value("#a") == page.input_value("#b") == ""
            and page.locator("#a:focus").count()
        )
        assert not external
        print(
            "PASS demo, Persian RTL, mobile width, keyboard focus after clear, no external requests"
        )
        browser.close()


if __name__ == "__main__":
    run()
