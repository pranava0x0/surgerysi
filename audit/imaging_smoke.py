"""Offline integration of the original depth exhibit, IC1 dials and specialty links."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1]/'docs/index.html').as_uri()
with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    print('Chromium', browser.version)
    for width in (320,390,768,960,961,1031,1150,1280,1321,1440):
        page=browser.new_page(viewport={'width':width,'height':844},has_touch=width<=390,
                              offline=True,reduced_motion='reduce')
        page.set_default_timeout(4000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        page.evaluate('document.fonts.ready')

        def fits():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,page.url)
            assert page.evaluate("""()=>[...document.querySelectorAll('header .bar, #imaging button, #imaging .im-tabs a, #imaging select')]
             .every(e=>!e.getClientRects().length || (e.getBoundingClientRect().right<=innerWidth+1 &&
                e.getBoundingClientRect().left>=-1 && e.scrollWidth<=e.clientWidth+1))"""),width

        def visit(key):
            page.locator('.im-tabs a[href="#imaging'+key+'"]').press('Enter')
            page.wait_for_selector('.im-tabs a[aria-current][href="#imaging'+key+'"]')
            fits()

        fits()
        if page.is_visible('#hamburger'):
            page.click('#hamburger')
        link=page.locator('#nav a[href="#imaging"]')
        if width<=390:
            link.tap()
        else:
            link.click()
        page.wait_for_selector('#im-time')
        assert page.title()=='Imaging · surgerysi'
        assert page.inner_text('#im-call')=='Withheld'
        assert page.inner_text('#im-err')=='8 cells off'
        if width==390:
            assert page.locator('#im-status').bounding_box()['y']<780
        fits()
        raw=page.locator('#im-volume image').evaluate_all('imgs=>imgs.map(i=>i.getAttribute("href"))')
        assert len(raw)==2 and all(i.startswith('data:image/png;base64,') for i in raw)
        for i,label in enumerate(['Accepted · synchronized','Withheld','Withheld','Withheld','Accepted in error']):
            page.locator('#im-buttons button').nth(i).press('Enter')
            assert page.inner_text('#im-call')==label
            assert page.locator('#im-volume image').evaluate_all('imgs=>imgs.map(i=>i.getAttribute("href"))')==raw
        page.select_option('#im-stamp','missing')
        assert page.inner_text('#im-call')=='Withheld'
        page.locator('#im-lag').press('ArrowLeft')
        page.select_option('#im-stamp','receipt')
        assert page.inner_text('#im-call')=='Accepted in error'
        page.click('#im-time summary')
        fits()
        visit('/depth')
        frame=page.frame_locator('#im-depth iframe')
        frame.get_by_role('button',name='Depth flip').click()
        assert '10 cells' in frame.locator('#verdict').inner_text()
        frame.locator('#depth').press('End')
        assert '+8' in frame.locator('#z').inner_text()
        frame.locator('#a').click()
        assert 'unknown' in frame.locator('#verdict').inner_text()
        assert frame.locator('html').evaluate('e=>e.scrollWidth<=e.clientWidth')
        for key,route in [('heart','cardiothoracic/adult'),('pelvis','urogynecology/anatomy')]:
            visit('/'+key)
            page.locator('#im-state').press('Home')
            before=page.inner_html('#im-schematic')
            page.locator('#im-state').press('PageUp')
            assert before!=page.inner_html('#im-schematic')
            page.click('.im-foot [href="#'+route+'"]')
            page.wait_for_selector('[aria-controls$="-'+route.split('/')[1]+'"][aria-pressed=true]')
            page.locator('#'+route.split('/')[0]+' a[href="#imaging/'+key+'"]').press('Enter')
            page.wait_for_selector('#im-special')
        visit('')
        assert not errors, errors
        print('PASS',width)
        page.close()
    browser.close()
