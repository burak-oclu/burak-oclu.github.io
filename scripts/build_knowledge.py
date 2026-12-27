"""Build the bilingual evergreen Knowledge Hub; research notes remain in their own archive."""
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
placements = {r: categories_for(r.strip('/').split('/')[-1], *en_notes[r]) for r in en_notes}
assert set(placements) == set(note_routes)
assert all(set(ids) <= {c[0] for c in CATEGORIES} for ids in placements.values())
guide_routes = {tuple(g['slug']): [bases[j]+g['category'][j]+'/'+g['slug'][j]+'/' for j in range(2)] for g in data}
assert len(guide_routes) == len(data)
assert all(len({routes[i] for routes in guide_routes.values()}) == len(data) for i in range(2))
assert all(sum(g['category'][0] == c[0] for g in data) >= 3 for c in CATEGORIES)
# This library is an evergreen editorial resource, not another note archive.
knowledge_css = """
.knowledge .brt-grid { gap: 12px; margin: 16px 0 24px; }
.knowledge .brt-card {
  margin: 0; padding: 16px; background: var(--surface); border-color: var(--line); border-radius: 8px;
}
.knowledge .brt-card h2, .knowledge .brt-card h3 { font-size: 1.08rem; line-height: 1.35; margin: 0 0 8px; overflow-wrap: anywhere; }
.knowledge .brt-card p { font-size: .94rem; line-height: 1.55; margin: 0; color: var(--muted); }
.knowledge .brt-card small { font-size: .82rem; color: var(--accent); display: block; margin-top: 8px; }
.knowledge .brt-card:hover { border-color: var(--accent); }
.knowledge-guide { max-width: 696px; }
.knowledge-guide .knowledge-copy { font-size: 18px; line-height: 1.8; overflow-wrap: anywhere; }
.knowledge-guide .knowledge-copy h2 { font-size: 1.5rem; line-height: 1.35; margin: 26px 0 12px; }
.knowledge-guide .knowledge-copy p { margin-bottom: 18px; }
.knowledge-guide .knowledge-copy section { scroll-margin-top: 16px; }
.knowledge-guide .knowledge-toc { border: 1px solid var(--line); border-radius: 8px; padding: 14px 18px; margin: 20px 0; }
.knowledge-guide .knowledge-toc h2 { font-size: 1rem; margin-bottom: 8px; }
.knowledge-guide .knowledge-toc ol { margin: 0; padding-left: 20px; }
.knowledge-guide .knowledge-toc li { margin: 4px 0; line-height: 1.55; }
.knowledge-guide .knowledge-resources { margin: 26px 0 0; border-top: 1px solid var(--line); padding-top: 20px; }
.knowledge-guide .knowledge-resources li { margin: 8px 0; overflow-wrap: anywhere; }
.knowledge-guide .knowledge-resources h2 { margin-bottom: 10px; }
.knowledge-guide .knowledge-editorial { margin-top: 18px; color: var(--muted); font-size: .83rem; line-height: 1.55; }
@media (max-width: 680px) {
  .knowledge-guide .knowledge-copy { font-size: 17px; line-height: 1.75; }
  .knowledge .brt-card { padding: 14px; }
}
"""

