"""Check both languages at desktop and mobile sizes with a local axe-core script."""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    axe = Path(sys.argv[1]).read_text(encoding="utf8")
    failures = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for width in (320, 1280):
            page = browser.new_page(
                viewport={"width": width, "height": 850}, offline=True
            )
            page.goto((Path(__file__).resolve().parents[1] / "review.html").as_uri())
            page.evaluate(axe)
            for lang in ("en", "fa"):
                if lang == "fa":
                    page.click("#lang")
                assert page.locator("html").get_attribute("lang") == lang
                page.click("#clear")
                page.click("#batch-clear")
                for state in ("empty", "results"):
                    if state == "results":
                        page.click("#slot-demo")
                        page.click("#batch-demo")
                        page.locator(".row-review summary").first.click()
                        page.locator(".row-review textarea").first.wait_for()
                        page.locator("#limits").click()
                        assert page.locator("#out dd").all_text_contents() == [
                            "{reference}",
                            "{ref}",
                        ]
                    assert page.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth"
                    )
                    issues = page.evaluate(
                        """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(x=>[x.id,x.nodes.map(n=>n.target)])"""
                    )
                    print(width, lang, state, issues)
                    failures += len(issues)
                    if state == "results":
                        page.locator("#limits").click()
            page.close()
        browser.close()
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
