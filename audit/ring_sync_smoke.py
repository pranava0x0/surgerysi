"""Offline RP3 practice states within the existing Rings entry point."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
data = json.loads((root/'docs/sync-data.js').read_text().split(' = ')[1][:-2])
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    print('Chromium',browser.version)
    for width in (320,360,375,390,430,768,820,1024,1280,1440):
        errors = []
        mobile = width<500
        page = browser.new_page(offline=True,has_touch=mobile,viewport=dict(width=width,height=844))
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_default_timeout(4000)
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link = page.locator('.im-tabs a[href="#imaging/rings"]')
        link.tap() if mobile else link.press('Enter')
        page.wait_for_selector('#rp-verdict[data-state=right]')
        page.locator('#rs-study summary').press('Enter')
        page.wait_for_selector('#rs-answers')
        painted = {}
        for mode in ('sync','late','still'):
            button = page.locator('[data-sync="'+mode+'"]')
            button.tap() if mobile else button.press('Space')
            assert button.get_attribute('aria-pressed')=='true'
            assert page.locator('#rs-study [aria-pressed=true]').count()==1
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            answers = page.locator('#rs-answers b').all_inner_texts()
            scores = page.locator('#rs-answers span+span').all_inner_texts()
            for i,method in enumerate(('blind','paired','learned')):
                val,call = data['states'][mode][method]
                assert answers[i]==('Answer' if call else 'Withhold')
                assert abs(float(scores[i])-val)<.00051
            painted[mode] = page.evaluate("""()=>['ref','echo'].map(id=>{
                const c=document.getElementById('rs-'+id).getContext('2d')
                // Sample sector centers, away from antialiased boundaries and labels.
                return Array.from({length:6},(_,i)=>Array.from({length:40},(_,j)=>{
                    const a=(j/20-.5)*Math.PI
                    const x=150*i+75+53*Math.cos(a), y=75+53*Math.sin(a)
                    return c.getImageData(x,y,1,1).data[id==='ref'?1:0]
                }))
            })""")
        def distance(a,b):
            return max(abs(x-y) for x,y in zip(a,b))
        for i in range(6):
            assert distance(painted['sync'][0][i],painted['late'][0][i])<=2
            assert distance(painted['sync'][1][i-1],painted['late'][1][i])<=2
            assert distance(painted['sync'][1][i],painted['late'][1][i])>20
            for row in painted['still']:
                assert distance(row[0],row[i])<=2
        assert not errors,errors
        print('PASS',width)
        page.close()
    browser.close()
