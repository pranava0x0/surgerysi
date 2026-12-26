"""Read-only functional checks at mobile, tablet and desktop widths."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/'docs/screening.html').as_uri()
with sync_playwright() as app:
    browser=app.chromium.launch()
    for width in (320,390,900,1280):
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(url)
        page.evaluate('document.fonts.ready')
        page.emulate_media(reduced_motion='reduce')
        page.add_style_tag(content='html{scroll-behavior:auto!important}')
        if url.startswith('file:'):
            for ref in page.locator('[data-file]').evaluate_all('els=>els.map(a=>a.href)'):
                assert Path(ref.removeprefix('file://')).is_file(),ref
        for topic in ('robots','tissue','bypass','questions','alarms','simulation'):
            page.locator('.jump a[href="#'+topic+'"]').click()
            assert page.url.endswith('#'+topic)
            page.wait_for_function('id=>{const r=document.getElementById(id).getBoundingClientRect();return r.top<innerHeight && r.bottom>0}',arg=topic)
        assert page.locator('#seal-dots i').count()==12
        for i,expected in enumerate([10,44,3,7,38]):
            page.select_option('#lesion',index=i)
            assert page.locator('#lesion-result i:not(.miss)').count()==expected
        for key,n,checks in [('positive',3,5),('negative',10,134),('all',10,139),('none',3,0)]:
            page.select_option('#trigger',key)
            assert str(n)+' of 12' in page.inner_text('#graft-result')
            assert str(checks)+' dye' in page.inner_text('#graft-result')
        for topic,score in [('heart','92.6%'),('gyn','93.9%'),('all-heart','94.1%'),('all-gyn','95.8%'),('expert-heart','91.0%'),('expert-gyn','100.0%')]:
            page.select_option('#specialty',topic)
            assert score in page.inner_text('#model-result')
            lengths=page.locator('#model-result .track').evaluate_all('els=>els.map(e=>e.clientWidth)')
            assert len(lengths)==6 and min(lengths)>0 and len(set(lengths))==1,lengths
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        assert page.input_value('#reports')=='later'
        for key,expected,note in [
            ('later',['22 / 22','13 / 22','21 / 22'],'Excludes the self-test'),
            ('broader',['22 / 23','13 / 23','21 / 23'],'Includes the self-test as positive'),
            ('alarms',['29 / 29','8 / 29','15 / 29'],'Historical scores')]:
            page.select_option('#reports',key)
            assert page.locator('#alarm-result .value').all_text_contents()==expected
            assert ('Astra' in page.inner_text('#alarm-result'))==(key=='alarms')
            assert note in page.inner_text('#report-note')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert page.locator('#reports').evaluate('e=>e.scrollWidth<=e.clientWidth')
        if url.startswith('file:'):
            page.click('a.next')
            page.wait_for_selector('#experiments #bench')
            assert page.url.endswith('index.html#experiments')
            page.click('.studies-nav a[href="#experiments/checks"]')
            page.wait_for_selector('#mini-reports')
            refs=page.locator('#mini-reports a').evaluate_all('els=>els.map(a=>a.href)')
            assert len(refs)==3 and all(Path(ref.removeprefix('file://')).is_file() for ref in refs)
            page.click('#experiments a[href="screening.html"]')
            page.wait_for_selector('#robots')
            assert page.url==url and page.input_value('#reports')=='later'
        assert not errors,errors
        print('PASS',width)
        page.close()
    browser.close()
