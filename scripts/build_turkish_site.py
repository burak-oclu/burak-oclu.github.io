"""Produce Turkish pages from the same built English pages, preserving HTML structure and links."""
from pathlib import Path
import re
import json
import sys
from bs4 import BeautifulSoup, NavigableString, Comment

root = Path(sys.argv[1])
routes = ('/', '/research/', '/publications/', '/teaching/', '/projects/', '/cv/', '/updates/', '/contact/', '/media/', '/insights/', '/media-kit/', '/insights/video-meeting-fatigue/', '/insights/hybrid-working/', '/insights/impulse-buying/', '/insights/social-media-purchasing/', '/insights/digital-fatigue-at-work/', '/insights/online-discounts/')
terms = dict(line.split('|', 1) for line in Path('scripts/turkish-translations.txt').read_text(encoding='utf-8').splitlines() if '|' in line)
en_host = 'https://www.burak.ie'
tr_host = 'https://www.burak.name.tr'
months = {'Jan':'Ocak','Feb':'Şubat','Mar':'Mart','Apr':'Nisan','May':'Mayıs','Jun':'Haziran','Jul':'Temmuz','Aug':'Ağustos','Sep':'Eylül','Oct':'Ekim','Nov':'Kasım','Dec':'Aralık','January':'Ocak','February':'Şubat','March':'Mart','April':'Nisan','June':'Haziran','July':'Temmuz','August':'Ağustos','September':'Eylül','October':'Ekim','November':'Kasım','December':'Aralık','Present':'Günümüz'}
names = {'İstanbul Kültür University':'İstanbul Kültür Üniversitesi','İzmir University':'İzmir Üniversitesi','Dokuz Eylül University':'Dokuz Eylül Üniversitesi','Istanbul University':'İstanbul Üniversitesi','Marmara University':'Marmara Üniversitesi'}
types = {'Teaching':'Öğretim ve öğrenme araştırması','Conference':'Konferans bildirisi','Book chapter':'Kitap bölümü','Journal article':'Bilimsel dergi makalesi','Thesis':'Tez','Teaching scholarship':'Öğretim ve öğrenme araştırması','Conference publication':'Konferans bildirisi','Open teaching case':'Açık erişimli eğitim amaçlı örnek olay','Publication':'Yayın'}
def translate(text):
    s = ' '.join(text.split())
    if not s:
        return text
    if s in terms:
        result = terms[s]
    elif re.fullmatch(r'\d+ selected records?', s):
        result = s.split()[0] + ' seçilmiş kayıt'
    elif s.startswith('Public ORCID records · refreshed '):
        result = 'Kamuya açık ORCID kayıtları · Son güncelleme: ' + s.split('refreshed ', 1)[1].split('.')[0] + '. Bazı çalışmalar yukarıdaki kaynakçada da yer alabilir.'
    elif re.match(r'^\d{4} · ', s):
        year, label = s.split(' · ', 1)
        result = year+' · '+types.get(label, terms.get(label, label.replace('-', ' ')))
    elif s.startswith('©'):
        result = s.replace('Built with Jekyll and','Jekyll ve')
    else:
        result = s
        if ' · ' in s:
            parts = s.split(' · ')
            result = ' · '.join(terms.get(p, names.get(p, {'Ireland':'İrlanda','Germany':'Almanya'}.get(p,p))) for p in parts)
        if s in names:
            result = names[s]
        if re.search(r'\d{4}', s) and not re.search(r'https?://|Öçlü,|DOI|ORCID', s):
            for a,b in months.items():
                result = re.sub(r'\b'+a+r'\b',b,result)
            result = re.sub(r'^From (.+)$',r'\1 itibarıyla',result)
    return (' ' if text[:1].isspace() else '')+result+(' ' if text[-1:].isspace() else '')

for route in routes:
    path = root / route.strip('/') / 'index.html'
    english = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    # One shared page structure: language link is inserted in both outputs.
    for lang, href in [('en',en_host+route),('tr',tr_host+route)]:
        link = english.new_tag('link', rel='alternate', hreflang=lang, href=href)
        english.head.append(link)
    footer = english.select_one('.bo-footer-inner > div:last-child')
    switch = english.new_tag('a', href='/tr'+route, hreflang='tr', lang='tr')
    switch.string = 'Türkçe'
    footer.append(' · ')
    footer.append(switch)
    path.write_text(str(english),encoding='utf-8')
    tr = BeautifulSoup(str(english),'html.parser')
    tr.html['lang']='tr'
    for tag in tr.select('title'):
        s=tag.get_text()
        if ' | ' in s:
            label,rest=s.split(' | ',1)
            tag.string=terms.get(label,label)+' | '+rest
    for meta in tr.select('meta[content]'):
        key=meta.get('name') or meta.get('property')
        if key in ('description','og:description'):
            meta['content']=translate(meta['content'])
        if key=='og:title':
            label,sep,rest=meta['content'].partition(' | ')
            meta['content']=terms.get(label,label)+sep+rest
        if key=='og:url':
            meta['content']=tr_host+route
    tr.select_one('link[rel=canonical]')['href']=tr_host+route
    schema = tr.select_one('#bo-research-schema')
    if schema:
        data = json.loads(schema.string)
        data.update(headline=translate(data['headline']), description=translate(data['description']), inLanguage='tr', url=tr_host+route, mainEntityOfPage=tr_host+route)
        schema.string = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    # Keep official publication titles, author names and citation strings intact.
    for node in list(tr.body.find_all(string=True)):
        if isinstance(node,Comment) or node.parent.name in ('script','style') or not node.strip():
            continue
        if node.find_parent('details') and node.parent.name != 'summary':
            continue
        if node.find_parent('h3') and node.find_parent(class_='bo-paper'):
            if str(node).strip() not in terms:
                continue
        if node.parent.name=='option' and node.parent.parent.get('id')=='pub-type' and not node.parent.has_attr('value'):
            node.parent['value']=str(node).strip()
            node.replace_with(types.get(str(node).strip(),translate(str(node))))
            continue
        if node.find_parent(class_='bo-event') and str(node).strip() in ('Lecturer in Business and Digital Marketing', 'Lecturer in Marketing', 'Lecturer'):
            node.replace_with('Dr. Öğretim Üyesi')
            continue
        node.replace_with(translate(str(node)))
    for tag in tr.select('[aria-label], [title], [placeholder], [alt]'):
        for attr in ('aria-label','title','placeholder','alt'):
            if tag.has_attr(attr):
                tag[attr]=translate(tag[attr])
    for link in tr.select('a[href]'):
        href=link['href']
        if link.get('hreflang')=='tr':
            link['href']=en_host+route
            link['hreflang']='en'
            link['lang']='en'
            link.string='English'
        elif href=='/' or any(href.startswith(r) for r in routes if r!='/'):
            link['href']='/tr'+href
        if href=='/assets/pdf/media-kit-en.pdf':
            link['href']='/assets/pdf/media-kit-tr.pdf'
        if href=='/assets/media/burak-media-bio-en.txt':
            link['href']='/assets/media/burak-media-bio-tr.txt'
        if href=='/assets/pdf/academic-cv.pdf':
            link['href']='/assets/pdf/academic-cv-tr.pdf'
    out=root / 'tr' / route.strip('/') / 'index.html'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(str(tr),encoding='utf-8')
(root / 'tr' / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join('<url><loc>'+tr_host+r+'</loc></url>' for r in routes) + '</urlset>', encoding='utf-8')
print(f'Generated {len(routes)} Turkish pages from the same English pages.')
