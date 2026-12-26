"""Optional browser checks. Requires Playwright with Chromium installed."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1]/'reports/ecosystem-map.html').as_uri()
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    for width in (390, 900, 1366):
        page = browser.new_page(viewport={'width':width,'height':844}, offline=True)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.fill('#search','Jmees')
        page.locator('#list button').press('Enter')
        assert page.locator('#detail h2').inner_text() == 'Jmees'
        page.locator('g[aria-label="Explore Showa Medical University"]').press('Enter')
        assert 'Showa' in page.locator('#detail h2').inner_text()
        page.fill('#search','')
        page.select_option('#category','person')
        assert page.locator('#list button').count() == page.evaluate('D.people.length')
        failures = page.evaluate("""() => {
            const bad=[];
            for (const id of nodes.keys()){
                select(id);
                if (document.documentElement.scrollWidth > innerWidth ||
                    document.querySelector('#detail h2').textContent!==nodes.get(id).name) bad.push(id);
            }
            return bad;
        }""")
        assert not failures and not errors,(width, failures,errors)
        print(width,'PASS')
        page.close()
    browser.close()
