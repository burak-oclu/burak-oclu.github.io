"""Produce Turkish pages from the same built English pages, preserving HTML structure and links."""
from pathlib import Path
import re
import json
import sys
from bs4 import BeautifulSoup, NavigableString, Comment

root = Path(sys.argv[1])
routes = ('/', '/research/', '/publications/', '/teaching/', '/projects/', '/cv/', '/updates/', '/contact/', '/media/', '/insights/', '/media-kit/', '/insights/video-meeting-fatigue/', '/insights/hybrid-working/', '/insights/impulse-buying/', '/insights/social-media-purchasing/', '/insights/digital-fatigue-at-work/', '/insights/online-discounts/', '/insights/supermarket-shopping-paths/', '/insights/black-friday-consumer-value/', '/insights/ai-christmas-shopping/', '/insights/january-consumer-behaviour/')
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


# Search metadata is kept apart from the visible page headings and translations.
SEO = {
  "/": [
    "Burak Öçlü | Digital Marketing & Consumer Behaviour",
    "Burak Öçlü | Dijital Pazarlama ve Tüketici Davranışları",
    "Academic at TU Dublin researching digital marketing, consumer behaviour, videoconferencing fatigue and business information systems.",
    "TU Dublin'de görev yapan Burak Öçlü'nün dijital pazarlama, tüketici davranışları, video konferans yorgunluğu ve işletme bilgi sistemleri araştırmaları."
  ],
  "/research/": [
    "Research in Digital Marketing & Videoconferencing Fatigue | Burak Öçlü",
    "Dijital Pazarlama ve Video Konferans Yorgunluğu | Burak Öçlü",
    "Research on videoconferencing fatigue, digital marketing, consumer behaviour, the sharing economy and business information systems.",
    "Video konferans yorgunluğu, dijital pazarlama, tüketici davranışları, paylaşım ekonomisi ve işletme bilgi sistemleri üzerine araştırmalar."
  ],
  "/publications/": [
    "Academic Publications & Research | Burak Öçlü",
    "Akademik Yayınlar ve Araştırmalar | Burak Öçlü",
    "Explore selected academic publications, conference papers and theses by Burak Öçlü, with DOI, ORCID and Google Scholar links.",
    "Burak Öçlü'nün seçilmiş akademik yayınları, konferans bildirileri ve tezleri; DOI, ORCID ve Google Scholar bağlantıları."
  ],
  "/teaching/": [
    "Business & Digital Marketing Teaching | Burak Öçlü",
    "İşletme ve Dijital Pazarlama Dersleri | Burak Öçlü",
    "Teaching portfolio at Technological University Dublin, including business, digital marketing, consumer behaviour and data analysis.",
    "Technological University Dublin'deki işletme, dijital pazarlama, insan davranışları ve veri analizi dersleri."
  ],
  "/projects/": [
    "Research Projects in Marketing & Technology | Burak Öçlü",
    "Pazarlama ve Teknoloji Araştırma Projeleri | Burak Öçlü",
    "Research projects on videoconferencing fatigue, sharing economy, user experience and digital education.",
    "Video konferans yorgunluğu, paylaşım ekonomisi, kullanıcı deneyimi ve dijital eğitim üzerine araştırma projeleri."
  ],
  "/cv/": [
    "Academic CV & Career | Burak Öçlü",
    "Akademik Özgeçmiş ve Kariyer | Burak Öçlü",
    "Academic appointments, doctoral research, qualifications and downloadable CV of Burak Öçlü.",
    "Burak Öçlü'nün akademik görevleri, doktora araştırmaları, eğitim geçmişi ve indirilebilir özgeçmişi."
  ],
  "/updates/": [
    "Academic News & Research Updates | Burak Öçlü",
    "Akademik Haberler ve Araştırma Gelişmeleri | Burak Öçlü",
    "Selected academic milestones, publications and professional updates from Burak Öçlü.",
    "Burak Öçlü'nün akademik gelişmeleri, bilimsel yayınları ve mesleki faaliyetleri."
  ],
  "/contact/": [
    "Contact & Research Collaboration | Burak Öçlü",
    "İletişim ve Akademik İş Birliği | Burak Öçlü",
    "Contact Burak Öçlü for academic enquiries, research collaboration and professional connections in Ireland or Türkiye.",
    "Akademik sorular, araştırma iş birlikleri ve mesleki iletişim için Burak Öçlü'ye ulaşın."
  ],
  "/media/": [
    "Media & Press: Digital Marketing Research | Burak Öçlü",
    "Basın ve Medya: Dijital Pazarlama | Burak Öçlü",
    "Media enquiries and research-based expert commentary on digital marketing, consumer behaviour and video meeting fatigue, in English or Turkish.",
    "Dijital pazarlama, tüketici davranışları ve video konferans yorgunluğu hakkında Türkçe veya İngilizce röportaj ve uzman görüşü için iletişim."
  ],
  "/insights/": [
    "Research Insights on Marketing & Digital Behaviour | Burak Öçlü",
    "Pazarlama ve Dijital Davranış Üzerine Yazılar | Burak Öçlü",
    "Accessible research notes on consumer psychology, online shopping, social media marketing, hybrid work and video meeting fatigue.",
    "Tüketici psikolojisi, online alışveriş, sosyal medya pazarlaması, hibrit çalışma ve video konferans yorgunluğu üzerine araştırma yazıları."
  ],
  "/media-kit/": [
    "Academic Media Kit & Biography | Burak Öçlü",
    "Akademik Basın Dosyası ve Biyografi | Burak Öçlü",
    "Biographies, profile photograph, media kit and academic contact details for journalists seeking research-based commentary.",
    "Gazeteciler için akademik biyografi, profil fotoğrafı, basın dosyası ve iletişim bilgileri."
  ],
  "/insights/video-meeting-fatigue/": [
    "Video Meeting Fatigue: Why Do Video Calls Tire Us? | Burak Öçlü",
    "Video Konferans Yorgunluğu: Neden Yoruluyoruz? | Burak Öçlü",
    "Why video meetings can be exhausting: research on self-view, attention and nonverbal demands, with practical ideas and published sources.",
    "Online toplantılar neden yoruyor? Kendi görüntümüzü izleme, dikkat ve sözsüz iletişim üzerine araştırmalar ve uygulamaya yönelik öneriler."
  ],
  "/insights/hybrid-working/": [
    "Hybrid Working, Job Satisfaction & Productivity | Burak Öçlü",
    "Hibrit Çalışma, İş Tatmini ve Verimlilik | Burak Öçlü",
    "What a randomised study of hybrid working found about job satisfaction, employee retention and performance.",
    "Hibrit çalışma üzerine randomize bir araştırmanın iş tatmini, çalışanların işte kalması ve performans hakkında bulguları."
  ],
  "/insights/impulse-buying/": [
    "Impulse Buying: The Psychology of Unplanned Purchases | Burak Öçlü",
    "Plansız Alışveriş: Dürtüsel Satın Alma Psikolojisi | Burak Öçlü",
    "Why people make unplanned purchases and how shopping environments and consumer psychology influence impulse buying.",
    "İnsanlar neden plansız alışveriş yapar? Alışveriş ortamı ve tüketici psikolojisinin dürtüsel satın alma üzerindeki etkileri."
  ],
  "/insights/social-media-purchasing/": [
    "Social Media, Influencer Marketing & Buying Decisions | Burak Öçlü",
    "Sosyal Medya, Influencer Pazarlaması ve Satın Alma | Burak Öçlü",
    "How influencer recommendations, brand fit and consumer trust can influence shopping decisions on social media.",
    "Influencer önerileri, marka uyumu ve tüketici güveni sosyal medyada satın alma kararlarını nasıl etkileyebilir?"
  ],
  "/insights/digital-fatigue-at-work/": [
    "Digital Fatigue at Work: What Should Employers Measure? | Burak Öçlü",
    "İş Yerinde Dijital Yorgunluk Nasıl Ölçülür? | Burak Öçlü",
    "Research-based guidance on measuring video meeting fatigue, including the Zoom Exhaustion and Fatigue Scale and its limitations.",
    "Zoom Yorgunluk Ölçeği ve sınırları dahil, video konferans yorgunluğunun ölçülmesine ilişkin araştırmalara dayalı açıklamalar."
  ],
  "/insights/online-discounts/": [
    "Online Discounts, Countdown Timers & Consumer Psychology | Burak Öçlü",
    "Online İndirimler ve Tüketici Psikolojisi | Burak Öçlü",
    "Why countdown timers and urgency can affect online purchase decisions, and how misleading digital sales tactics can influence shoppers.",
    "Geri sayım sayaçları, aciliyet hissi ve yanıltıcı dijital satış yöntemlerinin online alışveriş kararları üzerindeki etkileri."
  ]
}
SEO.update({
  "/insights/supermarket-shopping-paths/": [
    "Supermarket Layout and Unplanned Spending | Burak Öçlü",
    "Süpermarket Düzeni ve Plansız Alışveriş | Burak Öçlü",
    "How supermarket shopping routes and product placement can influence unplanned purchases, explained through consumer behaviour research.",
    "Süpermarketlerde raf düzeni ve alışveriş güzergâhı plansız satın almayı nasıl etkileyebilir? Tüketici davranışı araştırmaları üzerinden bir değerlendirme."
  ],
  "/insights/black-friday-consumer-value/": [
    "Black Friday Deals: Are the Savings Real? | Burak Öçlü",
    "Black Friday İndirimleri Gerçekten Avantajlı mı? | Burak Öçlü",
    "Are Black Friday discounts genuine? Irish consumer trust, price history research and a practical way to assess whether a sale saves money.",
    "Black Friday ve Kasım indirimleri gerçekten avantajlı mı? Tüketici güveni, fiyat geçmişi ve Türkiye'de 2026'da değişen indirim kuralları."
  ]
})
SEO.update({
  "/insights/ai-christmas-shopping/": [
    "AI and Christmas Shopping in 2026 | Burak Öçlü",
    "Yapay Zekâ ve Yılbaşı Alışverişi 2026 | Burak Öçlü",
    "How artificial intelligence is changing Christmas shopping, gift recommendations and consumer purchasing decisions in 2026.",
    "Yapay zekâ yılbaşı alışverişini, hediye seçimlerini ve tüketicilerin satın alma kararlarını nasıl değiştiriyor?"
  ],
  "/insights/january-consumer-behaviour/": [
    "January Spending and the Fresh Start Effect | Burak Öçlü",
    "Ocak Ayı Alışverişleri ve Yeni Başlangıç Etkisi | Burak Öçlü",
    "Why January changes our spending habits and how the fresh start effect influences New Year's purchasing decisions.",
    "Ocak ayında satın alma kararlarımızı yeni başlangıç etkisi ve tüketici psikolojisi nasıl şekillendiriyor?"
  ]
})
assert set(SEO) == set(routes), "Every bilingual page must have metadata"
PERSON_ID = en_host + '/#person'
PERSON_NAME = 'Burak Öçlü'
INSTITUTION = 'https://www.tudublin.ie/explore/faculties-and-schools/business/marketing-and-entrepreneurship/people/dr-burak-oclu.php'
RELATED = {
    '/insights/ai-christmas-shopping/': ('/research/#marketing', '/insights/social-media-purchasing/', '/insights/january-consumer-behaviour/'),
    '/insights/january-consumer-behaviour/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/ai-christmas-shopping/'),
    '/insights/supermarket-shopping-paths/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/black-friday-consumer-value/'),
    '/insights/black-friday-consumer-value/': ('/research/#behaviour', '/insights/online-discounts/', '/insights/supermarket-shopping-paths/'),
    '/insights/video-meeting-fatigue/': ('/research/#fatigue', '/insights/digital-fatigue-at-work/', '/insights/hybrid-working/'),
    '/insights/digital-fatigue-at-work/': ('/research/#fatigue', '/insights/video-meeting-fatigue/', '/insights/hybrid-working/'),
    '/insights/hybrid-working/': ('/research/#fatigue', '/insights/video-meeting-fatigue/', '/insights/digital-fatigue-at-work/'),
    '/insights/impulse-buying/': ('/research/#behaviour', '/insights/online-discounts/', '/insights/social-media-purchasing/'),
    '/insights/social-media-purchasing/': ('/research/#marketing', '/insights/impulse-buying/', '/insights/online-discounts/'),
    '/insights/online-discounts/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/social-media-purchasing/'),
}
RESEARCH_LABEL = {'#fatigue': ('Videoconferencing fatigue research', 'Video konferans yorgunluğu araştırmaları'),
                  '#behaviour': ('Consumer behaviour research', 'Tüketici davranışları araştırmaları'),
                  '#marketing': ('Digital marketing research', 'Dijital pazarlama araştırmaları')}