for i in range(2):
    tr=i==1; lang='tr' if tr else 'en'; prefix='/tr' if tr else ''
    def L(a,b):return b if tr else a
    def link(path,label):return f'<a href="{E(prefix+path,quote=True)}">{E(label)}</a>'
    def card(path,title,desc,heading=2,count=''):
        detail = '<small>'+E(count)+'</small>' if count else ''
        return f'<a class="brt-card" href="{E(prefix+path,quote=True)}"><h{heading}>{E(title)}</h{heading}><p>{E(desc)}</p>{detail}</a>'
    folder=root/'tr' if tr else root
    template=BeautifulSoup((folder/'tools/index.html').read_text(encoding='utf-8'),'html.parser')
    pages=[]
    def render(routes,title,desc,body,guide=None,hide_intro=False):
        route=routes[i]; doc=BeautifulSoup(str(template),'html.parser')
        for s in doc.select('script[src]'):
            if any(k in s['src'] for k in ('burak-research-tools.js','burak-everyday-tools.js','burak-apa7.','burak-student-tools.','burak-student-docx.')):s.decompose()
        doc.title.string=title+' | Burak Öçlü'
        doc.select_one('h1').string=title
        heading=doc.select_one('.bo-page-title p')
        if heading:
            if hide_intro: heading.decompose()
            else: heading.string=desc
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
        schema={'@context':'https://schema.org','@type':'Article' if guide else 'CollectionPage','name':title,'description':desc,'url':hosts[i]+route,'inLanguage':lang}
        if guide:
            published=guide.get('published',date)
            schema.update(headline=title,datePublished=published,dateModified=published,mainEntityOfPage=hosts[i]+route,
                          citation=[ref[1] for ref in guide['references']+([guide['localRefs'][i]] if 'localRefs' in guide else [])],
                          publisher={'@type':'Person','name':'Burak Öçlü','url':hosts[i]+'/'})
        og_type=doc.select_one('meta[property="og:type"]')
        if og_type: og_type['content']='article' if guide else 'website'
        style=doc.new_tag('style',id='bo-knowledge-css');style.string=knowledge_css;doc.head.append(style)
        sd=doc.new_tag('script',type='application/ld+json');sd.string=json.dumps(schema,ensure_ascii=False);doc.head.append(sd)
        for tag in doc.select('#bo-navigation [aria-current]'):tag.attrs.pop('aria-current',None)
        nav=doc.select_one('#bo-navigation a[href="'+prefix+L('/research/','/arastirma/')+'"]')
        if nav:nav['aria-current']='page'
        article=doc.select_one('main article');article.clear()
        article.append(BeautifulSoup('<div class="brt knowledge'+(' knowledge-guide' if guide else '')+'">'+body+'</div>','html.parser'))
        out=folder/route.strip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(str(doc),encoding='utf-8')
        pages.append(routes)
    hubtitle=L('Knowledge Hub','Bilgi Merkezi')
    # The description is metadata only on the hub. The cards explain the available topics.
    hubdesc=L('Practical, research-informed guides to research methods, consumer behaviour, digital marketing, digital wellbeing and the digital economy.','Araştırma yöntemleri, tüketici davranışları, dijital pazarlama, bilinçli dijital yaşam ve dijital ekonomi üzerine bilimsel kaynaklara dayalı uygulamalı rehberler.')
    cats=[]
    category_titles = {c[0]: c[2:4] for c in CATEGORIES}
    tool_guides={}
    archive_route=L('/insights/',TR_ROUTES['/insights/'])
    for g in data:
        cat=[bases[j]+g['category'][j]+'/' for j in range(2)]
        guide=guide_routes[tuple(g['slug'])]
        sections=''.join('<section id="section-'+str(n)+'"><h2>'+E(s[i][0])+'</h2><p>'+E(s[i][1])+'</p></section>' for n,s in enumerate(g['sections'],1))
        toc='<nav class="knowledge-toc" aria-label="'+L('Contents','İçindekiler')+'"><h2>'+L('On this page','İçindekiler')+'</h2><ol>'+''.join('<li><a href="#section-'+str(n)+'">'+E(s[i][0])+'</a></li>' for n,s in enumerate(g['sections'],1))+'</ol></nav>'
        refs=g['references']+([g['localRefs'][i]] if 'localRefs' in g else [])
        refhtml='<section class="knowledge-resources knowledge-sources"><h2>'+L('Sources and further reading','Kaynaklar ve ileri okuma')+'</h2><ul>'+''.join('<li><a href="'+E(url,quote=True)+'">'+E(label)+'</a></li>' for label,url in refs)+'</ul></section>'
        def related_group(items,heading,css):
            if not items:return ''
            return '<section class="knowledge-resources '+css+'"><h2>'+heading+'</h2><ul>'+''.join('<li>'+link(TR_ROUTES.get(r[2],r[3]) if tr else r[2],r[i])+'</li>' for r in items)+'</ul></section>'
        tools=[r for r in g['related'] if r[2].startswith('/tools/')]
        other=[r for r in g['related'] if r not in tools]
        related=related_group(tools,L('Apply this with free tools','Ücretsiz araçlarla uygulayın'),'knowledge-tool-links')
        related+=related_group(other,L('Related reading','İlgili okumalar'),'knowledge-related')
        for r in tools:
            tool_guides.setdefault(r[2],[]).append((guide[i],g['title'][i]))
        published=g.get('published',date)
        stamp=L('27 December 2026','27 Aralık 2026') if published=='2026-12-27' else L('13 December 2026','13 Aralık 2026')
        note='<p class="knowledge-editorial">'+L('Editorial guide · ','Editoryal rehber · ')+stamp+' · '+L('Based on cited sources; not a report of original research. AI-assisted preparation; author review pending.','Atıf verilen kaynaklara dayanır; özgün araştırma raporu değildir. Yapay zekâ destekli hazırlık; yazar incelemesi beklenmektedir.')+'</p>'
        render(guide,g['title'][i],g['description'][i],'<p class="brt-small">'+link(bases[i],hubtitle)+' / '+link(cat[i],category_titles[g['category'][0]][i])+'</p>'+toc+'<div class="knowledge-copy">'+sections+'</div>'+related+refhtml+note,g)
    for category in CATEGORIES:
        key, _, en_title, tr_title, en_desc, tr_desc = category
        cat = category_routes(category)
        title, desc = L(en_title, tr_title), L(en_desc, tr_desc)
        guides = [g for g in data if g['category'][0] == key]
        count = L(f'{len(guides)} guides', f'{len(guides)} rehber')
        cats.append(card(cat[i], title, desc, count=count))
        category_body = '<p>'+link(bases[i],'← '+hubtitle)+'</p>'
        category_body += '<section class="knowledge-guides"><div class="brt-grid">'+''.join(
            card(guide_routes[tuple(g['slug'])][i],g['title'][i],g['description'][i]) for g in guides
        )+'</div></section>'
        # Pricing psychology lives at its original canonical URL and is linked, not duplicated.
        if key == 'consumer-behaviour':
            pricing=next(g for g in data if g['slug'][0]=='pricing-psychology')
            category_body += '<p>'+L('Related guide: ','İlgili rehber: ')+link(guide_routes[tuple(pricing['slug'])][i],pricing['title'][i])+'</p>'
        category_body += '<p class="brt-small">'+link(archive_route+'?topic='+key,L('Research notes on this topic','Bu konudaki araştırma notları'))+'</p>'
        render(cat,title,desc,category_body)
    render(bases,hubtitle,hubdesc,'<div class="brt-grid knowledge-categories">'+''.join(cats)+'</div><p>'+link('/tools/',L('Free online tools','Ücretsiz çevrimiçi araçlar'))+' · '+link(archive_route,L('Research notes','Araştırma notları'))+'</p>',hide_intro=True)
    # Link each relevant research tool back to its explanatory guide(s).
    for tool, guides in tool_guides.items():
        path=folder/tool.strip('/')/'index.html'
        assert path.is_file(), f'Missing linked research tool: {path}'
        tool_doc=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
        tool_body=tool_doc.select_one('main article .brt')
        assert tool_body, f'Missing tool body: {path}'
        tool_body.append(BeautifulSoup('<section class="bo-section knowledge-tool-backlinks"><h2>'+L('Learn the method','Yöntemi öğrenin')+'</h2><ul>'+''.join('<li>'+link(route,title)+'</li>' for route,title in guides)+'</ul></section>','html.parser'))
        path.write_text(str(tool_doc),encoding='utf-8')
    # Make the archive and topic-based collection discoverable in both directions.
    archive_path = folder / L('insights/index.html','arastirma-notlari/index.html')
    archive_doc = BeautifulSoup(archive_path.read_text(encoding='utf-8'), 'html.parser')
    # Remove the visible archive subtitle, retaining descriptive SEO metadata.
    for subtitle in archive_doc.select('.bo-page-title p'):
        subtitle.decompose()
    archive_grid = archive_doc.select_one('main article .bo-grid')
    if archive_grid:
        archive_grid.insert_before(BeautifulSoup('<p class="bo-note">'+link(bases[i],L('Explore practical guides in the Knowledge Hub','Bilgi Merkezi’ndeki uygulamalı rehberleri inceleyin'))+'</p>', 'html.parser'))
        # The archive keeps its own topic filters, independent of the evergreen hub.
        # Query links permit sharing a filtered archive; without JS all notes remain available.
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
            chip = archive_doc.new_tag('a', href=prefix + archive_route + '?topic=' + category[0],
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
  const links = Array.from(filters.querySelectorAll('[data-insight-filter]'));
  function apply(selected) {
    if (!links.some(link => link.dataset.insightFilter === selected)) selected = 'all';
    for (const item of links) {
      if (item.dataset.insightFilter === selected) item.setAttribute('aria-current', 'true');
      else item.removeAttribute('aria-current');
    }
    let count = 0;
    for (const card of cards) {
      const matches = selected === 'all' || (card.dataset.insightCategories || '').split(' ').includes(selected);
      card.hidden = !matches;
      if (matches) count++;
    }
    status.textContent = count + status.dataset.countLabel;
  }
  function fromUrl() {
    return new URLSearchParams(window.location.search).get('topic') || 'all';
  }
  apply(fromUrl());
  filters.addEventListener('click', event => {
    const link = event.target.closest('[data-insight-filter]');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const selected = link.dataset.insightFilter;
    const url = new URL(window.location.href);
    if (selected === 'all') url.searchParams.delete('topic');
    else url.searchParams.set('topic', selected);
    window.history.pushState(null, '', url);
    apply(selected);
  });
  window.addEventListener('popstate', () => apply(fromUrl()));
})();
"""
        archive_doc.body.append(script)
        archive_path.write_text(str(archive_doc),encoding='utf-8')
    # Preserve the compact navigation: place the hub on the homepage, research page and tools page.
    for path in [folder/'index.html',folder/L('research/index.html','arastirma/index.html'),folder/'tools/index.html']:
        doc=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
        article=doc.select_one('main article')
        if not article:continue
        box=BeautifulSoup('<section class="bo-section knowledge-entry"><div class="bo-section-head"><h2>'+E(hubtitle)+'</h2>'+link(bases[i],L('All guides','Tüm rehberler'))+'</div></section>','html.parser')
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
                '<a class="bo-card" href="'+prefix+bases[i]+'"><strong>'+E(hubtitle)+' →</strong><span>'+L('Practical guides by subject.','Konulara göre uygulamalı rehberler.')+'</span></a>'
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
print(f'Built both Knowledge Hubs: {len(CATEGORIES)} categories and {len(data)} evergreen guides; {len(note_routes)} notes remain in the separate archive.')
