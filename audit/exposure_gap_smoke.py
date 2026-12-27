"""RP4 offline check of timestamp display and decisions in the Imaging Lab."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    print('Chromium',browser.version)
    for width in (320,360,375,390,430,768,820,1024,1280,1440):
        page = browser.new_page(offline=True,has_touch=width<500,viewport=dict(width=width,height=844))
        errors = []
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(4000)
        page.goto((root/'docs/index.html').as_uri()+'#imaging')
        page.evaluate('document.fonts.ready')
        link = page.locator('.im-tabs a[href="#imaging/rings"]')
        link.tap() if width<500 else link.press('Enter')
        page.wait_for_selector('#rp-verdict[data-state=right]')
        summary = page.locator('#eg-study summary')
        summary.tap() if width<500 else summary.press('Enter')
        assert page.locator('#eg-study').evaluate('e=>e.open')
        page.wait_for_selector('#eg-film [data-test=different]')
        assert page.inner_text('#eg-call')=='Time check failed'
        page.select_option('#eg-clock','coarse')
        assert page.inner_text('#eg-call')=='False timing pass'
        page.locator('#eg-freeze').press('Space')
        assert page.get_attribute('#eg-freeze','aria-pressed')=='true'
        rows = page.evaluate("""()=>{
          const e=k=>document.getElementById('eg-'+k), out=[]
          for(const scene of e('case').options){
            e('case').value=scene.value
            for(const clock of e('clock').options){
              e('clock').value=clock.value
              e('clock').dispatchEvent(new Event('change'))
              const cols=Array.from(e('film').children)
              const bands=cols.map(col=>Array.from(col.querySelectorAll('canvas'),
                c=>c.toDataURL()))
              const constant=bands.every(row=>row[0]===bands[0][0]&&row[1]===bands[0][1])
              const fits=document.documentElement.scrollWidth<=innerWidth &&
                cols.every(x=>x.scrollWidth<=x.clientWidth+1)
              out.push([scene.value,clock.value,e('status').dataset.state,constant,fits,
                cols.map(c=>c.dataset.test)])
            }
          }
          return out
        }""")
        assert len(rows)==28
        for scene,clock,state,constant,fits,marks in rows:
            assert fits and constant and len(marks)==6,(width,scene,clock)
            actual = scene in ('valid','donor')
            passed = clock!='missing' and (actual or clock=='arrival' or
                                            (scene=='half' and clock=='coarse'))
            assert state==('block' if not passed else 'ok' if actual else 'false')
            assert passed==all(m=='equal' for m in marks)
            if clock=='missing':
                assert marks[2]=='missing'
            if clock=='fine' and scene=='both':
                assert marks[2]=='repeated'
        assert page.locator('#eg-study a').is_visible()
        assert not errors,errors
        print('PASS',width,len(rows))
        page.close()
    browser.close()