def meta(doc, key, value, prop=False):
    attr = 'property' if prop else 'name'
    tags = doc.head.find_all('meta', attrs={attr:key})
    tag = tags[0] if tags else doc.new_tag('meta', attrs={attr:key})
    if not tags: doc.head.append(tag)
    tag['content'] = value
    for duplicate in tags[1:]: duplicate.decompose()

def jsonld(doc, key, data, tag=None):
    if tag is None:
        tag = doc.new_tag('script', attrs={'type':'application/ld+json','id':key})
        doc.head.append(tag)
    else:
        tag['id'] = key
    tag.string = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')

def page_seo(doc, route, lang):
    i = 0 if lang == 'en' else 1
    host = en_host if lang == 'en' else tr_host
    url = host + route
    title, description = SEO[route][i], SEO[route][2+i]
    doc.title.string = title
    meta(doc, 'description', description)
    meta(doc, 'og:title', title, True)
    meta(doc, 'og:description', description, True)
    meta(doc, 'og:url', url, True)
    meta(doc, 'og:site_name', PERSON_NAME, True)
    meta(doc, 'og:locale', 'en_IE' if lang == 'en' else 'tr_TR', True)
    meta(doc, 'og:locale:alternate', 'tr_TR' if lang == 'en' else 'en_IE', True)
    meta(doc, 'twitter:card', 'summary')
    meta(doc, 'twitter:title', title)
    meta(doc, 'twitter:description', description)
    image = doc.select_one('meta[property="og:image"]')
    if image: meta(doc, 'twitter:image', image['content'])
    doc.select_one('link[rel=canonical]')['href'] = url
    default = doc.head.find('link', attrs={'hreflang':'x-default'})
    if not default:
        default = doc.new_tag('link', rel='alternate', hreflang='x-default', href=en_host+route)
        doc.head.append(default)
    if route == '/':
        for tag in doc.select('script[type="application/ld+json"]'):
            d = json.loads(tag.string)
            if d.get('@type') != 'Person': continue
            d['alternateName'] = 'Burak Oclu'
            d['sameAs'] = list(dict.fromkeys(d.get('sameAs',[]) + [INSTITUTION,'https://www.researchgate.net/profile/Burak_Oeclue']))
            d['knowsLanguage'] = ['en','tr']
            # Keep one persistent person identity across both language sites.
            jsonld(doc,'bo-profile-schema',{'@context':'https://schema.org','@type':'ProfilePage','@id':url+'#profile','url':url,'name':title,'description':description,'inLanguage':lang,'mainEntity':{k:v for k,v in d.items() if k!='@context'}},tag)
            break
        else: raise ValueError('Missing source Person schema')
        jsonld(doc,'bo-website-schema',{'@context':'https://schema.org','@type':'WebSite','@id':host+'/#website','url':host+'/','name':PERSON_NAME,'inLanguage':lang,'about':{'@id':PERSON_ID}})
    article = doc.select_one('#bo-research-schema')
    if article:
        d=json.loads(article.string)
        d.update(inLanguage=lang,url=url,mainEntityOfPage=url,isPartOf={'@type':'WebSite','@id':host+'/#website','url':host+'/'},
                 author={'@type':'Person','@id':PERSON_ID,'name':PERSON_NAME,'url':en_host+'/'})
        d['description']=description
        citations=[a['href'] for a in doc.select('.bo-insight ul a[href]') if a['href'].startswith('https://')]
        if citations: d['citation']=list(dict.fromkeys(citations))
        jsonld(doc,'bo-research-schema',d,article)
        meta(doc,'author',PERSON_NAME)
        note=doc.select_one('.bo-insight .bo-note')
        if note:
            byline=doc.new_tag('span')
            byline.append(' · ')
            author=doc.new_tag('a',href=host+'/')
            author.string=PERSON_NAME
            byline.append(author)
            note.append(byline)
    def local_link(target):
        return host + target
    if route in RELATED:
        section=doc.new_tag('section',attrs={'class':'bo-section','aria-label':'Related research' if lang=='en' else 'İlgili araştırmalar'})
        heading=doc.new_tag('h2')
        heading.string='Related research' if lang=='en' else 'İlgili araştırmalar'
        section.append(heading)
        items=doc.new_tag('ul')
        for target in RELATED[route]:
            li=doc.new_tag('li')
            a=doc.new_tag('a',href=local_link(target))
            a.string=RESEARCH_LABEL[target[target.index('#'):]][i] if '#' in target else SEO[target][i].rsplit(' | ',1)[0]
            li.append(a);items.append(li)
        section.append(items)
        doc.select_one('main > article').append(section)
    if route=='/research/':
        for fragment, targets in {'fatigue':('/insights/video-meeting-fatigue/','/insights/digital-fatigue-at-work/','/insights/hybrid-working/'),
                                  'behaviour':('/insights/impulse-buying/','/insights/online-discounts/','/insights/supermarket-shopping-paths/','/insights/black-friday-consumer-value/','/insights/january-consumer-behaviour/'),
                                  'marketing':('/insights/social-media-purchasing/', '/insights/ai-christmas-shopping/')}.items():
            section=doc.find(id=fragment)
            if not section: continue
            label=doc.new_tag('p',attrs={'class':'bo-note'})
            label.string='Related research notes' if lang=='en' else 'İlgili araştırma yazıları'
            ul=doc.new_tag('ul')
            for target in targets:
                li=doc.new_tag('li')
                a=doc.new_tag('a',href=local_link(target));a.string=SEO[target][i].rsplit(' | ',1)[0]
                li.append(a);ul.append(li)
            section.append(label);section.append(ul)
    # Build-time integrity checks protect both language versions.
    assert len(doc.select('title'))==1 and doc.title.get_text()==title
    assert len(doc.select('link[rel=canonical]'))==1 and doc.select_one('link[rel=canonical]')['href']==url
    assert {a['hreflang']:a['href'] for a in doc.select('link[hreflang]')}=={'en':en_host+route,'tr':tr_host+route,'x-default':en_host+route}
    assert doc.html['lang']==lang and len(doc.select('h1'))==1
    for script in doc.select('script[type="application/ld+json"]'):json.loads(script.string)

