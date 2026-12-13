"""Add bilingual browser-only research tools after the ordinary bilingual build."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
import sys
import shutil

root = Path(sys.argv[1])
hosts = {'en':'https://www.burak.ie','tr':'https://www.burak.name.tr'}
slugs = ['sample-size','statistical-test','cronbach-alpha','descriptive-statistics','pearson-correlation','cohens-d']
sources = ['https://ask.ifas.ufl.edu/publication/PD006','https://stats.oarc.ucla.edu/other/mult-pkg/whatstat/','https://library.virginia.edu/data/articles/using-and-interpreting-cronbachs-alpha']
sources += ['https://www.itl.nist.gov/div898/handbook/','https://www.itl.nist.gov/div898/handbook/','https://doi.org/10.3389/fpsyg.2013.00863']
routes = ['/tools/'] + ['/tools/'+s+'/' for s in slugs]
for name in ('js','css'):
    dest=root/'assets'/name/('burak-research-tools.'+name)
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(Path('scripts')/('research_tools.'+name),dest)

def render(lang):
    tr=lang=='tr'
    def L(a,b): return b if tr else a
    prefix='/tr' if tr else ''
    titles=L(['Sample Size Calculator','Statistical Test Selector',"Cronbach’s Alpha Calculator"],['Örneklem Büyüklüğü Hesaplayıcı','İstatistiksel Test Seçici','Cronbach Alfa Hesaplayıcı'])
    descriptions=L(['Estimate the required responses for a survey proportion using confidence, precision and population size.','Find a starting point for selecting a statistical test based on your design and variable type.','Calculate raw Cronbach’s alpha from respondent-by-item numerical data in your browser.'],['Güven düzeyi, hata payı ve evren büyüklüğüne göre anket için gerekli yanıt sayısını hesaplayın.','Araştırma deseninize ve değişken türünüze göre uygun istatistiksel test için başlangıç önerisi alın.','Katılımcı ve madde düzeyindeki sayısal verilerden ham Cronbach alfa katsayısını tarayıcınızda hesaplayın.'])
    notes=L([
        'The calculator uses n₀ = z²p(1−p)/e² and, when N is known, n = n₀/[1+(n₀−1)/N]. Required completed responses are rounded up; invitations are rounded up after division by expected response rate. This estimates a population proportion under simple random sampling, not statistical power for hypotheses, regression or convenience sampling. A 50% expected proportion is conservative when unknown.',
        'Recommendations assume simple research designs. For association, choose categorical for two categorical variables, ordinal for ranked variables, and quantitative for two numerical variables. For categorical prediction, a binary outcome is assumed. The tool does not cover mixed variable types, covariates, clustered or complex designs. Check the actual assumptions with an appropriate methodological reference.',
        'Raw (unstandardised) alpha = k/(k−1) × [1 − sum of item variances / variance of total scores]. Reverse-code negatively worded items before pasting. Missing cells are rejected; handle missing data appropriately before analysis. Alpha does not establish validity or dimensionality, and there is no universal cutoff. Do not paste names or identifiers. Calculations run locally; the tool does not transmit the input.'],
        ['Hesaplayıcı n₀ = z²p(1−p)/e² formülünü, N biliniyorsa n = n₀/[1+(n₀−1)/N] düzeltmesini kullanır. Tamamlanmış yanıt sayısı yukarı yuvarlanır; davet sayısı beklenen yanıt oranına bölündükten sonra yukarı yuvarlanır. Basit rastgele örnekleme ile evren oranı tahmini içindir; hipotez, regresyon veya kolayda örnekleme için güç analizi değildir. Oran bilinmiyorsa %50 ihtiyatlı bir varsayımdır.',
        'Öneriler basit araştırma desenleri içindir. İlişki için iki kategorik değişkende kategorik, sıralı değişkenlerde sıralı, iki sayısal değişkende sayısal seçin. Kategorik tahminde ikili sonuç varsayılır. Farklı türde değişkenler, kovaryatlar, kümelenme ve karmaşık desenler kapsam dışıdır. Gerçek varsayımları uygun yöntem kaynaklarıyla kontrol edin.',
        'Ham (standartlaştırılmamış) alfa = k/(k−1) × [1 − madde varyansları toplamı / toplam puan varyansı]. Olumsuz ifadeli maddeleri yapıştırmadan önce ters kodlayın. Eksik hücreler kabul edilmez; eksik verileri analizden önce uygun şekilde ele alın. Alfa, geçerlilik veya boyutluluğu kanıtlamaz; evrensel eşik yoktur. İsim veya kimlik bilgisi yapıştırmayın. Hesaplamalar yerel yapılır; araç girdileri iletmez.'])
    titles += L(['Descriptive Statistics Calculator','Pearson Correlation Calculator',"Cohen’s d Calculator"],['Betimsel İstatistik Hesaplayıcı','Pearson Korelasyon Hesaplayıcı','Cohen d Hesaplayıcı'])
    descriptions += L(['Summarise numerical data with the mean, median, sample standard deviation, variance and range.','Calculate Pearson’s r from paired numerical observations.','Estimate the standardised mean difference for two independent groups using summary statistics.'],['Sayısal verilerin ortalama, medyan, örneklem standart sapması, varyans ve açıklığını hesaplayın.','Eşleştirilmiş sayısal gözlemlerden Pearson r katsayısını hesaplayın.','İki bağımsız grubun özet istatistiklerinden standartlaştırılmış ortalama farkını hesaplayın.'])
    notes += L([
        'Enter one numeric observation per line. The standard deviation and variance use the sample denominator n−1. At least two observations are required. The summary describes the supplied data; it does not test normality or statistical significance. Do not enter identifiers.',
        'Enter one pair of numerical observations per line. Pearson r measures linear association, ranges from −1 to +1 and is undefined when either variable has zero variance. Inspect outliers and a scatterplot before interpretation. Correlation does not establish causation; no significance test is performed.',
        'For independent groups, d = (M₁−M₂)/sₚ, where sₚ is the pooled sample standard deviation weighted by group degrees of freedom. Positive values indicate a higher mean in group 1. This is uncorrected Cohen d, not Hedges g, and is not suitable for paired observations. Interpret magnitude in context; no significance test is performed.'
    ],[
        'Her satıra bir sayısal gözlem girin. Standart sapma ve varyans için örneklem paydası n−1 kullanılır. En az iki gözlem gerekir. Özet girilen verileri betimler; normallik veya istatistiksel anlamlılık testi yapmaz. Kimlik bilgisi girmeyin.',
        'Her satıra bir sayısal gözlem çifti girin. Pearson r doğrusal ilişkiyi ölçer, −1 ile +1 arasındadır ve değişkenlerden birinin varyansı sıfırsa tanımsızdır. Yorumlamadan önce uç değerleri ve saçılım grafiğini inceleyin. Korelasyon nedensellik göstermez; anlamlılık testi yapılmaz.',
        'Bağımsız gruplar için d = (M₁−M₂)/sₚ; sₚ, grup serbestlik dereceleriyle ağırlıklandırılmış birleştirilmiş örneklem standart sapmasıdır. Pozitif değer grup 1 ortalamasının daha yüksek olduğunu gösterir. Bu, düzeltilmemiş Cohen d katsayısıdır; Hedges g değildir ve eşleştirilmiş gözlemlere uygun değildir. Büyüklüğü bağlam içinde yorumlayın; anlamlılık testi yapılmaz.'
    ])
    hub=L('Research Tools','Araştırma Araçları')
    hubdesc=L('Free online research and statistics tools for students and researchers.','Öğrenciler ve araştırmacılar için ücretsiz çevrimiçi araştırma ve istatistik araçları.')
    def field(label,control): return '<label>'+label+control+'</label>'
    def inp(id,val='',attr=''):return f'<input id="{id}" type="number" value="{val}" {attr}>'
    def sel(id,options):return f'<select id="{id}">'+''.join(f'<option value="{v}">{escape(label)}</option>' for v,label in options)+'</select>'
    # Put default 95% first.
    sf=field(L('Population size (optional)','Evren büyüklüğü (isteğe bağlı)'),inp('population','','min="1" step="1"'))+field(L('Confidence level','Güven düzeyi'),sel('confidence',[('1.959963984540054','95%'),('1.6448536269514722','90%'),('2.5758293035489004','99%')]))+field(L('Margin of error (%)','Hata payı (%)'),inp('margin',5,'min=".01" max="99.99" step="any" required'))+field(L('Expected proportion (%)','Beklenen oran (%)'),inp('proportion',50,'min=".01" max="99.99" step="any" required'))
    methods=[
        ('unsure',L('Not sure — 50% example','Emin değilim — örnek %50')),
        ('cold-email',L('Cold email — 10% example','Tanımadığınız kişilere e-posta — örnek %10')),
        ('warm-email',L('Email to known contacts — 40% example','Tanıdığınız kişilere e-posta — örnek %40')),
        ('direct-message',L('Direct social media message — 20% example','Doğrudan sosyal medya mesajı — örnek %20')),
        ('phone',L('Telephone invitation — 30% example','Telefonla davet — örnek %30')),
        ('postal',L('Postal invitation — 20% example','Postayla davet — örnek %20')),
        ('face',L('Face-to-face invitation — 70% example','Yüz yüze davet — örnek %70')),
        ('panel',L('Opt-in research panel — 60% example','Gönüllü araştırma paneli — örnek %60')),
        ('custom',L('Custom / mixed methods','Özel oran / karma yöntemler')),
    ]
    sf+=field(L('Invitation method (optional)','Davet yöntemi (isteğe bağlı)'),sel('invitation-method',methods))+field(L('Expected valid response rate (%) — editable','Beklenen geçerli yanıt oranı (%) — düzenlenebilir'),inp('response',50,'min=".01" max="100" step="any" required aria-describedby="brt-rate-help"'))
    sample_help='<p class="brt-small" id="brt-rate-help">'+L('Choose a method to load an illustrative planning assumption, or enter your own percentage. These are hypothetical examples, not measured industry averages. Use pilot data or relevant published evidence when available. The rate means the share of invitations expected to produce a usable completed response. For an open public survey link, the invitation denominator is generally unknown; use the required response target instead.','Bir yöntem seçerek örnek bir planlama varsayımı yükleyin veya kendi yüzdenizi girin. Bunlar varsayımsal örneklerdir; ölçülmüş sektör ortalamaları değildir. Varsa pilot araştırma verilerini veya ilgili bilimsel kaynakları kullanın. Oran, davet edilen kişilerden geçerli ve tamamlanmış yanıt vermesi beklenenlerin yüzdesidir. Herkese açık anket bağlantılarında davet edilen kişi sayısı genellikle bilinmez; bunun yerine gerekli yanıt sayısını hedefleyin.')+'</p>'
    tf=field(L('Research goal','Araştırma amacı'),sel('goal',[('compare',L('Compare groups','Grupları karşılaştır')),('relation',L('Assess association','İlişkiyi incele')),('predict',L('Predict an outcome','Sonucu tahmin et'))]))+field(L('Outcome / variable type','Sonuç / değişken türü'),sel('type',[('num',L('Quantitative','Sayısal')),('ord',L('Ordinal','Sıralı')),('cat',L('Categorical','Kategorik'))]))+field(L('Number of groups / conditions','Grup / koşul sayısı'),sel('groups',[('2','2'),('3',L('3 or more','3 veya daha fazla'))]))+field(L('Paired / repeated observations?','Eşleştirilmiş / tekrarlı gözlemler?'),sel('paired',[('no',L('No — independent','Hayır — bağımsız')),('yes',L('Yes — paired','Evet — eşleştirilmiş'))]))+field(L('Parametric assumptions reasonable?','Parametrik varsayımlar makul mü?'),sel('param',[('yes',L('Yes','Evet')),('no',L('No / unsure','Hayır / emin değilim'))]))
    af=field(L('Delimiter','Ayırıcı'),sel('delimiter',[(',',L('Comma (decimal point)','Virgül (ondalık nokta)')),(';',L('Semicolon','Noktalı virgül')),('tab',L('Tab (Excel paste)','Sekme (Excel yapıştırma)'))]))+'<label><input id="header" type="checkbox"> '+L('First row contains headers','İlk satır sütun başlıkları')+'</label>'
    ae=field(L('Data — one respondent per row, one item per column','Veri — her satır bir katılımcı, her sütun bir madde'),'<textarea id="data" required placeholder="1,2,3&#10;2,3,4&#10;3,4,5"></textarea>')+'<button type="button" id="example">'+L('Load example','Örnek veri yükle')+'</button>'
    def form(kind,fields,extra=''):
        return f'<section class="brt-panel"><form id="brt-calc" data-kind="{kind}"><div class="brt-fields">{fields}</div>{extra}<div class="brt-actions"><button type="submit">{L("Find a test","Test öner") if kind=="test" else L("Calculate","Hesapla")}</button><button type="button" id="copy-result">{L("Copy result","Sonucu kopyala")}</button></div></form><div class="brt-result" id="brt-result" aria-live="polite">{L("Your result will appear here.","Sonucunuz burada görünecek.")}</div></section>'
    cards=''.join(f'<a class="brt-card" href="{prefix}/tools/{slug}/"><span class="brt-small">0{i+1} / {L("FREE","ÜCRETSİZ")}</span><h2>{titles[i]}</h2><p>{descriptions[i]}</p><strong>{L("Open tool","Aracı aç")} →</strong></a>' for i,slug in enumerate(slugs))
    hubbody='<p>'+L('Practical, free tools for research design and quantitative analysis. No account needed.','Araştırma tasarımı ve nicel analiz için pratik, ücretsiz araçlar. Üyelik gerekmez.')+'</p><div class="brt-grid">'+cards+'</div><p class="brt-small">'+L('Calculations run locally in your browser. These educational resources do not replace a full methodological review.','Hesaplamalar tarayıcınızda yapılır. Bu eğitim kaynakları kapsamlı yöntem değerlendirmesinin yerini tutmaz.')+'</p>'
    numeric_data=field(L('Numerical observations (one per line)','Sayısal gözlemler (her satıra bir değer)'),'<textarea id="data" required placeholder="1&#10;2&#10;3&#10;4&#10;5"></textarea>')+'<button type="button" id="example">'+L('Load example','Örnek veri yükle')+'</button>'
    paired_data=field(L('Delimiter','Ayırıcı'),sel('delimiter',[(',',L('Comma (decimal point)','Virgül (ondalık nokta)')),(';',L('Semicolon','Noktalı virgül')),('tab',L('Tab (Excel paste)','Sekme (Excel yapıştırma)'))]))+'<label><input id="header" type="checkbox"> '+L('First row contains headers','İlk satır sütun başlıkları')+'</label>'
    paired_extra=field(L('Numerical pairs — X, Y','Sayısal çiftler — X, Y'),'<textarea id="data" required placeholder="1,2&#10;2,4&#10;3,6"></textarea>')+'<button type="button" id="example">'+L('Load example','Örnek veri yükle')+'</button>'
    df=''
    for g,mean,sd,n in [(1,75,10,30),(2,70,10,30)]:
        df+=field(L(f'Group {g} mean',f'Grup {g} ortalaması'),inp(f'mean{g}',mean,'step="any" required'))
        df+=field(L(f'Group {g} sample SD',f'Grup {g} örneklem standart sapması'),inp(f'sd{g}',sd,'min="0" step="any" required'))
        df+=field(L(f'Group {g} sample size',f'Grup {g} örneklem büyüklüğü'),inp(f'n{g}',n,'min="2" step="1" required'))
    bodies=[form('sample',sf,sample_help),form('test',tf),form('alpha',af,ae),form('desc','',numeric_data),form('pearson',paired_data,paired_extra),form('cohen',df)]
    template=root/('tr/arastirma/index.html' if tr else 'research/index.html')
    original=template.read_text(encoding='utf-8')
    for idx,route in enumerate(routes):
        doc=BeautifulSoup(original,'html.parser')
        title=hub if idx==0 else titles[idx-1]
        desc=hubdesc if idx==0 else descriptions[idx-1]
        target=hosts[lang]+route
        doc.title.string=title+' | Dr Dr Burak Öçlü'
        for selector,value in [('meta[name="description"]',desc),('meta[property="og:title"]',title+' | Dr Dr Burak Öçlü'),('meta[property="og:description"]',desc),('meta[property="og:url"]',target),('meta[name="twitter:title"]',title+' | Dr Dr Burak Öçlü'),('meta[name="twitter:description"]',desc)]:
            for tag in doc.select(selector): tag['content']=value
        doc.select_one('link[rel=canonical]')['href']=target
        for tag in doc.select('link[hreflang]'):
            tag['href']=hosts['tr' if tag['hreflang']=='tr' else 'en']+route
        for tag in doc.select('.bo-lang-options a, .bo-footer a[hreflang]'):
            code=tag.get('hreflang')
            if code in hosts:tag['href']=hosts[code]+route+('?lang=en' if code=='en' else '')
        for tag in doc.select('script[type="application/ld+json"]'):tag.decompose()
        doc.select_one('h1').string=title
        heading=doc.select_one('.bo-page-title p')
        if heading:heading.string=desc
        content=doc.select_one('main article')
        content.clear()
        if idx==0:body=hubbody
        else:
            i=idx-1
            body=f'<p><a href="{prefix}/tools/">← {hub}</a></p>'+bodies[i]+f'<section class="brt-panel"><h2>{L("Method and limitations","Yöntem ve sınırlılıklar")}</h2><p>{notes[i]}</p><a href="{sources[i]}">{L("Methodological reference","Yöntem kaynağı")}</a></section>'
        content.append(BeautifulSoup('<div class="brt">'+body+'</div>','html.parser'))
        doc.head.append(doc.new_tag('link',rel='stylesheet',href='/assets/css/burak-research-tools.css'))
        doc.head.append(doc.new_tag('script',src='/assets/js/burak-research-tools.js',defer='defer'))
        # Research remains the active parent navigation item; no existing menu layout changes.
        out=root/(prefix+route).strip('/')/'index.html'
        assert not out.exists(),f'Existing tool page would be overwritten: {out}'
        out.parent.mkdir(parents=True,exist_ok=True)
        assert len(doc.select('h1'))==1 and doc.html['lang']==lang
        out.write_text(str(doc),encoding='utf-8')
    # Link from the existing home and research pages without altering menu width.
    for path in [root/('tr/index.html' if tr else 'index.html'),template]:
        text=path.read_text(encoding='utf-8')
        doc=BeautifulSoup(text,'html.parser')
        article=doc.select_one('main article')
        link=doc.new_tag('a',href=prefix+'/tools/',attrs={'class':'bo-action secondary'})
        link.string=L('Free Research Tools','Ücretsiz Araştırma Araçları')
        wrapper=doc.new_tag('div',attrs={'class':'bo-actions'})
        wrapper.append(link)
        article.insert(0 if path==template else len(article.contents),wrapper)
        path.write_text(str(doc),encoding='utf-8')
    # Replace Updates in the existing navigation, retaining the archived pages.
    for path in (root/'tr' if tr else root).rglob('index.html'):
        if not tr and path.is_relative_to(root/'tr'):continue
        text=path.read_text(encoding='utf-8')
        if 'bo-footer-inner' not in text:continue
        doc=BeautifulSoup(text,'html.parser')
        nav=doc.select_one('#bo-navigation')
        if not nav:continue
        old=nav.select_one('a[href="/tr/guncellemeler/"]' if tr else 'a[href="/updates/"]')
        if not old:continue
        old['href']=prefix+'/tools/'
        old.string=L('Tools','Araçlar')
        old.attrs.pop('aria-current',None)
        current=path.relative_to(root).as_posix()
        if current.startswith(('tr/' if tr else '')+'tools/'):
            for a in nav.select('[aria-current]'):a.attrs.pop('aria-current',None)
            old['aria-current']='page'
        path.write_text(str(doc),encoding='utf-8')


for lang in hosts:render(lang)
ns='http://www.sitemaps.org/schemas/sitemap/0.9'
xh='http://www.w3.org/1999/xhtml'
ET.register_namespace('',ns);ET.register_namespace('xhtml',xh)
for lang,files in [('en',[root/'sitemap.xml']),('tr',[root/'tr/sitemap.xml',root/'tr/sitemap-full.xml'])]:
    for path in files:
        tree=ET.parse(path)
        existing={el.findtext('{'+ns+'}loc') for el in tree.getroot()}
        for route in routes:
            loc=hosts[lang]+route
            if loc in existing:continue
            entry=ET.SubElement(tree.getroot(),'{'+ns+'}url')
            ET.SubElement(entry,'{'+ns+'}loc').text=loc
            for code in ('en','tr','x-default'):
                ET.SubElement(entry,'{'+xh+'}link',rel='alternate',hreflang=code,href=hosts['tr' if code=='tr' else 'en']+route)
        tree.write(path,encoding='utf-8',xml_declaration=True)
print('Built fourteen bilingual research-tool pages and updated both sitemaps.')
