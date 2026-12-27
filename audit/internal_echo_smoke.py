"""Offline EE2 entry point. Pass the Python executable with NumPy."""
from pathlib import Path
import json
import subprocess
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
expected = json.loads(subprocess.check_output([sys.argv[1],'-B','-c',"""
import json, numpy as np
import internal_echo as ee
raw=json.loads((ee.ROOT/'docs/internal-weights.js').read_text().split(' = ')[1][:-2])
w=[[np.array(v) for v in arm] for arm in raw['weights']]
base=ee.generate('demo')
out={}
for mode in ee.MODES[1:]:
    b=ee.scene(base,mode,np.zeros(len(base),bool))
    p,e=[ee.encode(x,y)[0] for x,y in zip(ee.features(b),w)]
    out[mode]=np.stack([ee.gap(p,e),ee.gap(p,e,False)],-1).tolist()
print(json.dumps([out,[raw['cut'],raw['fixed']]]))
"""],cwd=root/'research',text=True))
scenes,cuts = expected
with sync_playwright() as p:
    browser = p.chromium.launch()
    print('Chromium',browser.version)
    for width in [320,360,375,390,430,768,820,1024,1280,1440]:
        page = browser.new_page(offline=True,has_touch=width<500,viewport=dict(width=width,height=844))
        page.set_default_timeout(4000)
        errors = []
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link = page.locator('.im-tabs a[href="#imaging/inside"]')
        if width<500:
            link.tap()
        else:
            link.press('Enter')
        page.wait_for_selector('#ix-comparison .ix-rank')
        assert link.get_attribute('aria-current')=='page'
        assert page.locator('.ix-rank b').all_inner_texts()==['A · right','B · wrong','Unsure']
        page.locator('#ix-map').press('Space')
        assert page.locator('#ix-p').get_attribute('height')=='8'
        page.select_option('#ix-mode','mirror')
        assert page.locator('.ix-rank b').first.inner_text()=='Unsure'
        for summary in page.locator('#im-inside summary').element_handles():
            summary.press('Enter')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.reload()
        page.wait_for_selector('#ix-comparison .ix-rank')
        if width==390:
            rows=page.evaluate("""()=>{
              const e=k=>document.getElementById('ix-'+k), out=[];
              for(let i=0;i<8;i++){
                e('next').click();
                for(const opt of e('mode').options){
                  e('mode').value=opt.value;e('mode').dispatchEvent(new Event('change'));
                  for(let q=0;q<2;q++){
                    for(let s=0;s<2;s++){
                      const scores=Array.from(document.querySelectorAll('.ix-rank'),r=>[+r.dataset.gap,r.querySelector('b').innerText]);
                      out.push([i,opt.value,q,s,scores]);
                      e('swap').click();
                    }
                    e('query').click();
                  }
                }
              }
              return out;
            }""")
            diffs=[]
            for i,mode,q,s,scores in rows:
                assert scores[2]==[0,'Unsure']
                for j,z in enumerate(scenes[mode][i][q]):
                    diffs.append(abs(abs(z)-scores[j][0]))
                    answer=int(z<0)^s
                    label='Unsure' if abs(z)<cuts[j] else 'AB'[answer]+' · '+('right' if q^s==answer else 'wrong')
                    assert scores[j][1]==label,(mode,q,s,label,scores)
            assert len(diffs)==320 and max(diffs)<1e-10
            print('PASS',len(rows),'states, max gap difference',max(diffs))
        page.click('.im-tabs a[href="#imaging"]')
        page.wait_for_selector('#im-time')
        assert not page.is_visible('#im-inside')
        assert not errors,errors
        print('PASS',width)
        page.close()
    browser.close()