for route in routes:
    path = root / route.strip('/') / 'index.html'
    english = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    # One shared page structure: language link is inserted in both outputs.
    for lang, href in [('en',en_host+route),('tr',tr_host+route)]:
        link = english.new_tag('link', rel='alternate', hreflang=lang, href=href)
        english.head.append(link)
    footer = english.select_one('.bo-footer-inner > div:last-child')
    switch = english.new_tag('a', href=tr_host+route, hreflang='tr', lang='tr')
    switch.string = 'Türkçe'
    footer.append(' · ')
    footer.append(switch)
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
    page_seo(english,route,'en')
    page_seo(tr,route,'tr')
    path.write_text(str(english),encoding='utf-8')
    out=root / 'tr' / route.strip('/') / 'index.html'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(str(tr),encoding='utf-8')
# The live Turkish worker may still serve its original static /sitemap.xml.
# Both XML files contain identical canonical Turkish URLs and are built automatically.
from xml.etree import ElementTree as ET
ns='http://www.sitemaps.org/schemas/sitemap/0.9'
xhtml='http://www.w3.org/1999/xhtml'
ET.register_namespace('',ns)
ET.register_namespace('xhtml',xhtml)
def bilingual_sitemap(host):
    tree=ET.Element('{'+ns+'}urlset')
    for route in routes:
        entry=ET.SubElement(tree,'{'+ns+'}url')
        ET.SubElement(entry,'{'+ns+'}loc').text=host+route
        for lang,dest in [('en',en_host),('tr',tr_host),('x-default',en_host)]:
            ET.SubElement(entry,'{'+xhtml+'}link',rel='alternate',hreflang=lang,href=dest+route)
    return ET.tostring(tree,encoding='utf-8',xml_declaration=True)
tr_xml=bilingual_sitemap(tr_host)
for filename in ('sitemap.xml','sitemap-full.xml'):
    (root/'tr'/filename).write_bytes(tr_xml)
# Existing English sitemap retains English-only pages (such as EX30 and plugins).
en_path=root/'sitemap.xml'
if en_path.exists():
    tree=ET.parse(en_path)
    for entry in tree.getroot().findall('{'+ns+'}url'):
        loc=entry.findtext('{'+ns+'}loc','')
        route=loc[len(en_host):] if loc.startswith(en_host) else ''
        if route not in SEO:continue
        for old in entry.findall('{'+xhtml+'}link'):entry.remove(old)
        for lang,dest in [('en',en_host),('tr',tr_host),('x-default',en_host)]:
            ET.SubElement(entry,'{'+xhtml+'}link',rel='alternate',hreflang=lang,href=dest+route)
    tree.write(en_path,encoding='utf-8',xml_declaration=True)
assert len(ET.fromstring(tr_xml))==len(routes)
print(f'Generated {len(routes)} Turkish pages with unique bilingual SEO metadata, profile and article schemas, related links and complete sitemap.')
