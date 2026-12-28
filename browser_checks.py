"""Optional developer smoke test. Requires Playwright and Chromium."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check_csv_review(page):
    page.click("#lang")
    page.click("#batch-demo")
    assert page.inner_text("#batch-status") == "6 of 7 rows flagged."
    assert "negation" in page.inner_text("#batch-caution")
    records = page.locator("#batch-results > li")
    assert records.count() == 6
    assert [records.nth(i).get_attribute("value") for i in range(6)] == [
        "1",
        "2",
        "3",
        "4",
        "5",
        "6",
    ]
    assert all("Numbers" in line for line in records.all_text_contents()[:2])
    assert all("Year-first dates" in line for line in records.all_text_contents()[2:4])
    assert records.nth(0).locator("dd").all_text_contents() == ["£300", "£380"]
    assert records.nth(2).locator("dd").all_text_contents() == [
        "2027-04-08",
        "2027-04-09",
    ]
    currency = records.nth(4).locator('[data-warning="currency_mismatch"]')
    assert currency.locator("dd").all_text_contents() == ["€50", "£50"]
    assert records.nth(5).locator("dd").all_text_contents() == [
        "10%",
        "No value found",
    ]
    with page.expect_download() as file:
        page.click("#batch-download")
    assert file.value.suggested_filename == "persianbridge-review.csv"
    assert Path(file.value.path()).read_text() == (
        "row,warnings\n1,number_mismatch\n2,number_mismatch\n"
        "3,date_mismatch\n4,date_mismatch\n"
        "5,number_mismatch;currency_mismatch\n6,percent_mismatch\n"
    )
    page.click("#lang")
    assert "ردیف" in page.inner_text("#batch-status")
    assert "موارد حذف‌شده" in page.inner_text("#batch-caution")
    assert "تاریخ" in records.nth(2).inner_text()
    assert records.nth(0).locator("dd").all_text_contents() == ["£۳۰۰", "£۳۸۰"]
    assert page.evaluate("document.documentElement.scrollWidth<=360")
    page.click("#lang")

    def load_csv(content, expected):
        page.set_input_files(
            "#batch-file",
            {"name": "pairs.csv", "mimeType": "text/csv", "buffer": content},
        )
        expect(page.locator("#batch-status")).to_contain_text(expected)

    # The extra column and multiline quoted cell do not change data-row numbering.
    load_csv(
        (
            "\ufeffid,target,source\r\n"
            'a,"مبلغ ۵۰ پوند است.\r\n""تایید""","Amount, ""confirmed"": 50 pounds."\r\n'
            "b,هزینه £۳۸۰.,Fee £300.\r\n"
            "c,ارائه شد.,Submitted.\r\n"
            "d,,Hearing: 2027/04/09.\r\n"
        ).encode("utf-8"),
        "2 of 4 rows flagged.",
    )
    assert [records.nth(i).get_attribute("value") for i in range(2)] == ["2", "4"]
    assert "Translation missing." in records.nth(1).inner_text()
    load_csv(b"source,target\nOK,OK", "0 of 1 rows flagged.")
    assert records.count() == 0
    assert "negation" in page.inner_text("#batch-caution")
    load_csv(
        Path("examples/translate-toolkit-fa.csv").read_bytes(),
        "1 of 3 rows flagged.",
    )
    assert records.count() == 1
    assert records.first.get_attribute("value") == "1"
    assert records.first.locator("dd").all_text_contents() == ["£175.5", "£157.5"]
    load_csv(
        Path("examples/browser-terms-benchmark.csv").read_bytes(),
        "16 of 30 rows flagged.",
    )
    assert records.count() == 16
    assert records.nth(0).get_attribute("value") == "1"
    assert records.nth(0).locator("dd").all_text_contents() == ["ZX-28", "ZY-28"]
    changed_currency = page.locator('[data-warning="written_currency_mismatch"]').first
    assert changed_currency.locator("dd").all_text_contents() == ["70 euros", "70 پوند"]
    changed_unit = page.locator('[data-warning="unit_mismatch"]').first
    assert changed_unit.locator("dd").all_text_contents() == ["8 km", "8 متر"]
    with page.expect_download() as report:
        page.click("#batch-download")
    exported = Path(report.value.path()).read_text().splitlines()
    assert "1,identifier_mismatch" in exported
    assert "5,written_currency_mismatch" in exported
    assert "9,unit_mismatch" in exported
    assert "25,negation_review" in exported
    assert "29,number_order_review" in exported
    load_csv(Path("examples/follow-up.csv").read_bytes(), "3 of 6 rows flagged.")
    assert [row.get_attribute("value") for row in records.all()] == ["1", "2", "3"]
    assert records.first.locator("dd").all_text_contents() == ["AB-204", "AB-240"]
    assert records.nth(1).locator("dd").all_text_contents() == [
        "80, 15, 65",
        "80, 65, 15",
    ]
    with page.expect_download() as download:
        page.click("#batch-download")
    assert Path(download.value.path()).read_text().splitlines() == [
        "row,warnings",
        "1,identifier_mismatch",
        "2,number_order_review",
        "3,negation_review",
    ]
    load_csv(b"source,target,source\na,b,c", "unique column headers")
    load_csv(b"source,target\na,b\nmissing", "Row 2")
    load_csv(b'source,target\n"unclosed,b', "Check the CSV quotes")
    load_csv(b"source,target\n", "Add at least one data row")
    load_csv(b"source,target\n\xff,b", "Could not read the file as UTF-8")
    load_csv(b"source,target\n" + b"a,b\n" * 2001, "more than 2,000")
    load_csv(b" " * (2 * 1024 * 1024 + 1), "no larger than 2 MiB")
    assert records.count() == 0
    assert page.locator("#batch-download").is_disabled()
    page.click("#batch-demo")
    page.click("#batch-clear")
    assert page.locator("#batch-file:focus").count()
    assert page.input_value("#batch-file") == ""
    assert page.inner_text("#batch-status") == ""
    assert page.locator("#batch-caution").is_hidden()
    assert records.count() == 0 and page.locator("#batch-download").is_disabled()
    print(
        "PASS CSV sample, UTF-8, quoted records, validation, local report, Persian and reset"
    )


