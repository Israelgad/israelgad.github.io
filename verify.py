"""Check the site's page navigation, research content, and responsive layouts."""
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'output' / 'playwright'
OUTPUT.mkdir(parents=True, exist_ok=True)
data = json.loads((ROOT / 'site-data.json').read_text(encoding='utf-8'))
URL = os.environ.get('WEBSITE_TEST_URL', 'http://127.0.0.1:8765/').rstrip('/') + '/'
ORIGIN = data['site_url'].rstrip('/')
routes = {'index.html': 'Home', 'about.html': 'About', 'research.html': 'Research', 'teaching.html': 'Teaching & activities'}
results = []
errors = []
failed_requests = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={'width': 1440, 'height': 1050})
    context.on('page', lambda pg: pg.on('pageerror', lambda error: errors.append(str(error))))
    context.on('response', lambda response: failed_requests.append(str(response.status) + ' ' + response.url) if response.status >= 400 and response.url.startswith(URL) else None)
    page = context.new_page()

    for filename, label in routes.items():
        response = page.goto(URL + filename, wait_until='networkidle')
        assert response.status == 200
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(750)
        assert page.locator('h1').count() == 1
        assert page.locator('.site-nav [aria-current="page"]').inner_text().replace('↗', '').strip() == label
        assert page.locator('a[href^="tel:"]').count() == 0
        for email_link in page.locator('a[href^="mailto:"]').all():
            assert email_link.get_attribute('href') == 'mailto:' + data['email']
        body = page.locator('body').inner_text()
        assert 'israel.garcia-dominguez@thuenen.de' not in body
        assert '+49' not in body
        if filename == 'index.html':
            assert page.locator('.intro-portrait img').evaluate('(img) => img.complete && img.naturalWidth > 0')
        assert page.evaluate("document.fonts.check('16px \"DM Sans\"') && document.fonts.check('16px \"Source Serif\"')")
        assert page.locator('.cv-link').get_attribute('href') == data['cv']
        ids = page.locator('[id]').evaluate_all('(elements) => elements.map(e => e.id)')
        assert len(ids) == len(set(ids)), 'Duplicate IDs on ' + filename
        for target in page.locator('a[href^="#"]').evaluate_all('(elements) => elements.map(e => e.getAttribute("href"))'):
            assert page.locator(target).count() == 1, 'Missing anchor: ' + target
        for href in page.locator('a[href]').evaluate_all('(elements) => elements.map(e => e.getAttribute("href"))'):
            if href.startswith(('http', 'mailto:', '#')):
                continue
            local_path = urlparse(urljoin(URL + filename, href)).path.lstrip('/')
            assert (ROOT / 'dist' / (local_path or 'index.html')).is_file(), 'Missing linked file: ' + href
        canonical = page.locator('link[rel="canonical"]').get_attribute('href')
        expected_path = '' if filename == 'index.html' else filename
        assert canonical == ORIGIN + '/' + expected_path
        if data.get('google_site_verification'):
            assert page.locator('meta[name="google-site-verification"]').get_attribute('content') == data['google_site_verification']
        else:
            assert page.locator('meta[name="google-site-verification"]').count() == 0
        assert 'noindex' not in page.locator('meta[name="robots"]').get_attribute('content')
        if filename == 'index.html':
            profile = json.loads(page.locator('script[type="application/ld+json"]').text_content())
            assert profile['mainEntity']['name'] == data['name']
            assert profile['url'] == canonical
            assert page.locator('.paper').count() == 0
            assert page.locator('.courses').count() == 0
            assert page.locator('.research-figure img').evaluate('(img) => img.complete && img.naturalWidth == 1405')
            assert page.locator('.featured-copy a[href="https://doi.org/10.1016/j.jebo.2026.107720"]').count() == 1
            page.screenshot(path=str(OUTPUT / 'homepage.png'))
        elif filename == 'research.html':
            assert page.locator('#publications .paper').count() == 4
            assert page.locator('#working-papers .paper').count() == 3
            assert page.locator('.project').count() == 3
            assert page.locator('#publications .paper').first.get_attribute('id') == 'paper-fiscal-reform'
            first = page.locator('.paper').first
            assert not first.locator('.abstract p').is_visible()
            first.locator('summary').click()
            assert first.locator('.abstract p').is_visible()
            first.locator('summary').click()
            assert not first.locator('.abstract p').is_visible()
        elif filename == 'teaching.html':
            assert page.locator('.courses tbody tr').count() == 5
            assert page.locator('.conference-list li').count() == 10
            older = page.locator('.earlier-activities')
            assert not older.locator('li').first.is_visible()
            older.locator('summary').click()
            assert older.locator('li').first.is_visible()
            older.locator('summary').click()
            assert 'Hacienda Pública Española' in page.locator('.journal-list').inner_text()
        else:
            assert page.locator('#experience .timeline-entry').count() == 6
            assert page.locator('#education .timeline-entry').count() == 4
            assert 'Universitat de Valencia' in page.locator('#experience').inner_text()
            assert page.locator('#skills .skills-list').count() == 2
        page.evaluate('window.scrollTo({top: 0, left: 0, behavior: "instant"}); document.activeElement.blur()')
        page.screenshot(path=str(OUTPUT / filename.replace('.html', '-desktop.png')), full_page=True)
    cv_response = context.request.get(URL + data['cv'])
    assert cv_response.status == 200 and cv_response.body().startswith(b'%PDF-')
    results.append('All four pages, active navigation, internal links, fonts, images, downloadable CV, and personal-email-only contact details passed.')
    results.append('Verified 4 publications, 3 working papers, 3 projects, 5 courses, 10 conference entries, and the new education and experience sections.')
    sitemap_response = context.request.get(URL + 'sitemap.xml')
    assert sitemap_response.status == 200
    sitemap_urls = [node.text for node in ET.fromstring(sitemap_response.body()).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    expected_urls = [ORIGIN + '/' + ('' if filename == 'index.html' else filename) for filename in routes]
    assert sitemap_urls == expected_urls
    robots = context.request.get(URL + 'robots.txt').text()
    assert 'Disallow:' not in robots and 'Allow: /' in robots
    assert 'Sitemap: ' + ORIGIN + '/sitemap.xml' in robots
    results.append('Google verification, canonical URLs, indexing directives, profile structured data, robots.txt, and the four-page sitemap passed.')

    page.goto(URL, wait_until='networkidle')
    page.get_by_role('link', name='Explore my research').click()
    page.wait_for_url('**/research.html')
    page.get_by_role('navigation', name='Main navigation').get_by_role('link', name='Home', exact=True).click()
    page.wait_for_url(URL)
    page.get_by_role('link', name='Abstract', exact=True).click()
    page.wait_for_url('**/research.html#paper-fiscal-reform')
    assert page.locator('#paper-fiscal-reform details').get_attribute('open') is not None
    for legacy, destination in [('#research', 'research.html'), ('#projects', 'research.html#projects'), ('#teaching', 'teaching.html')]:
        page.goto(URL + legacy, wait_until='networkidle')
        page.wait_for_url(URL + destination)
    results.append('Page-to-page navigation, featured-paper deep links, and legacy links passed.')

    for width in [320, 390, 640, 768, 850, 1024, 1440]:
        page.set_viewport_size({'width': width, 'height': 900})
        for filename in routes:
            page.goto(URL + filename, wait_until='networkidle')
            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), f'Overflow at {width} on {filename}'
            if width <= 850:
                menu = page.get_by_role('button', name='Menu')
                assert menu.is_visible()
                assert not page.locator('#site-navigation').is_visible()
                menu.click()
                assert page.locator('#site-navigation').is_visible()
                page.keyboard.press('Escape')
                assert not page.locator('#site-navigation').is_visible()
                assert page.evaluate('document.activeElement === document.querySelector(".menu-toggle")')
            if width == 390:
                page.evaluate('window.scrollTo({top: 0, left: 0, behavior: "instant"}); document.activeElement.blur()')
                page.wait_for_timeout(750)
                page.screenshot(path=str(OUTPUT / filename.replace('.html', '-mobile.png')), full_page=True)
    results.append('All four pages fit 320, 390, 640, 768, 850, 1024, and 1440 pixels; mobile menu, Escape, and focus passed.')

    static = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
    static_page = static.new_page()
    static_page.goto(URL + 'research.html', wait_until='networkidle')
    assert static_page.locator('#site-navigation').is_visible()
    assert static_page.locator('.paper').count() == 7
    static_page.locator('summary').first.click()
    assert static_page.locator('.abstract p').first.is_visible()
    assert not static_page.evaluate('document.documentElement.scrollWidth > innerWidth')
    results.append('Navigation, content, and native abstracts also work without JavaScript.')
    assert not errors, errors
    assert not failed_requests, failed_requests
    results.append('No JavaScript errors or failed local asset requests.')
    report = {'passed': True, 'checks': results, 'browser_errors': errors, 'failed_requests': failed_requests}
    (OUTPUT / 'verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    browser.close()
