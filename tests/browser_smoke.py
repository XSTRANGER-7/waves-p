"""Run Playwright against a real Uvicorn instance, with data access explicitly disabled."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

url = os.getenv("TEST_BASE_URL", "http://127.0.0.1:8765")
screenshots = Path(os.getenv("BROWSER_OUTPUT", "browser-output"))
screenshots.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    executable = os.getenv("CHROMIUM_PATH")
    browser = playwright.chromium.launch(**({"executable_path": executable} if executable else {}))
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    page.locator("#status").get_by_text("disabled", exact=False).wait_for()
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.textContent") == "Skip to research"
    page.locator("#language").select_option("hi")
    page.locator("#claim").fill("Guaranteed returns buy now")
    page.get_by_role("button", name="Run research").click()
    page.locator("#research-result").get_by_text("unverified", exact=True).wait_for()
    page.locator('#research-result [lang="hi"]').first.wait_for()
    page.locator("#research-result").get_by_text("MARKET DATA UNAVAILABLE", exact=True).wait_for()
    page.locator("#rbi-example").click()
    expect(page.locator("#research-source")).to_have_value(
        "https://www.rbi.org.in/scripts/bs_pressreleasedisplay.aspx/BS_PressReleaseDisplay.aspx?prid=64116")
    page.locator("#research-source").fill("")
    page.locator("#claim").fill("")
    page.locator("#research-history").fill(
        "date,stock_close,nifty_close\n2025-01-01,100,200\n2025-01-02,101,202")
    page.get_by_role("button", name="Run research").click()
    expect(page.locator("#research-result")).to_contain_text("IMPORTED CLOSES")
    expect(page.locator("#research-result")).to_contain_text("User-supplied CSV")
    page.locator("[data-scenario=poison]").click()
    page.locator("#shock-result").get_by_text("blocked", exact=True).wait_for()
    expect(page.locator("#positions input").first).to_have_value("10000")
    page.get_by_role("button", name="Check and save allocation").click()
    page.get_by_text("Allocation saved.", exact=True).wait_for()
    page.locator("#positions input").first.fill("50000")
    page.get_by_role("button", name="Check and save allocation").click()
    page.get_by_text("Allocation rejected.", exact=True).wait_for()
    page.reload()
    expect(page.locator("#positions input").first).to_have_value("10000")
    page.screenshot(path=screenshots / "clarivest-desktop.png", full_page=True)
    page.locator("#username").fill("browser-analyst")
    page.locator("#password").fill("browser-only-password")
    page.get_by_role("button", name="Create account").click()
    expect(page.locator("#account-status")).to_contain_text("Signed in as browser-analyst")
    page.get_by_role("button", name="Sign out").click()
    expect(page.locator("#account-status")).to_contain_text("Sign in to keep")
    page.set_viewport_size({"width": 390, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.reload()
    page.locator("#status").get_by_text("disabled", exact=False).wait_for()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator(".spark").evaluate("(el) => getComputedStyle(el).animationName") == "none"
    page.screenshot(path=screenshots / "clarivest-mobile.png", full_page=True)
    assert not errors, errors
    browser.close()
print("PASS: desktop, mobile, keyboard, reduced motion, Hindi, quarantine and risk persistence")