def check_handover(page):
    page.click("#context-demo")
    assert page.inner_text("#batch-status") == "4 of 8 rows flagged."
    assert [
        entry.get_attribute("data-warning")
        for entry in page.locator(".batch-warnings li").all()
    ] == ["party_review", "modality_review", "weekday_review", "timing_review"]
    assert page.locator(".batch-warnings dd").first.inner_text() == "tenant"
    page.click("#batch-demo")
    first = page.locator(".row-review").first
    first.locator("summary").click()
    edit, note = first.locator("textarea").nth(0), first.locator("textarea").nth(1)
    confirm = first.locator("input")
    assert "۳۸۰" in edit.input_value()
    assert page.locator("#hand-download").is_disabled()
    edit.fill("هزینه درخواست: £۳۰۰.")
    assert confirm.is_disabled()
    first.locator("button").click()
    expect(first.locator("[role=status]")).to_contain_text("No warnings")
    note.fill("Verified with example\n<img> =123")
    confirm.check()
    expect(page.locator("#handover-summary")).to_contain_text("Clear on recheck: 1")
    expect(page.locator("#handover-summary")).to_contain_text("Marked reviewed: 1")
    page.check("#hand-opt")
    with page.expect_download() as report:
        page.click("#hand-download")
    body = Path(report.value.path()).read_text()
    assert report.value.suggested_filename == "persianbridge-handover.txt"
    assert 'Source: "£300"' in body and 'Translation: "£380"' in body
    assert "After recheck" in body and "Marked as reviewed" in body
    assert "Verified with example\\n<img>" in body and "Application fee" not in body
    with page.expect_download() as codes:
        page.click("#batch-download")
    csv = Path(codes.value.path()).read_text()
    assert "Verified" not in csv and "£" not in csv and "1,number_mismatch" in csv
    page.click("#lang")
    assert page.locator("#hand-download").is_disabled()
    assert confirm.is_checked() and "Verified" in note.input_value()
    assert "۳۰۰" in edit.input_value() and not page.locator("img").count()
    edit.fill("هزینه درخواست: £۴۲۰.")
    assert not confirm.is_checked() and confirm.is_disabled()
    first.locator("button").click()
    expect(first.locator("[role=status]")).to_contain_text("اعداد")
    page.click("#lang")
    page.click("#batch-clear")
    assert page.locator("#handover").is_hidden()
    assert not page.locator(".row-review").count()
    assert not page.is_checked("#hand-opt")
    assert not page.inner_text("#handover-summary")
    print("PASS handover, privacy, recheck, edit invalidation and clear")


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(viewport={"width": 980, "height": 740}, offline=True)
        external = []
        page.on(
            "request",
            lambda r: (
                external.append(r.url)
                if not r.url.startswith(("file:", "blob:"))
                else None
            ),
        )
        page.goto(Path("review.html").resolve().as_uri())
        assert page.locator("#offline-download").is_hidden()
        feedback_url = (
            "https://github.com/kashkolitranslations-creator/persianbridge-ai"
            "/issues/new?template=pilot-feedback.md"
        )
        assert page.get_attribute("#pilot-feedback", "href") == feedback_url
        assert "Share pilot feedback" in page.inner_text("#pilot-feedback")
        page.click("#slot-demo")
        assert page.locator("#out dd").all_text_contents() == ["{reference}", "{ref}"]
        assert page.locator("#fix").is_hidden()
        page.click("#clear")
        no_warnings = "No warnings from these checks."
        for a, b, expected in [
            ("£10 €20", "£20 €10", "Currency"),
            ("Hi {person}", "سلام {name}", "Placeholders differ"),
            ("%s then %d", "%d و %s", "Placeholders differ"),
            ("{a} then {b}", "{b} و {a}", no_warnings),
            ("No records", "هیچ رکوردی وجود ندارد", no_warnings),
            ("No records", "رکورد موجود است", "Possible change"),
            (
                "The £45 fee is not refundable.",
                "هزینهٔ ۴۵ پوندی قابل استرداد است.",
                "Possible change",
            ),
            ("قابل استرداد نیست", "Refundable", "Possible change"),
            ("Not refundable", "قابل استرداد نیست", no_warnings),
            (
                "The £45 fee is refundable.",
                "هزینهٔ ۴۵ یورویی قابل استرداد است.",
                "Currency",
            ),
            ("12 returned, 21 accepted", "۲۱ برگشت، ۱۲ پذیرفته شد", "different order"),
            ("Invoice AB-12, fee £39", "فاکتور AB-۲۱ مبلغ £۳۸", "Numbers differ"),
            ("References AB-12, CD-34", "مراجع CD-۳۴ و AB-۱۲", no_warnings),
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
        page.fill("#a", "Invoice AB-204")
        page.fill("#b", "فاکتور AB-۲۴۰")
        page.click("#check")
        assert page.locator("#out dd").all_text_contents() == ["AB-204", "AB-240"]
        page.click("#lang")
        assert page.locator("#out dd").all_text_contents() == ["AB-۲۰۴", "AB-۲۴۰"]
        page.fill("#b", "فاکتور AB-۲۰۴")
        assert page.locator("#out dd").count() == 0
        page.click("#lang")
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
        check_csv_review(page)
        check_handover(page)
        assert not external
        print(
            "PASS demo, Persian RTL, mobile width, keyboard focus after clear, no external requests"
        )
        browser.close()


if __name__ == "__main__":
    run()
