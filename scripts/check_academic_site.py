"""Verify the academic site's generated pages and key interactions before publishing."""
import functools
import http.server
import json
from pathlib import Path
import shutil
import sys
import threading
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
en_routes = ['/', '/research/', '/publications/', '/teaching/', '/projects/', '/cv/', '/updates/', '/contact/']
en_routes.append('/media/')
all_routes = en_routes + ['/insights/new-year-attention/', '/insights/permanent-sales/', '/insights/ai-spend-your-money/', '/insights/personal-data-receipt/', '/insights/marketing-and-infinite-scroll/', '/insights/unused-christmas-gift-cards/', '/insights/pay-it-forward/', '/insights/premium-brand-authenticity/', '/insights/', '/media-kit/', '/insights/video-meeting-fatigue/', '/insights/hybrid-working/', '/insights/impulse-buying/', '/insights/social-media-purchasing/', '/insights/digital-fatigue-at-work/', '/insights/online-discounts/', '/insights/supermarket-shopping-paths/', '/insights/black-friday-consumer-value/', '/insights/ai-christmas-shopping/', '/insights/january-consumer-behaviour/', '/insights/christmas-instalment-shopping/', '/insights/christmas-delivery-scam-messages/', '/insights/why-we-advertise-spotify-for-free/', '/insights/free-returns-and-consumer-behaviour/', '/insights/is-zoom-fatigue-still-a-thing/', '/insights/subscription-cancellation/', '/insights/after-hours-work-messages/', '/insights/buy-now-pay-later-consumer-behaviour/', '/insights/discount-psychology-reference-prices/']
from academic_routes import TR_ROUTES, turkish_route
assert set(all_routes) == set(TR_ROUTES)
tool_routes = ['/tools/', '/tools/sample-size/', '/tools/statistical-test/', '/tools/cronbach-alpha/', '/tools/descriptive-statistics/', '/tools/pearson-correlation/', '/tools/cohens-d/', '/tools/net-salary/', '/tools/mortgage/', '/tools/ev-charging/', '/tools/deposit-interest/', '/tools/electricity-cost/', '/tools/rent-vs-buy/', '/tools/apa7-citation-generator/', '/tools/reference-consistency-checker/', '/tools/word-count-planner/']
routes = all_routes + ['/tr'+turkish_route(r) for r in all_routes] + tool_routes + ['/tr'+r for r in tool_routes]
from knowledge_categories import CATEGORIES, category_routes, categories_for
from bs4 import BeautifulSoup
knowledge_guides = json.loads(Path('scripts/knowledge_guides.json').read_text(encoding='utf-8'))
knowledge_routes = ['/knowledge/', '/tr/bilgi-merkezi/']
for category in CATEGORIES:
    en, tr = category_routes(category)
    knowledge_routes += [en, '/tr'+tr]
for guide in knowledge_guides:
    knowledge_routes += [
        '/knowledge/'+guide['category'][0]+'/'+guide['slug'][0]+'/',
        '/tr/bilgi-merkezi/'+guide['category'][1]+'/'+guide['slug'][1]+'/',
    ]
routes += knowledge_routes
for path in ('assets/css/academic-style-v8.css', 'assets/js/academic-site-v7.js',
             'assets/js/academic-publications.js', 'assets/img/burak-profile-hd.svg',
             'assets/bibliography/selected-works.bib'):
    assert (root / path).is_file(), f'Missing {path}'
assert (root / 'assets/pdf/academic-cv.pdf').read_bytes().startswith(b'%PDF-'), 'Invalid PDF'
for route in routes:
    html = (root / route.strip('/') / 'index.html').read_text(encoding='utf-8')
    assert 'bo-header' in html and 'bo-navigation' in html, f'Wrong layout: {route}'
    assert 'id="navbar"' not in html, f'Legacy navigation: {route}'
    if route.startswith('/tr/'):
        assert f'https://www.burak.name.tr{route[3:]}' in html, f'Missing Turkish canonical: {route}'
# Check evergreen guides and independent research-note filters in both languages.
from urllib.parse import urlsplit
note_routes = [r for r in TR_ROUTES if r.startswith('/insights/') and r != '/insights/']
knowledge_filter_notes = {}
english_archive = BeautifulSoup((root/'insights/index.html').read_text(encoding='utf-8'), 'html.parser')
expected_placements = {}
for a in english_archive.select('.bo-grid a.bo-card[href]'):
    route = a['href']
    if route not in note_routes: continue
    title = a.find('strong')
    description = a.find('span')
    expected_placements[route] = set(categories_for(route.strip('/').split('/')[-1],
        title.get_text(' ',strip=True) if title else '', description.get_text(' ',strip=True) if description else ''))
