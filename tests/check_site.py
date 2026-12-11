from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.buttons = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a':
            self.links.append(a.get('href', ''))
        if tag == 'button' and 'data-panel' in a:
            self.buttons.append(a)

def main():
    source = (ROOT / 'index.html').read_text(encoding='utf-8')
    p = Markup()
    p.feed(source)
    assert all(v == 1 for v in Counter(p.ids).values()), 'Duplicate IDs'
    assert all(h[1:] in p.ids for h in p.links if h.startswith('#') and h != '#'), 'Broken internal link'
    assert len(p.buttons) == 4
    assert all(b['aria-controls'] == b['data-panel'] and b['data-panel'] in p.ids for b in p.buttons)
    assert 'REPLACE_WITH_' not in source
    assert (ROOT / 'CNAME').read_text().strip() == 'contractshield.ca'
    ET.parse(ROOT / 'sitemap.xml')
    ET.parse(ROOT / 'favicon.svg')
    assert 'https://contractshield.ca/sitemap.xml' in (ROOT / 'robots.txt').read_text()
    print('Static checks passed', flush=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), lambda *a, **kw: SimpleHTTPRequestHandler(*a, directory=str(ROOT), **kw))
    Thread(target=server.serve_forever, daemon=True).start()
    out = ROOT / 'test-artifacts'
    out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width in (320, 375, 390, 640, 768, 820, 1024, 1440):
                page = browser.new_page(viewport={'width': width, 'height': 900}, device_scale_factor=1)
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
                page.evaluate('document.fonts.ready')
                page.evaluate('window.scrollTo(0,0)')
                assert page.locator('h1').count() == 1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'Horizontal overflow at {width}px'
                assert page.get_by_role('link', name='Review my contract').get_attribute('href') == 'https://app.contractshield.ca/'
                if width <= 820:
                    toggle = page.get_by_role('button', name='Menu')
                    toggle.click()
                    assert toggle.get_attribute('aria-expanded') == 'true'
                    assert page.locator('#mobile-menu').is_visible()
                    page.keyboard.press('Escape')
                    assert toggle.get_attribute('aria-expanded') == 'false'
                    assert not page.locator('#mobile-menu').is_visible()
                    toggle.click()
                    page.locator('#mobile-menu a[href="#sample"]').click()
                    assert not page.locator('#mobile-menu').is_visible()
                for name in ('payment', 'liability', 'termination', 'scope'):
                    button = page.locator(f'button[data-panel="{name}"]')
                    button.click()
                    assert button.get_attribute('aria-pressed') == 'true'
                    assert page.locator(f'article#{name}').is_visible()
                    assert page.locator('.demo-content article:visible').count() == 1
                    assert page.locator(f'#{name} .sample-amend').is_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'Panel overflow at {width}px'
                page.locator('button[data-panel="payment"]').click()
                page.locator('details summary').first.click()
                assert page.locator('details').first.get_attribute('open') is not None
                page.locator('details summary').first.click()
                assert not errors, errors
                if width in (390, 1440):
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=str(out / f'homepage-{width}.png'), full_page=True, animations='disabled')
                print(f'{width}px: layout, interactive sample and FAQ passed', flush=True)
                page.close()
            browser.close()
    finally:
        server.shutdown()

if __name__ == '__main__':
    main()
