"""Build the bilingual evergreen knowledge hub from editorial guide records."""
from pathlib import Path
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
from html import escape as E
import json,sys
root=Path(sys.argv[1])
data=json.loads(Path('scripts/knowledge_guides.json').read_text(encoding='utf-8'))
hosts=['https://www.burak.ie','https://www.burak.name.tr']
bases=['/knowledge/','/bilgi-merkezi/']
ns='http://www.sitemaps.org/schemas/sitemap/0.9';xh='http://www.w3.org/1999/xhtml'
ET.register_namespace('',ns);ET.register_namespace('xhtml',xh)
date='2026-12-13'
for i in range(2):
    tr=i==1; lang='tr' if tr else 'en'; prefix='/tr' if tr else ''
    def L(a,b):return b if tr else a
    def link(path,label):return f'<a href="{E(prefix+path,quote=True)}">{E(label)}</a>'
    def card(path,title,desc):return f'<a class="brt-card" href="{E(prefix+path,quote=True)}"><h2>{E(title)}</h2><p>{E(desc)}</p><strong>{L("Read more","Devamını oku")} →</strong></a>'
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
    hubdesc=L('Research-informed guides for students, researchers and anyone interested in digital business and communication.','Öğrenciler, araştırmacılar ve dijital iş dünyasıyla ilgilenenler için bilimsel kaynaklara dayalı rehberler.')
    cats=[]
    for g in data:
        cat=[bases[j]+g['category'][j]+'/' for j in range(2)]
        guide=[cat[j]+g['slug'][j]+'/' for j in range(2)]
        cats.append(card(cat[i],g['categoryTitle'][i],g['categoryDesc'][i]))
        render(cat,g['categoryTitle'][i],g['categoryDesc'][i],'<p>'+link(bases[i],'← '+hubtitle)+'</p><div class="brt-grid">'+card(guide[i],g['title'][i],g['description'][i])+'</div>')
        sections=''.join('<section id="section-'+str(n)+'"><h2>'+E(s[i][0])+'</h2><p>'+E(s[i][1])+'</p></section>' for n,s in enumerate(g['sections'],1))
        toc='<nav aria-label="'+L('Contents','İçindekiler')+'"><h2>'+L('On this page','Bu sayfada')+'</h2><ol>'+''.join('<li><a href="#section-'+str(n)+'">'+E(s[i][0])+'</a></li>' for n,s in enumerate(g['sections'],1))+'</ol></nav>'
        refs=g['references']+([g['localRefs'][i]] if 'localRefs' in g else [])
        refhtml='<h2>'+L('Sources and further reading','Kaynaklar ve ileri okuma')+'</h2><ul>'+''.join('<li><a href="'+E(url,quote=True)+'">'+E(label)+'</a></li>' for label,url in refs)+'</ul>'
        related='<h2>'+L('Related resources','İlgili kaynaklar')+'</h2><ul>'+''.join('<li>'+link(r[2+i],r[i])+'</li>' for r in g['related'])+'</ul>'
        note='<p class="brt-small">'+L('Editorial guide · 13 December 2026 · A synthesis of cited sources, not a report of new research. Prepared with AI assistance; personal author review pending.','Editoryal rehber · 13 Aralık 2026 · Atıf verilen kaynakların sentezidir, yeni bir araştırma raporu değildir. Yapay zekâ desteğiyle hazırlanmıştır; kişisel yazar incelemesi beklenmektedir.')+'</p>'
        render(guide,g['title'][i],g['description'][i],'<p>'+link(bases[i],hubtitle)+' / '+link(cat[i],g['categoryTitle'][i])+'</p>'+note+toc+sections+refhtml+related,True)
    render(bases,hubtitle,hubdesc,'<p>'+E(hubdesc)+'</p><div class="brt-grid">'+''.join(cats)+'</div><p>'+link('/tools/',L('Explore free online tools','Ücretsiz çevrimiçi araçları keşfedin'))+'</p>')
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
print('Built both Knowledge Hubs, category pages and starter guides.')
