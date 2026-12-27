"""Local guide specialty routes, controls, keyboard, contrast and source targets."""
import csv
from fractions import Fraction
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = (root / 'docs/index.html').as_uri()
with (root / 'reports/landmark-calibration-cells.csv').open(newline='') as f:
    cells = list(csv.DictReader(f))
flow = json.loads((root / 'reports/flow-pairing-receipt.json').read_text())['test']
motion = json.loads((root / 'reports/cardiac-motion-cues-receipt.json').read_text())['results']
motion_input = json.loads((root / 'reports/cardiac-motion-cues-input.json').read_text())
bronch = json.loads((root / 'reports/bronchoscopy-transfer-receipt.json').read_text())
airflow = json.loads((root / 'reports/reverse-airflow-receipt.json').read_text())['readers']
mesh = json.loads((root / 'reports/mesh-interaction-receipt.json').read_text())
mesh_cells = json.loads((root / 'reports/mesh-interaction-input.json').read_text())
mitral = json.loads((root / 'reports/mitral-reference-receipt.json').read_text())['results']
aortic = json.loads((root / 'reports/aortic-phase-receipt.json').read_text())['results']
valve = json.loads((root / 'reports/valve-linkage-receipt.json').read_text())
with (root / 'reports/bladder-factor-input.csv').open(newline='') as f:
    phantom = list(csv.reader(f))[1:]
edge = json.loads((root / 'reports/pelvic-edge-receipt.json').read_text())['cine']
boundary = json.loads((root / 'reports/thoracic-boundaries-receipt.json').read_text())['results']['5']
sling = json.loads((root / 'reports/sling-clusters-receipt.json').read_text())['signals']
transfer = json.loads((root / "reports/mitral-transfer-receipt.json").read_text())["metrics"]
# Computed solid backgrounds and foregrounds. Inspect artwork and focus separately.
check = """() => {
 const lum = c => {
   const v = c.match(/[0-9.]+/g).slice(0,3).map(x=>x/255).map(x=>x<=.04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
   return .2126*v[0]+.7152*v[1]+.0722*v[2];
 };
 let min=Infinity;
 const bad=[];
 for (const e of document.querySelectorAll('header *, .specialty:not([hidden]) *, #memory:not([hidden]) *')) {
   if(!e.getClientRects().length || ![...e.childNodes].some(n=>n.nodeType===3 && n.textContent.trim())) continue;
   let el=e;
   while(el && getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)') el=el.parentElement;
   const svg = e instanceof SVGTextElement ? e.ownerSVGElement : null;
   const a=lum(svg?getComputedStyle(e).fill:getComputedStyle(e).color);
   const b=lum(el?getComputedStyle(el).backgroundColor:'rgb(255,255,255)');
   const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
   min=Math.min(min,ratio);
   const rect=e.getBoundingClientRect();
   // SVG text uses drawing coordinates. Check the rendered box against its viewport.
   const box=svg && svg.getBoundingClientRect();
   const clipped=svg ? (rect.left<box.left-1 || rect.right>box.right+1 ||
     rect.top<box.top-1 || rect.bottom>box.bottom+1) : (e.clientWidth && e.scrollWidth>e.clientWidth+1);
   if (ratio<4.5 || rect.right>innerWidth+1 || rect.left < -1 || clipped)
     bad.push([e.textContent.slice(0,30),ratio]);
 }
 if(document.documentElement.scrollWidth>innerWidth) bad.push('page overflow');
 return {min,bad};
}"""

