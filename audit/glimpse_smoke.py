"""Offline PM2 route, single-choice lock and browser/reader parity."""
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'research'))
import one_glimpse as pm

url = (root/'docs/index.html').as_uri()
saved = json.loads((root/'reports/one-glimpse-receipt.json').read_text())
rates = pm.smoothed({divmod(i,4):pair for i,pair in enumerate(saved['training'])})
cal = pm.smoothed(dict(enumerate(saved['calibration'])))
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    print('Chromium',browser.version)
    for width in (320,390,740,768,960,961,1024,1150,1280,1440):
        errors = []
        page = browser.new_page(viewport=dict(width=width,height=844), offline=True,
                                reduced_motion='reduce',has_touch=width<=390)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_default_timeout(3000)
        page.goto(url+'#memory')
        page.locator('#memory a[href="#glimpse"]').press('Enter')
        page.wait_for_selector('#glimpse')
        page.evaluate('document.fonts.ready')
        assert page.locator('#gl-times button').count() == 7
        assert page.locator('#gl-next').bounding_box()['y'] < 840
        if width<=390:
            page.tap('#gl-times button:nth-child(4)')
        else:
            page.locator('#gl-times button').nth(3).press('Space')
        assert 'hid both' in page.inner_text('#gl-hint')
        assert page.is_disabled('#gl-times button:nth-child(3)')
        page.locator('#gl-times button').nth(2).press('Enter')
        assert page.inner_text('#gl-capture')=='Frame 4'
        page.click('#gl-reset')
        page.locator('#gl-ask').press('Enter')
        assert page.inner_text('#gl-capture')=='Frame 3'
        assert 'Correct' in page.inner_text('#gl-response')
        page.click('#gl-twin')
        assert 'above' in page.inner_text('#gl-response')
        page.click('#gl-shift')
        for summary in page.locator('#glimpse summary').element_handles():
            summary.press('Enter')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert '317' in page.inner_text('#glimpse table')
        page.reload()
        page.wait_for_selector('#glimpse')
        if width==390:
            rows = page.evaluate("""() => {
              const el = k=>document.getElementById('gl-'+k), rows=[];
              for(let i=0;i<6;i++){
                for(let h=0;h<2;h++){
                  el('ask').click();
                  const chosen=el('capture').textContent;
                  el('reset').click();
                  for(let j=0;j<7;j++){
                    el('times').children[j].click();
                    for(let s=0;s<2;s++){
                      rows.push([i,h,j+1,s,chosen,Number(el('fill').dataset.probability)]);
                      el('twin').click();
                    }
                    el('reset').click();
                  }
                  el('shift').click();
                }
                el('next').click();
              }
              return rows;
            }""")
            assert len(rows)==168
            for i,h,t,s,chosen,value in rows:
                rails, program, mount = pm.world(8434000+i)
                assert chosen=='Frame '+str(pm.choose(rails,rates))
                image=pm.render(program,mount,t,(-1)**(i+s),bool(h))
                assert abs(value-pm.read(pm.moment(image),cal)[0])<1e-12
            print('PASS',len(rows),'probabilities')
        page.click('.gl-top a')
        page.wait_for_selector('#memory')
        assert not errors, errors
        print('PASS',width)
        page.close()
    browser.close()
