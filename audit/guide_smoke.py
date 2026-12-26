"""Run against a local guide or a live Pages URL. Only visits the guide itself."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/'docs/index.html').as_uri()

with sync_playwright() as runtime:
    b=runtime.chromium.launch()
    for width in [320,390,768,1024,1440]:
        page=b.new_page(viewport={'width':width,'height':844},reduced_motion='reduce')
        page.set_default_timeout(4500)
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
        page.goto(url)
        page.evaluate("document.fonts.ready")
        assert page.title()=='surgerysi'
        assert page.locator('.brand').all_text_contents()==['surgerysi','surgerysi']
        def fits():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,page.url)
        def nav(link):
            if page.locator('#hamburger').is_visible():
                page.click('#hamburger')
            page.click('nav a[href="#'+link+'"]')
            page.wait_for_selector('#'+link)
            fits()
        fits()
        assert page.evaluate("document.querySelector('.plate img').naturalWidth>0")
        for pin in ['heart','tool','arm']:
            page.click('.pin.'+pin)
            page.wait_for_selector('dialog[open]')
            page.keyboard.press('Escape')
        page.click('header .glossary')
        page.fill('#word','calibration')
        assert 'Calibration' in page.inner_text('#terms')
        page.click('.close')
        page.click('a[href="#basics"]')
        page.click('[data-topic=see]')
        page.click('dialog [data-topic=predict]')
        page.click('dialog [data-topic=act]')
        page.click('dialog a.primary')
        page.wait_for_selector('#research')
        fits()
        for name in ['cardiac','robots','simulation','organs']:
            page.click('[data-study='+name+']')
            fits()
        for rule,num in [('fixed_exclusions',28),('fold_purge',0),('t50_only',0),('unadjusted',33)]:
            page.select_option('#rule',rule)
            assert page.locator('#dots .on').count()==num
        nav('organizations')
        page.fill('#organizations input[type=search]','Jmees')
        assert page.locator('#organizations .row').count()==1
        page.fill('#organizations input[type=search]','')
        page.select_option('#directory select','Companies')
        assert '33 companies' in page.inner_text('#directory [role=status]').replace('organizations','companies')
        page.click('#organizations .more')
        assert page.locator('#organizations .row').count()==24
        page.select_option('#org-pick','I027')
        page.wait_for_selector('#network [data-model=M019]')
        page.click('#network [data-model=M019]')
        assert 'eight specimens' in page.inner_text('dialog')
        page.keyboard.press('Escape')
        page.click('.subnav [href="#models"]')
        page.wait_for_selector('#matrix .model')
        assert page.locator('#matrix .model').count()==42
        for index,label in enumerate(('S2M2-S','whole network','0.645','occlusion')):
            page.select_option('#stage-pick',str(index))
            assert page.locator('#path-rows section').count()==15
            assert label in page.inner_text('#path-rows'), (width, label)
            fits()
        for slug,token in [('pulse','81/120'),('bilateral','3/144'),('annular','0.4798'),('valve','0.688'),('heart','six'),('lung','0.607'),('pelvis','14'),
                           ('proxy','78.73%'),('tissue','1.09%'),('endpoint','16.41'),('drift','81.32'),('phantom','17.19'),('appearance','72.6'),('radius','330 of 448'),('margin','60.6%')]:
            page.locator(f'#path-rows dt a[href="#models/{slug}"]').press('Enter')
            page.wait_for_selector('#path-back')
            assert page.locator('#path-title:focus').count()==1
            assert page.locator('#path-rows dt').count()==4
            assert token in page.inner_text('#path-rows').lower()
            if slug=='pulse':
                assert page.is_visible('#pulse a[data-study="pulse-evidence"]')
                for field,negative,clear,weak in [
                    ('all',[119,65,23],[7,47,81],[0,5,1]),
                    ('band',[40,34,0],[4,5,30],[0,0,0]),
                    ('stripes',[40,12,9],[0,28,31],[0,5,1]),
                    ('spot',[39,19,14],[3,14,20],[0,0,0])]:
                    page.select_option('#pulse-field',field)
                    n = 120 if field=='all' else 40
                    for arm,expected in [('clear',clear),('weak',weak),('zero',None)]:
                        page.select_option('#pulse-arm',arm)
                        values = page.locator('.pulse-line b').all_text_contents()
                        assert values[::2]==[f'{x}/{n}' for x in negative]
                        if expected is None:
                            assert 'pixel-identical' in page.inner_text('#pulse-note')
                            if field=='all':
                                assert values[1::2]==['7/120','6/120','3/120']
                        else:
                            assert values[1::2]==[f'{x}/{n}' for x in expected]
                        fits()
            if slug=='bilateral':
                assert page.is_visible('#bilateral a[data-study="bilateral-events"]')
                assert all(token in page.inner_text('#bilateral') for token in
                           ('3/48', '3/22', '41 false triggers', '36/72'))
                assert page.locator('#be-rows tr').nth(2).locator('td').all_text_contents()==['5','10','9']
                assert page.locator('#be-rows tr').nth(3).locator('td').all_text_contents()==['0','0','24']
                for group in ('repeat','both','motion'):
                    page.select_option('#be-truth',group)
                    for view,n in [('clear',48),('turn',48),('continuous',24),('gap',24),('obscured',48),('all',144)]:
                        page.select_option('#be-view',view)
                        count = n//2 if group=='motion' else n
                        assert f'{count} clips per rule' in page.inner_text('#be-caption')
                        values = list(map(int,page.locator('#be-rows td').all_text_contents()))
                        assert len(values)==12 and all(sum(values[i:i+3])==count for i in range(0,12,3))
                        if group=='repeat' and view=='obscured':
                            assert values[9:]==[3,19,26]
                        if group=='repeat' and view=='all':
                            assert values[::3]==[133,77,13,3]
                        if group=='motion' and view=='all':
                            assert values[::3]==[5,2,3,2]
                        fits()
                page.select_option('#be-truth','both')
                page.select_option('#be-view','gap')
            if slug=='annular':
                assert page.is_visible('#annular a[data-study="annular-points"]')
                assert '111/240' in page.inner_text('#ap-chart')
                assert '475/960' in page.inner_text('#ap-note')
                assert page.locator('#ap-chart .ap-gap').count()==4
                for m,fine,broad in [('merge',62,193),('abstain',102,90),('single',635,648),('split',34,18)]:
                    page.select_option('#ap-measure',m)
                    assert f'Fine {fine}/960 · Broad {broad}/960' in page.inner_text('#ap-note')
                    fits()
                page.select_option('#ap-measure','exact')
                for l,fine,broad in [('even',289,228),('dim',143,106),('glare',43,49)]:
                    page.select_option('#ap-light',l)
                    assert f'Fine {fine}/320 · Broad {broad}/320' in page.inner_text('#ap-note')
                    for cover in ('partial','open'):
                        page.select_option('#ap-cover',cover)
                        assert all(s.endswith('/40') for s in page.locator('.ap-bar b').all_text_contents())
                        fits()
                    page.select_option('#ap-cover','')
            if slug=='margin':
                assert page.is_visible('#margin a[data-study="phantom-margin"]')
                assert '1409/5536' in page.inner_text('#mg-output')
                assert page.locator('#mg-output .mg-row').count()==4
                assert '1970' in page.inner_text('.mg-paired')
                for metric in ('visible','correct','error','hidden','out','prompt','eventual','substitute'):
                    page.select_option('#mg-metric',metric)
                    assert page.is_visible('.mg-paired') == (metric not in ('error','eventual'))
                    if metric=='prompt':
                        assert '30/128' in page.inner_text('#mg-output')
                    fits()
                assert page.locator('#mg-scene option').count()==9
                for option in page.locator('#mg-scene option').all():
                    page.select_option('#mg-scene',option.get_attribute('value'))
                    assert page.locator('#mg-output .mg-row').count()==4
                    assert 'undefined' not in page.inner_text('#mg-output').lower()
                    fits()
                page.locator('#mg-metric').press('v')
                assert page.input_value('#mg-metric')=='visible'
            elif slug=='radius':
                assert page.is_visible('#radius a[data-study="phantom-radius"]')
                assert '73.7%' in page.inner_text('#ra-result')
                for dist,bias,n,shutter,exit_calls,correct in [
                        ('far','aligned',0,0,0,63), ('far','biased',0,0,0,41),
                        ('near','biased',3840,334,470,19), ('near','aligned',3840,330,467,46)]:
                    page.select_option('#ra-distance',dist)
                    page.select_option('#ra-bias',bias)
                    assert f'at {n} of 3840' in page.inner_text('#ra-output')
                    assert ('1668 of 2769' if bias=='biased' else '2496 of 2769') in page.inner_text('#ra-output')
                    hybrid = page.locator('#ra-output section>div>div:first-child').all_inner_texts()
                    assert f'{shutter}/448' in hybrid[0] and f'{exit_calls}/623' in hybrid[1]
                    assert f'{correct}/64' in hybrid[-1]
                    assert ('Above limit' in hybrid[0]) == (dist=='near')
                    assert page.get_attribute('#ra-copy','x') == ('139' if dist=='near' else '39')
                    assert ('-44' in page.get_attribute('#ra-center','transform')) == (bias=='biased')
                    fits()
                page.locator('#ra-distance').press('f')
                assert page.input_value('#ra-distance')=='far'
            elif slug=='appearance':
                assert page.is_visible('#appearance a[data-study="phantom-appearance"]')
                assert '2 of 128' in page.inner_text('#ap-finding')
                for texture in ('stable','change'):
                    page.select_option('#ap-texture',texture)
                    for decoy in ('plain','copy'):
                        page.select_option('#ap-decoy',decoy)
                        local = page.locator('#ap-output section').nth(1).inner_text()
                        hybrid = page.locator('#ap-output section').nth(2).inner_text()
                        assert ('448/448' if decoy=='copy' else '0/448') in local
                        assert ('64/64' if texture=='stable' else '1/64') in hybrid
                        assert '0/630' in hybrid
                        fits()
                page.locator('#ap-all').press('Space')
                assert page.is_disabled('#ap-decoy') and page.is_disabled('#ap-texture')
                for value in ('8022/11048','130/256','896/1792','0/2520','2627 of 9067'):
                    assert value in page.inner_text('#ap-output')
                page.locator('#ap-all').press('Space')
                assert page.is_enabled('#ap-texture')
            elif slug=='phantom':
                assert page.is_visible('#phantom a[data-study="phantom-duration"]')
                assert 'Visibility failed' in page.inner_text('#ph-verdict')
                assert 'Six extra' in page.inner_text('#ph-opportunity')
                for length in ('528','68'):
                    page.select_option('#ph-length',length)
                    for policy in ('pool','chain','fixed','PE3','short','direct'):
                        page.select_option('#ph-policy',policy)
                        result = page.inner_text('#ph-output')
                        for value in (('45/64','2156/2240','4146/4584') if length=='528'
                                      else ('50/64','311/320','606/654')):
                            assert value in result
                        if length=='528' and policy=='pool':
                            assert '34/64' in result
                        if length=='528' and policy=='direct':
                            assert '13.10 px' in result
                        fits()
                page.locator('#ph-length').press('2')
                assert '45/64' in page.inner_text('#ph-output')
            else:
                assert not page.is_visible('#phantom')
                assert page.locator('#path-rows a[href^="https://"]').count()
            fits()
            if slug=='drift':
                assert page.input_value('#drift-clip')=='11'
                assert 'Frame 527 · 256.78' in page.inner_text('#drift-gap')
                for value in ('72.82','132.65','175.74','83.70','236.84'):
                    assert value+' px' in page.inner_text('#drift-errors')
                assert '0/1' in page.inner_text('#drift-guard')
                assert page.is_visible('#drift-outside')
                page.locator('#drift-breach').press('Enter')
                assert 'Frame 15 · 46.65' in page.inner_text('#drift-gap')
                page.locator('#drift-peak').press('Enter')
                assert 'Frame 445 · 408.31' in page.inner_text('#drift-gap')
                page.locator('.drift-pair [data-clip="04"]').press('Enter')
                assert page.input_value('#drift-clip')=='04'
                assert not page.is_visible('#drift-breach')
                assert not page.is_visible('#drift-guard')
                assert not page.is_visible('#drift-outside')
                assert '915.69 px' in page.inner_text('#drift-errors')
                assert 'Frame 362 · 435.39' in page.inner_text('#drift-gap')
                page.locator('#drift-peak').press('Enter')
                assert page.locator('#drift-frame:focus').count()==1
                assert 'Frame 300 · 582.68' in page.inner_text('#drift-gap')
                page.keyboard.press('Home')
                assert 'Frame 0 · 0.00' in page.inner_text('#drift-gap')
                page.select_option('#drift-clip','03')
                assert '12.42 px' in page.inner_text('#drift-errors')
                assert not page.locator('.drift-pair [aria-pressed=true]').count()
                assert '10 frames' not in page.inner_text('#drift-errors')
                assert 'Frame 67 · 8.00' in page.inner_text('#drift-gap')
                page.locator('#drift-frame').press('ArrowLeft')
                assert 'Frame 65' in page.get_attribute('#drift-frame','aria-valuetext')
                fits()
            page.click('#path-back')
            page.wait_for_selector('#drift',state='hidden')
            page.wait_for_selector('#stage-pick')
        page.click('.path-index')
        page.wait_for_selector('#model-index:focus')
        page.click('#matrix [data-model="M038"]')
        assert 'leaflet' in page.inner_text('dialog')
        page.keyboard.press('Escape')
        page.select_option('#task','Robotics')
        assert 0<page.locator('#matrix .model').count()<42
        fits()
        page.click('.subnav [href="#funding"]')
        page.wait_for_selector('#money summary')
        for group,n in [('robots',8),('air',7),('video',8)]:
            page.select_option('#capital',group)
            assert page.locator('#money summary').count()==n
            page.locator('#money summary').last.click()
            assert page.locator('#money details[open] a').count()
            fits()
        nav('experiments')
        assert '73 of 78' in page.inner_text('#bench')
        page.select_option('#result-pick','gyn')
        assert '32 of 33' in page.inner_text('#bench')
        assert '40.2%' in page.inner_text('#bench')
        for section,condition,expected in [('heart','readmission_30d','0.475'),('heart','shift','249.6'),('gyn','refresh','22.2%'),('gyn','phase','Specimen Removal'),('gyn','matched_frames_held_out','99.7%'),('motion','full','0 / 80'),('robot','5-2','0 of 13')]:
            page.click('.studies-nav a[href="#experiments/'+section+'"]')
            page.wait_for_selector('.studies-nav a[href="#experiments/'+section+'"][aria-current]')
            page.select_option('#result-pick',condition)
            assert expected in page.inner_text('#bench'),(width,section)
            if condition=='full':
                page.click('#try-format')
                assert 'Changed color' in page.inner_text('#bench')
            if condition=='shift':
                page.select_option('#detail-pick','recorded_female')
                assert '38.1' in page.inner_text('#bench')
            if condition=='refresh':
                page.select_option('#detail-pick','15')
                assert '62.6%' in page.inner_text('#bench')
            fits()
        page.click('.studies-nav a[href="#experiments/checks"]')
        page.wait_for_selector('#checks')
        grid=page.locator('#bead-grid')
        def check_beads(ticks):
            assert grid.get_by_role('img').count()==len(ticks)
            assert grid.locator(':scope > div > div').count()==2*len(ticks)
            tree=grid.aria_snapshot()
            assert all('Tick '+str(t)+'.' in tree for t in ticks)
            assert ('no longer line up' in tree)==(8 in ticks)
            assert 'circled in gold' in tree and 'match at the finish' in tree
        check_beads([0,3,6,9,12])
        page.get_by_role('button',name='Four uneven').press('Enter')
        check_beads([0,6,8,12])
        assert 'tick 8' in page.inner_text('#bead-note')
        fits()
        page.get_by_role('button',name='Five regular').press('Space')
        check_beads([0,3,6,9,12])
        assert 'Every column matches' in page.inner_text('#bead-note')
        assert '90.2%' in page.inner_text('#choice-bars')
        page.click('#rotate button:last-child')
        assert '25%' in page.inner_text('#choice-bars')
        page.select_option('#choices','open')
        assert '99 / 396' in page.inner_text('#choice-bars')
        page.select_option('#robot-split','all')
        assert '194 / 2000' in page.inner_text('#robot-bars')
        page.select_option('#fold','1')
        assert '22 / 35' in page.inner_text('#slot-bars')
        fits()
        assert 'blue square' in page.inner_text('#pair-note')
        page.locator('#pair-frame').press('End')
        assert '17 / 17' in page.inner_text('#pair-position')
        page.select_option('#pair-order','shuffled')
        assert 'same sequence' in page.inner_text('#pair-note')
        fits()
        nav('build')
        assert page.inner_text('#amount')=='360 GB'
        page.locator('#hours').press('End')
        assert page.inner_text('#amount')=='9 TB'
        nav('sources')
        page.fill('#sources input','S140')
        assert 'reader study' in page.inner_text('#sources .rows')
        page.fill('#sources input','zzznothing')
        assert 'No matches' in page.inner_text('#sources [role=status]')
        nav('overview')
        page.get_by_role('button',name='No',exact=True).click()
        assert 'Correct.' in page.inner_text('#feedback')
        assert not errors,errors
        print('PASS',width)
        page.close()
    b.close()
