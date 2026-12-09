"""Run against a local uvicorn instance with MARKET_PROVIDER=disabled."""
from playwright.sync_api import sync_playwright
import os
url=os.getenv('TEST_BASE_URL','http://127.0.0.1:8765')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url);page.wait_for_function("document.querySelector('#status').textContent.includes('disabled')")
    page.locator('#claim').fill('Guaranteed returns buy now');page.locator('#research button').click();page.locator('#research-result').get_by_text('unverified',exact=True).wait_for();page.locator('#research-result').get_by_text('MARKET DATA UNAVAILABLE',exact=True).wait_for()
    page.locator('[data-scenario=poison]').click();page.locator('#shock-result').get_by_text('blocked',exact=True).wait_for()
    page.locator('#risk-form button[type=submit]').click();page.get_by_text('Allocation saved.',exact=True).wait_for()
    page.locator('#positions input').first.fill('50000');page.locator('#risk-form button[type=submit]').click();page.get_by_text('Allocation rejected.',exact=True).wait_for()
    page.reload();page.wait_for_function("document.querySelector('#positions input')?.value==='10000'")
    page.screenshot(path='clarivest-desktop.png',full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.reload();page.wait_for_function("document.querySelector('#status').textContent.includes('disabled')");assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path='clarivest-mobile.png',full_page=True)
    assert not errors,errors;browser.close();print('PASS: desktop/mobile render, claim quarantine, poison scenario, allocation save/reject, persistence, no overflow or uncaught JS errors')