with sync_playwright() as runtime:
    browser = runtime.chromium.launch()
    for width in (320, 390, 740, 768, 960, 961, 1024, 1150, 1280, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 844}, offline=True,
                                has_touch=width <= 390, reduced_motion='reduce')
        page.set_default_timeout(4000)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(url)
        page.evaluate("document.fonts.ready")
        ratios = []

        def check_view():
            result = page.evaluate(check)
            assert not result['bad'], (width, result)
            ratios.append(result['min'])

        def navigate(view):
            if page.locator('#hamburger').is_visible():
                page.click('#hamburger')
                check_view()
            link = page.locator(f'#nav a[href="#{view}"]')
            if width <= 390:
                link.tap()
            else:
                link.click()
            page.wait_for_selector('#'+view)
            assert link.get_attribute('aria-current') == 'page'
            assert page.title().startswith(link.inner_text())
            assert page.locator('.page:visible').count() == 1
            check_view()

        def panel(name, expected):
            button = page.locator(f'[aria-controls="{name}"]')
            # The selected color pair reverses immediately, with no low-contrast midpoint.
            assert button.evaluate("b => getComputedStyle(b).transitionDuration") == '0s'
            button.press('Enter')
            assert page.locator('#'+name).is_visible()
            assert button.get_attribute('aria-pressed') == 'true'
            assert expected in page.inner_text('#'+name)
            check_view()

        if page.is_visible('#hamburger'):
            def focused(selector):
                assert page.locator(selector + ':focus').count() == 1, (width, selector)

            def open_and_tab(last, key):
                focused('#hamburger')
                page.keyboard.press(key)
                assert page.get_attribute('#hamburger', 'aria-expanded') == 'true'
                for i, target in enumerate(('overview', 'research', 'cardiothoracic', 'urogynecology')):
                    if i:
                        page.keyboard.press('Tab')
                    focused(f'#nav a[href="#{target}"]')
                    if target == last:
                        break

            for selector in ('.skip', 'header .brand', 'header .glossary', '#hamburger'):
                page.keyboard.press('Tab')
                focused(selector)
            for target in ('cardiothoracic', 'urogynecology'):
                open_and_tab(target, 'Enter')
                page.keyboard.press('Escape')
                assert page.is_hidden('#nav')
                assert page.get_attribute('#hamburger', 'aria-expanded') == 'false'
                open_and_tab(target, 'Space')
                page.keyboard.press('Enter')
                page.wait_for_selector('#'+target)
                focused('#main')
                assert page.is_hidden('#nav')
                page.keyboard.press('Shift+Tab')
                focused('#hamburger')
            open_and_tab('overview', 'Enter')
            page.keyboard.press('Shift+Tab')
            focused('header .brand')
            assert page.is_hidden('#nav')

        navigate('cardiothoracic')
        lr = page.locator('#cardiothoracic .sp-test').filter(has_text='(LR1)').inner_text()
        assert all(s in lr for s in ('75%', 'cutoff', 'visibility labels', 'all 16'))
        for crossing, name in enumerate(('lr-far', 'lr-cross')):
            panel(name, '256 / 256')
            bars = page.locator('#'+name+' .lr-bar')
            for i, method in enumerate(('fixed', 'stabilized', 'two_tick')):
                group = [r for r in cells if r['reader'] == method and r['cross'] == str(crossing)
                         and r['absent_ticks'] == '16']
                alarms = sum(int(r['alarm']) for r in group)
                assert sum(int(r['episodes']) for r in group) == 256
                assert bars.nth(i).locator('b').inner_text() == f'{alarms} / 256'
                fill = bars.nth(i).locator('i').evaluate("""e =>
                    parseFloat(getComputedStyle(e,'::after').width)/e.getBoundingClientRect().width""")
                assert abs(fill - alarms/256) < .001
        assert page.is_visible('#vl-study a[data-study="valve-linkage"]')
        reader, rule = page.locator('#vl-reader'), page.locator('#vl-rule')
        assert (reader.input_value(), rule.input_value()) == ('ordered', 'joint')
        reader.press('c')
        assert reader.input_value() == 'clock'
        reader.press('Tab')
        assert rule.evaluate('e => document.activeElement === e')
        page.locator('#vl-study summary').press('Space')
        assert page.is_visible('#vl-text')
        for method, outcomes in valve['results'].items():
            reader.select_option(method)
            for pairing in ('nearest', 'restricted', 'joint'):
                rule.select_option(pairing)
                expected = outcomes[pairing]
                assert page.inner_text('#vl-score') == (
                    f"{expected['exact']} correct · {expected['wrong']} wrong · {expected['withheld']} unresolved")
                assert page.locator('#vl-text li').all_text_contents() == [
                    q + (' paired with '+d if d else ' unresolved')
                    for q, d in zip(valve['queries'], expected['links'])]
                assert page.locator('#vl-right span').all_text_contents() == valve['gallery']
                assert page.locator('#vl-map path.miss').count() == expected['wrong']
                assert page.locator('#vl-map .tie').count() == expected['withheld']
                if pairing != 'nearest':
                    assert expected['unused'] in page.inner_text('#vl-detail')
                ends = page.locator('#vl-map path').evaluate_all('''paths => paths.map(p => {
                    const pos = n => p.getPointAtLength(n).matrixTransform(p.getScreenCTM()).y;
                    return [pos(0), pos(p.getTotalLength())];
                })''')
                def centers(side):
                    return page.locator('#vl-'+side+' span').evaluate_all('''spans => spans.map(s => {
                        const b = s.getBoundingClientRect(); return b.y + b.height/2;
                    })''')
                left, right = centers('left'), centers('right')
                targets = [(left[i], right[valve['gallery'].index(d)])
                           for i, d in enumerate(expected['links']) if d]
                assert len(ends) == len(targets)
                assert all(abs(a-u)<1 and abs(b-v)<1 for (a,b),(u,v) in zip(ends, targets)), (ends, targets)
                assert page.locator('#vl-map svg').bounding_box()['width'] >= 44
                check_view()
        weight = page.locator('#mt-weight input:checked')
        assert weight.input_value() == 'F1'
        assert page.is_visible('.mt-study a[data-study="mitral-transfer"]')
        for key, metric in [('ArrowLeft', 'F0.5'), ('ArrowLeft', 'F2'), ('ArrowLeft', 'F1')]:
            weight.press(key)
            assert weight.input_value() == metric
            diff = transfer[metric]['comparisons']['v2_minus_v1']
            lead = 2 if diff['mean'] > 0 else 1
            wins = sum(x * diff['mean'] > 0 for x in diff['by_column'])
            assert page.inner_text('#mt-summary') == (
                f"Variant {lead} leads by {abs(diff['mean']):.6f} in mean {metric} and wins {wins} of 4 columns.")
            rows = page.locator('#mt-columns [role=listitem]')
            assert rows.count() == 4
            for i, x in enumerate(diff['by_column']):
                assert rows.nth(i).inner_text().startswith('f'+str(i+1))
                assert rows.nth(i).locator('b').inner_text() == f'{x:+.4f}'.replace('-', '−')
                shown = rows.nth(i).locator('i').evaluate("""e => {
                    const bar = getComputedStyle(e,'::after');
                    const w = e.getBoundingClientRect().width;
                    return (parseFloat(bar.left) < w/2 - 1 ? -1 : 1)*parseFloat(bar.width)/w;
                }""")
                assert abs(shown - x/.16) < .001
            check_view()
        slider = page.locator('#me-steps')
        assert page.inner_text('#me-delta') == 'Difference of 42.55 seconds'
        slider.press('Home')
        assert page.inner_text('#me-play') == page.inner_text('#me-scale') == '0.00 s'
        slider.press('ArrowRight')
        assert page.inner_text('#me-play') == '0.67 s'
        assert page.inner_text('#me-scale') == '0.43 s'
        slider.press('End')
        assert page.inner_text('#me-scale') == '77.45 s'
        assert page.inner_text('#me-play') == '120.00 s'
        assert page.is_visible('.me-clock a[data-study="motion-evidence"]')
        check_view()
        panel('ct-deposit', '86,241')
        panel('ct-paper', '2,400')
        panel('ct-adult', '14,500')
        assert page.is_visible('#cm-study a[data-study="cardiac-motion-cues"]')
        mode_pick = page.locator('#cm-mode')
        switch = page.locator('#cm-switch')
        assert mode_pick.input_value() == 'VNCconv' and not switch.is_checked()
        mode_pick.press('c')
        for mode in ('VNCpc','VNCconv'):
            mode_pick.select_option(mode)
            volume = motion[mode]['volume']
            example = volume['constructed']
            assert ('more' in page.inner_text('#cm-rule')) == (volume['direction'] > 0)
            for rate in ('80','100'):
                mu,sd = motion_input[mode]['volume'][rate]
                assert f'{rate} bpm · {mu/10:.1f} ± {sd/10:.1f}' in page.inner_text('#cm-measured')
            for side in ('many','few'):
                switch.press('Space')
                assert switch.is_checked() == (side == 'many')
                count = example[side]['wins']
                assert page.inner_text('#cm-outcome') == f"{count} of 9 correct · " + (
                    'Majority' if count >= 5 else 'No majority')
                pairs = page.locator('#cm-pairs tr').evaluate_all(
                    'a=>a.map(r=>Array.from(r.cells,c=>c.textContent))')
                assert len(pairs) == 9
                for i,j in enumerate(example[side]['indices']):
                    low,high = example['low20'][i],example['high20'][j]
                    label = 'Correct' if (high-low)*volume['direction']>0 else 'Miss'
                    assert pairs[i] == [f'{low/20:.2f}', f'{high/20:.2f}', label]
                check_view()
        assert page.url.endswith('#cardiothoracic/adult')
        assert page.is_visible('#mr-study a[data-study="mitral-reference"]')
        for ref in ('coupled', 'opposite', 'forward'):
            page.select_option('#mr-ref', ref)
            for n in (2, 3):
                page.locator('#mr-drop').press('Space')
                assert page.is_checked('#mr-drop') == (n == 2)
                r = mitral[ref]
                gain = r['advantage'] if n == 3 else r['drop'][2]
                leader = 'Speed' if gain > 0 else 'Lookup'
                assert page.inner_text('#mr-head') == f'{leader} leads by {abs(gain):.3f} mmHg'
                vals = [abs(r['signed'][method][i]) for i in range(n) for method in ('corrected', 'lookup')]
                assert page.locator('#mr-bars .mr-value').all_text_contents() == [f'{v:.3f}' for v in vals]
                bars = page.locator('#mr-bars i').evaluate_all('bars=>bars.map(b=>parseFloat(b.style.width))')
                assert all(v <= 8 and abs(v*12.5-b) < .001 for v,b in zip(vals, bars))
                assert ('Hard' in page.inner_text('#mr-bars')) == (n == 3)
                assert ('Both the formula' in page.inner_text('#mr-note')) == (ref == 'coupled')
                check_view()
        assert '0.4798' in page.inner_text('.ap-heart')
        assert page.locator(".ap-heart svg").bounding_box()["height"] >= 60
        assert page.is_visible('.ap-heart a[href="#models/annular"]')
        assert page.is_visible('#af-study a[data-study="aortic-phase"]')
        assert page.is_visible('#af-study a[href="https://zenodo.org/records/1163562"]')
        assert '21 of 24' in page.inner_text('#af-study')
        root_pick, method = page.locator('#af-root :checked'), page.locator('#af-method')
        assert method.input_value() == 'speed' and root_pick.input_value() == 'S'
        if width <= 390:
            page.locator('#af-root label').last.tap()
            assert root_pick.input_value() == 'NS'
            page.locator('#af-root label').first.tap()
        for g in ('S', 'L', 'NS'):
            if g != 'S':
                root_pick.press('ArrowRight')
            assert root_pick.input_value() == g
            methods = aortic[g]['readers']
            for choice in sorted(set(methods)-{'volume'}):
                method.select_option(choice)
                assert method.evaluate('''s => {
                    const ctx = document.createElement("canvas").getContext("2d");
                    ctx.font = getComputedStyle(s).font;
                    return ctx.measureText(s.selectedOptions[0].text).width + 34 <= s.clientWidth;
                }''')
                for j, key in enumerate(('volume', choice)):
                    expected = methods[key]
                    strip = page.locator('#af-results .af-strip').nth(j)
                    assert strip.locator('span').all_text_contents() == [
                        {0:'E', 1:'L', None:'-'}[d['prediction']] for d in expected['decisions']]
                    assert strip.locator('.af-hit').count() == expected['correct']
                    assert strip.locator('.af-miss').count() == expected['wrong']
                    assert strip.locator('.af-tie').count() == expected['withheld']
                    assert page.locator('#af-results b').nth(j).inner_text().endswith(f"{expected['correct']}/8")
                    labels = strip.locator('span').evaluate_all("items => items.map(e=>e.getAttribute('aria-label'))")
                    for label, d in zip(labels, expected['decisions']):
                        assert label.startswith('Early' if not d['label'] else 'Late')
                        assert label.endswith('no call' if d['prediction'] is None else
                                              'correct' if d['prediction']==d['label'] else 'wrong')
                check_view()
        panel('ct-thorax', '269,806')
        assert page.is_visible('#bt-study a[data-study="bronchoscopy-transfer"]')
        assert '74 of 144' in page.inner_text('#bt-study')
        pool, peek = page.locator('#bt-pool'), page.locator('#bt-peek')
        assert 'full benchmark' in page.inner_text('#bt-study')
        assert 'recording order' in page.inner_text('#bt-study')
        assert pool.input_value() == 'primary' and not peek.is_checked()
        pool.press('l')
        assert pool.input_value() == 'restricted'
        for mode in ('restricted','primary'):
            pool.select_option(mode)
            for policy in ('hindsight','first'):
                peek.press('Space')
                assert peek.is_checked() == (policy == 'hindsight')
                score = bronch[mode]
                gain = score['excess']['default'] - score['excess'][policy]
                direction = 'more' if gain < 0 else 'less'
                assert page.inner_text('#bt-summary') == f'{abs(gain):.2f} mm {direction} error on average'
                assert ('Hindsight' in page.inner_text('#bt-warning')) == peek.is_checked()
                rows = page.locator('#bt-rows li')
                assert rows.count() == 2
                expected = [score['excess'][name] for name in ('default',policy)]
                assert page.locator('#bt-rows b').all_text_contents() == [f'{v:.3f}' for v in expected]
                assert 'six other series' in rows.first.inner_text()
                label = 'scoring answers' if peek.is_checked() else 'part 0'
                assert label in rows.last.inner_text()
                bars = page.locator('#bt-rows i').evaluate_all('a=>a.map(b=>parseFloat(b.style.width))')
                assert len(bars) == 2 and all(0 <= b <= 100 and abs(25*v-b) < .001
                                             for b,v in zip(bars,expected))
                check_view()
        assert 'Pulmonary-AV' in page.inner_text('#ct-thorax')
        assert page.is_visible('#tb-study a[data-study="thoracic-boundaries"]')
        assert 'First 4/4 · Mirror 0/4' in page.inner_text('#tb-preview')
        length = page.locator('#tb-width')
        switch = page.locator('#tb-switch')
        rule = page.locator('#tb-rule input:checked')
        switch.press('End')
        assert 'First 0/4 · Mirror 4/4' in page.inner_text('#tb-preview')
        length.press('Home')
        assert switch.input_value() == '1'
        length.press('End')
        assert switch.get_attribute('max') == '12'
        for mode in ('ordered','union','anchored','strict'):
            if mode != 'ordered':
                rule.press('ArrowRight')
            assert rule.input_value() == mode
            check_view()
            # Exercise the actual input listeners over all 90 omissions per rule.
            grid = page.evaluate("""() => {
              const set = (id, value) => {
                const node = document.getElementById(id);
                node.value = value;
                node.dispatchEvent(new Event('input'));
              };
              const rows = [];
              for (let w=1; w<=12; w++) {
                set('tb-width',w);
                for (let q=0; q<=w; q++) {
                  set('tb-switch',q);
                  const strips = [...document.querySelectorAll('#tb-study .tb-strip')];
                  rows.push([w,q,...strips.map(s=>s.textContent),document.getElementById('tb-preview').textContent]);
                }
              }
              return rows;
            }""")
            assert len(grid) == 90
            for w,q,ref,a,sa,b,sb,preview in grid:
                assert ref == 'A'+'B'*w+'C'
                assert (a,b) == ('A'*(1+q)+'C'*(1+w-q),'A'*(1+w-q)+'C'*(1+q))
                expected = boundary[mode]['credited_by_width_then_q'][str(w)]
                assert (sa.count('B'),sb.count('B')) == (expected[q],expected[w-q])
                assert f'First {expected[q]}/{w} · Mirror {expected[w-q]}/{w}' in preview
            check_view()
        assert page.url.endswith('#cardiothoracic/thorax')
        assert page.is_visible('#ra-study a[data-study="reverse-airflow"]')
        assert 'twelfth row' in page.inner_text('#ra-study')
        choice = page.locator('#ra-weight')
        assert choice.input_value() == 'balanced'
        choice.press('m')
        assert choice.input_value() == 'macro'
        for score, lead in [('macro','Vacuum level'), ('balanced','Duration')]:
            choice.select_option(score)
            assert page.inner_text('#ra-winner').startswith(lead + ' leads')
            keys = ('duration','level','order','reverse')
            scores = [100*float(Fraction(airflow[r][score])) for r in keys]
            assert page.locator('#ra-scores b').all_text_contents() == [f'{v:.1f}%' for v in scores]
            bars = page.locator('#ra-scores i').evaluate_all('a=>a.map(b=>parseFloat(b.style.width))')
            assert len(bars) == 4 and all(abs(v-b) < .001 for v,b in zip(scores,bars))
            assert ('sole scored row' in page.inner_text('#ra-why')) == (score == 'macro')
            check_view()
        panel('ct-robot', 'Five teaching videos')
        assert '1,504 frames' in page.inner_text('#ct-robot')
        panel('ct-congenital', 'right ventricle')
        navigate('urogynecology')
        panel('ur-continence', 'Midurethral')
        assert page.is_visible('#sc-study a[data-study="sling-clusters"]')
        assert page.is_visible('#sc-study a[href="https://pubmed.ncbi.nlm.nih.gov/41627304/"]')
        signal = page.locator('#sc-signal input:checked')
        budget = page.locator('#sc-budget input:checked')
        assert signal.input_value() == 'hand' and budget.input_value() == '2'
        for key in ('hand', 'head', 'force'):
            if key != 'hand':
                signal.press('ArrowRight')
            assert signal.input_value() == key
            study = sling[key]
            assert page.inner_text('#sc-novice') == f"{study['novice_clusters']} clusters"
            assert page.inner_text('#sc-expert') == f"{study['expert_clusters']} clusters"
            floor = page.inner_text('#sc-floor')
            assert 'at least one novice contributor' in floor and 'original assignments stay fixed' in floor
            assert 'eight of the 16 novices uniformly at random without replacement' in floor
            assert f"average of at least {study['novice_half_mean_floor']:g} occupied clusters" in floor
            for size in ('2', '3'):
                if budget.input_value() != size:
                    budget.press('ArrowRight')
                assert budget.input_value() == size
                assert f'{16*int(size)} memberships' in page.inner_text('#sc-reading')
                for i, mode in enumerate(('concentrated','spread')):
                    record = study['scenarios'][size][mode]
                    row = page.locator('#sc-pairs section').nth(i)
                    tiles = row.locator('.sc-tiles span').all_text_contents()
                    assert Counter(tiles) == record['labels_by_support']
                    assert row.locator('.sc-tiles').get_attribute('aria-hidden') == 'true'
                    for people, count in record['labels_by_support'].items():
                        label = 'cluster' if count == 1 else 'clusters'
                        unit = 'person' if people == '1' else 'people'
                        assert f'{count} {label} with {people} {unit}' in row.locator('p').inner_text()
                    shown = f"{record['mean_shared']:.4f}".rstrip('0').rstrip('.')
                    assert row.locator('strong').inner_text() == f'{shown} shared on average'
                check_view()
        assert page.is_visible('#bf-study a[data-study="bladder-factor"]')
        assert page.is_visible('#bf-study a[href="https://doi.org/10.3390/bioengineering10050525"]')
        selected = page.locator('#bf-pair input:checked')
        reference = page.locator('#bf-rows input:checked')
        assert selected.input_value() == '1,2' and reference.input_value() == '0'
        if width <= 390:
            page.locator('#bf-pair label').first.tap()
            assert selected.input_value() == '0,1'
            page.locator('#bf-pair label').last.tap()
        for a, b in ((0, 1), (0, 2), (1, 2)):
            selected.press('ArrowRight')
            assert selected.input_value() == f'{a},{b}'
            volume_ratios = [float(row[b+2])/float(row[a+2]) for row in phantom]
            positions = [.06+.88*(x-min(volume_ratios))/(max(volume_ratios)-min(volume_ratios)) for x in volume_ratios]
            for i, row in enumerate(phantom):
                if i:
                    reference.press('ArrowRight')
                assert reference.input_value() == str(i)
                assert page.locator('#bf-rows b').all_text_contents() == [f'{x:.4f}×' for x in volume_ratios]
                assert page.inner_text('#bf-equation') == f'{row[b+2]} ÷ {row[a+2]} = {volume_ratios[i]:.4f}×'
                far = max(range(5), key=lambda k: abs(volume_ratios[k]-volume_ratios[i]))
                other = phantom[far]
                prediction = float(other[a+2])*volume_ratios[i]
                reading = page.inner_text('#bf-comparison')
                assert all(x in reading for x in (row[0], other[0], f'{prediction:.2f}', other[b+2]))
                shown = page.locator('#bf-rows i').evaluate_all('''items => items.map(e => {
                    const w = e.getBoundingClientRect().width;
                    return [w, ...['::before','::after'].map(p => parseFloat(getComputedStyle(e,p).left)/w)];
                })''')
                assert len(shown) == 5
                for k, (w, mark, point) in enumerate(shown):
                    assert w >= 90 and abs(mark-positions[i]) < .001 and abs(point-positions[k]) < .001
                check_view()
            reference.press('ArrowRight')
        assert page.is_visible('#fp-study a[data-study="flow-pairing"]')
        assert page.is_visible('#fp-study a[href="https://doi.org/10.6084/m9.figshare.27606642.v1"]')
        selector, slider = page.locator('#fp-mode'), page.locator('#fp-pair')
        assert selector.input_value() == 'carry'
        assert slider.input_value() == '8'
        page.locator('#fp-study summary').press('Space')
        assert page.is_visible('#fp-list')
        if width <= 390:
            slider.tap()
            assert slider.input_value() != '8'
        for mode, record in flow['methods'].items():
            selector.select_option(mode)
            assert page.inner_text('#fp-score') == f"{record['correct']} of 9 matched"
            assert selector.evaluate('''s => {
                const ctx = document.createElement("canvas").getContext("2d");
                ctx.font = getComputedStyle(s).font;
                return ctx.measureText(s.selectedOptions[0].text).width + 34 <= s.clientWidth;
            }''')
            marks = page.locator('#fp-matrix .fp-line').evaluate_all('''rows => rows.map(r =>
                ['.fp-pick','.fp-true'].map(q => Array.from(r.children).indexOf(r.querySelector(q))*5))''')
            assert marks == [[j, 5*(i+1)] for i, j in enumerate(record['choices'])]
            assert page.locator('#fp-matrix .fp-true.fp-pick').count() == record['correct']
            lines = page.locator('#fp-list li').all_text_contents()
            assert lines == [f"Phone {i*5} picked watch {j} · "+('match' if i*5 == j else 'miss')
                             for i, j in enumerate(record['choices'], 1)]
            check_view()
        slider.press('Home')
        selector.select_option('carry')
        for i, d in enumerate(flow['diagonal']):
            if i:
                slider.press('ArrowRight')
            assert slider.get_attribute('aria-valuetext') == f"{(i+1)*5} mL/s"
            assert page.inner_text('#fp-matrix .fp-selected span') == str(5*(i+1))
            note = page.inner_text('#fp-reading')
            assert all(str(d[k]*10)+' ms' in note for k in ('lag','late'))
            assert f"picked watch {flow['methods']['carry']['choices'][i]}." in note
        check_view()
        panel('ur-anatomy', 'Levator ani')
        assert page.is_visible('#px-study a[data-study="pelvic-edge"]')
        assert page.locator('#px-chart').bounding_box()['height'] >= 116
        assert page.locator('#px-example svg').bounding_box()['height'] >= 110
        assert page.locator('#px-oval').get_attribute('d').count('M') == 57
        assert '99.68%' in page.inner_text('#px-result')
        assert '6 px at frame 4' in page.inner_text('#px-result')
        raw = [0,1,12,4,6,4,2,1,0]
        filtered = [0,1,4,6,4,4,2,1,0]
        truth = page.locator('#px-truth input:checked')
        method = page.locator('#px-filter input:checked')
        frame = page.locator('#px-frame')
        frame.press('Home')
        assert 'Frame 1 of 9' in frame.get_attribute('aria-valuetext')
        frame.press('End')
        assert 'Frame 9 of 9' in frame.get_attribute('aria-valuetext')
        for case in ('bottom','genuine'):
            if case == 'genuine':
                truth.press('ArrowRight')
            assert truth.input_value() == case
            expected = raw if case == 'genuine' else [0,1,2,4,6,4,2,1,0]
            for name, values in [('edge_median',filtered),('edge',raw)]:
                if method.input_value() != name:
                    method.press('ArrowRight')
                assert method.input_value() == name
                peak = edge[case][name]
                same = expected.index(max(expected)) == values.index(max(values))
                assert peak['unique' if same else 'miss'] == peak['n'] == 576
                result = page.inner_text('#px-result')
                assert ('100.00%' if case == 'genuine' else '99.68%') in result
                assert f'true peak is {max(expected)} px at frame {expected.index(max(expected))+1}' in result
                assert f'estimate peaks at {max(values)} px at frame {values.index(max(values))+1}' in result
                points = page.locator('#px-chart polyline').evaluate_all("""els=>els.map(
                    e=>Array.from(e.points,p=>(142-p.y)/10))""")
                assert points == [expected,values]
                samples = frame.evaluate("""s=>Array.from({length:9},(_,i)=>{
                  s.value = i+1;
                  s.dispatchEvent(new Event('input'));
                  return s.getAttribute('aria-valuetext');
                })""")
                assert samples == [f'Frame {i+1} of 9. True motion {expected[i]} px · Estimate {v} px'
                                   for i,v in enumerate(values)]
                check_view()
        anatomy = page.inner_text('#ur-anatomy')
        assert all(s in anatomy for s in ('CC BY 4.0', '110', '111', '101', '102', 'privacy'))
        assert page.is_visible('#ur-anatomy a[href="https://zenodo.org/records/10800787#rights"]')
        panel('ur-prolapse', '0.40')
        assert page.url.endswith('#urogynecology/prolapse')
        assert page.is_visible('#mx-study a[data-study="mesh-interaction"]')
        assert '22 of 23' in page.inner_text('#mx-study')
        pick = page.locator('#mx-pick')
        pick.focus()
        pick.press('u')
        assert pick.input_value() == 'UT'
        for i, code in enumerate(mesh['order']):
            pick.select_option(code)
            check_view()
            inputs = [mesh_cells[code][key] for key in 'ABCD']
            assert page.locator('#mx-study tbody td').all_text_contents() == inputs
            values = [mesh['observed'][i]] + [
                mesh['methods'][k]['predicted'][i] for k in ('raw', 'adjusted', 'dry')]
            assert page.locator('#mx-bars b').all_text_contents() == [f'{v:.2f}' for v in values]
            bars = page.locator('#mx-bars i').evaluate_all('a=>a.map(b=>parseFloat(b.style.width))')
            assert len(bars) == 4 and all(0 < b <= 100 and abs(b-v*100/26) < .001
                                          for b,v in zip(bars, values))
            note = page.inner_text('#mx-result')
            assert code in note and all(f'{abs(v-values[0]):.2f} N/mm' in note for v in values[2:])
        assert '97.4%' in page.inner_text('.ur-side')
        assert '3.8 s' in page.inner_text('.me-ports')
        assert page.locator('.me-ports li').count() == 3
        assert page.is_visible('.me-ports a[data-study="motion-evidence"]')
        assert page.is_visible('.ur-side a[data-study="bilateral-events"]')
        assert 'two patients' in page.inner_text('#ur-prolapse')
        assert page.is_visible('.be-inset a[href="#models/bilateral"]')
        assert '24 clips' in page.inner_text('.be-inset')
        assert page.is_visible('.pe-link a[href="#models/pulse"]')
        assert '14 of 40' in page.inner_text('.pe-link')
        page.locator('#ur-prolapse summary').first.press('Space')
        assert '11 of 15' in page.inner_text('#ur-prolapse')
        check_view()
        page.locator('#ur-prolapse summary').last.press('Space')
        assert page.get_by_text('Separate uterine-preserving', exact=False).is_visible()
        check_view()
        for href in page.locator('.specialty a').evaluate_all('links=>links.map(a=>a.href)'):
            parsed = urlsplit(href)
            if parsed.scheme == 'file':
                assert Path(unquote(parsed.path)).is_file(), href
            else:
                assert parsed.scheme == 'https' and parsed.hostname and not parsed.username
        assert page.evaluate("""[...document.querySelectorAll('.specialty [data-refs]')].every(box=>
              box.dataset.refs.split(' ').map(id=>guideData.sources[id][1]).join('|')===
              [...box.querySelectorAll('a')].map(a=>a.getAttribute('href')).join('|'))""")
        page.click('#urogynecology a.next')
        page.wait_for_selector('#cardiothoracic')
        page.go_back()
        page.wait_for_selector('#urogynecology')
        page.reload()
        page.wait_for_selector('#ur-prolapse')
        for route, name in [('cardiothoracic/thorax', 'ct-thorax'),
                            ('urogynecology/prolapse', 'ur-prolapse'),
                            ('cardiothoracic/adult', 'ct-adult'), ('urogynecology/continence', 'ur-continence')]:
            page.goto(url + '#' + route)
            page.reload()
            page.wait_for_selector('#'+name)
            button = page.locator(f'button[aria-controls="{name}"]')
            assert button.get_attribute('aria-pressed') == 'true'
            assert button.evaluate('b=>document.activeElement===b')
            assert button.bounding_box()['y'] >= page.locator('header').bounding_box()['height']
            assert button.bounding_box()['y'] < 400
            nav = page.locator('#nav [aria-current="page"]')
            assert nav.get_attribute('href') == '#' + route.split('/')[0]
            check_view()
        page.go_back()
        page.wait_for_selector('#ct-adult')
        page.locator('#cardiothoracic a[href="#memory"]').press('Enter')
        page.wait_for_selector('#memory')
        assert page.inner_text('#pm-read') == page.inner_text('#pm-truth') == 'Below'
        assert page.locator('#pm-turn').bounding_box()['y'] < 800
        check_view()
        film = page.inner_html('#pm-film')
        heads = '#pm-read, #pm-last, #pm-bias'
        observed = page.eval_on_selector_all(heads, 'els=>els.map(e=>e.dataset.logit)')
        page.locator('#pm-turn').press('Space')
        assert page.inner_html('#pm-film') == film
        assert page.inner_text('#pm-truth') == 'Above'
        assert page.eval_on_selector_all(heads, 'els=>els.map(e=>e.dataset.logit)') == observed
        page.locator('#pm-turn').press('Enter')
        page.locator('#pm-order').press('Enter')
        assert page.inner_text('#pm-read') == page.inner_text('#pm-geo') == 'Above'
        page.locator('.pm-modes a').last.press('Enter')
        page.wait_for_selector('#memory a[aria-current][href="#memory/ports"]')
        assert page.inner_text('#pm-truth') == 'Same'
        for opt in ('light', 'glare'):
            page.click('#pm-'+opt)
            assert page.get_attribute('#pm-'+opt, 'aria-pressed') == 'true'
        page.locator('#pm-angle').press('End')
        assert page.inner_text('#pm-deg') == '55°'
        assert page.inner_text('#pm-read') == 'Unsure'
        for summary in page.locator('#memory summary').element_handles():
            summary.press('Enter')
        assert page.is_visible('#pm-bars') and '976/1,024' in page.inner_text('#memory')
        check_view()
        page.reload()
        page.wait_for_selector('#pm-title')
        assert 'port' in page.inner_text('#pm-title')
        page.click('#pm-return')
        page.wait_for_selector('#urogynecology')
        page.click('#urogynecology a[href="#memory/ports"]')
        page.wait_for_selector('#memory')
        page.click('.pm-top a')
        page.wait_for_selector('#build')
        page.click('#build a[href="#memory"]')
        page.wait_for_selector('#memory')
        page.click('header .brand')
        page.wait_for_selector('#overview')
        page.click('.pm-invite')
        page.wait_for_selector('#memory')
        check_view()
        assert not errors, errors
        print('PASS', width, 'min contrast', round(min(ratios), 2))
        page.close()
    browser.close()
