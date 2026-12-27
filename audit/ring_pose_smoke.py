"""Offline RP1 entry point and cross-runtime comparison. Argument is NumPy Python."""
import json
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
expected = json.loads(subprocess.check_output([sys.argv[1],'-B','-c',"""
import json, numpy as np
import ring_pose as r
data=json.loads((r.ROOT/'docs/ring-weights.js').read_text().split(' = ')[1][:-2])
a=r.generate('demo')
out={}
for mode in ('ordinary','outside','mirror','erased','null'):
    out[mode]={}
    for flip in (0,1):
        y=r.poses('demo')
        y[:,1]*=(-1)**flip
        if mode=='outside':
            y[:,2]=np.sign(y[:,2])*6
        batch=r.observe(a,y,mode,np.roll(a,-2,axis=0))
        for key,score in r.scores(batch,np.array(data['w'])).items():
            if key not in ('known','phase','learned'): continue
            p,c,valid=r.read(score)
            keep=valid&(c>=data['cuts'][key])
            out[mode][key+str(flip)]=[[float(c[i]),'skip' if not keep[i] else
                'right' if mode=='ordinary' and np.array_equal(p[i],y[i]) else 'wrong']
                for i in range(len(y))]
print(json.dumps(out))
"""],cwd=root/'research',text=True))
with sync_playwright() as p:
    browser = p.chromium.launch()
    print('Chromium',browser.version)
    for width in (320,360,375,390,430,768,820,1024,1280,1440):
        errors = []
        page = browser.new_page(offline=True,has_touch=width<500,viewport=dict(width=width,height=844))
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.set_default_timeout(4000)
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link = page.locator('.im-tabs a[href="#imaging/rings"]')
        if width<500:
            link.tap()
        else:
            link.press('Enter')
        page.wait_for_selector('#rp-verdict[data-state=right]')
        assert link.get_attribute('aria-current')=='page'
        assert len(page.locator('#rp-bars i').all())==17
        page.locator('#rp-map').press('Space')
        assert page.get_attribute('#rp-map','aria-pressed')=='true'
        page.click('[data-rp=phase]')
        assert page.get_attribute('#rp-verdict','data-state')=='wrong'
        page.click('#rp-align')
        page.locator('#rp-shift').press('End')
        assert page.input_value('#rp-case')=='outside'
        page.select_option('#rp-case','mirror')
        assert page.inner_text('#rp-result').startswith('Tied')
        for summary in page.locator('#im-rings summary').element_handles():
            summary.press('Enter')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.reload()
        page.wait_for_selector('#rp-verdict[data-state=right]')
        if width==390:
            rows=page.evaluate("""()=>{
              const e=k=>document.getElementById('rp-'+k),out=[];
              for(let i=0;i<8;i++){
                for(const m of ['ordinary','mirror','erased','null','outside']){
                  e('case').value=m;e('case').dispatchEvent(new Event('change'));
                  for(let j=0;j<2;j++){
                    for(const b of document.querySelectorAll('[data-rp]')){
                      b.click();
                      out.push([(6+i)%8,m,b.dataset.rp+j,+e('verdict').dataset.score,e('verdict').dataset.state]);
                    }
                    e('flip').click();
                  }
                }
                e('case').value='ordinary';e('case').dispatchEvent(new Event('change'));e('next').click();
              }
              return out;
            }""")
            diffs=[]
            for i,m,k,v,state in rows:
                value,status=expected[m][k][i]
                assert status==state,(i,m,k,state,status)
                diffs.append(abs(v-value))
            assert len(rows)==240 and max(diffs)<1e-9,max(diffs)
            print('PASS',len(rows),'decisions, max diff',max(diffs))
        page.click('.im-tabs a[href="#imaging/inside"]')
        page.wait_for_selector('#ix-comparison .ix-rank')
        assert not page.is_visible('#im-rings')
        assert not errors,errors
        print('PASS',width)
        page.close()
    browser.close()
