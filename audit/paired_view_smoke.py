"""Exercise both specialty paths and compare the lab readout with the receipt."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = (root/'docs/index.html').as_uri()
tests = json.loads((root/'reports/paired-view.json').read_text())['tests']

with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    for width in (320, 390, 1366):
        page = browser.new_page(offline=True, viewport=dict(width=width, height=844))
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        if page.is_visible('#hamburger'):
            page.click('#hamburger')
        page.click('nav a[href="#imaging"]')
        page.click('.im-tabs a[href="#imaging/paired"]')
        page.wait_for_selector('#pv-lab')
        for kind in ('ring', 'ports'):
            page.select_option('#pv-geometry', kind)
            page.wait_for_selector('#pv-'+kind)
            for key in ('offset', 'accurate', 'slip', 'donor'):
                page.select_option('#pv-case', key)
                expected = tests[kind][key]
                for method, value in expected['mean'].items():
                    assert page.inner_text(f'[data-method="{method}"] b') == f'{value:.2f} px'
                assert str(expected['calls']['learned']['wrong']) in page.inner_text('#pv-calls')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.locator('#pv-tick').press('Home')
                assert 'visible' in page.inner_text('#pv-explain')
                page.locator('#pv-tick').press('End')
                assert 'px' in page.inner_text('#pv-explain')
        page.click('#pv-mask summary')
        page.select_option('#pv-grid', '4')
        assert '8.91' in page.inner_text('#pv-mask-result')
        for route, kind in [('cardiothoracic/adult', 'ring'), ('urogynecology/prolapse', 'ports')]:
            page.goto(url+'#'+route)
            page.click('.specialty:visible a[href^="#imaging/paired"]')
            page.wait_for_selector('#pv-'+kind)
            assert page.input_value('#pv-geometry') == kind
        assert not errors, errors
        print('PASS', width)
        page.close()
    browser.close()
