"""Build bilingual student tools, with canonical URLs and local scripts."""
from pathlib import Path
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
import hashlib,json,sys
root=Path(sys.argv[1])
hosts={'en':'https://www.burak.ie','tr':'https://www.burak.name.tr'}
routes=['/tools/reference-consistency-checker/','/tools/word-count-planner/']
apa='/tools/apa7-citation-generator/'
raw=Path('scripts/student_tools.js').read_bytes()
asset='/assets/js/burak-student-tools.'+hashlib.sha256(raw).hexdigest()[:12]+'.js'
(root/asset.lstrip('/')).write_bytes(raw)
for lang,host in hosts.items():
    tr=lang=='tr';prefix='/tr' if tr else ''
    def L(a,b):return b if tr else a
    titles=[L('Free Reference Consistency Checker','Ücretsiz Atıf ve Kaynakça Tutarlılık Kontrolü'),L('Free Assignment Word Count Planner','Ücretsiz Ödev Kelime Dağılımı Planlayıcı')]
    descriptions=[L('Compare APA-style citations with your reference list and review possible missing entries, year mismatches, duplicates and more.','APA biçimindeki atıfları kaynakçayla karşılaştırın; olası eksik kayıtları, yıl uyuşmazlıklarını ve tekrarları inceleyin.'),L('Plan the word count of an essay, report, dissertation, case study or literature review with editable section percentages.','Makale, rapor, tez, vaka analizi veya literatür taraması için kelime sayısını düzenlenebilir bölüm oranlarıyla planlayın.')]
    hub=root/(prefix+'/tools/index.html').lstrip('/')
    template=BeautifulSoup(hub.read_text(encoding='utf-8'),'html.parser')
    grid=template.select_one('.brt-grid')
    for i,route in enumerate(routes):
        grid.insert(i+1,BeautifulSoup(f'<a class="brt-card" href="{prefix+route}"><span class="brt-small">{L("NEW / FREE","YENİ / ÜCRETSİZ")}</span><h2>{titles[i]}</h2><p>{descriptions[i]}</p><strong>{L("Open tool","Aracı aç")} →</strong></a>','html.parser'))
    hub.write_text(str(template),encoding='utf-8')
    ap=root/(prefix+apa).strip('/')/'index.html';adoc=BeautifulSoup(ap.read_text(encoding='utf-8'),'html.parser')
    adoc.select_one('.apa').append(BeautifulSoup(f'<section class="brt-panel"><h2>{L("Check your assignment references","Ödevinizdeki atıfları kontrol edin")}</h2><p><a href="{prefix+routes[0]}">{titles[0]} →</a></p></section>','html.parser'))
    ap.write_text(str(adoc),encoding='utf-8')
    def btn(id,label,extra=''):return f'<button type="button" id="{id}" {extra}>{label}</button>'
    privacy=L('Free · No account · Your text is processed in this browser; this tool does not upload or save it.','Ücretsiz · Üyelik yok · Metin tarayıcınızda işlenir; araç metni yüklemez veya kaydetmez.')
    rcc=f'''<p>{privacy}</p><section class="brt-panel"><form id="rcc-form" autocomplete="off">
<div class="stu-field"><label for="rcc-text">{L("1. Assignment text","1. Ödev metni")}</label><textarea id="rcc-text" rows="9" spellcheck="false" maxlength="300000" placeholder="{L("Paste your assignment without the reference list.","Kaynakça hariç ödev metnini yapıştırın.")}"></textarea></div>
<div class="stu-field"><label for="rcc-refs">{L("2. Reference list","2. Kaynakça")}</label><textarea id="rcc-refs" rows="8" spellcheck="false" maxlength="150000" placeholder="{L("One reference per line.","Her satıra bir kaynak.")}"></textarea><p class="stu-hint">{L("Use APA-style author–date entries, one complete reference per line. Remove personal identifiers before pasting.","Her satıra APA biçiminde, yazar ve tarih içeren bir tam kaynak yazın. Yapıştırmadan önce kişisel tanımlayıcıları kaldırın.")}</p></div>
<div class="brt-actions"><button type="submit">{L("Check references","Atıfları kontrol et")}</button>{btn("rcc-example",L("Load example","Örnek yükle"))}{btn("rcc-clear",L("Clear","Temizle"))}</div></form><p id="rcc-status" role="status"></p></section>
<section class="brt-panel" id="rcc-output" hidden><h2>{L("Review results","Kontrol sonuçları")}</h2><p id="rcc-summary"></p><div class="stu-metrics">'''+''.join(f'<div><strong id="rcc-n{i}">0</strong><span>{label}</span></div>' for i,label in enumerate([L("Matched","Eşleşen"),L("Missing","Olası eksik"),L("Needs review","İncelenecek"),L("Potentially unused","Olası kullanılmayan")]))+f'''</div><div id="rcc-detail"></div><div class="brt-actions">{btn("rcc-copy",L("Copy report","Raporu kopyala"))}{btn("rcc-download",L("Download TXT","TXT indir"))}</div></section>
<section class="brt-panel"><h2>{L("What this tool checks","Araç neyi kontrol eder?")}</h2><p>{L("This rule-based review detects common APA author–date patterns, including two authors, et al., some group authors and year suffixes. It flags possible year or author mismatches, duplicates, alphabetical order and some DOI formatting issues. Results are suggestions, not a grade. It can miss unusual citations, wrapped entries, unfamiliar abbreviations, multiple works in one sentence and sources without authors; it may flag ordinary dates. It does not check plagiarism, source existence, complete APA formatting or whether a source supports your argument.","Kural tabanlı kontrol iki yazarlı atıflar, et al., bazı kurum yazarları ve yıl ekleri dahil yaygın APA yazar–tarih biçimlerini tanır. Olası yıl veya yazar uyuşmazlıklarını, tekrarları, alfabetik sıralamayı ve bazı DOI biçim sorunlarını işaretler. Sonuçlar öneridir, not değildir. Sıra dışı atıfları, satıra bölünmüş kaynakları, bilinmeyen kısaltmaları, aynı cümlede birden çok eseri ve yazarsız kaynakları kaçırabilir; sıradan tarihleri atıf sanabilir. İntihali, kaynağın gerçekliğini, APA biçiminin tamamını veya kaynağın argümanı desteklediğini doğrulamaz.")}</p><p><a href="{prefix+apa}">{L("Open APA 7 Citation Generator","APA 7 Kaynakça Oluşturucuyu aç")} →</a></p><p><a href="https://apastyle.apa.org/style-grammar-guidelines/citations">{L("Official APA citation guidance","Resmî APA atıf rehberi")}</a></p></section>'''
    opts=[('essay',L('Essay','Akademik makale / essay')),('report',L('Report','Rapor')),('dissertation',L('Dissertation / thesis','Tez')),('case',L('Case study','Vaka analizi')),('review',L('Literature review','Literatür taraması'))]
    select=''.join(f'<option value="{v}">{n}</option>' for v,n in opts)
    wcp=f'''<p>{privacy}</p><section class="brt-panel"><form id="wcp-form"><div class="brt-fields"><label>{L("Assignment type","Ödev türü")}<select id="wcp-type">{select}</select></label><label>{L("Total assessed word count","Değerlendirilen toplam kelime sınırı")}<input id="wcp-total" type="number" min="1" max="1000000" step="1" value="2500"></label><label>{L("Allowed tolerance (if specified)","İzin verilen tolerans (belirtilmişse)")}<select id="wcp-tolerance"><option value="0">0%</option><option value="5">±5%</option><option value="10">±10%</option></select></label></div>
<h2>{L("Section plan","Bölüm planı")}</h2><p class="stu-hint">{L("Edit section names and percentages. Your percentages must total 100%.","Bölüm adlarını ve yüzdeleri düzenleyin. Toplam %100 olmalı.")}</p>
<div class="stu-word-header"><span>{L("Section","Bölüm")}</span><span>%</span><span>{L("Words","Kelime")}</span></div><div id="wcp-sections"></div>
<p><strong>{L("Total allocation:","Toplam dağılım:")} <span id="wcp-sum">100%</span></strong></p><p id="wcp-status" role="status"></p><div class="brt-actions">{btn("wcp-reset",L("Restore suggested shares","Önerilen oranları geri yükle"))}</div></form>
<div id="wcp-result" hidden><h2 id="wcp-target"></h2><p id="wcp-range" class="stu-hint"></p><div class="brt-actions">{btn("wcp-copy",L("Copy plan","Planı kopyala"))}{btn("wcp-download",L("Download TXT","TXT indir"))}</div></div></section>
<section class="brt-panel"><h2>{L("How to use the plan","Plan nasıl kullanılır?")}</h2><p>{L("These allocations are illustrative, not university marking rules. Start with your assignment brief, rubric and learning outcomes. Give more space to the sections that require evidence and critical analysis. Confirm whether references, tables, quotations, appendices and headings count towards your word limit. The planner distributes whole words so that the section totals equal the exact target. Tolerance is off by default; only use it if your brief permits it.","Dağılımlar örnektir, üniversite değerlendirme kuralları değildir. Ödev yönergesinden, rubrikten ve öğrenme çıktılarından başlayın. Kanıt ve eleştirel analiz gereken bölümlere daha fazla yer ayırın. Kaynakça, tablo, alıntı, ekler ve başlıkların kelime sınırına dahil olup olmadığını doğrulayın. Planlayıcı tam sayı kelimeleri toplam hedefe eşit olacak şekilde dağıtır. Tolerans varsayılan olarak kapalıdır; yalnızca yönergeniz izin veriyorsa kullanın.")}</p><p><a href="{prefix+apa}">{L("APA 7 Citation Generator","APA 7 Kaynakça Oluşturucu")}</a> · <a href="{prefix+routes[0]}">{L("Reference Consistency Checker","Atıf ve Kaynakça Kontrolü")}</a></p></section>'''
    for i,route in enumerate(routes):
        doc=BeautifulSoup(str(template),'html.parser')
        for s in doc.select('script[src]'):
            if any(k in s['src'] for k in ('burak-research-tools.js','burak-everyday-tools.js','burak-apa7.')):s.decompose()
        doc.title.string=titles[i]+' | Burak Öçlü';doc.select_one('h1').string=titles[i]
        h=doc.select_one('.bo-page-title p')
        if h:h.string=descriptions[i]
        for tag in doc.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):tag['content']=descriptions[i]
        for tag in doc.select('meta[property="og:title"],meta[name="twitter:title"]'):tag['content']=titles[i]
        for tag in doc.select('meta[property="og:url"]'):tag['content']=host+route
        for tag in doc.select('link[rel="canonical"]'):tag['href']=host+route
        for tag in doc.select('link[hreflang]'):tag['href']=hosts.get(tag['hreflang'],hosts['en'])+route
        for tag in doc.select('.bo-lang-options a,.bo-footer a[hreflang]'):
            if tag.get('hreflang') in hosts:tag['href']=hosts[tag['hreflang']]+route+('?lang=en' if tag['hreflang']=='en' else '')
        for s in doc.select('script[type="application/ld+json"]'):s.decompose()
        sd=doc.new_tag('script',type='application/ld+json');sd.string=json.dumps({'@context':'https://schema.org','@type':'WebApplication','name':titles[i],'description':descriptions[i],'url':host+route,'inLanguage':lang,'applicationCategory':'EducationalApplication','operatingSystem':'Any','isAccessibleForFree':True,'offers':{'@type':'Offer','price':'0','priceCurrency':'TRY' if tr else 'EUR'}},ensure_ascii=False);doc.head.append(sd)
        doc.head.append(doc.new_tag('script',src=asset,defer='defer'))
        style=doc.new_tag('style');style.string='.stu [hidden]{display:none!important}.stu-field{display:flex;flex-direction:column;gap:6px;margin-bottom:16px}.stu-field label{font-weight:600}.stu textarea{width:100%;min-height:120px;resize:vertical;box-sizing:border-box}.stu-hint{font-size:.87rem;line-height:1.55;opacity:.82;margin:6px 0}.stu-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:16px 0}.stu-metrics>div{border:1px solid var(--line);border-radius:10px;padding:12px;min-width:0}.stu-metrics strong{font-size:1.6rem;display:block}.stu-metrics span{font-size:.8rem;overflow-wrap:anywhere}.stu-findings{list-style:none;padding:0}.stu-findings li{padding:10px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.stu-findings p{margin:4px 0}.stu-word-header,.stu-word-row{display:grid;grid-template-columns:minmax(0,1fr) 76px 88px;gap:8px;align-items:center}.stu-word-header{font-size:.8rem;opacity:.85;margin:8px 0}.stu-word-row{margin-bottom:12px}.stu-word-row input{min-width:0;width:100%;box-sizing:border-box}.stu-word-row output{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}.stu-word-row progress{grid-column:1/-1;width:100%;height:7px;accent-color:#5786b7}.stu #wcp-result{border-top:1px solid var(--line);margin-top:16px;padding-top:12px}.stu .brt-actions{flex-wrap:wrap}.stu [role=status]:empty{display:none}@media(max-width:600px){.stu-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.stu-word-header,.stu-word-row{grid-template-columns:minmax(0,1fr) 58px 60px;gap:6px}.stu-word-row input{padding:8px 5px;font-size:.85rem}}';doc.head.append(style)
        article=doc.select_one('main article');article.clear();article.append(BeautifulSoup(f'<div class="brt stu"><p><a href="{prefix}/tools/">← {L("Free Online Tools","Ücretsiz Online Araçlar")}</a></p>'+[rcc,wcp][i]+'</div>','html.parser'))
        out=root/(prefix+route).strip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(str(doc),encoding='utf-8')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9';xh='http://www.w3.org/1999/xhtml';ET.register_namespace('',ns);ET.register_namespace('xhtml',xh)
    for path in ([root/'sitemap.xml'] if not tr else [root/'tr/sitemap.xml',root/'tr/sitemap-full.xml']):
        tree=ET.parse(path);entries=tree.getroot();existing={e.findtext('{'+ns+'}loc') for e in entries}
        for route in routes:
            if host+route in existing:continue
            entry=ET.SubElement(entries,'{'+ns+'}url');ET.SubElement(entry,'{'+ns+'}loc').text=host+route
            for code in ('en','tr','x-default'):ET.SubElement(entry,'{'+xh+'}link',rel='alternate',hreflang=code,href=hosts.get(code,hosts['en'])+route)
        tree.write(path,encoding='utf-8',xml_declaration=True)
print('Built bilingual reference checker and word count planner.')
