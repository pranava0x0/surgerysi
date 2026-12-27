"""Offline RP2 chart against the receipt, including the old Rings entry point."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
results = json.loads((root/'reports/ring-reject-receipt.json').read_text())['results']
with sync_playwright() as p:
    browser = p.chromium.launch()
    print('Chromium',browser.version)
    for width in (320,360,375,390,430,768,820,1024,1280,1440):
        errors = []
        page = browser.new_page(offline=True,has_touch=width<500,viewport=dict(width=width,height=844))
        page.set_default_timeout(4000)
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link = page.locator('.im-tabs a[href="#imaging/rings"]')
        link.tap() if width<500 else link.press('Enter')
        page.wait_for_selector('#rp-verdict[data-state=right]')
        page.locator('#rr-study summary').press('Enter')
        page.wait_for_selector('#rr-output')
        page.select_option('#rr-sensor','stale')
        assert 'undefined' in page.inner_text('#rr-note')
        page.locator('.rr-switch button').last.press('Space')
        assert 'Retrospective' in page.inner_text('#rr-note')
        rows = page.evaluate("""()=>{
          const e=k=>document.getElementById('rr-'+k), out=[]
          for (const opt of e('method').options) for (const sensor of e('sensor').options){
            e('method').value=opt.value
            e('sensor').value=sensor.value
            e('sensor').dispatchEvent(new Event('change'))
            document.querySelectorAll('.rr-switch button').forEach((b,i)=>{
              b.click()
              const n=s=>e('cells').querySelectorAll(s).length
              const bars=Array.from(e('bars').querySelectorAll('b'),x=>Number(x.innerText))
              out.push([sensor.value,opt.value,i,n('i'),n('.rr-good'),n('.rr-bad'),bars,
                        document.documentElement.scrollWidth<=innerWidth &&
                        e('output').scrollWidth<=e('output').clientWidth])
            })
          }
          return out
        }""")
        assert len(rows)==32
        for sensor,method,i,n,right,wrong,bars,fits in rows:
            v = results[sensor]['policies'][method]['rows']
            key = 'top80_' if i else ''
            assert fits and n==320
            assert v['ordinary'][key+'calls']==right+wrong
            assert v['ordinary'][key+'wrong']==wrong
            assert bars==[v[k][key+'calls'] for k in ('unrelated','partial','outside')]
        assert not errors,errors
        print('PASS',width,len(rows))
        page.close()
    browser.close()
