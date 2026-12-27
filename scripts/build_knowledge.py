"""Build the bilingual Knowledge Hub with evergreen guides and linked research notes."""
from pathlib import Path
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
from html import escape as E
import json,sys
from academic_routes import TR_ROUTES
from knowledge_categories import CATEGORIES, categories_for, category_routes
root=Path(sys.argv[1])
data=json.loads(Path('scripts/knowledge_guides.json').read_text(encoding='utf-8'))
hosts=['https://www.burak.ie','https://www.burak.name.tr']
bases=['/knowledge/','/bilgi-merkezi/']
ns='http://www.sitemaps.org/schemas/sitemap/0.9';xh='http://www.w3.org/1999/xhtml'
ET.register_namespace('',ns);ET.register_namespace('xhtml',xh)
date='2026-12-13'
# Use the existing research-note archive for display order and editorial card text.
# The canonical route map also picks up newly published bilingual notes automatically.
note_routes = [route for route in TR_ROUTES if route.startswith('/insights/') and route != '/insights/']
def archive_notes(folder, archive, local_routes):
    doc = BeautifulSoup((folder / archive.strip('/') / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    prefix = '/tr' if archive != '/insights/' else ''
    route_set = set(local_routes)
    cards = {}
    for entry in doc.select('main article a.bo-card[href]'):
        href = entry['href'].removeprefix(prefix) if prefix else entry['href']
        title = entry.find('strong')
        description = entry.find('span')
        if href in route_set and title:
            cards[href] = (title.get_text(' ', strip=True), description.get_text(' ', strip=True) if description else '')
    # Fall back to the note's own localized page if its archive card is not yet present.
    for route in local_routes:
        if route in cards:
            continue
        note = BeautifulSoup((folder / route.strip('/') / 'index.html').read_text(encoding='utf-8'), 'html.parser')
        title = note.select_one('main h1') or note.find('h1')
        desc = note.select_one('meta[name="description"]')
        assert title, f'Missing research note title: {route}'
        cards[route] = (title.get_text(' ', strip=True), desc.get('content', '') if desc else '')
    return cards

en_notes = archive_notes(root, '/insights/', note_routes)
tr_notes = archive_notes(root / 'tr', TR_ROUTES['/insights/'], [TR_ROUTES[r] for r in note_routes])
placements = {r: categories_for(r.strip('/').split('/')[-1], *en_notes[r]) for r in en_notes}
assert set(placements) == set(note_routes)
assert all(set(ids) <= {c[0] for c in CATEGORIES} for ids in placements.values())
guide_routes = {tuple(g['slug']): [bases[j]+g['category'][j]+'/'+g['slug'][j]+'/' for j in range(2)] for g in data}
for i in range(2):
    tr=i==1; lang='tr' if tr else 'en'; prefix='/tr' if tr else ''
    def L(a,b):return b if tr else a
    def link(path,label):return f'<a href="{E(prefix+path,quote=True)}">{E(label)}</a>'
    def card(path,title,desc,heading=2):return f'<a class="brt-card" href="{E(prefix+path,quote=True)}"><h{heading}>{E(title)}</h{heading}><p>{E(desc)}</p><strong>{L("Read more","Devamını oku")} →</strong></a>'
    folder=root/'tr' if tr else root
    template=BeautifulSoup((folder/'tools/index.html').read_text(encoding='utf-8'),'html.parser')
    pages=[]
    def render(routes,title,desc,body,guide=False):
        route=routes[i]; doc=BeautifulSoup(str(template),'html.parser')
        for s in doc.select('script[src]'):
            if any(k in s['src'] for k in ('burak-research-tools.js','burak-everyday-tools.js','burak-apa7.')):s.decompose()
        doc.title.string=title+' | Burak Öçlü'
        doc.select_one('h1').string=title
        heading=doc.select_one('.bo-page-title p')
        if heading:heading.string=desc
        for tag in doc.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):tag['content']=desc
        for tag in doc.select('meta[property="og:title"],meta[name="twitter:title"]'):tag['content']=title
        for tag in doc.select('meta[property="og:url"]'):tag['content']=hosts[i]+route
        for tag in doc.select('link[rel="canonical"]'):tag['href']=hosts[i]+route
        for tag in doc.select('link[hreflang]'):
            j=1 if tag['hreflang']=='tr' else 0
            tag['href']=hosts[j]+routes[j]
        for tag in doc.select('.bo-lang-options a,.bo-footer a[hreflang]'):
            if tag.get('hreflang') in ('en','tr'):
                j=1 if tag['hreflang']=='tr' else 0
                tag['href']=hosts[j]+routes[j]+('?lang=en' if j==0 else '')
        for tag in doc.select('script[type="application/ld+json"]'):tag.decompose()
        schema={'@context':'https://schema.org','@type':'Article' if guide else 'CollectionPage','headline':title,'description':desc,'url':hosts[i]+route,'inLanguage':lang}
        if guide:schema.update(datePublished=date,dateModified=date,mainEntityOfPage=hosts[i]+route,publisher={'@type':'Person','name':'Burak Öçlü','url':hosts[i]+'/'})
        sd=doc.new_tag('script',type='application/ld+json');sd.string=json.dumps(schema,ensure_ascii=False);doc.head.append(sd)
        for tag in doc.select('#bo-navigation [aria-current]'):tag.attrs.pop('aria-current',None)
        nav=doc.select_one('#bo-navigation a[href="'+prefix+L('/research/','/arastirma/')+'"]')
        if nav:nav['aria-current']='page'
        article=doc.select_one('main article');article.clear();article.append(BeautifulSoup('<div class="brt knowledge">'+body+'</div>','html.parser'))
        out=folder/route.strip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(str(doc),encoding='utf-8')
        pages.append(routes)
    hubtitle=L('Knowledge Hub','Bilgi Merkezi')
    hubdesc=L('Research-informed guides and research notes, organised by topic for students, researchers and curious readers.','Öğrenciler, araştırmacılar ve konuya ilgi duyan okurlar için konularına göre düzenlenmiş bilimsel kaynaklara dayalı rehberler ve araştırma notları.')
    cats=[]
    category_titles = {c[0]: c[2:4] for c in CATEGORIES}
    for g in data:
        cat=[bases[j]+g['category'][j]+'/' for j in range(2)]
        guide=guide_routes[tuple(g['slug'])]
        sections=''.join('<section id="section-'+str(n)+'"><h2>'+E(s[i][0])+'</h2><p>'+E(s[i][1])+'</p></section>' for n,s in enumerate(g['sections'],1))
        toc='<nav aria-label="'+L('Contents','İçindekiler')+'"><h2>'+L('On this page','Bu sayfada')+'</h2><ol>'+''.join('<li><a href="#section-'+str(n)+'">'+E(s[i][0])+'</a></li>' for n,s in enumerate(g['sections'],1))+'</ol></nav>'
        refs=g['references']+([g['localRefs'][i]] if 'localRefs' in g else [])
        refhtml='<h2>'+L('Sources and further reading','Kaynaklar ve ileri okuma')+'</h2><ul>'+''.join('<li><a href="'+E(url,quote=True)+'">'+E(label)+'</a></li>' for label,url in refs)+'</ul>'
        related='<h2>'+L('Related resources','İlgili kaynaklar')+'</h2><ul>'+''.join('<li>'+link(TR_ROUTES.get(r[2],r[3]) if tr else r[2],r[i])+'</li>' for r in g['related'])+'</ul>'
        note='<p class="brt-small">'+L('Editorial guide · 13 December 2026 · A synthesis of cited sources, not a report of new research. Prepared with AI assistance; personal author review pending.','Editoryal rehber · 13 Aralık 2026 · Atıf verilen kaynakların sentezidir, yeni bir araştırma raporu değildir. Yapay zekâ desteğiyle hazırlanmıştır; kişisel yazar incelemesi beklenmektedir.')+'</p>'
        render(guide,g['title'][i],g['description'][i],'<p>'+link(bases[i],hubtitle)+' / '+link(cat[i],category_titles[g['category'][0]][i])+'</p>'+note+toc+sections+refhtml+related,True)
    for category in CATEGORIES:
        key, _, en_title, tr_title, en_desc, tr_desc = category
        cat = category_routes(category)
        title, desc = L(en_title, tr_title), L(en_desc, tr_desc)
        # Pricing psychology is also useful to consumer-behaviour readers,
        # but it keeps its original Digital Marketing URL and canonical page.
        guides = [g for g in data if g['category'][0] == key or (
            key == 'consumer-behaviour' and g['slug'][0] == 'pricing-psychology')]
        notes = [r for r in en_notes if key in placements[r]]
        count = L(f'{len(notes)} research note' + ('s' if len(notes) != 1 else ''), f'{len(notes)} araştırma notu')
        if guides:
            count = L(f'{len(guides)} guide' + ('s' if len(guides) != 1 else ''), f'{len(guides)} rehber') + ' · ' + count
        cats.append(card(cat[i], title, desc+' '+count+'.'))
        category_body = '<p>'+link(bases[i],'← '+hubtitle)+'</p>'
        if guides:
            category_body += '<section class="knowledge-guides"><h2>'+L('Essential guides','Temel rehberler')+'</h2><div class="brt-grid">'+''.join(
                card(guide_routes[tuple(g['slug'])][i],g['title'][i],g['description'][i],3) for g in guides
            )+'</div></section>'
        if notes:
            category_body += '<section class="knowledge-notes"><h2>'+L('Research notes','Araştırma notları')+'</h2><div class="brt-grid">'+''.join(
                card(TR_ROUTES[r] if tr else r, *(tr_notes[TR_ROUTES[r]] if tr else en_notes[r]), heading=3) for r in notes
            )+'</div></section>'
        category_body += '<p>'+link(TR_ROUTES['/insights/'] if tr else '/insights/',L('All research notes','Tüm araştırma notları'))+'</p>'
        render(cat,title,desc,category_body)
    render(bases,hubtitle,hubdesc,'<div class="brt-grid knowledge-categories">'+''.join(cats)+'</div><p>'+link('/tools/',L('Explore free online tools','Ücretsiz çevrimiçi araçları keşfedin'))+' · '+link(TR_ROUTES['/insights/'] if tr else '/insights/',L('All research notes','Tüm araştırma notları'))+'</p>')
    # Make the archive and topic-based collection discoverable in both directions.
    archive_path = folder / L('insights/index.html','arastirma-notlari/index.html')
    archive_doc = BeautifulSoup(archive_path.read_text(encoding='utf-8'), 'html.parser')
    # Remove the visible archive subtitle, retaining descriptive SEO metadata.
    for subtitle in archive_doc.select('.bo-page-title p'):
        subtitle.decompose()
    archive_grid = archive_doc.select_one('main article .bo-grid')
    if archive_grid:
        archive_grid.insert_before(BeautifulSoup('<p class="bo-note">'+link(bases[i],L('Browse by topic in the Knowledge Hub','Bilgi Merkezi’nde konularına göre inceleyin'))+'</p>', 'html.parser'))
        # Reuse the canonical Knowledge Hub taxonomy so both languages and future
        # articles stay in sync. Links work as category navigation without JS.
        archive_routes = {prefix + (TR_ROUTES[r] if tr else r): r for r in note_routes}
        for card in archive_grid.select('a.bo-card[href]'):
            note = archive_routes.get(card['href'])
            if note:
                card['data-insight-categories'] = ' '.join(placements[note])
        filters = archive_doc.new_tag('nav', attrs={
            'class': 'bo-insight-filters',
            'aria-label': L('Filter research notes by topic', 'Araştırma notlarını konuya göre filtrele'),
        })
        all_link = archive_doc.new_tag('a', href=prefix + L('/insights/', '/arastirma-notlari/'),
                                       attrs={'data-insight-filter': 'all', 'aria-current': 'true'})
        all_link.string = L('All', 'Tümü')
        filters.append(all_link)
        # Lead with the main editorial topics; the shared taxonomy retains its original order in the hub.
        filter_order = ('consumer-behaviour', 'digital-marketing', 'digital-wellbeing', 'ai-digital-economy', 'research-methods')
        for category in sorted(CATEGORIES, key=lambda c: filter_order.index(c[0]) if c[0] in filter_order else len(filter_order)):
            chip = archive_doc.new_tag('a', href=prefix + category_routes(category)[i],
                                        attrs={'data-insight-filter': category[0]})
            chip.string = category[2+i]
            filters.append(chip)
        archive_grid.insert_before(filters)
        status = archive_doc.new_tag('p', attrs={'class': 'bo-insight-filter-status', 'role': 'status', 'aria-live': 'polite'})
        status.string = str(len(note_routes)) + L(' research notes', ' araştırma notu')
        status['data-count-label'] = L(' research notes', ' araştırma notu')
        filters.insert_after(status)
        style = archive_doc.new_tag('style', id='bo-insight-filter-css')
        style.string = """
.bo-insight-filters { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 18px 0; }
.bo-insight-filters a {
    display: inline-flex; align-items: center; min-height: 36px; padding: 7px 12px;
    border: 1px solid var(--line); border-radius: 999px; background: var(--surface);
    color: var(--text); font-size: 14px; line-height: 1.35; text-decoration: none;
}
.bo-insight-filters a:hover { border-color: var(--accent); color: var(--link); }
.bo-insight-filters a[aria-current="true"] {
    background: var(--button); border-color: var(--button); color: var(--button-text); font-weight: 650;
}
.bo-insight-filter-status {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;
}
@media (max-width: 680px) {
    .bo-insight-filters { gap: 7px; margin: 14px 0; }
    .bo-insight-filters a { min-height: 44px; padding: 8px 12px; }
}
"""
        archive_doc.head.append(style)
        script = archive_doc.new_tag('script', id='bo-insight-filter-js')
        script.string = """
(() => {
  const filters = document.querySelector('.bo-insight-filters');
  const grid = document.querySelector('.bo-insight-cover-grid');
  const status = document.querySelector('.bo-insight-filter-status');
  if (!filters || !grid || !status) return;
  const cards = Array.from(grid.querySelectorAll('a.bo-card'));
  filters.addEventListener('click', event => {
    const link = event.target.closest('[data-insight-filter]');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const selected = link.dataset.insightFilter;
    for (const item of filters.querySelectorAll('[data-insight-filter]')) {
      if (item === link) item.setAttribute('aria-current', 'true');
      else item.removeAttribute('aria-current');
    }
    let count = 0;
    for (const card of cards) {
      const matches = selected === 'all' || (card.dataset.insightCategories || '').split(' ').includes(selected);
      card.hidden = !matches;
      if (matches) count++;
    }
    status.textContent = count + status.dataset.countLabel;
  });
})();
"""
        archive_doc.body.append(script)
        archive_path.write_text(str(archive_doc),encoding='utf-8')
    # Preserve the compact navigation: place the hub on the homepage, research page and tools page.
    for path in [folder/'index.html',folder/L('research/index.html','arastirma/index.html'),folder/'tools/index.html']:
        doc=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
        article=doc.select_one('main article')
        if not article:continue
        box=BeautifulSoup('<section class="bo-section"><h2>'+hubtitle+'</h2><p>'+E(hubdesc)+'</p><div class="bo-actions"><a class="bo-action secondary" href="'+prefix+bases[i]+'">'+L('Explore the Knowledge Hub','Bilgi Merkezini keşfedin')+' →</a></div></section>','html.parser')
        if path == folder/L('research/index.html','arastirma/index.html'):
            # Put visitor resources immediately after the academic introduction.
            # The existing research sections and their related-note links stay intact.
            tool_url=prefix+'/tools/'
            old_tools=next((a for a in article.find_all('div',class_='bo-actions',recursive=False)
                            if a.find('a',href=tool_url) and len(a.find_all('a'))==1),None)
            if old_tools:old_tools.decompose()
            resources=BeautifulSoup(
                '<section class="bo-section" id="research-resources"><h2>'+L('Research resources','Araştırma kaynakları')+'</h2>'
                '<div class="bo-grid">'
                '<a class="bo-card" href="'+prefix+bases[i]+'"><strong>'+E(hubtitle)+' →</strong><span>'+E(hubdesc)+'</span></a>'
                '<a class="bo-card" href="'+tool_url+'"><strong>'+L('Free Research Tools','Ücretsiz Araştırma Araçları')+' →</strong><span>'
                +L('Practical online tools for research planning, calculations and referencing.','Araştırma planlama, hesaplama ve kaynak gösterme için ücretsiz çevrimiçi araçlar.')+'</span></a>'
                '</div><p class="bo-note"><a href="'+prefix+L('/insights/','/arastirma-notlari/')+'">'+L('Browse research notes','Araştırma yazılarını inceleyin')+'</a> · '
                '<a href="'+prefix+L('/publications/','/yayinlar/')+'">'+L('View academic publications','Akademik yayınları inceleyin')+'</a></p></section>',
                'html.parser').section
            methods=next((s for s in article.select('section.bo-section') if s.h2 and s.h2.get_text(strip=True)==L('Research methods','Araştırma yöntemleri')),None)
            if methods:methods['id']='research-methods'
            # Derive jump labels from the existing section headings to avoid duplication or drift.
            targets=[s for s in article.select('section.bo-section[id]') if s.h2 and s['id'] in ('fatigue','marketing','bis','behaviour','research-methods')]
            jumps=BeautifulSoup('<nav aria-label="'+L('Research topics','Araştırma konuları')+'" class="bo-section"><h2>'+L('Research topics','Araştırma konuları')+'</h2>'
                '<div style="display:flex;flex-wrap:wrap;gap:8px 18px">'+''.join('<a href="#'+E(s['id'],quote=True)+'">'+E(s.h2.get_text(" ",strip=True))+'</a>' for s in targets)+'</div></nav>','html.parser').nav
            lead=article.select_one('p.bo-lead')
            if lead:
                lead.insert_after(resources)
                resources.insert_after(jumps)
            else:
                article.insert(0,jumps)
                article.insert(0,resources)
        else:
            article.append(box)
        path.write_text(str(doc),encoding='utf-8')
    for path in ([root/'sitemap.xml'] if not tr else [folder/'sitemap.xml',folder/'sitemap-full.xml']):
        tree=ET.parse(path);entries=tree.getroot();existing={e.findtext('{'+ns+'}loc') for e in entries}
        for routes in pages:
            url=hosts[i]+routes[i]
            if url in existing:continue
            entry=ET.SubElement(entries,'{'+ns+'}url');ET.SubElement(entry,'{'+ns+'}loc').text=url
            for code,j in [('en',0),('tr',1),('x-default',0)]:ET.SubElement(entry,'{'+xh+'}link',rel='alternate',hreflang=code,href=hosts[j]+routes[j])
        tree.write(path,encoding='utf-8',xml_declaration=True)
print(f'Built both Knowledge Hubs: {len(CATEGORIES)} categories, {len(data)} guides, {len(note_routes)} unique research notes.')
