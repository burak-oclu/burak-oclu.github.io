"""Add bilingual browser-only research tools after the ordinary bilingual build."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
import sys
import shutil
import hashlib

root = Path(sys.argv[1])
hosts = {'en':'https://www.burak.ie','tr':'https://www.burak.name.tr'}
slugs = ['sample-size','statistical-test','cronbach-alpha','descriptive-statistics','pearson-correlation','cohens-d']
sources = ['https://ask.ifas.ufl.edu/publication/PD006','https://stats.oarc.ucla.edu/other/mult-pkg/whatstat/','https://library.virginia.edu/data/articles/using-and-interpreting-cronbachs-alpha']
sources += ['https://www.itl.nist.gov/div898/handbook/','https://www.itl.nist.gov/div898/handbook/','https://doi.org/10.3389/fpsyg.2013.00863']
LIFE_DATA = [["net-salary","Ireland Net Salary Calculator 2026","2026 Türkiye Net Maaş Hesaplayıcı","Estimate annual and monthly take-home pay with PAYE, USC, PRSI and pension contributions.","Brüt maaştan SGK, işsizlik, kümülatif gelir vergisi ve damga vergisi kesintilerini ay ay hesaplayın."],["mortgage","Mortgage Calculator","Konut Kredisi Hesaplayıcı","Estimate repayment, remaining balance and interest saved with overpayments.","Aylık kredi faiziyle taksit, toplam faiz, kalan borç ve erken ödeme senaryosu."],["ev-charging","EV Charging Calculator","Elektrikli Araç Şarj Hesaplayıcı","Estimate grid energy, charging time and day/night tariff cost.","Batarya, şarj kayıpları, gece/gündüz tarifesi ve şarj süresini hesaplayın."],["deposit-interest","Deposit Interest Calculator","Mevduat Faizi Hesaplayıcı","Estimate gross and net deposit returns, DIRT and inflation-adjusted purchasing power.","TL vadeli mevduatın stopaj sonrası getirisini ve enflasyona göre reel kazancını hesaplayın."],["electricity-cost","Electricity Cost Calculator","Elektrik Tüketimi ve Fatura Hesaplayıcı","Estimate appliance use and electricity bills from metered consumption and tariffs.","Cihaz tüketimi, gündüz/gece birim fiyatı, sabit bedel ve vergilerle fatura tahmini."],["rent-vs-buy","Rent vs Buy Calculator","Kira mı Ev Almak mı Hesaplayıcı","Compare projected wealth under renting and buying with explicit assumptions.","Kira artışı, kredi, aidat/bakım, ev değer artışı ve alternatif yatırım getirisiyle karşılaştırın."]]
LIFE_NOTES = [["2026 standard PAYE employee, Class A PRSI, steady annual earnings. Single or married one-income presets; adjust credits and rate band using your tax credit certificate. Pension reduces PAYE only; assumes deductible contributions within limits. PRSI uses 4.2% January–September and 4.35% October–December with weekly tapered credit. Excludes special USC rates, benefits in kind and other income. Estimate, not payroll.","2026 boyunca aynı brüt aylık ücret, tek işveren, tam ay çalışan standart 4/a işçi. SGK %14, işsizlik %1, aylık tavan 297.270 TL; brüt asgari ücret 33.030 TL. Asgari ücretin kümülatif gelir vergisi ve damga vergisi istisnası uygulanır. BES/engellilik/teşvik/ek ödeme dahil değildir. Bordro yuvarlaması farklı olabilir."],["Fixed nominal annual rate divided by 12, equal monthly payments, extra principal payments monthly. No fees or early repayment charges included; check your lender. Income limits are not an approval.","Sabit aylık nominal faiz, eşit taksit ve her ay ek anapara ödemesi. Dosya masrafı, sigorta ve erken ödeme tazminatı dahil değildir; bankanın teklifini ve BDDK kredi/değer sınırlarını kontrol edin."],["Grid energy = battery energy / efficiency. Time assumes constant effective AC power; real charging may slow down. Enter tariffs including taxes; no live tariffs.","Şebekeden çekilen enerji = bataryaya aktarılan enerji / verim. Sabit etkin AC şarj gücü varsayılır; gerçek şarj yavaşlayabilir. Vergiler dahil kendi tarifenizi girin; canlı tarife yoktur."],["Simple daily interest on a 365-day basis, or repeated periods with net interest reinvested at unchanged rates. Standard Irish DIRT 33%; exceptions and other tax liabilities excluded. Inflation assumption annual.","365 gün bazında basit faiz veya net faizin aynı oranla yeniden bağlandığı dönemler. 9 Temmuz 2025 sonrası açılan/yenilenen standart TL mevduat için 6 aya kadar %17,5; 1 yıla kadar %15; 1 yıldan uzun %10. Bankanızın vade sınıfını ve stopajını doğrulayın. Oran değişebilir; enflasyon yıllık varsayımdır."],["Enter actual unit rates, standing charge and tax from your bill. Unit rates and fixed charges must be before tax if you enter VAT separately. Appliance consumption is a separate estimate, not added to household usage.","Faturanızdaki gerçek kWh fiyatlarını ve sabit bedeli girin. KDV ayrı giriliyorsa birim fiyatlar ve sabit bedel vergisiz olmalı. Kademe ve dağıtım bedelini etkin birim fiyata dahil edin. Cihaz tüketimi ayrı tahmindir, toplam tüketime eklenmez."],["Scenario, not forecast: fixed mortgage rate, annual rent and home value growth, annual maintenance as a share of home value, investment return net of tax. Both start with equal cash; monthly housing cost differences are invested by the cheaper option. Buying includes purchase/sale costs; no rent deposit or tax reliefs. Negative investment growth is permitted.","Tahmin değil senaryo: sabit aylık kredi faizi, yıllık kira/konut değer artışı, konut değerine oranlı bakım/aidat ve vergi sonrası yatırım getirisi. Eşit başlangıç sermayesi; aylık konut gideri farkı daha ucuz seçenekte biriktirilir. Alım/satım masrafları dahil; depozito ve vergi teşvikleri hariç."]]
LIFE_SOURCES = [["https://www.revenue.ie/en/personal-tax-credits-reliefs-and-exemptions/tax-relief-charts/index.aspx?year=2026","https://gib.gov.tr/mevzuat/kanun/433/madde/6937"],["https://www.centralbank.ie/financial-system/financial-stability/macro-prudential-policy/mortgage-measures","https://www.bddk.org.tr/Mevzuat/Liste/56"],["https://www.seai.ie/","https://www.epdk.gov.tr/"],["https://www.revenue.ie/en/additional-incomes/dirt/what-dirt-rate-is-applicable.aspx","https://gib.gov.tr/mevzuat/kanun/433/bkk/1237"],["https://www.cru.ie/","https://www.epdk.gov.tr/"],["https://www.ccpc.ie/consumers/housing/","https://www.bddk.org.tr/Mevzuat/Liste/56"]]
LIFE_FIELDS = [[["gross","Annual gross salary (€)","Aylık brüt maaş (TL)",56000,50000,0,100000000],["pension","Annual deductible pension (€)","",0,0,0,100000000],["band","20% annual tax band (€)","",44000,0,0,100000000],["credits","Annual tax credits (€)","",4000,0,0,100000000]],[["price","Home price (€)","Konut fiyatı (TL)",285000,3000000,1,1000000000000],["deposit","Deposit (€)","Peşinat (TL)",60000,1500000,0,1000000000000],["rate","Annual nominal rate (%)","Aylık faiz (%)",3.5,2.5,0,100],["years","Term (years)","Vade (yıl)",30,10,1,40],["extra","Monthly extra payment (€)","Aylık ek ödeme (TL)",100,1000,0,1000000000000],["elapsed","Months already paid","Ödenmiş taksit sayısı",12,12,0,480]],[["capacity","Usable battery (kWh)","Kullanılabilir batarya (kWh)",64,64,1,300],["start","Current charge (%)","Mevcut şarj (%)",20,20,0,100],["target","Target charge (%)","Hedef şarj (%)",80,80,0,100],["power","Effective AC input power (kW)","Etkin AC giriş gücü (kW)",7.4,7.4,0.1,350],["eff","Charging efficiency (%)","Şarj verimi (%)",90,90,1,100],["day","Day price (€/kWh)","Gündüz fiyatı (TL/kWh)",0.35,4,0,1000],["night","Night price (€/kWh)","Gece fiyatı (TL/kWh)",0.15,2.5,0,1000],["nightshare","Energy charged at night (%)","Gece şarj edilen enerji (%)",100,100,0,100]],[["principal","Deposit (€)","Anapara (TL)",10000,500000,0,1000000000000],["rate","Annual gross interest (%)","Yıllık brüt faiz (%)",3,40,0,500],["days","Days per term","Vade (gün)",365,32,1,3650],["cycles","Number of identical terms","Aynı koşullarla vade sayısı",1,1,1,120],["tax","Withholding tax (%)","Stopaj (%)",33,17.5,0,100],["inflation","Annual inflation assumption (%)","Yıllık enflasyon varsayımı (%)",2,30,-99,500]],[["daykwh","Day / standard usage (kWh)","Gündüz / tek zamanlı tüketim (kWh)",250,180,0,10000000],["nightkwh","Night usage (kWh)","Gece tüketimi (kWh)",100,70,0,10000000],["day","Day unit rate before tax (€/kWh)","Gündüz vergisiz birim fiyat (TL/kWh)",0.3,2.5,0,1000],["night","Night unit rate before tax (€/kWh)","Gece vergisiz birim fiyat (TL/kWh)",0.15,1.8,0,1000],["days","Billing days","Fatura dönemi (gün)",30,30,1,366],["fixed","Daily fixed charge before tax (€)","Günlük sabit bedel (TL, vergisiz)",0.65,0,0,1000],["tax","VAT / effective tax (%)","KDV / etkin vergi (%)",9,10,0,100],["watts","Appliance power (W)","Cihaz gücü (W)",2000,2000,0,100000],["hours","Appliance hours per day","Cihaz günlük kullanım (saat)",2,2,0,24]],[["price","Home price (€)","Konut fiyatı (TL)",285000,3000000,1,1000000000000],["deposit","Deposit (€)","Peşinat (TL)",60000,1500000,0,1000000000000],["rate","Annual mortgage rate (%)","Aylık kredi faizi (%)",3.5,2.5,0,100],["term","Mortgage term (years)","Kredi vadesi (yıl)",30,10,1,40],["rent","Monthly rent (€)","Aylık kira (TL)",1400,20000,0,1000000000000],["years","Comparison years","Karşılaştırma yılı",10,10,1,40],["rentgrowth","Annual rent growth (%)","Yıllık kira artışı (%)",3,25,-99,500],["homegrowth","Annual home appreciation (%)","Yıllık konut değer artışı (%)",3,25,-99,500],["maintenance","Annual ownership costs (% of home value)","Yıllık bakım/aidat/vergi (konut değerinin %'si)",1,1,0,100],["invest","Annual net investment return (%)","Yıllık net yatırım getirisi (%)",4,25,-99,500],["buycost","Purchase costs (% of price)","Alım masrafı (% fiyat)",2,4,0,100],["sellcost","Selling costs (%)","Satış masrafı (%)",2,2,0,100]]]
research_count = len(slugs)
slugs += [x[0] for x in LIFE_DATA]
routes = ['/tools/'] + ['/tools/'+s+'/' for s in slugs]
for name in ('js','css'):
    dest=root/'assets'/name/('burak-research-tools.'+name)
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(Path('scripts')/('research_tools.'+name),dest)

shutil.copyfile(Path('scripts/everyday_tools.js'),root/'assets/js/burak-everyday-tools.js')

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
    titles += [x[2 if tr else 1] for x in LIFE_DATA]
    descriptions += [x[4 if tr else 3] for x in LIFE_DATA]
    notes += [x[1 if tr else 0]+' '+L('Illustrative inputs, not live offers. Reviewed 13 December 2026.','Örnek girdiler canlı teklif değildir. Kontrol tarihi: 13 Aralık 2026.') for x in LIFE_NOTES]
    local_sources = sources + [x[1 if tr else 0] for x in LIFE_SOURCES]
    hub=L('Free Online Tools','Ücretsiz Online Araçlar')
    hubdesc=L('Free research and everyday calculators for Ireland.','Türkiye için ücretsiz araştırma ve günlük yaşam hesaplayıcıları.')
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
    cards=[f'<a class="brt-card" href="{prefix}/tools/{slug}/"><span class="brt-small">{i+1:02d} / {L("FREE","ÜCRETSİZ")}</span><h2>{titles[i]}</h2><p>{descriptions[i]}</p><strong>{L("Open tool","Aracı aç")} →</strong></a>' for i,slug in enumerate(slugs)]
    hubbody='<h2>'+L('Research Tools','Araştırma Araçları')+'</h2><div class="brt-grid">'+''.join(cards[:research_count])+'</div><h2>'+L('Everyday Tools — Ireland','Günlük Yaşam Araçları — Türkiye')+'</h2><div class="brt-grid">'+''.join(cards[research_count:])+'</div><p class="brt-small">'+L('Free, no account needed. Research and household calculators run locally; energy comparison uses an external data source. Financial results are estimates.','Ücretsiz, üyelik gerekmez. Hesaplamalar tarayıcıda yapılır; finansal sonuçlar tahminidir.')+'</p>'
    numeric_data=field(L('Numerical observations (one per line)','Sayısal gözlemler (her satıra bir değer)'),'<textarea id="data" required placeholder="1&#10;2&#10;3&#10;4&#10;5"></textarea>')+'<button type="button" id="example">'+L('Load example','Örnek veri yükle')+'</button>'
    paired_data=field(L('Delimiter','Ayırıcı'),sel('delimiter',[(',',L('Comma (decimal point)','Virgül (ondalık nokta)')),(';',L('Semicolon','Noktalı virgül')),('tab',L('Tab (Excel paste)','Sekme (Excel yapıştırma)'))]))+'<label><input id="header" type="checkbox"> '+L('First row contains headers','İlk satır sütun başlıkları')+'</label>'
    paired_extra=field(L('Numerical pairs — X, Y','Sayısal çiftler — X, Y'),'<textarea id="data" required placeholder="1,2&#10;2,4&#10;3,6"></textarea>')+'<button type="button" id="example">'+L('Load example','Örnek veri yükle')+'</button>'
    df=''
    for g,mean,sd,n in [(1,75,10,30),(2,70,10,30)]:
        df+=field(L(f'Group {g} mean',f'Grup {g} ortalaması'),inp(f'mean{g}',mean,'step="any" required'))
        df+=field(L(f'Group {g} sample SD',f'Grup {g} örneklem standart sapması'),inp(f'sd{g}',sd,'min="0" step="any" required'))
        df+=field(L(f'Group {g} sample size',f'Grup {g} örneklem büyüklüğü'),inp(f'n{g}',n,'min="2" step="1" required'))
    bodies=[form('sample',sf,sample_help),form('test',tf),form('alpha',af,ae),form('desc','',numeric_data),form('pearson',paired_data,paired_extra),form('cohen',df)]
    for i,entries in enumerate(LIFE_FIELDS):
        life=''
        if i==0 and not tr:
            life+=field('Tax status preset',sel('status',[('single','Single'),('married','Married / one income'),('custom','Custom tax certificate')]))
        for key,en,tu,ev,tv,lo,high in entries:
            if tr and not tu: continue
            life+=field(tu if tr else en,inp(key,tv if tr else ev,f'min="{lo}" max="{high}" step="any" required'))
        if i==3 and tr:
            life+=field('Mevduat vade sınıfı',sel('taxclass',[('17.5','6 aya kadar'),('15','6 ay – 1 yıl'),('10','1 yıldan uzun'),('custom','Özel stopaj oranı')]))
        bodies.append(form('life-'+LIFE_DATA[i][0],life))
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
            body=f'<p><a href="{prefix}/tools/">← {hub}</a></p>'+bodies[i]+f'<section class="brt-panel"><h2>{L("Method and limitations","Yöntem ve sınırlılıklar")}</h2><p>{notes[i]}</p><a href="{local_sources[i]}">{L("Methodological reference","Yöntem kaynağı")}</a></section>'
        content.append(BeautifulSoup('<div class="brt">'+body+'</div>','html.parser'))
        doc.head.append(doc.new_tag('link',rel='stylesheet',href='/assets/css/burak-research-tools.css'))
        if idx==0 or idx<=research_count:
            doc.head.append(doc.new_tag('script',src='/assets/js/burak-research-tools.js',defer='defer'))
        else:
            doc.head.append(doc.new_tag('script',src='/assets/js/burak-everyday-tools.js',defer='defer'))
            if slugs[idx-1]=='net-salary':
                extra_sources = [('SGK','https://www.sgk.gov.tr/Content/Post/2e0c9e1a-2cfe-4456-af10-49d3de0c58ba/Prime-Esas-Kazanc-Miktarlari-2026-01-14-10-35-39'),('Asgari ücret','https://www.csgb.gov.tr/poco-pages/asgari-ucret')] if tr else [('USC','https://www.revenue.ie/en/jobs-and-pensions/usc/standard-rates-thresholds.aspx'),('PRSI','https://www.gov.ie/en/department-of-social-protection/publications/prsi-pay-related-social-insurance/')]
                for label,url in extra_sources:
                    a=doc.new_tag('a',href=url)
                    a.string=label
                    p=doc.new_tag('p')
                    p.append(a)
                    content.append(p)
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

# Ireland-only comparison, separate from the localized calculator pairs.
energy_route='/tools/energy-supplier-finder/'
energy_title='Ireland Energy Supplier Finder'
energy_desc='Compare estimated electricity, gas and dual fuel prices using your annual consumption and meter type.'
hub_path=root/'tools/index.html'
hub_doc=BeautifulSoup(hub_path.read_text(encoding='utf-8'),'html.parser')
hub_doc.select('.brt-grid')[-1].append(BeautifulSoup('<a class="brt-card" href="'+energy_route+'"><span class="brt-small">13 / FREE</span><h2>'+energy_title+'</h2><p>'+energy_desc+'</p><strong>Compare tariffs →</strong></a>','html.parser'))
hub_path.write_text(str(hub_doc),encoding='utf-8')
doc=BeautifulSoup((root/'tools/electricity-cost/index.html').read_text(encoding='utf-8'),'html.parser')
target=hosts['en']+energy_route
doc.title.string=energy_title+' | Dr Dr Burak Öçlü'
for selector,value in [('meta[name="description"]',energy_desc),('meta[property="og:title"]',energy_title),('meta[property="og:description"]',energy_desc),('meta[property="og:url"]',target),('meta[name="twitter:title"]',energy_title),('meta[name="twitter:description"]',energy_desc)]:
    for tag in doc.select(selector):tag['content']=value
doc.select_one('link[rel=canonical]')['href']=target
for tag in doc.select('link[hreflang]'):
    if tag['hreflang']=='tr':tag.decompose()
    else:tag['href']=target
for tag in doc.select('.bo-lang-options a, .bo-footer a[hreflang]'):
    if tag.get('hreflang')=='tr':tag['href']=hosts['tr']+'/tools/'
    elif tag.get('hreflang')=='en':tag['href']=target+'?lang=en'
doc.select_one('h1').string=energy_title
heading=doc.select_one('.bo-page-title p')
if heading:heading.string=energy_desc
article=doc.select_one('main article')
article.clear()
article.append(BeautifulSoup("""<div class="brt">
<p><a href="/tools/">← Free Online Tools</a></p>
<p>Find an estimated annual cost based on your own consumption in the Republic of Ireland. Enter annual usage from your bill, not a single month's usage. No account, MPRN, address or bill upload is needed.</p>
<section class="brt-panel"><form id="energy-form"><div class="brt-fields">
<label>Fuel<select id="fuel"><option value="electricity">Electricity</option><option value="gas">Gas</option><option value="dual">Electricity and gas</option></select></label>
<label>Meter type<select id="meter"><option value="24h">24-hour</option><option value="day_night">Day/night</option><option value="smart">Smart meter</option></select></label>
<label>Standing charge region<select id="region"><option value="urban">Urban</option><option value="rural">Rural</option></select></label>
<label>Annual electricity (kWh)<input id="electricity" type="number" min="0" max="100000" value="4200" required></label>
<label>Annual gas (kWh)<input id="gas" type="number" min="0" max="100000" value="11000" required></label>
<label>Night usage (%)<input id="night-share" type="number" min="0" max="100" step="any" value="30" required></label>
<label>Peak usage (17:00–19:00, %)<input id="peak-share" type="number" min="0" max="100" step="any" value="10" required></label>
<label>Weekend usage (%)<input id="weekend-share" type="number" min="0" max="100" step="any" value="28.6" required></label>
<label>Electric vehicle owner?<select id="profile"><option value="standard">No</option><option value="ev">Yes — include EV plans</option></select></label>
<label>Payment<select id="payment"><option value="direct_debit">Direct debit</option><option value="other">Other</option><option value="payg">Pay as you go</option></select></label>
<label>Current annual cost including tax (€), optional<input id="current" type="number" min="0" step="any" placeholder="e.g. 1800"></label>
<label>Results<select id="one"><option value="true">Cheapest per supplier</option><option value="false">All available plans (up to 100)</option></select></label>
</div><p class="brt-small">Usage and preferences are sent to the third-party Alva Compare API when you click Compare. No personal identifiers are requested. Your IP address may be visible to the API provider. <a href="https://www.alvacompare.com/privacy">Data provider privacy notice</a>.</p><div class="brt-actions"><button type="submit">Compare energy plans</button><button type="button" id="energy-print" disabled>Print / Save as PDF</button></div><p class="brt-small" id="energy-print-status" role="status">Compare plans to enable printing.</p></form><div id="energy-results" class="brt-result" aria-live="polite">Enter your usage and compare.</div></section>
<section class="brt-panel"><h2>About these comparisons</h2><p>Tariff data and estimates: <a href="https://www.alvacompare.com/">Alva Compare (alvacompare.com)</a>. Published supplier rates are refreshed by the data provider; this site does not independently verify every tariff. First-year estimates include discounts and cashback where applicable; ongoing costs may differ. Check the supplier's terms, eligibility and exit fees before switching. Smart-meter usage shares are estimates; exact time-of-use billing may differ.</p><p>This is an independent informational tool, not a CRU-accredited comparison website or switching service. Coverage may be incomplete. For accredited alternatives see <a href="https://www.cru.ie/en-ie/consumer-information/switch-supplier/price-comparison-websites/">CRU's list</a> or <a href="https://www.alvacompare.com/energy/compare">Alva Compare</a>.</p></section></div>""",'html.parser'))
for tag in doc.select('script[src="/assets/js/burak-everyday-tools.js"]'):tag.decompose()
# Fingerprinted assets prevent browsers/CDNs from retaining older comparison code.
for source,folder,stem in [('energy_finder.js','js','burak-energy-finder'),('research_tools.css','css','burak-research-tools')]:
    raw=(Path('scripts')/source).read_bytes()
    version=hashlib.sha256(raw).hexdigest()[:12]
    name=stem+'.'+version+'.'+folder
    (root/'assets'/folder/name).write_bytes(raw)
    url='/assets/'+folder+'/'+name
    if folder=='js':
        doc.head.append(doc.new_tag('script',src=url,defer='defer'))
    else:
        for tag in doc.select('link[href="/assets/css/burak-research-tools.css"]'):
            tag['href']=url
out=root/energy_route.strip('/')/'index.html'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(str(doc),encoding='utf-8')
shutil.copyfile(Path('scripts/energy_finder.js'),root/'assets/js/burak-energy-finder.js')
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
        if lang=='en':
            entry=ET.SubElement(tree.getroot(),'{'+ns+'}url')
            ET.SubElement(entry,'{'+ns+'}loc').text=hosts['en']+energy_route
        tree.write(path,encoding='utf-8',xml_declaration=True)
print('Built twenty-six bilingual tool pages and one Ireland-only energy finder and updated both sitemaps.')