assert set(expected_placements) == set(note_routes)
assert len(knowledge_guides) >= 16, 'The evergreen library is incomplete'
for i, prefix, hub in [(0, '', '/knowledge/'), (1, '/tr', '/bilgi-merkezi/')]:
    def read_page(route):
        return BeautifulSoup((root / route.strip('/') / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    hub_doc = read_page(prefix+hub)
    assert not hub_doc.select('.bo-page-title p'), 'Remove redundant Knowledge Hub introduction'
    assert hub_doc.select_one('meta[name="description"]')['content'].strip()
    assert {a['href'] for a in hub_doc.select('.knowledge-categories a.brt-card')} == {
        prefix+category_routes(c)[i] for c in CATEGORIES
    }, f'Incorrect Knowledge Hub category list: {prefix}'
    home = read_page(prefix+'/')
    assert not home.select('main article a[href="'+prefix+'/tools/"]'), 'Duplicate homepage Tools link'
    assert len(home.select('.knowledge-entry a[href="'+prefix+hub+'"]')) == 1
    archive = prefix+(TR_ROUTES['/insights/'] if i else '/insights/')
    archive_doc = read_page(archive)
    expected_notes = {prefix+(TR_ROUTES[r] if i else r): expected_placements[r] for r in note_routes}
    actual_notes = {a['href']: set(a.get('data-insight-categories','').split()) for a in archive_doc.select('.bo-grid a.bo-card[href]')}
    assert actual_notes == expected_notes, f'Incorrect independent note classification: {archive}'
    for category in CATEGORIES:
        route = prefix+category_routes(category)[i]
        doc = read_page(route)
        assert not doc.select('.knowledge-notes'), f'Duplicated research-note archive: {route}'
        guide_links = {a['href'] for a in doc.select('.knowledge-guides a.brt-card[href]')}
        expected_guides = {route+g['slug'][i]+'/' for g in knowledge_guides if g['category'][0]==category[0]}
        assert guide_links == expected_guides and len(guide_links) >= 3, f'Missing guides: {route}'
        assert doc.select_one('a[href="'+archive+'?topic='+category[0]+'"]'), 'Missing related archive filter'
        knowledge_filter_notes[(i, category[0])] = {r for r, topics in expected_notes.items() if category[0] in topics}
    for guide in knowledge_guides:
        relative = hub+guide['category'][i]+'/'+guide['slug'][i]+'/'
        route = prefix+relative
        doc = read_page(route)
        assert doc.select_one('.knowledge-guide .knowledge-copy') and len(doc.select('.knowledge-copy section')) == len(guide['sections'])
        assert len(doc.select('.knowledge-toc a')) == len(guide['sections'])
        assert all(doc.select_one(a['href']) for a in doc.select('.knowledge-toc a')), f'Broken guide jump link: {route}'
        assert doc.select('.knowledge-sources a'), f'Missing guide sources: {route}'
        assert doc.select_one('.knowledge-editorial'), f'Missing editorial provenance: {route}'
        assert doc.select_one('link[rel="canonical"]')['href'] == ('https://www.burak.name.tr' if i else 'https://www.burak.ie')+relative
        for a in doc.select('.knowledge a[href^="/"]'):
            target = urlsplit(a['href']).path
            assert (root / target.strip('/') / 'index.html').is_file(), f'Broken guide resource: {a["href"]}'
        for a in doc.select('.knowledge-tool-links a'):
            tool = read_page(a['href'])
            assert len(tool.select('.knowledge-tool-backlinks a[href="'+route+'"]')) == 1, f'Missing tool backlink: {route}'
for old, new in TR_ROUTES.items():
    if old != new:
        alias = (root / 'tr' / old.strip('/') / 'index.html').read_text(encoding='utf-8')
        assert 'http-equiv="refresh"' in alias and 'https://www.burak.name.tr'+new in alias, f'Missing redirect: {old}'

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
handler = functools.partial(QuietHandler, directory=str(root))
with http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as pw:
        chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
        opts = {'executable_path': chrome} if chrome else {}
        browser = pw.chromium.launch(headless=True, args=['--no-sandbox'], **opts)
        pdf_page = browser.new_page()
        pdf_page.goto(url + '/tr/ozgecmis/', wait_until='load')
        pdf_page.emulate_media(media='print')
        pdf_page.pdf(path=str(root / 'assets/pdf/academic-cv-tr.pdf'), format='A4', print_background=True, margin={'top':'16mm','bottom':'16mm','left':'15mm','right':'15mm'}, display_header_footer=True, header_template='<div style="font-size:10px;width:100%;text-align:center">Dr Dr Burak Öçlü</div>', footer_template='<div style="font-size:9px;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
        for lang, route in [('en','/media-kit/'),('tr','/tr/basin-kiti/')]:
            pdf_page.goto(url + route, wait_until='load')
            pdf_page.emulate_media(media='print')
            pdf_page.pdf(path=str(root / f'assets/pdf/media-kit-{lang}.pdf'), format='A4', print_background=True, margin={'top':'16mm','bottom':'16mm','left':'15mm','right':'15mm'})
            assert (root / f'assets/pdf/media-kit-{lang}.pdf').read_bytes().startswith(b'%PDF-')
        pdf_page.close()
        assert (root / 'assets/pdf/academic-cv-tr.pdf').read_bytes().startswith(b'%PDF-')
        checks = []
        for width in (320, 390, 768, 1024, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 850})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            for route in routes:
                response = page.goto(url + route, wait_until='load')
                assert response and response.ok, f'HTTP error: {route}'
                page.locator('html.bo-js').wait_for()
                assert page.locator('html').get_attribute('data-theme') == 'dark', f'Dark theme should be the default: {route}'
                assert page.locator('body').evaluate('el => getComputedStyle(el).backgroundColor') == 'rgb(17, 23, 21)'
                assert page.locator('#bo-navigation a').first.evaluate('el => getComputedStyle(el).fontSize') == '14px'
                assert page.locator('h1').count() == 1, f'Unexpected heading count: {route}'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'Horizontal overflow: {route} at {width}px'
                assert page.locator('#bo-navigation a').count() == len(en_routes), f'Incomplete navigation: {route}'
                assert page.locator('#bo-navigation [aria-current="page"]').count() == (0 if route in ('/updates/', '/tr/guncellemeler/') else 1), f'Wrong active page: {route}'
                tool_path = '/tr/tools/' if route.startswith('/tr/') else '/tools/'
                assert page.locator(f'#bo-navigation a[href="{tool_path}"]').count() == 1
                assert page.locator('#bo-navigation a[href="/updates/"], #bo-navigation a[href="/tr/guncellemeler/"]').count() == 0
                if route in tool_routes or route in ['/tr'+r for r in tool_routes]:
                    assert page.locator('.brt').count() == 1
                    if route in ('/tools/', '/tr/tools/'):
                        assert page.locator('.brt-card').count() == (15 if route.startswith('/tr/') else 16)
                    elif route.endswith('/reference-consistency-checker/'):
                        page.locator('#rcc-example').evaluate('el => el.click()')
                        page.locator('#rcc-form').evaluate('el => el.requestSubmit()')
                        assert page.locator('#rcc-n0').inner_text() == '1'
                        assert page.locator('#rcc-n1').inner_text() == '1'
                        assert page.locator('#rcc-n2').inner_text() == '1'
                        assert page.locator('#rcc-n3').inner_text() == '1'
                    elif route.endswith('/word-count-planner/'):
                        page.locator('#wcp-type').select_option('report')
                        assert page.locator('#wcp-sum').inner_text() == '100%'
                        assert page.locator('.stu-word-row output').first.inner_text() == '250'
                        page.locator('.stu-weight').first.fill('15')
                        assert not page.locator('#wcp-result').is_visible()
                        page.locator('#wcp-reset').evaluate('el => el.click()')
                        assert page.locator('#wcp-result').is_visible()
                    elif route.endswith('/apa7-citation-generator/'):
                        page.locator('#apa-example').evaluate('el => el.click()')
                        page.locator('#apa-output').wait_for(state='visible')
                        assert 'Smith, A.' in page.locator('#apa-ref').inner_text()
                        page.locator('#apa-add').evaluate('el => el.click()')
                        assert page.locator('#apa-count').inner_text() == '1'
                    elif any(route.endswith('/'+s+'/') for s in ["net-salary","mortgage","ev-charging","deposit-interest","electricity-cost","rent-vs-buy"]):
                        assert page.locator('#brt-result strong').count() == 1
                        assert 'Check your inputs' not in page.locator('#brt-result').inner_text()
                        assert 'Girdilerinizi kontrol edin' not in page.locator('#brt-result').inner_text()
                    elif route.endswith('/descriptive-statistics/'):
                        page.locator('#data').fill('1\n2\n3\n4\n5')
                        page.locator('#brt-calc').evaluate('el => el.requestSubmit()')
                        assert '3' in page.locator('#brt-result strong').inner_text()
                    elif route.endswith('/pearson-correlation/'):
                        page.locator('#data').fill('1,2\n2,4\n3,6')
                        page.locator('#brt-calc').evaluate('el => el.requestSubmit()')
                        assert page.locator('#brt-result strong').inner_text() in ('r = 1.000', 'r = 1,000')
                    elif route.endswith('/cohens-d/'):
                        assert page.locator('#brt-result strong').inner_text() in ('d = 0.500', 'd = 0,500')
                    elif route.endswith('/sample-size/'):
                        assert '385' in page.locator('#brt-result').inner_text()
                        assert '770' in page.locator('#brt-result').inner_text()
                        assert page.locator('#response').input_value() == '50'
                        page.locator('#invitation-method').select_option('cold-email')
                        assert page.locator('#response').input_value() == '10'
                        assert '3,850' in page.locator('#brt-result').inner_text() or '3.850' in page.locator('#brt-result').inner_text()
                        page.locator('#response').fill('70')
                        assert page.locator('#invitation-method').input_value() == 'custom'
                        assert '550' in page.locator('#brt-result').inner_text()
                        page.locator('#response').fill('100')
                        assert '100%' in page.locator('#brt-result').inner_text()
                    elif route.endswith('/statistical-test/'):
                        assert 'Welch' in page.locator('#brt-result').inner_text()
                    elif route.endswith('/cronbach-alpha/'):
                        # Fill data and submit directly to avoid cookie banner interference.
                        page.locator('#data').fill('1,1\n2,2\n3,3')
                        page.locator('#brt-calc').evaluate('el => el.requestSubmit()')
                        assert '1.000' in page.locator('#brt-result').inner_text() or '1,000' in page.locator('#brt-result').inner_text()
                if width <= 980:
                    assert not page.locator('#bo-navigation').is_visible(), 'Mobile menu must start closed'
                    assert page.locator('.bo-header').bounding_box()['height'] <= 52, 'Mobile header exceeds compact height'
                    assert page.locator('#bo-menu-toggle span').is_visible(), 'Menu label hidden'
                    page.locator('#bo-menu-toggle').click()
                    assert page.locator('#bo-navigation').is_visible(), 'Mobile menu did not open'
                    page.keyboard.press('Escape')
                    assert not page.locator('#bo-navigation').is_visible(), 'Mobile menu did not close'
                else:
                    assert page.locator('#bo-navigation').is_visible(), 'Desktop menu hidden'
                assert page.locator('html').get_attribute('lang') == ('tr' if route.startswith('/tr/') else 'en')
                assert page.locator('[data-bo-analytics]').count() == 1
                assert page.locator('[data-bo-analytics]').get_attribute('data-gtm-id') == ('GTM-MF633TQN' if route.startswith('/tr/') else 'GTM-TSTRQ4VH')
                assert page.locator('#bo-gtm-container').count() == 0
                if page.locator('#bo-cookie-banner').is_visible():
                    page.locator('#bo-cookie-reject').click()
                if route.startswith('/tr/'):
                    body_text = page.locator('body').inner_text().casefold()
                    assert 'öğretim destek personeli' not in body_text and 'akademik öğretim desteği' not in body_text, f'Outdated Turkish title: {route}'
                if route in ('/', '/cv/', '/teaching/', '/tr/', '/tr/ozgecmis/', '/tr/dersler/'):
                    galway = page.locator('.bo-event, .bo-card').filter(has_text='University of Galway').filter(has_text=('Öğretim Görevlisi' if route.startswith('/tr/') else 'Teaching Support Staff'))
                    assert galway.count() == 1, f'Missing or duplicate Galway teaching appointment: {route}'
                    assert ('Eylül 2021 – Ocak 2025' if route.startswith('/tr/') else 'Sep 2021 – Jan 2025') in galway.inner_text(), f'Wrong Galway employment period: {route}'
                    for institution in ('Technological University of the Shannon', 'Atlantic Technological University'):
                        appointment = page.locator('.bo-event, .bo-card').filter(has_text=institution)
                        assert appointment.count() == 1, f'Missing or duplicate appointment: {institution}, {route}'
                        assert ('Eylül 2024 – Ocak 2025' if route.startswith('/tr/') else 'Sep 2024 – Jan 2025') in appointment.inner_text(), f'Wrong employment period: {institution}, {route}'
                    atu = page.locator('.bo-event, .bo-card').filter(has_text='Atlantic Technological University')
                    assert ('Dr. Öğretim Üyesi' if route.startswith('/tr/') else 'Lecturer in BIS') in atu.inner_text(), f'Wrong ATU appointment title: {route}'
                    if route.startswith('/tr/'):
                        kultur = page.locator('.bo-event, .bo-card').filter(has_text='İstanbul Kültür Üniversitesi')
                        assert kultur.count() == 1 and 'Öğretim Görevlisi' in kultur.inner_text(), f'Wrong Kültür University title: {route}'
                        assert 'Dr. Öğretim Üyesi' not in kultur.inner_text(), f'Incorrect Turkish title: {route}'
                        assert body_text.count('öğretim görevlisi') == 2, f'Unexpected Turkish title outside Galway and Kültür appointments: {route}'
                if route in ('/', '/tr/'):
                    assert page.locator('.bo-section + .bo-metrics').evaluate("el => getComputedStyle(el).borderTopWidth === '0px' && getComputedStyle(el.previousElementSibling).borderBottomWidth === '1px'"), 'Duplicate separator above homepage metrics'
                    portrait = page.locator('.bo-portrait img')
                    assert portrait.evaluate('el => el.complete && el.naturalWidth > 0 && el.currentSrc.endsWith(".webp")'), 'Optimized portrait did not load'
                    assert portrait.get_attribute('width') == '840' and portrait.get_attribute('height') == '840'
                    from urllib.parse import urlsplit
                    from PIL import Image
                    chosen = root / urlsplit(portrait.evaluate('el => el.currentSrc')).path.lstrip('/')
                    with Image.open(chosen) as im:
                        assert im.format == 'WEBP' and im.size in ((420,420),(840,840))
                        assert chosen.stat().st_size <= (40000 if im.width == 420 else 100000)
                    assert page.locator('#bo-home-css').count() == 1
                    assert page.locator('link[rel="stylesheet"][href*="academic-style-v8.css"]').count() == 0
                    assert 'burak-profile-hd.svg' not in portrait.get_attribute('src')
                    assert page.locator('.bo-portrait').evaluate("el => getComputedStyle(el).overflow === 'hidden' && getComputedStyle(el).borderTopLeftRadius === '18px'"), 'Portrait crop or shape incorrect'
                    assert '100+' in page.locator('.bo-metrics').inner_text()
                    research = page.locator('.bo-research-interests')
                    research_cards = research.locator('a.bo-card')
                    research_path = '/tr' + turkish_route('/research/') if route == '/tr/' else '/research/'
                    assert [card.get_attribute('href') for card in research_cards.all()] == [
                        research_path + '#' + fragment for fragment in ('marketing', 'bis', 'fatigue', 'behaviour')
                    ], f'Missing research links: {route}'
                    expected_columns = 1 if width <= 350 else 2 if width <= 900 else 4
                    assert research.locator('.bo-grid').evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == expected_columns
                    assert all(card.bounding_box()['height'] >= 48 for card in research_cards.all()), f'Research link touch target too small: {route}'
                    assert research.locator('.bo-card span').count() == 0, f'Research cards should remain compact: {route}'
                if route in ('/', '/tr/'):
                    prefix = '/tr' if route == '/tr/' else ''
                    archive = '/insights/' if not prefix else turkish_route('/insights/')
                    assert page.locator(f'.bo-hero a[href="{prefix}{archive}"]').count() == 1
                    latest = page.locator(f'.bo-section-head:has(a[href="{prefix}{archive}"]) + .bo-grid .bo-card')
                    assert latest.count() == 2, f'Expected two latest notes: {route}'
                    for index, slug in enumerate(('new-year-attention', 'permanent-sales')):
                        article_route = f'/insights/{slug}/'
                        if prefix: article_route = turkish_route(article_route)
                        assert latest.nth(index).get_attribute('href') == prefix + article_route
                if route in ('/media/', '/tr/medya/'):
                    for target in ('/insights/new-year-attention/', '/insights/permanent-sales/', '/insights/ai-spend-your-money/', '/insights/personal-data-receipt/', '/insights/marketing-and-infinite-scroll/', '/insights/unused-christmas-gift-cards/', '/insights/pay-it-forward/', '/insights/premium-brand-authenticity/'):
                        if route.startswith('/tr/'): target = '/tr' + turkish_route(target)
                        assert page.locator(f'.bo-card[href="{target}"]').count() == 1
                if route in ('/insights/', '/tr/arastirma-notlari/'):
                    assert page.locator('.bo-page-title p').count() == 0
                    assert page.locator('meta[name="description"]').get_attribute('content').strip()
                    assert 'Short explanations of published research for a general audience.' not in page.locator('main article').inner_text()
                    assert 'Yayımlanmış araştırmaların genel okuyucuya yönelik kısa açıklamaları.' not in page.locator('main article').inner_text()
                    assert page.locator('.bo-grid .bo-card').count() == len(note_routes)
                    gallery = page.locator('.bo-insight-cover-grid')
                    cards = gallery.locator('a.bo-insight-cover-card')
                    assert cards.count() == len(note_routes), f'Missing gallery covers: {route}'
                    assert gallery.evaluate("(el) => getComputedStyle(el).gridTemplateColumns.split(' ').length") == (1 if width <= 680 else 2)
                    for i, card in enumerate(cards.all()):
                        img = card.locator('picture img')
                        assert img.count() == 1 and card.locator('picture source[type="image/webp"]').count() == 1
                        assert img.get_attribute('loading') == ('eager' if i < 2 else 'lazy')
                        assert urlsplit(img.get_attribute('src')).query.startswith('v=')
                        assert urlsplit(card.locator('picture source').get_attribute('srcset')).query.startswith('v=')
                        assert img.get_attribute('width') == '1200' and img.get_attribute('height') == '630'
                        assert urlsplit(img.get_attribute('src')).path.endswith(('-tr.jpg' if route.startswith('/tr/') else '-en.jpg'))
                        title = card.locator('strong')
                        assert title.text_content().strip() and card.get_attribute('aria-label') == title.text_content().strip()
                        assert title.evaluate('(el) => el.getBoundingClientRect().width') <= 1
                        assert card.locator('span').evaluate('(el) => el.getBoundingClientRect().width') <= 1
                    cards.first.locator('img').evaluate("(img) => img.decode()")
                    assert cards.first.locator('img').evaluate('(img) => img.naturalWidth') == 1200
                    filters = page.locator('.bo-insight-filters')
                    assert filters.locator('a[data-insight-filter]').count() == 1 + len(CATEGORIES)
                    assert filters.locator('[aria-current="true"]').get_attribute('data-insight-filter') == 'all'
                    assert gallery.locator('a[data-insight-categories]').count() == len(note_routes)
                    assert gallery.locator('a.bo-insight-cover-card:visible').count() == len(note_routes)
                    for category in CATEGORIES:
                        key = category[0]
                        expected = knowledge_filter_notes[(int(route.startswith('/tr/')), key)]
                        chip = filters.locator(f'[data-insight-filter="{key}"]')
                        assert chip.get_attribute('href') == route + '?topic=' + key
                        chip.click()
                        assert urlsplit(page.url).query == 'topic='+key
                        assert filters.locator('[aria-current="true"]').get_attribute('data-insight-filter') == key
                        assert set(gallery.locator('a.bo-insight-cover-card:visible').evaluate_all("els => els.map(el => el.getAttribute('href'))")) == expected
                        assert gallery.locator(f'a.bo-insight-cover-card[data-insight-categories~="{key}"]:visible').count() == len(expected)
                    if width == 390:
                        page.reload(wait_until='load')
                        assert page.locator('.bo-insight-filters [aria-current="true"]').get_attribute('data-insight-filter') == key
                    filters.locator('[data-insight-filter="all"]').click()
                    assert not urlsplit(page.url).query
                    assert gallery.locator('a.bo-insight-cover-card:visible').count() == len(note_routes)
                    assert page.locator('.bo-insight-filter-status').text_content().startswith(str(len(note_routes)))
                    for slug in ('permanent-sales', 'ai-spend-your-money', 'personal-data-receipt', 'marketing-and-infinite-scroll', 'unused-christmas-gift-cards', 'pay-it-forward', 'premium-brand-authenticity', 'subscription-cancellation', 'after-hours-work-messages', 'buy-now-pay-later-consumer-behaviour', 'discount-psychology-reference-prices'):
                        target = f'/insights/{slug}/'
                        if route.startswith('/tr/'): target = '/tr' + turkish_route(target)
                        assert page.locator(f'.bo-grid .bo-card[href="{target}"]').count() == 1
                example_prices = {
                    '/tr/arastirma-notlari/yapay-zekanin-paranizi-harcamasina-izin-verir-miydiniz/': ('25.000 tl', '22.500 tl'),
                    '/tr/arastirma-notlari/unutulan-hediye-kartlari/': ('1.500 tl', '350 tl'),
                    '/tr/arastirma-notlari/iyilik-zincirini-kiran-kisi/': ('150 tl', '900 tl'),
                }
                if route in example_prices:
                    article = ' '.join(page.locator('.bo-insight p').all_inner_texts()).casefold()
                    assert all(price in article for price in example_prices[route]), f'Missing Turkish lira examples: {route}'
                    assert '€' not in article and 'avro' not in article, f'Unlocalized example: {route}'
                if route == '/tr/arastirma-notlari/yilbasi-ve-taksitli-alisveris/':
                    assert '6.000 tl' in body_text and '€120' not in body_text
                    assert page.locator('.bo-insight a[href="https://doi.org/10.33437/ksusbd.739952"]').count() == 1
                if route in ('/insights/why-we-advertise-spotify-for-free/', '/tr/arastirma-notlari/spotify-reklamini-neden-ucretsiz-yapiyoruz/'):
                    linkedin = page.locator('.bo-insight a[href^="https://www.linkedin.com/pulse/"]')
                    assert linkedin.count() == 1
                    expected = 'https://www.linkedin.com/pulse/spotify%C4%B1n-reklam%C4%B1n%C4%B1-neden-%C3%BCcretsiz-yap%C4%B1yoruz-burak-%C3%B6%C3%A7l%C3%BC-5kl8f/' if route.startswith('/tr/') else 'https://www.linkedin.com/pulse/why-do-we-advertise-spotify-free-burak-%C3%B6%C3%A7l%C3%BC-meuff/'
                    assert linkedin.get_attribute('href') == expected
                    lang = 'tr' if route.startswith('/tr/') else 'en'
                    jpg = f'/assets/img/research-covers/spotify-wrapped-2026-{lang}.jpg'
                    webp = f'/assets/img/research-covers/spotify-wrapped-2026-{lang}.webp'
                    if (root / jpg.lstrip('/')).is_file():
                        cover = page.locator('.bo-article-cover img')
                        assert cover.count() == 1 and cover.get_attribute('width') == '1200' and cover.get_attribute('height') == '630'
                        assert cover.evaluate('el => el.complete && el.naturalWidth === 1200 && el.naturalHeight === 630')
                        actual_og = page.locator('meta[property="og:image"]').evaluate_all("els => els.map(el => el.getAttribute('content'))")
                        assert actual_og == [('https://www.burak.name.tr' if lang == 'tr' else 'https://www.burak.ie') + jpg], f'OG image mismatch on {route}: {actual_og!r}; expected {jpg}'
                        assert page.locator('meta[name="twitter:card"]').get_attribute('content') == 'summary_large_image'
                        assert (root / jpg.lstrip('/')).stat().st_size <= 150000
                        if (root / webp.lstrip('/')).is_file():
                            assert (root / webp.lstrip('/')).stat().st_size <= 80000
                            assert urlsplit(cover.evaluate('el => el.currentSrc')).path.endswith(webp)
                if route == '/tr/arastirma-notlari/sahte-kargo-mesajlari/':
                    assert page.locator('.bo-insight a[href="https://gonderitakip.ptt.gov.tr/"]').count() == 1
                # Every available localized cover must load and provide the matching OG image.
                if route.startswith('/insights/') or route.startswith('/tr/arastirma-notlari/'):
                    lang = 'tr' if route.startswith('/tr/') else 'en'
                    original_route = route if lang == 'en' else next((r for r, tr in TR_ROUTES.items() if '/tr'+tr == route), '')
                    if original_route.startswith('/insights/') and original_route != '/insights/':
                        slug = original_route.strip('/').split('/')[-1]
                        stem = 'spotify-wrapped-2026' if slug == 'why-we-advertise-spotify-for-free' else slug
                        jpg = f'/assets/img/research-covers/{stem}-{lang}.jpg'
                        webp = f'/assets/img/research-covers/{stem}-{lang}.webp'
                        assert (root / jpg.lstrip('/')).is_file() and (root / webp.lstrip('/')).is_file(), f'Missing localized cover pair: {route}'
                        if (root / jpg.lstrip('/')).is_file():
                            cover = page.locator('.bo-article-cover img')
                            assert cover.count() == 1 and cover.get_attribute('width') == '1200' and cover.get_attribute('height') == '630'
                            assert cover.evaluate('el => el.complete && el.naturalWidth === 1200 && el.naturalHeight === 630')
                            actual_og = page.locator('meta[property="og:image"]').evaluate_all("els => els.map(el => el.getAttribute('content'))")
                            assert actual_og == [('https://www.burak.name.tr' if lang == 'tr' else 'https://www.burak.ie') + jpg], f'OG image mismatch on {route}: {actual_og!r}; expected {jpg}'
                            assert (root / jpg.lstrip('/')).stat().st_size <= 150000
                            if (root / webp.lstrip('/')).is_file():
                                assert (root / webp.lstrip('/')).stat().st_size <= 80000
                                assert urlsplit(cover.evaluate('el => el.currentSrc')).path.endswith(webp)
                if (route.startswith('/insights/') or route.startswith('/tr/arastirma-notlari/')) and route not in ('/insights/', '/tr/arastirma-notlari/'):
                    assert page.locator('.bo-insight').count() == 1
                    assert page.locator('#bo-research-schema').count() == 1
                    assert page.locator('main.bo-reading').count() == 1
                    assert page.locator('#bo-reading-css').count() == 1
                    reading = page.locator('.bo-insight')
                    assert reading.evaluate('el => getComputedStyle(el).fontSize') == '18px'
                    assert abs(reading.evaluate('el => parseFloat(getComputedStyle(el).lineHeight)') - 32.04) < 0.1
                    if width >= 768:
                        assert abs(reading.evaluate('el => el.getBoundingClientRect().width') - 696) < 1
                        assert 38 <= page.locator('h1').evaluate('el => parseFloat(getComputedStyle(el).fontSize)') <= 42
                    for heading in reading.locator('h2, h3').all():
                        assert 24 <= heading.evaluate('el => parseFloat(getComputedStyle(el).fontSize)') <= 26
                    for note in reading.locator('.bo-note, figcaption, small, .bo-references').all():
                        assert note.evaluate('el => getComputedStyle(el).fontSize') == '15px'
                    for refs in reading.locator('ul.bo-references, ol.bo-references').all():
                        assert refs.locator('li').first.evaluate('el => getComputedStyle(el).fontSize') == '15px'
                    headings = page.locator('.bo-insight h2, .bo-insight h3, .bo-insight h4').evaluate_all(
                        """nodes => nodes.filter(h => h.textContent.trim() &&
                        !h.closest('nav, aside, footer, .bo-related, [hidden]')).map(h => h.id)"""
                    )
                    toc = page.locator('.bo-article-toc')
                    assert toc.count() == int(len(headings) >= 2)
                    if len(headings) >= 2:
                        assert toc.get_attribute('open') is None
                        assert toc.locator('summary').evaluate('el => getComputedStyle(el).fontSize') == '14px'
                        assert toc.locator('.bo-toc-count').evaluate('el => getComputedStyle(el).fontSize') == '14px'
                        links = toc.locator('a')
                        assert links.count() == len(headings)
                        assert links.evaluate_all(
                            'nodes => nodes.map(a => decodeURIComponent(a.hash.slice(1)))'
                        ) == headings
                        assert all(headings) and len(set(headings)) == len(headings)
                        toc.locator('summary').click()
                        assert links.first.is_visible()
                        links.first.click()
                        assert page.evaluate('decodeURIComponent(location.hash.slice(1))') == headings[0]
                else:
                    assert page.locator('#bo-reading-css').count() == 0
                if route in ('/media-kit/', '/tr/basin-kiti/'):
                    lang = 'tr' if route.startswith('/tr/') else 'en'
                    assert page.locator(f'a[href="/assets/pdf/media-kit-{lang}.pdf"]').count() == 1
                checks.append({'route': route, 'width': width, 'passed': True})
            page.goto(url + '/publications/', wait_until='load')
            rows = page.locator('#pub-list .bo-paper')
            english_total = rows.count()
            assert english_total >= 14
            page.locator('#pub-search').fill('zz_no_publication_matches_zz')
            assert page.locator('#pub-list .bo-paper:visible').count() == 0
            assert page.locator('#pub-empty').is_visible()
            page.locator('#pub-reset').click()
            assert page.locator('#pub-list .bo-paper:visible').count() == rows.count()
            page.locator('#pub-year').select_option('2025')
            assert page.locator('#pub-list .bo-paper:visible').count() > 0
            assert page.locator('#pub-list .bo-paper:visible').count() < rows.count()
            page.locator('#bo-theme').click()
            assert page.locator('html').get_attribute('data-theme') == 'light'
            page.goto(url + '/cv/', wait_until='load')
            assert page.locator('html').get_attribute('data-theme') == 'light'
            assert page.locator('body').evaluate('el => getComputedStyle(el).backgroundColor') == 'rgb(245, 247, 245)'
            page.locator('#bo-theme').click()
            assert page.locator('html').get_attribute('data-theme') == 'dark'
            assert page.locator('a[href="/assets/pdf/academic-cv.pdf"]').count() == 1
            page.goto(url + '/tr/yayinlar/', wait_until='load')
            assert page.locator('html').get_attribute('data-theme') == 'dark'
            page.locator('#bo-theme').click()
            assert page.locator('html').get_attribute('data-theme') == 'light'
            page.reload(wait_until='load')
            assert page.locator('html').get_attribute('data-theme') == 'light'
            assert page.locator('#pub-list .bo-paper').count() == english_total
            page.locator('#pub-type').select_option('Conference')
            assert page.locator('#pub-list .bo-paper:visible').count() > 0
            assert 'seçilmiş kayıt' in page.locator('#pub-count').inner_text()
            page.locator('#pub-reset').click()
            assert page.locator('#pub-list .bo-paper:visible').count() >= 14
            assert not errors, f'Browser errors at {width}px: {errors}'
            page.close()
        # Exercise real DOCX import (deflated XML), local-only, on both languages.
        import io, zipfile
        from playwright.sync_api import expect
        def docx_fixture(turkish=False):
            data=io.BytesIO()
            ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
            def p(text,heading=False):
                return '<w:p>'+('<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>' if heading else '')+'<w:r><w:t>'+text+'</w:t></w:r></w:p>'
            body=p('Introduction',True)+p('Research (Smith, 2022).')+p('Discussion',True)+p('More evidence today.')+p('KAYNAKÇA' if turkish else 'References',True)+p('Smith, J. (2022). Example.')+p('Appendix A',True)+p('Extra material.')
            with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED) as z:
                z.writestr('word/document.xml',f'<w:document xmlns:w="{ns}"><w:body>{body}</w:body></w:document>')
            return {'name':'fixture.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':data.getvalue()}
        for prefix in ('','/tr'):
            for slug,kind in [('reference-consistency-checker','rcc'),('word-count-planner','wcp')]:
                p=browser.new_page(viewport={'width':390,'height':844})
                p.goto(url+prefix+'/tools/'+slug+'/',wait_until='load')
                p.context.set_offline(True)
                p.locator('#'+kind+'-file').set_input_files(docx_fixture(prefix=='/tr'))
                if kind=='rcc':
                    expect(p.locator('#rcc-text')).to_have_value('Introduction\nResearch (Smith, 2022).\nDiscussion\nMore evidence today.\nAppendix A\nExtra material.')
                    expect(p.locator('#rcc-refs')).to_have_value('Smith, J. (2022). Example.')
                    p.locator('#rcc-form').evaluate('el => el.requestSubmit()')
                    expect(p.locator('#rcc-n0')).to_have_text('1')
                else:
                    expect(p.locator('#wcp-document')).to_be_visible()
                    expect(p.locator('#wcp-doc-total')).to_contain_text('8')
                    expect(p.locator('#wcp-doc-sections .stu-doc-row')).to_have_count(3)
                    p.locator('#wcp-exclude-refs').uncheck()
                    expect(p.locator('#wcp-doc-sections .stu-doc-row')).to_have_count(4)
                    p.locator('#wcp-exclude-refs').check()
                    p.locator('#wcp-use-sections').evaluate('el => el.click()')
                    expect(p.locator('#wcp-sections .stu-actual')).to_have_count(3)
                    assert p.locator('#wcp-sum').inner_text()=='100%'
                    p.locator('#wcp-clear-file').evaluate('el => el.click()')
                    expect(p.locator('#wcp-document')).to_be_hidden()
                p.context.set_offline(False)
                p.close()
        # Check analytics opt-in, rejection and withdrawal without sending real data.
        for consent_route, expected_gtm in [('/', 'GTM-TSTRQ4VH'), ('/tr/', 'GTM-MF633TQN')]:
            consent_page = browser.new_page()
            consent_page.route('https://www.googletagmanager.com/**', lambda route: route.fulfill(status=200, content_type='application/javascript', body=''))
            consent_page.goto(url + consent_route, wait_until='load')
            assert consent_page.locator('#bo-cookie-banner').is_visible()
            assert consent_page.locator('#bo-gtm-container').count() == 0
            consent_page.locator('#bo-cookie-reject').click()
            consent_page.reload(wait_until='load')
            assert not consent_page.locator('#bo-cookie-banner').is_visible()
            assert consent_page.locator('#bo-gtm-container').count() == 0
            consent_page.locator('#bo-cookie-settings').click()
            consent_page.locator('#bo-cookie-accept').click()
            assert expected_gtm in consent_page.locator('#bo-gtm-container').get_attribute('src')
            consent_page.reload(wait_until='load')
            assert consent_page.locator('#bo-gtm-container').count() == 1
            consent_page.locator('#bo-cookie-settings').click()
            consent_page.locator('#bo-cookie-reject').click()
            consent_page.wait_for_load_state('load')
            consent_page.reload(wait_until='load')
            assert consent_page.locator('#bo-gtm-container').count() == 0
            consent_page.close()
        browser.close()
    server.shutdown()
(root / 'assets' / 'site-checks.json').write_text(json.dumps({'status':'passed','viewport_widths':[320,390,768,1024,1440],'page_checks':checks,'interactions':['menu','publication filters','theme persistence','portrait','PDF']},indent=2))
print(f'PASS: {len(checks)} responsive page checks and interaction tests')
