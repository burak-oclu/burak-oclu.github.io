"""Add bilingual APA 7 tool to the existing hub and canonical sitemaps."""
from pathlib import Path
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
from html import escape
import hashlib, json, sys

root=Path(sys.argv[1])
hosts={'en':'https://www.burak.ie','tr':'https://www.burak.name.tr'}
route='/tools/apa7-citation-generator/'
raw=Path('scripts/apa7.js').read_bytes()
asset='/assets/js/burak-apa7.'+hashlib.sha256(raw).hexdigest()[:12]+'.js'
(root/asset.lstrip('/')).write_bytes(raw)
for lang,host in hosts.items():
    tr=lang=='tr'
    def L(a,b):return b if tr else a
    prefix='/tr' if tr else ''
    title=L('Free APA 7 Citation Generator','Ücretsiz APA 7 Kaynakça Oluşturucu')
    desc=L('Create APA 7 references and in-text citations for journal articles, books, websites, reports and theses. Free, no account, browser-only.','Makale, kitap, web sitesi, rapor ve tezler için APA 7 kaynakça ve metin içi atıf oluşturun. Ücretsiz, üyelik yok; tarayıcıda çalışır.')
    hub=root/(prefix+'/tools/index.html').lstrip('/')
    doc=BeautifulSoup(hub.read_text(encoding='utf-8'),'html.parser')
    card=f'<a class="brt-card" href="{prefix+route}"><span class="brt-small">{L("NEW / FREE","YENİ / ÜCRETSİZ")}</span><h2>{title}</h2><p>{desc}</p><strong>{L("Open tool","Aracı aç")} →</strong></a>'
    doc.select_one('.brt-grid').insert(0,BeautifulSoup(card,'html.parser'))
    hub.write_text(str(doc),encoding='utf-8')
    for tag in doc.select('script[src]'):
        if 'burak-research-tools.js' in tag['src'] or 'burak-everyday-tools.js' in tag['src']:tag.decompose()
    doc.title.string=title+' | Burak Öçlü'
    doc.select_one('h1').string=title
    heading=doc.select_one('.bo-page-title p')
    if heading:heading.string=desc
    for tag in doc.select('meta[name="description"], meta[property="og:description"], meta[name="twitter:description"]'):tag['content']=desc
    for tag in doc.select('meta[property="og:title"], meta[name="twitter:title"]'):tag['content']=title
    for tag in doc.select('meta[property="og:url"]'):tag['content']=host+route
    for tag in doc.select('link[rel="canonical"]'):tag['href']=host+route
    for tag in doc.select('link[hreflang]'):
        code=tag['hreflang'];tag['href']=hosts.get(code,hosts['en'])+route
    for tag in doc.select('.bo-lang-options a, .bo-footer a[hreflang]'):
        if tag.get('hreflang') in hosts:tag['href']=hosts[tag['hreflang']]+route+('?lang=en' if tag['hreflang']=='en' else '')
    for tag in doc.select('script[type="application/ld+json"]'):tag.decompose()
    schema={"@context":"https://schema.org","@type":"WebApplication","name":title,"description":desc,"url":host+route,"inLanguage":lang,"applicationCategory":"EducationalApplication","operatingSystem":"Any","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"EUR" if not tr else "TRY"}}
    sd=doc.new_tag('script',type='application/ld+json');sd.string=json.dumps(schema,ensure_ascii=False);doc.head.append(sd)
    doc.head.append(doc.new_tag('script',src=asset,defer='defer'))
    style=doc.new_tag('style');style.string='.apa [hidden]{display:none!important}.apa textarea{min-height:84px;resize:vertical}.apa .brt-fields{align-items:start}.apa .apa-wide{grid-column:1/-1;min-width:0}.apa .apa-field{display:flex;flex-direction:column;gap:6px;min-width:0}.apa .apa-field>label{margin:0}.apa .apa-hint{font-size:.84rem;line-height:1.55;font-weight:400;color:var(--muted);margin:0}.apa .apa-author-note{display:flex;align-items:flex-start;gap:8px;flex-wrap:wrap}.apa .apa-author-example{font-size:.8rem;color:var(--muted);font-family:inherit}.apa .apa-section-title{grid-column:1/-1;font-size:.95rem;margin:10px 0 0}.apa .brt-fields input,.apa .brt-fields textarea,.apa .brt-fields select{box-sizing:border-box;max-width:100%;min-width:0}.apa #apa-output{border-top:1px solid var(--line);margin-top:16px;padding-top:12px}.apa #apa-output h3{margin:18px 0 8px}.apa #apa-output [data-apa-copy]{margin-top:8px}.apa #apa-status:empty{display:none}.apa .brt-actions button:focus-visible{outline:2px solid var(--ring);outline-offset:3px}.apa-reference{margin:0;padding-left:1.2em;text-indent:-1.2em;line-height:1.7;overflow-wrap:anywhere}.apa-list{list-style:none;padding:0}.apa-list li{padding:10px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.apa-list p{margin:0 0 8px;padding-left:1.2em;text-indent:-1.2em}.apa input[type=checkbox]{width:auto}.apa label small{font-weight:normal}.apa .brt-actions{flex-wrap:wrap}';doc.head.append(style)
    def field(name,label,kind='text',optional=False,placeholder=''):
        attr=f' data-apa-field="{name}"' if optional else ''
        control=(f'<textarea name="{name}" placeholder="{escape(placeholder,quote=True)}"></textarea>' if kind=='textarea' else f'<input name="{name}" type="{kind}" placeholder="{escape(placeholder,quote=True)}">')
        labid=f' id="apa-{name}-label"' if name in ('source','publisher') else ''
        return f'<label{attr}><span{labid}>{label}</span>{control}</label>'
    options=[('journal',L('Journal article','Dergi makalesi')),('book',L('Book','Kitap')),('chapter',L('Edited book chapter','Editörlü kitap bölümü')),('web',L('Webpage','Web sayfası')),('news',L('Newspaper article','Gazete makalesi')),('report',L('Report','Rapor')),('thesis',L('Published thesis / dissertation','Yayımlanmış tez'))]
    select='<label>'+L('Source type','Kaynak türü')+'<select id="apa-type" name="type">'+''.join(f'<option value="{v}">{n}</option>' for v,n in options)+'</select></label>'
    fields='<div class="apa-wide">'+select+'</div>'
    fields+=f'''<div class="apa-field apa-wide"><label for="apa-authors">{L("Authors","Yazarlar")}</label><textarea id="apa-authors" name="authors" rows="3" aria-describedby="apa-author-help" placeholder="Smith, Alex&#10;Lee, Jordan"></textarea><p class="apa-hint" id="apa-author-help">{L("One author per line, in the order shown on the source. Use Surname, Given names. For an organisation, enter its full name without a comma. Leave blank if no author is known.","Kaynakta belirtilen sırayla her satıra bir yazar girin. Soyadı, Adı biçimini kullanın. Kurum yazarı için kurumun tam adını virgülsüz girin. Yazar bilinmiyorsa boş bırakın.")}</p></div>'''
    fields+=f'''<div class="apa-field apa-wide"><label for="apa-title">{L("Title","Başlık")}</label><input id="apa-title" name="title" type="text" aria-describedby="apa-title-help"><p class="apa-hint" id="apa-title-help">{L("Use sentence case and preserve proper nouns.","Cümle düzeninde yazın; özel isimleri koruyun.")}</p></div>'''
    fields+=field('year',L('Year (if known)','Yıl (biliniyorsa)'),placeholder='2024')
    fields+=field('month',L('Month (1–12, optional)','Ay (1–12, isteğe bağlı)'),optional=True)+field('day',L('Day (optional)','Gün (isteğe bağlı)'),optional=True)
    for name,label,kind,hint in [('source',L('Source title','Kaynak adı'),'text',''),('editors',L('Editors (one per line: Surname, Given names)','Editörler (her satıra Soyadı, Adı)'),'textarea',''),('publisher',L('Publisher / institution','Yayınevi / kurum'),'text',''),('edition',L('Edition (if not first)','Baskı (ilk baskı değilse)'),'text','2nd'),('volume',L('Volume','Cilt'),'text','12'),('issue',L('Issue','Sayı'),'text','2'),('pages',L('Pages or article number','Sayfalar veya makale numarası'),'text','34–49'),('number',L('Report number, e.g. Report No. 12','Rapor numarası, ör. Report No. 12'),'text',''),('doi','DOI','text','10.xxxx/xxxxx'),('url','URL','url','https://')]:
        fields+=field(name,label,kind,True,hint)
    fields+='<label data-apa-field="articleNumber"><span><input type="checkbox" name="articleNumber"> '+L('Use article number instead of pages','Sayfa yerine makale numarası')+'</span></label>'
    fields+='<label data-apa-field="thesisKind">'+L('Thesis type','Tez türü')+'<select name="thesisKind"><option value="doctoral">'+L('Doctoral dissertation','Doktora tezi')+'</option><option value="masters">'+L('Master’s thesis','Yüksek lisans tezi')+'</option></select></label>'
    def btn(id,label,extra=''):return f'<button type="button" id="{id}" {extra}>{label}</button>'
    def output(label,id,key):return f'<h3>{label}</h3><p class="apa-reference" id="{id}"></p><button type="button" data-apa-copy="{key}">{L("Copy","Kopyala")}</button>'
    body=f'''<div class="brt apa"><p><a href="{prefix}/tools/">← {L("Free Online Tools","Ücretsiz Online Araçlar")}</a></p>
<p>{L("Enter your source details once to generate a reference and both common in-text citation forms. No account or payment. Inputs are processed in your browser and are not sent or stored by the tool.","Kaynak bilgilerini bir kez girerek kaynakça ve iki temel metin içi atıf biçimini oluşturun. Üyelik ve ödeme gerekmez. Girdiler tarayıcınızda işlenir; araç tarafından gönderilmez veya kaydedilmez.")}</p>
<section class="brt-panel"><form id="apa-form"><div class="brt-fields">{fields}</div><div class="brt-actions"><button type="submit">{L("Generate citation","Kaynakça oluştur")}</button>{btn("apa-example",L("Load example","Örnek yükle"))}<button type="reset">{L("Reset fields","Alanları temizle")}</button></div></form><p id="apa-status" role="status" aria-live="polite"></p>
<div id="apa-output" hidden>{output(L("Reference list entry","Kaynakça kaydı"),"apa-ref","html")}{output(L("Parenthetical citation","Parantez içi atıf"),"apa-parenthetical","parenthetical")}{output(L("Narrative citation","Anlatı içi atıf"),"apa-narrative","narrative")}<div class="brt-actions">{btn("apa-add",L("Add to reference list","Kaynakça listesine ekle"))}</div></div></section>
<section class="brt-panel"><h2>{L("Your reference list","Kaynakça listeniz")} (<span id="apa-count">0</span>)</h2><p>{L("Entries are sorted by author; copy rich text to preserve italics where supported, or download plain text. List is cleared on reload.","Kayıtlar yazara göre sıralanır; desteklenen uygulamalara italikleri koruyarak kopyalayabilir veya düz metin indirebilirsiniz. Sayfa yenilenince liste silinir.")}</p><ul class="apa-list" id="apa-list"></ul><div class="brt-actions">{btn("apa-copy-list",L("Copy list","Listeyi kopyala"),"disabled")}{btn("apa-download",L("Download TXT","TXT indir"),"disabled")}{btn("apa-clear",L("Clear list","Listeyi temizle"),"disabled")}</div></section>
<section class="brt-panel"><h2>{L("How APA 7 references work","APA 7 kaynakça nasıl oluşturulur?")}</h2><p>{L("APA references usually contain author, date, title and source. Journal names and volume numbers are italicised; book and webpage titles are italicised. A DOI is preferred over an ordinary URL when available. Enter titles in the correct APA case yourself to preserve acronyms and proper nouns. Three or more authors use et al. in standard in-text citations; references with 21 or more authors list the first 19 and final author.","APA kaynakları genellikle yazar, tarih, başlık ve kaynak bilgilerini içerir. Dergi adı ve cilt numarası; kitap ve web sayfası başlığı italik yazılır. Varsa DOI normal URL yerine tercih edilir. Kısaltmaları ve özel isimleri korumak için başlığı APA düzeninde kendiniz girin. Üç ve üzeri yazarlı standart metin içi atıflarda et al. kullanılır; 21 ve üzeri yazarlı kaynaklarda ilk 19 ve son yazar yazılır.")}</p><h3>{L("Example","Örnek")}</h3><p class="apa-reference">Smith, A., &amp; Lee, J. (2024). Digital habits in everyday life. <i>Example Journal, 12</i>(2), 34–49.</p><p>{L("Fictional example. This tool uses English APA 7 conventions in both languages and does not verify metadata or fetch DOI records. Special cases (retrieval dates, unpublished theses, legal sources, same-author/year suffixes, ambiguous et al. citations and translations) require manual review. Check your institution's requirements.","Kurgusal örnektir. Araç iki dilde de İngilizce APA 7 kurallarını kullanır; bibliyografik bilgileri doğrulamaz veya DOI bilgisi çekmez. Erişim tarihleri, yayımlanmamış tezler, hukuk kaynakları, aynı yazar/yıl ekleri, çakışan et al. atıfları ve çeviriler elle kontrol gerektirir. Kurumunuzun kurallarını kontrol edin.")}</p><p><a href="https://apastyle.apa.org/style-grammar-guidelines/references/examples">{L("Official APA reference examples","Resmî APA kaynakça örnekleri")}</a> · <a href="https://apastyle.apa.org/style-grammar-guidelines/citations">{L("Official APA in-text citations","Resmî APA metin içi atıflar")}</a></p></section></div>'''
    article=doc.select_one('main article');article.clear();article.append(BeautifulSoup(body,'html.parser'))
    out=root/(prefix+route).strip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(str(doc),encoding='utf-8')
    assert len(doc.select('h1'))==1
    ns='http://www.sitemaps.org/schemas/sitemap/0.9';xh='http://www.w3.org/1999/xhtml'
    ET.register_namespace('',ns);ET.register_namespace('xhtml',xh)
    for path in ([root/'sitemap.xml'] if not tr else [root/'tr/sitemap.xml',root/'tr/sitemap-full.xml']):
        tree=ET.parse(path);entries=tree.getroot();loc=host+route
        if not any(el.findtext('{'+ns+'}loc')==loc for el in entries):
            entry=ET.SubElement(entries,'{'+ns+'}url');ET.SubElement(entry,'{'+ns+'}loc').text=loc
            for code in ('en','tr','x-default'):ET.SubElement(entry,'{'+xh+'}link',rel='alternate',hreflang=code,href=hosts.get(code,hosts['en'])+route)
        tree.write(path,encoding='utf-8',xml_declaration=True)
print('Built bilingual APA 7 tool, hub cards and sitemap entries.')
