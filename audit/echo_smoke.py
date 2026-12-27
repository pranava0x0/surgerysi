"""EE1 offline guide path and cross-runtime scores. Pass a NumPy Python executable."""
from pathlib import Path
import json
import subprocess
import sys
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
expected=json.loads(subprocess.check_output([sys.argv[1],'-B','-c',"""
import json, numpy as np
import echo_encoder as ee
models=json.loads((ee.ROOT/'docs/echo-weights.js').read_text().split(' = ')[1][:-2])
w=[[np.array(a) for a in arm] for arm in models['weights']]
batch=ee.materialize('demo')
print(json.dumps({s:ee.learned(ee.inputs(ee.corrupt(batch,s)),w).tolist() for s in ee.SCENES}))
"""],cwd=root/'research',text=True))
with sync_playwright() as p:
    browser=p.chromium.launch()
    print('Chromium',browser.version)
    for width in [320,390,768,1024,1440]:
        page=browser.new_page(offline=True,has_touch=width<=390,viewport=dict(width=width,height=844))
        page.set_default_timeout(4000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link=page.locator('a[href="#imaging/match"]').filter(has_text='Match').first
        if width<=390:
            link.tap()
        else:
            link.press('Enter')
        page.wait_for_selector('#im-match')
        assert page.inner_text('#ee-choice')=='Pick B · correct'
        assert page.locator('#ee-strip').bounding_box()['y']<700
        page.locator('#ee-strip').press('End')
        assert page.inner_text('#ee-local').startswith('Strip 24')
        page.select_option('#ee-tag','stale77')
        assert page.inner_text('#ee-valid').startswith('Withheld')
        page.select_option('#ee-tag','signError')
        assert page.inner_text('#ee-valid').startswith('Invalid')
        page.select_option('#ee-mode','reverse')
        assert page.inner_text('#ee-choice')=='Pick A · wrong'
        page.click('#ee-swap')
        assert page.inner_text('#ee-choice')=='Pick B · wrong'
        page.click('#ee-other')
        for summary in page.locator('#im-match summary').element_handles():
            summary.press('Enter')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.reload()
        page.wait_for_selector('#ee-answer[data-margin]')
        if width==390:
            rows=page.evaluate("""()=>{
              const e=k=>document.getElementById('ee-'+k), out=[];
              for(let i=0;i<6;i++){
                e('next').click();
                for(const opt of e('mode').options){
                  e('mode').value=opt.value;e('mode').dispatchEvent(new Event('change'));
                  for(let q=0;q<2;q++){
                    for(let s=0;s<2;s++){
                      out.push([(5+i)%6,opt.value,q,s,+e('answer').dataset.margin]);
                      e('swap').click();
                    }
                    e('other').click();
                  }
                }
              }
              return out;
            }""")
            diffs=[abs(expected[scene][i][q]*(-1)**s-val) for i,scene,q,s,val in rows]
            assert len(diffs)==120 and max(diffs)<1e-10
            print('PASS',len(diffs),'scores, max diff',max(diffs))
        page.click('.im-tabs a[href="#imaging"]')
        page.wait_for_selector('#im-time')
        assert not page.is_visible('#im-match')
        assert not errors,errors
        print('PASS',width)
        page.close()
    browser.close()
