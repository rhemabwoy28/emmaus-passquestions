#!/usr/bin/env python3
"""Optional Chromium smoke check (python -m pip install playwright; playwright install chromium)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def run():
    handler = partial(QuietHandler, directory=ROOT)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
            for width in (320, 390, 768, 1440):
                page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme='light')
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                responses = []
                page.on('response', lambda r: responses.append(r.url))

                def check_accessibility():
                    axe_path = os.environ.get("AXE_PATH")
                    if not axe_path:
                        return
                    page.add_script_tag(path=axe_path)
                    violations = page.evaluate("""async () => (await axe.run({
                        runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa'] }
                    })).violations.map(x => [x.id, x.nodes.map(n => n.target)])""")
                    assert not violations, violations

                def open_page(path):
                    page.goto(base + path, wait_until="domcontentloaded")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), path

                open_page("bece/mathematics.html")
                assert not any(url.endswith("/assets/questions.js") for url in responses), responses
                if width <= 680:
                    page.get_by_role("button", name="Open menu").click()
                    page.get_by_role("navigation", name="Mobile").get_by_role("link", name="Start practising").click()
                else:
                    page.locator(".header-actions").get_by_role("link", name="Start practising").click()
                page.wait_for_url("**/practice.html")
                assert page.locator("#practice-subject").is_visible()
                check_accessibility()

                open_page("sign-in.html")
                assert not page.locator('input[type="tel"]').count()
                open_page("search.html?q=" + quote("Eshun is a good singer"))
                result = page.get_by_role("link", name="english · 1990 · Eshun is a good singer, ...?", exact=False)
                assert result.get_attribute("href") == "practice.html?question=engp-1990-22"
                result.click()
                page.wait_for_url("**/practice.html?question=engp-1990-22")
                assert page.locator(".quiz-question").inner_text() == "Eshun is a good singer, ...?"
                assert page.get_by_text("Question 1 of 1", exact=True).is_visible()
                page.locator('[data-practice-option="0"]').click()
                assert page.evaluate("document.activeElement.hasAttribute('data-practice-verdict')")
                page.get_by_role("button", name="See results").click()
                assert page.get_by_text("Individual question · not saved to your bests").is_visible()
                assert page.evaluate("localStorage.length === 0")
                page.locator('.review-item summary').first.click()
                assert page.get_by_text("Your answer:", exact=False).is_visible()
                assert page.get_by_text("Correct answer:", exact=False).is_visible()
                check_accessibility()
                page.get_by_role("button", name="Try again").click()
                assert page.locator(".quiz-question").inner_text() == "Eshun is a good singer, ...?"

                open_page("practice.html?subject=mathematics&year=1991&paper=1")
                assert page.get_by_text("Question 1 of 10", exact=True).is_visible()
                # Changing a control mid-run must not reclassify the completed set.
                assert page.locator("[data-practice-settings]").get_attribute("open") is None
                page.locator("[data-practice-settings] summary").click()
                page.locator("#practice-year").select_option("")
                page.locator("[data-practice-settings] summary").click()
                for i in range(10):
                    page.locator('[data-practice-option="0"]').click()
                    page.locator("[data-practice-next]").click()
                assert page.get_by_text("Best on this device:", exact=False).is_visible()
                assert page.evaluate("localStorage.getItem('emmaus:best:1991:1:mathematics') !== null")
                assert page.evaluate("localStorage.getItem('emmaus:best:all:1:mathematics') === null")
                page.get_by_role("button", name="Try again").click()
                assert page.locator("#practice-year").input_value() == "1991"

                open_page("practice.html?question=m-equa-2000-01")
                assert page.locator(".question-figure img").is_visible()
                assert page.locator(".question-figure img").evaluate("(img) => img.complete && img.naturalWidth > 0")
                assert page.locator('[data-practice-option="4"] .letter').inner_text() == "E"
                page.locator('[data-practice-option="3"]').click()
                page.get_by_role("button", name="See results").click()
                page.locator(".review-item summary").first.click()
                assert page.locator(".question-figure img").is_visible()
                open_page("practice.html?question=m-alge-1991-01")
                assert page.get_by_text("This question is unavailable.", exact=False).is_visible()
                open_page("practice.html?year=2002&subject=mathematics&paper=1")
                assert page.get_by_text("No questions match those filters.", exact=False).is_visible()
                open_page("bece/papers/2002/paper-1.html")
                assert page.get_by_role("link", name="Practise other years").is_visible()
                open_page("bece/topics/algebra.html")
                assert page.locator('.samples a').first.get_attribute('href').startswith('../../practice.html?question=')
                open_page("bece/topics/index.html")
                check_accessibility()
                open_page("leaderboard.html")
                assert page.get_by_role("heading", name="My progress").is_visible()
                assert page.locator('tbody tr').count() == 1
                assert not page.get_by_text('Demo Learner A').count()
                responses.clear()
                open_page("index.html")
                assert any(url.endswith("/assets/daily-questions.js") for url in responses)
                assert not any(url.endswith("/assets/questions.js") for url in responses)
                assert page.locator('.subject-card').count() == 10
                assert page.locator('.subject-card').first.bounding_box()['height'] >= 44
                assert page.get_by_role('searchbox').count() == 0
                check_accessibility()
                page.get_by_role('button', name='Switch to dark mode').click()
                assert page.locator('html').evaluate("el => el.classList.contains('dark')")
                page.reload()
                assert page.locator('html').evaluate("el => el.classList.contains('dark')")
                page.locator("[data-correct]").first.click()
                assert page.locator("[data-explanation]").is_visible()
                check_accessibility()
                assert not errors, errors
                page.close()
                print(f"PASS {width}px: navigation, search deep links, scoring, retry, filter accuracy and layout")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
