"""Browser-level regression checks for the self-contained dashboard."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

from veridicta.dashboard import render_dashboard, summarize


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "dist/release-candidate/two-domain-dashboard-reviewed-dec8.html"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def visible_cases(page):
    return page.locator("tr[data-case]:visible").count()


def main():
    if not REPORT.is_file() or not EDGE.is_file():
        raise ValueError("generate the two-domain dashboard and use installed Edge before this check")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE), headless=True,
                                              args=["--disable-background-networking", "--no-first-run"])
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.route("http**", lambda route: route.abort())
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(REPORT.resolve().as_uri())
            assert visible_cases(page) == 12
            assert page.locator("article[data-passport]:visible").count() == 2
            assert "6 finding or review cases" in page.locator(".stats").inner_text()
            assert "1 invalid initial-state cases" in page.locator(".stats").inner_text()
            assert page.locator("a:has-text('Open complete JSON Passport')").count() == 2
            assert page.locator("a:has-text('Open detailed HTML Passport')").count() == 2
            page.get_by_role("button", name="Clean").click()
            assert visible_cases(page) == 5
            assert page.locator("article[data-passport]:visible").count() == 2
            assert "Active filter: Clean" in page.locator("#matches").inner_text()
            page.get_by_role("button", name="Findings").click()
            assert visible_cases(page) == 6
            page.get_by_role("button", name="Invalid").click()
            assert visible_cases(page) == 1
            assert page.locator("tr[data-case]:visible").first.locator("th").inner_text() == "invalid_initial"
            page.get_by_role("button", name="All").click()
            page.locator("#query").fill("one_cent_cap")
            assert visible_cases(page) == 1
            assert page.locator("tr[data-case]:visible").first.locator("th").inner_text() == "one_cent_cap"
            page.get_by_role("button", name="Findings").click()
            assert visible_cases(page) == 1
            page.get_by_role("button", name="Clean").click()
            assert visible_cases(page) == 0 and page.locator("#empty").is_visible()
            assert "0 matching cases" in page.locator("#matches").inner_text()
            page.get_by_role("button", name="Clear search").click()
            assert visible_cases(page) == 5 and not page.locator("#empty").is_visible()
            page.get_by_role("button", name="All").click()
            page.screenshot(path=str(ROOT / "dist/release-candidate/two-domain-dashboard-reviewed-dec8.png"),
                            full_page=True)
            row = page.locator("tr[data-case]").filter(has=page.get_by_role("rowheader", name="one_cent_cap"))
            row.get_by_text("Technical details").click()
            assert "seeded_regression_fixed" in row.inner_text()
            page.set_viewport_size({"width": 390, "height": 844})
            assert visible_cases(page) == 12
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
            with tempfile.TemporaryDirectory() as folder:
                temp = Path(folder)
                report = {"kind": "software_change_passport", "change_id": "<script>bad</script>",
                          "mode": "paired_recorded_observations", "cases": [{"id": "<img src=x>",
                          "status": "clean"}], "risk_flags": [], "limitations": ["<unsafe>"]}
                (temp / "safe.html").write_text(render_dashboard([summarize("unsafe.json", report)]),
                                                  encoding="utf-8")
                page.goto((temp / "safe.html").as_uri())
                assert page.locator("script").count() == 1 and page.locator("img").count() == 0
                assert "<img src=x>" in page.locator("tr[data-case]").inner_text()
                (temp / "bad.json").write_text(json.dumps({"kind": "unknown"}), encoding="utf-8")
                process = subprocess.run([sys.executable, "-B", "-m", "veridicta", "dashboard",
                                          str(temp / "bad.json"), "--html", str(temp / "bad.html")],
                                         cwd=ROOT, capture_output=True, text=True, timeout=15)
                assert process.returncode == 2 and not (temp / "bad.html").exists()
            assert not errors, errors
            print(json.dumps({"browser": "installed Edge, headless", "all_cases": 12,
                              "clean_cases": 5, "finding_or_review_cases": 6, "invalid_cases": 1,
                              "combined_search_filter": "passed", "empty_state": "passed",
                              "malformed_rejected": True, "html_escaped": True,
                              "mobile_no_horizontal_overflow": True, "page_errors": len(errors)}, sort_keys=True))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
