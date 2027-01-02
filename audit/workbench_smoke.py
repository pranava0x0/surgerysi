"""Offline browser check for the public entry point, controls and replay links."""
from pathlib import Path

from playwright.sync_api import sync_playwright


url = (Path(__file__).resolve().parents[1]/'docs/index.html').as_uri()
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    for width in (320, 390, 1366):
        page = browser.new_page(viewport={'width': width, 'height': 844}, offline=True)
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        page.click('#palette-open')
        page.fill('#cp-input', 'ureter')
        page.get_by_role('option', name='Ureter', exact=False).first.click()
        assert page.locator('#terms details[open] summary').all_text_contents() == ['Ureter']
        page.click('dialog[aria-labelledby="dialog-title"] .close')
        page.click('#palette-open')
        page.fill('#cp-input', 'Model workbench')
        page.locator('#cp-input').press('Enter')
        page.wait_for_selector('#wb-plot')
        page.evaluate('document.fonts.ready')

        def fits():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate("""()=>[...document.querySelectorAll('#im-workbench select, #im-workbench a')]
                .every(e=>!e.getClientRects().length || (e.getBoundingClientRect().right<=innerWidth+1 &&
                e.getBoundingClientRect().left>=-1 && e.scrollWidth<=e.clientWidth+1))""")

        fits()
        page.locator('#wb-cut').press('Home')
        assert '100 tool events' in page.inner_text('#wb-note')
        page.select_option('#wb-shape', 'ports')
        page.wait_for_url('**/motion/ports')
        page.locator('#wb-cut').press('ArrowRight')
        page.locator('#wb-cut').press('ArrowRight')
        assert '34 tool events' in page.inner_text('#wb-note')
        for task, case, lab, shape in [('activity', 'swap', 'ac', 'robot'),
                                       ('view', 'shift', 'av', 'ports'),
                                       ('overlay', 'deep', 'sf', 'ports')]:
            page.click('#wb-'+task)
            page.wait_for_selector('#wb-'+task+'[aria-current]')
            assert page.input_value('#wb-shape') == shape
            page.select_option('#wb-case', case)
            fits()
            for link in page.locator('#wb-src-'+task+' a[data-ps-path]').all():
                assert link.evaluate("a=>a.href.endsWith(a.dataset.psPath)")
            page.click('#wb-lab')
            page.wait_for_selector('#'+lab+'-panel')
            assert page.input_value('#'+lab+'-case') == case
            assert page.input_value('#'+lab+'-kind') == shape
            page.click('#im-work-link')
            page.wait_for_selector('#wb-'+task+'[aria-current]')
            assert page.input_value('#wb-case') == case
        assert not errors, errors
        page.close()
    browser.close()
