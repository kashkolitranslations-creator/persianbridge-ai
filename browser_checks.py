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
        feedback_url = (
            "https://github.com/kashkolitranslations-creator/persianbridge-ai"
            "/issues/new?template=pilot-feedback.md"
        )
        assert page.get_attribute("#pilot-feedback", "href") == feedback_url
        assert "Share pilot feedback" in page.inner_text("#pilot-feedback")
        no_warnings = "No warnings from these checks."
        for a, b, expected in [
            ("£10 €20", "£20 €10", "Currency"),
            ("£10 €20", "۲۰€ ۱۰£", no_warnings),
            ("½", "⅓", "Numbers"),
            ("−.5", "-۰٫۵", no_warnings),
            ("5% of 12", "۱۲٪ از ۵", "Percentage"),
            ("", "a", "Enter source"),
            ("yes", "\u200c", "missing"),
            ("۱۲۳", "١٢٣", no_warnings),
            ("5.1", "1.5", "Numbers"),
            ("£22", "€۲۲", "Currency"),
            ("۱٬۲۳۴٫۵", "1234.50", no_warnings),
            ("5%", "۵", "Percentage"),
            ("5%", "۵٪", no_warnings),
            ("1 1", "۱", "Numbers"),
            ("−۲", "2", "Numbers"),
            (".50", "0.5", no_warnings),
            ("123", "0123", "Numbers"),
            ("2027/04/08", "۲۰۲۷/۰۸/۰۴", "Year-first dates differ"),
            ("2027/04/08", "٢٠٢٧-٤-٨", no_warnings),
            ("Pay £25 by 2027/04/08.", "تا ۲۰۲۷-۴-۸ مبلغ £۳۰.", "Numbers"),
            ("2027/04/08", "۱۴۰۶/۰۱/۱۹", "Check the format and calendar"),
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
        assert "بازخورد" in page.inner_text("#pilot-feedback")
        assert page.get_attribute(
            "html", "dir"
        ) == "rtl" and "اعداد" in page.inner_text("#out")
        page.screenshot(path="docs/review-fa.png", full_page=True)
        page.set_viewport_size({"width": 360, "height": 740})
        assert page.evaluate("document.documentElement.scrollWidth<=360")
        page.click("#fix")
        assert "هشداری نشان ندادند" in page.inner_text("#out")
        page.click("#demo")
        page.fill("#b", "<img alt=test>")
        assert not page.locator("#fix").is_visible()
        page.click("#check")
        assert not page.locator("img").count()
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
