#!/usr/bin/env python3
"""Play through Sounds Right in headless Chromium and save one screenshot per screen.

It also reports, for every screen, whether the page scrolls (it must not: the design rule is
"every screen fits one viewport"). Output goes to docs/screenshots/<size>/NN-name.jpg.

    pip install playwright && playwright install chromium
    python3 tools/screenshots.py                      # default sizes
    python3 tools/screenshots.py 1280x720 360x640     # your own sizes (WxH)

Fonts: the game loads Fredoka and Nunito from Google Fonts. If your machine is offline, point
FONTS_DIR at a folder holding npm @fontsource/fredoka and @fontsource/nunito (node_modules).
"""
import base64, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = 'file://' + os.path.join(ROOT, 'index.html')
OUT = os.path.join(ROOT, 'docs', 'screenshots')
SIZES = sys.argv[1:] or ['1440x900', '768x1024', '390x844']
COSTUME, QUESTION = 'teacher', 'sky'


def offline_fonts():
    d = os.environ.get('FONTS_DIR')
    if not d:
        return None
    css = ''
    for fam, folder, weights in (('Fredoka', 'fredoka', (400, 500, 600, 700)), ('Nunito', 'nunito', (400, 600, 700, 800))):
        for w in weights:
            b = base64.b64encode(open('%s/@fontsource/%s/files/%s-latin-%d-normal.woff2' % (d, folder, folder, w), 'rb').read()).decode()
            css += "@font-face{font-family:'%s';font-style:normal;font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2');}" % (fam, w, b)
    return css


OVERFLOW = "(function(){var de=document.documentElement;return [de.scrollHeight-innerHeight, de.scrollWidth-innerWidth]})()"


def run(size, fonts_css):
    w, h = map(int, size.split('x'))
    folder = os.path.join(OUT, size)
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        os.remove(os.path.join(folder, f))
    n = [0]
    report = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or None)
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, reduced_motion='reduce')
        pg = ctx.new_page()
        if fonts_css:
            pg.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=fonts_css))
            pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
        pg.goto(PAGE)
        pg.evaluate("document.fonts.ready.then(function(){return true})")
        pg.wait_for_timeout(1200)

        def shot(name):
            pg.wait_for_timeout(350)
            n[0] += 1
            pg.screenshot(path=os.path.join(folder, '%02d-%s.jpg' % (n[0], name)), type='jpeg', quality=88)
            dy, dx = pg.evaluate(OVERFLOW)
            report.append((name, dy, dx))

        shot('intro')
        pg.click('#start'); shot('pick-costume')
        pg.click('.tile[data-id=%s]' % COSTUME); shot('pick-costume-selected')
        pg.click('#go'); shot('choose-question')
        pg.click('[data-q=%s]' % QUESTION); pg.wait_for_timeout(600)
        shot('round-1-start')
        rounds = 0
        for _ in range(60):
            if pg.locator('[data-act=pred]').count():
                break
            steps = pg.evaluate("Array.from(new Set(Array.from(document.querySelectorAll('[data-act=opt]:not(.lock)')).map(function(e){return e.dataset.step})))")
            for st in steps:
                vals = pg.evaluate("Array.from(document.querySelectorAll('[data-act=opt][data-step=%s]:not(.lock)')).map(function(e){return e.dataset.val})" % st)
                if vals:
                    pg.click('[data-act=opt][data-step=%s][data-val=%s]' % (st, vals[0]), force=True)
            if pg.locator('[data-act=keep]').count():
                shot('round-keep-step')
                ks = pg.locator('[data-act=keep]')
                for j in range(ks.count()):
                    if pg.locator('[data-act=keep-ok]').is_enabled():
                        break
                    ks.nth(j).click()
                pg.click('[data-act=keep-ok]')
            elif pg.locator('#next').count() and pg.locator('#next').is_enabled():
                rounds += 1
                pg.wait_for_timeout(500)
                if rounds <= 3:
                    shot('round-%d-after-reply' % rounds)
                pg.click('#next')
            pg.wait_for_timeout(300)
        shot('predict')
        for k, v in (('pip', 'yes'), ('dana', 'mid'), ('reed', 'no')):
            pg.click('[data-act=pred][data-key=%s][data-val=%s]' % (k, v))
        pg.click('[data-act=pred][data-key=truth][data-val=yes]')
        shot('predict-filled')
        pg.click('#reveal'); pg.wait_for_timeout(3500)
        shot('result')
        if pg.locator('.rnav').count() and pg.locator('.rnav').is_visible():
            # narrow screens: the result is split into three pages
            for val, nm in (('det', 'result-details'), ('learn', 'result-learn')):
                pg.click('[data-act=rpage][data-val=%s]' % val); shot(nm)
            pg.click('[data-act=rpage][data-val=det]')
        for label in ('Why', 'Numbers', 'Careful path'):
            tab = pg.locator('.tabs:not(.ltabs) .tab', has_text=label)
            if tab.count() and tab.first.is_visible():
                tab.first.click(); shot('result-tab-' + label.lower().replace(' ', '-'))
        if pg.locator('.rnav').count() and pg.locator('.rnav').is_visible():
            pg.click('[data-act=rpage][data-val=res]')   # the Field guide button lives on the Result page
        pg.locator('[data-act=guide]').first.click(); shot('field-guide')
        browser.close()
    return report


if __name__ == '__main__':
    fonts_css = offline_fonts()
    for size in SIZES:
        rep = run(size, fonts_css)
        bad = [r for r in rep if r[1] > 2 or r[2] > 2]
        print('%-10s %2d screens, scrolling screens: %s' % (size, len(rep), bad or 'none'))
