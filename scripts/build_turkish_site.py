"""Produce Turkish pages from the same built English pages, preserving HTML structure and links."""
from pathlib import Path
import re
import hashlib
import json
import sys
from bs4 import BeautifulSoup, NavigableString, Comment
from article_readability import apply_article_readability
from academic_routes import TR_ROUTES, turkish_route, turkish_target
from html import escape
from urllib.parse import urlsplit

root = Path(sys.argv[1])
routes = ('/insights/new-year-attention/', '/insights/permanent-sales/', '/insights/ai-spend-your-money/', '/insights/personal-data-receipt/', '/insights/marketing-and-infinite-scroll/', '/insights/unused-christmas-gift-cards/', '/insights/pay-it-forward/','/insights/premium-brand-authenticity/', '/', '/research/', '/publications/', '/teaching/', '/projects/', '/cv/', '/updates/', '/contact/', '/media/', '/insights/', '/media-kit/', '/insights/video-meeting-fatigue/', '/insights/hybrid-working/', '/insights/impulse-buying/', '/insights/social-media-purchasing/', '/insights/digital-fatigue-at-work/', '/insights/online-discounts/', '/insights/supermarket-shopping-paths/', '/insights/black-friday-consumer-value/', '/insights/ai-christmas-shopping/', '/insights/january-consumer-behaviour/', '/insights/christmas-instalment-shopping/', '/insights/christmas-delivery-scam-messages/', '/insights/why-we-advertise-spotify-for-free/', '/insights/free-returns-and-consumer-behaviour/', '/insights/is-zoom-fatigue-still-a-thing/', '/insights/subscription-cancellation/', '/insights/after-hours-work-messages/', '/insights/buy-now-pay-later-consumer-behaviour/', '/insights/discount-psychology-reference-prices/')
assert set(TR_ROUTES) == set(routes), 'Every bilingual page needs an explicit Turkish URL'
assert len(set(TR_ROUTES.values())) == len(routes), 'Duplicate Turkish URLs'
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
  "/insights/new-year-attention/": ["Who Will Get Your Attention in 2027? | Burak Öçlü","2027’de dikkatinizi kime vereceksiniz? | Burak Öçlü","Technology can save us time. As we enter 2027, how much of that time do we actually get back?","Teknoloji bize zaman kazandırabiliyor. Peki 2027’ye girerken kazandığımız bu zamanın ne kadarını kendimize ayırabiliyoruz?"],
  "/insights/permanent-sales/": ["If Everything Is Always on Sale, What Is the Real Price? | Burak Öçlü","Her Gün İndirim Varsa, Gerçek Fiyat Nedir? | Burak Öçlü","How repeated discounts can change the price we expect to pay, and why that matters for retailers and shoppers.","Tekrarlanan indirimler bir ürüne ödemeyi beklediğimiz fiyatı nasıl değiştirir?"],
  "/insights/unused-christmas-gift-cards/": ["The Christmas Gift You Keep Saving for Later | Burak Öçlü","Bir türlü harcamaya kıyamadığımız hediye kartları | Burak Öçlü","Why might a €50 bookshop voucher stay in a drawer while you pay for books with your own money?","Kitap parasını kendi cebinizden öderken 1.500 TL’lik hediye kartınız neden hâlâ çekmecede duruyor?"],
  "/insights/marketing-and-infinite-scroll/": ["When Does Good Marketing Become Bad Design? | Burak Öçlü","İyi pazarlama ne zaman kötü tasarıma dönüşür? | Burak Öçlü","A longer visit looks good in a marketing report. Would the person who stayed agree?","Bir uygulamada daha uzun vakit geçirmek pazarlama raporunda iyi görünüyor. Peki kullanıcı da öyle mi düşünüyor?"],
  "/insights/ai-spend-your-money/": ["Would You Let AI Spend Your Money? | Burak Öçlü","Yapay Zekânın Paranızı Harcamasına İzin Verir miydiniz? | Burak Öçlü","We increasingly ask AI what to buy. Are we ready to let it do the shopping for us?","Ne satın alacağımızı giderek daha fazla yapay zekâya soruyoruz. Peki, alışverişi tamamen ona bırakmaya hazır mıyız?"],
  "/insights/personal-data-receipt/": ["If My Personal Data Is a Form of Payment, Where Is My Receipt? | Burak Öçlü","Kişisel verilerim bir ödeme aracıysa fişim nerede? | Burak Öçlü","Two people open free accounts. An advertiser values one audience more than the other. Has anyone paid a higher price?","İki kişi ücretsiz hesap açıyor. Reklamveren birine ulaşmak için daha fazla ödemeye hazır. Peki hangisi daha pahalıya üye oldu?"],
  "/insights/pay-it-forward/": ["The person who breaks the chain | Burak Öçlü", "İyilik zincirini kıran kişi | Burak Öçlü", "Someone has paid for your coffee. Would you feel free to walk away if the barista could see your choice?", "Birisi kahvenizi ısmarladı. Barista seçiminizi görebilseydi sıradaki kişi için ödeme yapmadan rahatça çıkabilir miydiniz?"],
  "/insights/premium-brand-authenticity/": ["Could human effort become a new form of luxury in the age of AI? | Burak Öçlü","Yapay zekâ çağında insan emeği yeni bir lüks hâline gelebilir mi? | Burak Öçlü","A Volvo customer's reflection on AI-generated holiday advertising, perceived authenticity and the expectations we have of premium brands.","Volvo'nun Noel mesajından hareketle yapay zekâ kullanımı, marka özgünlüğü ve premium marka algısı üzerine bir tüketici değerlendirmesi."],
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
SEO.update({
  "/insights/christmas-instalment-shopping/": [
    "Would You Still Buy It If You Had to Pay Today? | Burak Öçlü",
    "Parasının Tamamını Bugün Ödemek Zorunda Olsaydınız Yine Alır mıydınız? | Burak Öçlü",
    "How instalment payments change the way consumers perceive prices and make Christmas shopping decisions.",
    "Taksitli alışverişin fiyat algımızı ve yılbaşı dönemindeki satın alma kararlarımızı nasıl değiştirdiği."
  ],
  "/insights/christmas-delivery-scam-messages/": [
    "Why Are We More Vulnerable to Scam Messages at Christmas? | Burak Öçlü",
    "Kargo Beklerken Neden Dolandırıcılığa Daha Açık Olabiliriz? | Burak Öçlü",
    "How time pressure and divided attention may affect our response to fraudulent delivery messages during the festive season.",
    "Zaman baskısı ve bölünen dikkatin sahte kargo mesajlarına verdiğimiz tepkiler üzerindeki etkisi."
  ]
})
SEO.update({"/insights/why-we-advertise-spotify-for-free/": ["Why Do We Advertise Spotify for Free? | Burak Öçlü","Spotify'ın Reklamını Neden Ücretsiz Yapıyoruz? | Burak Öçlü","How Spotify Wrapped 2026 turns personal data, consumer identity and social sharing into a powerful digital marketing campaign.","Spotify Wrapped 2026 üzerinden tüketici kimliğini, kişisel verilerin pazarlamadaki rolünü ve gönüllü marka tanıtımını inceliyoruz."]})
SEO.update({
  "/insights/free-returns-and-consumer-behaviour/": [
    "Why Free Returns Make Us Buy More | Burak Öçlü",
    "Ücretsiz İade Neden Daha Fazla Alışveriş Yapmamıza Yol Açıyor? | Burak Öçlü",
    "How generous return policies influence online purchasing decisions and the environmental cost of clothing returns.",
    "Ücretsiz iadenin internetten satın alma kararlarımıza etkisi ve giyim ürünlerinin iadesinin çevresel sonuçları."
  ],
  "/insights/is-zoom-fatigue-still-a-thing/": [
    "Is Zoom Fatigue Still a Thing? | Burak Öçlü",
    "Zoom Yorgunluğu Hâlâ Var mı? | Burak Öçlü",
    "What recent research tells us about videoconferencing fatigue, camera use and the design of online meetings.",
    "Video konferans yorgunluğu, kamera kullanımı ve çevrim içi toplantıların düzenlenmesine ilişkin güncel araştırmalar."
  ]
})
SEO.update({
  "/insights/subscription-cancellation/": [
    "Why Is Cancelling a Subscription Harder Than Joining? | Burak Öçlü",
    "Abone Olmak Bir Dakika, İptal Etmek Neden Bu Kadar Zor? | Burak Öçlü",
    "How deceptive digital design influences subscription decisions, customer retention and the EU’s proposed Digital Fairness Act.",
    "Dijital tasarımın abonelik kararları, müşteri sadakati ve Avrupa Birliği'nin yeni dijital adalet düzenlemesi teklifi üzerindeki etkisi."
  ],
  "/insights/after-hours-work-messages/": [
    "When the Working Day Ends, Why Are We Still Working? | Burak Öçlü",
    "Mesai Bitiyor, Peki İş Neden Bitmiyor? | Burak Öçlü",
    "Research on workplace telepressure, after-hours messages, employee expectations and the right to disconnect.",
    "Mesai dışında iş mesajlarına cevap verme baskısı, kurum kültürü ve işle bağlantıyı kesebilme üzerine araştırmalar."
  ]
})
SEO.update({
  "/insights/buy-now-pay-later-consumer-behaviour/": [
    "Buy now, pay later: When the payment becomes part of the purchase decision | Burak Öçlü",
    "Taksitli alışveriş satın alma kararlarımızı nasıl etkiliyor? | Burak Öçlü",
    "How the presentation of instalments influences perceived prices, product choices and consumer behaviour at checkout.",
    "Ödeme ekranında taksitlerin sunuluş biçimi, fiyat algımızı ve alışveriş tercihlerimizi nasıl etkiliyor?"
  ],
  "/insights/discount-psychology-reference-prices/": [
    "What does a 50% discount actually tell us? | Burak Öçlü",
    "Yüzde 50 indirim gerçekten avantajlı bir alışveriş yaptığımız anlamına mı geliyor? | Burak Öçlü",
    "Why reference prices and personalised promotions can influence perceived value, even when the final price is not the best offer.",
    "Referans fiyatlar ve kişiye özel kampanyalar, ödediğimiz tutarı ve avantaj algımızı nasıl farklılaştırıyor?"
  ]
})
assert set(SEO) == set(routes), "Every bilingual page must have metadata"
PERSON_ID = en_host + '/#person'
PERSON_NAME = 'Burak Öçlü'
INSTITUTION = 'https://www.tudublin.ie/explore/faculties-and-schools/business/marketing-and-entrepreneurship/people/dr-burak-oclu.php'
RELATED = {
    '/insights/new-year-attention/': ('/research/#fatigue', '/insights/marketing-and-infinite-scroll/', '/insights/after-hours-work-messages/'),
    '/insights/permanent-sales/': ('/research/#behaviour', '/insights/discount-psychology-reference-prices/', '/insights/black-friday-consumer-value/'),
    '/insights/unused-christmas-gift-cards/': ('/research/#behaviour', '/insights/personal-data-receipt/', '/insights/marketing-and-infinite-scroll/'),
    '/insights/marketing-and-infinite-scroll/': ('/research/#marketing', '/insights/unused-christmas-gift-cards/', '/insights/personal-data-receipt/'),
    '/insights/ai-spend-your-money/': ('/research/#marketing', '/insights/ai-christmas-shopping/', '/insights/personal-data-receipt/'),
    '/insights/personal-data-receipt/': ('/research/#marketing', '/insights/marketing-and-infinite-scroll/', '/insights/unused-christmas-gift-cards/'),
    '/insights/pay-it-forward/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/buy-now-pay-later-consumer-behaviour/'),
    '/insights/premium-brand-authenticity/': ('/research/#marketing', '/insights/why-we-advertise-spotify-for-free/', '/insights/ai-christmas-shopping/'),
    '/insights/buy-now-pay-later-consumer-behaviour/': ('/research/#behaviour', '/insights/christmas-instalment-shopping/', '/insights/free-returns-and-consumer-behaviour/'),
    '/insights/discount-psychology-reference-prices/': ('/research/#behaviour', '/insights/black-friday-consumer-value/', '/insights/online-discounts/'),
    '/insights/subscription-cancellation/': ('/research/#marketing', '/insights/online-discounts/', '/insights/free-returns-and-consumer-behaviour/'),
    '/insights/after-hours-work-messages/': ('/research/#fatigue', '/insights/digital-fatigue-at-work/', '/insights/hybrid-working/'),
    '/insights/free-returns-and-consumer-behaviour/': ('/research/#behaviour', '/insights/christmas-instalment-shopping/', '/insights/online-discounts/'),
    '/insights/is-zoom-fatigue-still-a-thing/': ('/research/#fatigue', '/insights/video-meeting-fatigue/', '/insights/digital-fatigue-at-work/'),
    '/insights/why-we-advertise-spotify-for-free/': ('/research/#marketing', '/insights/social-media-purchasing/', '/insights/ai-christmas-shopping/'),
    '/insights/christmas-instalment-shopping/': ('/research/#behaviour', '/insights/free-returns-and-consumer-behaviour/', '/insights/online-discounts/', '/insights/christmas-delivery-scam-messages/'),
    '/insights/christmas-delivery-scam-messages/': ('/research/#marketing', '/insights/social-media-purchasing/', '/insights/christmas-instalment-shopping/'),
    '/insights/ai-christmas-shopping/': ('/research/#marketing', '/insights/social-media-purchasing/', '/insights/january-consumer-behaviour/'),
    '/insights/january-consumer-behaviour/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/ai-christmas-shopping/'),
    '/insights/supermarket-shopping-paths/': ('/research/#behaviour', '/insights/impulse-buying/', '/insights/black-friday-consumer-value/'),
    '/insights/black-friday-consumer-value/': ('/research/#behaviour', '/insights/online-discounts/', '/insights/supermarket-shopping-paths/'),
    '/insights/video-meeting-fatigue/': ('/research/#fatigue', '/insights/is-zoom-fatigue-still-a-thing/', '/insights/digital-fatigue-at-work/', '/insights/hybrid-working/'),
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

# Each article may opt in to a pair of small local cover assets. JPEG is
# used for social crawlers; modern browsers select WebP without downloading both.
COVERS = {
    '/insights/new-year-attention/': {'en': ('new-year-attention-en', 'An analogue clock near midnight beside a phone with its screen off'), 'tr': ('new-year-attention-tr', 'Gece yarısına yaklaşan bir saat ve ekranı kapalı bir telefon')},
    '/insights/buy-now-pay-later-consumer-behaviour/': {
        'en': ('buy-now-pay-later-consumer-behaviour-en', 'Headphones, payment cards and four emerald tokens illustrating instalment payments.'),
        'tr': ('buy-now-pay-later-consumer-behaviour-tr', 'Taksitli ödemeyi anlatan kulaklık, ödeme kartları ve dört zümrüt renkli jeton.'),
    },
    '/insights/discount-psychology-reference-prices/': {
        'en': ('discount-psychology-reference-prices-en', 'Headphones with two blank price tags illustrating discount psychology.'),
        'tr': ('discount-psychology-reference-prices-tr', 'İndirim psikolojisini anlatan iki boş fiyat etiketinin yanındaki kulaklık.'),
    },
    '/insights/permanent-sales/': {'en': ('permanent-sales-en', 'Stacked retail price tags on a dark counter'), 'tr': ('permanent-sales-tr', 'Koyu renkli bir tezgâhta üst üste duran fiyat etiketleri')},
    '/insights/unused-christmas-gift-cards/': {'en': ('unused-christmas-gift-cards-en', 'A green gift card in a drawer with a Christmas ribbon'), 'tr': ('unused-christmas-gift-cards-tr', 'Çekmecede kırmızı kurdelenin yanında yeşil bir hediye kartı')},
    '/insights/marketing-and-infinite-scroll/': {'en': ('marketing-and-infinite-scroll-en', 'A ribbon of videos looping above a phone'), 'tr': ('marketing-and-infinite-scroll-tr', 'Telefonun üzerinde döngü oluşturan video şeridi')},
    '/insights/ai-spend-your-money/': {'en': ('ai-spend-your-money-en', 'A smartphone and unbranded payment card connected by a green light'), 'tr': ('ai-spend-your-money-tr', 'Yeşil bir ışıkla birbirine bağlanan telefon ve markasız ödeme kartı')},
    '/insights/personal-data-receipt/': {'en': ('personal-data-receipt-en', 'A phone and a receipt dissolving into pixels'), 'tr': ('personal-data-receipt-tr', 'Piksellere dönüşen bir fiş ve cep telefonu')},
    '/insights/pay-it-forward/': {
        'en': ('pay-it-forward-en', 'A cappuccino beside a card reader on a café counter.'),
        'tr': ('pay-it-forward-tr', 'Kafe tezgâhında bir fincan kapuçino ve ödeme terminali.'),
    },
    '/insights/premium-brand-authenticity/': {
        'en': ('premium-brand-authenticity-en', 'A wrapped Christmas present dissolving into a digital wireframe.'),
        'tr': ('premium-brand-authenticity-tr', 'Dijital çizime dönüşen bir Noel hediyesi.'),
    },
    '/insights/subscription-cancellation/': {
        'en': ('subscription-cancellation-en', "A smartphone showing account settings, illustrating the difficulty of cancelling digital subscriptions."),
        'tr': ('subscription-cancellation-tr', "Dijital abonelik iptallerinin zorluğunu anlatan, hesap ayarları açık bir akıllı telefon."),
    },
    '/insights/after-hours-work-messages/': {
        'en': ('after-hours-work-messages-en', "A lit smartphone beside a closed laptop at a dining table in the evening, illustrating after-hours work messages."),
        'tr': ('after-hours-work-messages-tr', "Akşam yemek masasında kapalı dizüstü bilgisayarın yanında ekranı aydınlanan telefon; mesai sonrası iş mesajları."),
    },
    '/insights/free-returns-and-consumer-behaviour/': {
        'en': ('free-returns-and-consumer-behaviour-en', "An open parcel containing a folded sweater, illustrating online shopping and free returns."),
        'tr': ('free-returns-and-consumer-behaviour-tr', "İnternetten alışveriş ve ücretsiz iadeyi anlatan, içinde katlanmış kazak bulunan açık kargo kutusu."),
    },
    '/insights/is-zoom-fatigue-still-a-thing/': {
        'en': ('is-zoom-fatigue-still-a-thing-en', "A person at a dimly lit desk attending a video meeting on a laptop."),
        'tr': ('is-zoom-fatigue-still-a-thing-tr', "Loş ışıklı bir çalışma masasında dizüstü bilgisayardan video konferansa katılan kişi."),
    },
    '/insights/video-meeting-fatigue/': {
        'en': ('video-meeting-fatigue-en', "Laptop showing a video meeting; why do video meetings leave us tired?"),
        'tr': ('video-meeting-fatigue-tr', "Video konferans ekranı; video konferanslar neden bizi yoruyor?"),
    },
    '/insights/hybrid-working/': {
        'en': ('hybrid-working-en', "Laptop illustrating home and office work; hybrid working and job satisfaction."),
        'tr': ('hybrid-working-tr', "Ev ve ofis çalışmasını gösteren ekran; hibrit çalışma ve iş tatmini."),
    },
    '/insights/impulse-buying/': {
        'en': ('impulse-buying-en', "Online shopping screen; the psychology of impulse buying."),
        'tr': ('impulse-buying-tr', "İnternet alışverişi ekranı; dürtüsel satın alma psikolojisi."),
    },
    '/insights/social-media-purchasing/': {
        'en': ('social-media-purchasing-en', "Social media shopping interface; influencer recommendations and consumer trust."),
        'tr': ('social-media-purchasing-tr', "Sosyal medya alışveriş ekranı; influencer önerileri ve tüketici güveni."),
    },
    '/insights/digital-fatigue-at-work/': {
        'en': ('digital-fatigue-at-work-en', "Multiple devices with notifications; measuring digital fatigue at work."),
        'tr': ('digital-fatigue-at-work-tr', "Bildirimlerle dolu dijital cihazlar; iş yerinde dijital yorgunluğun ölçülmesi."),
    },
    '/insights/online-discounts/': {
        'en': ('online-discounts-en', "Online discount and price display; urgency and consumer psychology."),
        'tr': ('online-discounts-tr', "İnternet indirimi ve fiyat ekranı; aciliyet hissi ve tüketici psikolojisi."),
    },
    '/insights/supermarket-shopping-paths/': {
        'en': ('supermarket-shopping-paths-en', "Shopping trolley and highlighted route through supermarket aisles."),
        'tr': ('supermarket-shopping-paths-tr', "Alışveriş arabası ve süpermarket rafları arasında gösterilen güzergâh."),
    },
    '/insights/black-friday-consumer-value/': {
        'en': ('black-friday-consumer-value-en', "Online product comparison; Black Friday discounts and consumer value."),
        'tr': ('black-friday-consumer-value-tr', "İnternette ürün karşılaştırması; Kara Cuma indirimleri ve tüketici değeri."),
    },
    '/insights/ai-christmas-shopping/': {
        'en': ('ai-christmas-shopping-en', "Gift recommendations on a laptop; AI and Christmas shopping."),
        'tr': ('ai-christmas-shopping-tr', "Bilgisayarda hediye önerileri; yapay zekâ ve yılbaşı alışverişi."),
    },
    '/insights/january-consumer-behaviour/': {
        'en': ('january-consumer-behaviour-en', "Budget planning and shopping dashboard; the fresh start effect."),
        'tr': ('january-consumer-behaviour-tr', "Bütçe planlaması ve alışveriş ekranı; yeni başlangıç etkisi."),
    },
    '/insights/christmas-instalment-shopping/': {
        'en': ('christmas-instalment-shopping-en', "Gift box, credit card and four payment instalments on a smartphone."),
        'tr': ('christmas-instalment-shopping-tr', "Hediye paketi, kredi kartı ve telefonda dört taksit göstergesi."),
    },
    '/insights/christmas-delivery-scam-messages/': {
        'en': ('christmas-delivery-scam-messages-en', "Parcel and illustrative suspicious message notification on a phone."),
        'tr': ('christmas-delivery-scam-messages-tr', "Paket ve telefonda temsili şüpheli mesaj bildirimi."),
    },
    '/insights/why-we-advertise-spotify-for-free/': {
        'en': ('spotify-wrapped-2026-en', 'Spotify Wrapped 2026 on a smartphone, with headphones and notes about music, identity and marketing.'),
        'tr': ('spotify-wrapped-2026-tr', 'Spotify Wrapped 2026 özeti, kulaklık ve müzik, kimlik, pazarlama notları.'),
    },
}

def finalize_cover_metadata(doc, route, lang):
    """Emit one authoritative social cover after all localization and SEO work."""
    spec = COVERS.get(route, {}).get(lang)
    if not spec:
        return
    stem, alt = spec
    path = '/assets/img/research-covers/' + stem + '.jpg'
    if not (root / path.lstrip('/')).is_file():
        return
    full = (en_host if lang == 'en' else tr_host) + path
    properties = {
        'og:image': full, 'og:image:secure_url': full, 'og:image:type': 'image/jpeg',
        'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': alt,
    }
    names = {'twitter:card': 'summary_large_image', 'twitter:image': full,
             'twitter:image:alt': alt}
    for key, value in {**properties, **names}.items():
        for tag in list(doc.find_all('meta')):
            if tag.get('property') == key or tag.get('name') == key:
                tag.decompose()
        attr = 'property' if key in properties else 'name'
        doc.head.append(doc.new_tag('meta', attrs={attr: key, 'content': value}))
    serialized = BeautifulSoup(str(doc), 'html.parser')
    assert [tag.get('content') for tag in serialized.select('meta[property="og:image"]')] == [full], f'Invalid final cover metadata: {route} {lang}'
    print(f'Cover SEO: {lang} {route} -> {full}')

def versioned_cover_url(path):
    """Change image URLs whenever the underlying cover content changes."""
    digest = hashlib.sha256((root / path.lstrip('/')).read_bytes()).hexdigest()[:12]
    return f'{path}?v={digest}'

def article_cover(doc, route, lang):
    spec = COVERS.get(route, {}).get(lang)
    if not spec:
        return None
    stem, alt = spec
    jpg = '/assets/img/research-covers/' + stem + '.jpg'
    webp = '/assets/img/research-covers/' + stem + '.webp'
    # Never publish a broken cover or broken OG URL if the asset upload is incomplete.
    if not (root / jpg.lstrip('/')).is_file():
        return None
    host = en_host if lang == 'en' else tr_host
    full = host + jpg
    for key, value in {
        'og:image': full, 'og:image:secure_url': full, 'og:image:type': 'image/jpeg',
        'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': alt,
    }.items():
        meta(doc, key, value, True)
    meta(doc, 'twitter:card', 'summary_large_image')
    meta(doc, 'twitter:image', full)
    meta(doc, 'twitter:image:alt', alt)
    note = doc.select_one('.bo-insight .bo-note')
    if note:
        picture = doc.new_tag('picture', attrs={'class': 'bo-article-cover'})
        if (root / webp.lstrip('/')).is_file():
            picture.append(doc.new_tag('source', attrs={'srcset': versioned_cover_url(webp), 'type': 'image/webp'}))
        picture.append(doc.new_tag('img', attrs={'src': versioned_cover_url(jpg), 'alt': alt, 'width': '1200',
            'height': '630', 'decoding': 'async', 'loading': 'eager', 'fetchpriority': 'high'}))
        note.insert_after(picture)
    return full

def archive_cover_cards(doc, lang):
    """Render the complete bilingual archive as cover-only, accessible links."""
    grid = doc.select_one('main article .bo-grid')
    assert grid is not None, f'Missing research archive grid: {lang}'
    grid['class'] = grid.get('class', []) + ['bo-insight-cover-grid']
    local_routes = {'/tr' + turkish_route(route): route for route in COVERS}
    for index, card in enumerate(grid.select('a.bo-card[href]')):
        route = card['href'] if lang == 'en' else local_routes.get(card['href'])
        spec = COVERS.get(route, {}).get(lang)
        if not spec:
            continue  # Keep a readable text card until an approved cover is available.
        stem, _ = spec
        jpg = '/assets/img/research-covers/' + stem + '.jpg'
        webp = '/assets/img/research-covers/' + stem + '.webp'
        if not (root / jpg.lstrip('/')).is_file():
            continue
        title = card.find('strong')
        assert title and title.get_text(strip=True), f'Missing accessible card title: {route}'
        card['class'] = card.get('class', []) + ['bo-insight-cover-card']
        card['aria-label'] = title.get_text(' ', strip=True)
        picture = doc.new_tag('picture')
        if (root / webp.lstrip('/')).is_file():
            picture.append(doc.new_tag('source', attrs={'srcset': versioned_cover_url(webp), 'type': 'image/webp'}))
        picture.append(doc.new_tag('img', attrs={
            'src': versioned_cover_url(jpg), 'alt': '', 'width': '1200', 'height': '630',
            'loading': 'eager' if index < 2 else 'lazy', 'decoding': 'async',
        }))
        card.insert(0, picture)
    # Scope the gallery rules to the archive; home and Knowledge Hub retain text cards.
    style = doc.new_tag('style', id='bo-insight-cover-css')
    style.string = """
.bo-insight-cover-grid { gap: 18px; }
.bo-insight-cover-grid .bo-insight-cover-card {
    position: relative; display: block; padding: 0; overflow: hidden;
    border-radius: 8px; line-height: 0;
}
.bo-insight-cover-card picture, .bo-insight-cover-card img {
    display: block; width: 100%; height: auto; margin: 0;
}
.bo-insight-cover-card img { aspect-ratio: 1200 / 630; object-fit: contain; }
.bo-insight-cover-card > strong, .bo-insight-cover-card > span {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;
}
.bo-insight-cover-card:focus-visible { outline: 3px solid var(--ring); outline-offset: 3px; }
@media (max-width: 680px) {
    .bo-insight-cover-grid { grid-template-columns: minmax(0, 1fr); gap: 14px; }
}
"""
    doc.head.append(style)

def page_seo(doc, route, lang):
    i = 0 if lang == 'en' else 1
    host = en_host if lang == 'en' else tr_host
    url = host + (route if lang == 'en' else turkish_route(route))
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
    cover_url = article_cover(doc, route, lang)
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
        if cover_url: d['image']=cover_url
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
        return host + (target if lang == 'en' else turkish_target(target))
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
        for fragment, targets in {'fatigue':('/insights/after-hours-work-messages/','/insights/is-zoom-fatigue-still-a-thing/','/insights/video-meeting-fatigue/','/insights/digital-fatigue-at-work/','/insights/hybrid-working/'),
                                  'behaviour':('/insights/permanent-sales/', '/insights/pay-it-forward/','/insights/discount-psychology-reference-prices/','/insights/buy-now-pay-later-consumer-behaviour/','/insights/free-returns-and-consumer-behaviour/','/insights/impulse-buying/','/insights/online-discounts/','/insights/supermarket-shopping-paths/','/insights/black-friday-consumer-value/','/insights/january-consumer-behaviour/'),
                                  'marketing':('/insights/ai-spend-your-money/', '/insights/subscription-cancellation/', '/insights/why-we-advertise-spotify-for-free/', '/insights/social-media-purchasing/', '/insights/ai-christmas-shopping/')}.items():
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
    assert {a['hreflang']:a['href'] for a in doc.select('link[hreflang]')}=={'en':en_host+route,'tr':tr_host+turkish_route(route),'x-default':en_host+route}
    assert doc.html['lang']==lang and len(doc.select('h1'))==1
    for script in doc.select('script[type="application/ld+json"]'):json.loads(script.string)


# The selector is added after translation so language names and URLs stay intact.
LANGUAGE_CSS = """
.bo-lang-picker{position:relative;flex:0 0 auto;color:var(--nav-ink)}
.bo-lang-picker summary{list-style:none;display:flex;align-items:center;justify-content:center;gap:4px;cursor:pointer;height:40px;padding:0 7px;border:1px solid var(--nav-line);border-radius:5px;font-size:.78rem;font-weight:650;white-space:nowrap}
.bo-lang-picker summary::-webkit-details-marker{display:none}
.bo-lang-picker summary svg{width:15px;height:15px;flex-shrink:0}
.bo-lang-picker summary:focus-visible,.bo-lang-options a:focus-visible{outline:2px solid var(--nav-ring);outline-offset:2px}
.bo-lang-options{position:absolute;right:0;top:calc(100% + 6px);min-width:145px;background:var(--nav);border:1px solid var(--nav-line);border-radius:8px;padding:5px;box-shadow:0 8px 20px #0004;z-index:25}
.bo-lang-options a{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 10px;color:var(--nav-ink);text-decoration:none;font-size:.85rem;white-space:nowrap;border-radius:4px}
.bo-lang-options a:hover,.bo-lang-options a[aria-current="true"]{background:var(--nav-active);color:#fff}
@media(max-width:980px){.bo-lang-picker summary{height:44px;border:0;padding:0 5px;gap:3px}}
@media(max-width:360px){.bo-lang-picker summary{padding:0 3px}.bo-lang-picker summary svg{width:13px;height:13px}.bo-nav-shell{gap:4px}.bo-brand{font-size:.82rem}}
"""
LANGUAGE_JS = r"""
(() => {
  const picker = document.querySelector('.bo-lang-picker');
  if (!picker) return;
  document.addEventListener('click', event => {
    if (!picker.contains(event.target)) picker.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && picker.open) {
      picker.open = false;
      picker.querySelector('summary').focus();
    }
  });
  document.querySelector('#bo-menu-toggle')?.addEventListener('click', () => { picker.open = false; });
  picker.querySelector('summary').addEventListener('click', () => {
    if (!picker.open && document.querySelector('#bo-navigation')?.classList.contains('bo-open')) {
      document.querySelector('#bo-menu-toggle')?.click();
    }
  });
  const englishHost = ['burak.ie', 'www.burak.ie'].includes(location.hostname);
  if (!englishHost || document.documentElement.lang !== 'en') return;
  const key = 'burak-language-preference';
  const url = new URL(location.href);
  if (url.searchParams.get('lang') === 'en') {
    try {
      localStorage.setItem(key, 'en');
      url.searchParams.delete('lang');
      history.replaceState(history.state, '', url.pathname + url.search + url.hash);
    } catch {}
    return;
  }
  let preference;
  try { preference = localStorage.getItem(key); } catch {}
  const turkish = document.querySelector('.bo-lang-options a[hreflang="tr"]');
  let manual = false;
  document.querySelectorAll('a[hreflang="tr"]').forEach(link => {
    link.addEventListener('click', () => {
      manual = true;
      try { localStorage.removeItem(key); } catch {}
    });
  });
  if (preference === 'en' || !turkish) return;
  const regionKey = 'burak-region-v1';
  const redirect = country => {
    if (!manual && country === 'TR') {
      const target = new URL(turkish.href);
      target.hash = location.hash;
      location.replace(target.href);
    }
  };
  let region;
  try { region = sessionStorage.getItem(regionKey); } catch {}
  if (region) { redirect(region); return; }
  const lookup = () => {
    if (manual) return;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 1800);
    fetch('/cdn-cgi/trace', {cache:'no-store', credentials:'omit', signal:controller.signal})
      .then(response => response.ok ? response.text() : '')
      .then(trace => {
        const country = trace.match(/^loc=([A-Z]{2})\s*$/m)?.[1];
        if (!country || controller.signal.aborted) return;
        try { sessionStorage.setItem(regionKey, country); } catch {}
        redirect(country);
      })
      .catch(() => {})
      .finally(() => clearTimeout(timer));
  };
  const afterLoad = () => {
    if ('requestIdleCallback' in window) requestIdleCallback(lookup, {timeout: 1000});
    else setTimeout(lookup, 0);
  };
  if (document.readyState === 'complete') afterLoad();
  else window.addEventListener('load', afterLoad, {once:true});
})();
"""
def add_language_picker(doc, route, lang):
    controls = doc.select_one('.bo-nav-controls')
    assert controls is not None
    picker = BeautifulSoup("""
<details class="bo-lang-picker">
<summary><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/></svg><span></span><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" style="width:10px;height:10px"><path d="m4 6 4 4 4-4"/></svg></summary>
<div class="bo-lang-options"></div></details>
""", 'html.parser').details
    picker.summary['aria-label'] = 'Site language: English' if lang == 'en' else 'Site dili: Türkçe'
    picker.summary.span.string = lang.upper()
    for code, label, host in [('en','English',en_host),('tr','Türkçe',tr_host)]:
        href = host + (route if code == 'en' else turkish_route(route)) + ('?lang=en' if code == 'en' else '')
        link = doc.new_tag('a', href=href, hreflang=code, lang=code)
        link.string = label
        if lang == code:
            link['aria-current'] = 'true'
            tick = doc.new_tag('span', attrs={'aria-hidden':'true'})
            tick.string = '✓'
            link.append(tick)
        picker.select_one('.bo-lang-options').append(link)
    controls.insert(0, picker)
    if lang == 'tr':
        footer = doc.select_one('.bo-footer a[hreflang="en"]')
        if footer:
            footer['href'] = en_host + route + '?lang=en'
    style = doc.new_tag('style', id='bo-language-style')
    style.string = LANGUAGE_CSS
    doc.head.append(style)
    script = doc.new_tag('script', id='bo-language-script')
    script.string = LANGUAGE_JS
    doc.body.append(script)
    assert len(doc.select('.bo-lang-options a')) == 2
    assert len(doc.select('.bo-footer a[hreflang]')) == 1


# Preserve the original portrait's square SVG viewBox, but deliver real raster
# images at the resolution needed by the screen. Keep the original SVG for
# media downloads and other existing references.
from PIL import Image, features
from io import BytesIO
from base64 import b64decode
from xml.etree import ElementTree as PortraitET
from hashlib import sha256

def prepare_portrait():
    assert features.check('webp'), 'Pillow WebP encoder is required'
    source = root / 'assets/img/burak-profile-hd.svg'
    raw = source.read_bytes()
    svg = PortraitET.fromstring(raw)
    embedded = svg.find('{http://www.w3.org/2000/svg}image')
    assert embedded is not None
    data = embedded.attrib['{http://www.w3.org/1999/xlink}href']
    assert data.startswith('data:image/jpeg;base64,')
    x, y, w, h = map(int, svg.attrib['viewBox'].split())
    with Image.open(BytesIO(b64decode(data.split(',', 1)[1]))) as original:
        assert original.size == (int(embedded.attrib['width']), int(embedded.attrib['height']))
        assert w == h and x >= 0 and y >= 0 and x+w <= original.width and y+h <= original.height
        crop = original.convert('RGB').crop((x, y, x+w, y+h))
    token = sha256(raw + b'portrait-webp-v1').hexdigest()[:12]
    prefix = 'assets/img/burak-portrait-' + token
    files = {}
    for size, limit in ((420, 40000), (840, 100000)):
        image = crop.resize((size, size), Image.Resampling.LANCZOS)
        webp = root / f'{prefix}-{size}.webp'
        for quality in (84, 80, 76, 72, 68):
            image.save(webp, 'WEBP', quality=quality, method=6)
            if webp.stat().st_size <= limit:
                break
        assert webp.stat().st_size <= limit, f'Portrait exceeds transfer budget: {webp}'
        files[size] = '/' + f'{prefix}-{size}.webp'
        print(f'Portrait {size}px: {webp.stat().st_size} bytes')
    jpeg = root / f'{prefix}-840.jpg'
    crop.resize((840,840), Image.Resampling.LANCZOS).save(jpeg, 'JPEG', quality=84, optimize=True, progressive=True)
    files['jpeg'] = '/' + f'{prefix}-840.jpg'
    return files

PORTRAIT = prepare_portrait()
HOME_CSS = (root / 'assets/css/academic-style-v8.css').read_text(encoding='utf-8')
assert '</style' not in HOME_CSS.lower() and 'url(' not in HOME_CSS.lower(), 'Homepage CSS must not contain external dependencies'

def optimize_home(doc, route, lang):
    # Use a supported raster format for the generic social preview, while
    # article-specific covers take precedence and keep their original URLs.
    host = en_host if lang == 'en' else tr_host
    if route not in COVERS:
        image = host + PORTRAIT['jpeg']
        meta(doc, 'og:image', image, True)
        meta(doc, 'twitter:image', image)
        meta(doc, 'og:image:type', 'image/jpeg', True)
        meta(doc, 'og:image:width', '840', True)
        meta(doc, 'og:image:height', '840', True)
    if route != '/':
        return
    img = doc.select_one('.bo-portrait img')
    assert img is not None
    img['src'] = PORTRAIT[840]
    img['srcset'] = f"{PORTRAIT[420]} 420w, {PORTRAIT[840]} 840w"
    img['sizes'] = '(max-width: 680px) 234px, 292px'
    img['decoding'] = 'async'
    img['fetchpriority'] = 'high'
    # Inline this small, dependency-free stylesheet on the landing page only.
    # Keeping it in its existing position preserves the cascade, both themes,
    # print styles, and the no-JavaScript appearance.
    stylesheet = next((tag for tag in doc.select('link[rel="stylesheet"]') if '/assets/css/academic-style-v8.css' in tag.get('href','')), None)
    assert stylesheet is not None
    style = doc.new_tag('style', id='bo-home-css')
    style.string = HOME_CSS
    stylesheet.replace_with(style)
    schema = doc.select_one('#bo-profile-schema')
    if schema:
        data = json.loads(schema.string)
        data['mainEntity']['image'] = en_host + PORTRAIT['jpeg']
        schema.string = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')

for route in routes:
    path = root / route.strip('/') / 'index.html'
    english = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    # One shared page structure: language link is inserted in both outputs.
    for lang, href in [('en',en_host+route),('tr',tr_host+turkish_route(route))]:
        link = english.new_tag('link', rel='alternate', hreflang=lang, href=href)
        english.head.append(link)
    footer = english.select_one('.bo-footer-inner > div:last-child')
    switch = english.new_tag('a', href=tr_host+turkish_route(route), hreflang='tr', lang='tr')
    switch.string = 'Türkçe'
    footer.append(' · ')
    footer.append(switch)
    tr = BeautifulSoup(str(english),'html.parser')
    tr.html['lang']='tr'
    analytics = tr.select_one('[data-bo-analytics]')
    if analytics:
        analytics['data-gtm-id'] = 'GTM-MF633TQN'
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
            meta['content']=tr_host+turkish_route(route)
    tr.select_one('link[rel=canonical]')['href']=tr_host+turkish_route(route)
    schema = tr.select_one('#bo-research-schema')
    if schema:
        data = json.loads(schema.string)
        data.update(headline=translate(data['headline']), description=translate(data['description']), inLanguage='tr', url=tr_host+turkish_route(route), mainEntityOfPage=tr_host+turkish_route(route))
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
        # Turkish academic ranks depend on the institution; do not change the English title.
        if str(node).strip() == 'Lecturer' or str(node).strip().startswith('Lecturer ·'):
            appointment = node.find_parent(class_=('bo-event', 'bo-card'))
            institution = appointment.find('strong') if appointment else None
            if institution and institution.get_text(strip=True).split(' · ', 1)[0] in (
                'İstanbul Kültür University', 'İstanbul Kültür Üniversitesi'
            ):
                node.replace_with(str(node).replace('Lecturer', 'Öğretim Görevlisi', 1))
                continue
        if node.find_parent(class_='bo-event') and str(node).strip() in ('Lecturer in Business and Digital Marketing', 'Lecturer in Marketing', 'Lecturer'):
            node.replace_with('Dr. Öğretim Üyesi')
            continue
        node.replace_with(translate(str(node)))
    if route in ('/', '/cv/', '/teaching/'):
        appointments = [
            card for card in tr.select('.bo-event, .bo-card')
            if card.find('strong') and card.find('strong').get_text(strip=True).split(' · ', 1)[0] == 'İstanbul Kültür Üniversitesi'
        ]
        assert appointments and all('Öğretim Görevlisi' in card.get_text() and 'Dr. Öğretim Üyesi' not in card.get_text() for card in appointments), f'Incorrect Kültür University title: {route}'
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
        elif urlsplit(href).path in TR_ROUTES and not urlsplit(href).netloc and not urlsplit(href).scheme:
            link['href']='/tr'+turkish_target(href)
        if href=='/assets/pdf/media-kit-en.pdf':
            link['href']='/assets/pdf/media-kit-tr.pdf'
        if href=='/assets/media/burak-media-bio-en.txt':
            link['href']='/assets/media/burak-media-bio-tr.txt'
        if href=='/assets/pdf/academic-cv.pdf':
            link['href']='/assets/pdf/academic-cv-tr.pdf'
    # Use independently authored Turkish articles where available, not literal translations.
    localized = Path('scripts/localized-insights') / (route.strip('/').split('/')[-1] + '.html')
    if route.startswith('/insights/') and localized.is_file():
        replacement = BeautifulSoup(localized.read_text(encoding='utf-8'), 'html.parser').select_one('.bo-insight')
        assert replacement is not None and tr.select_one('.bo-insight') is not None
        tr.select_one('.bo-insight').replace_with(replacement)
    # Localise the analytics notice after the general translation pass.
    if analytics:
        banner = analytics.select_one('#bo-cookie-banner')
        banner['aria-label'] = 'Analiz çerezi tercihleri'
        banner.select_one('strong').string = 'Analiz çerezleri'
        paragraph = banner.select('p')[1]
        google_link = paragraph.select_one('a').extract()
        google_link.string = 'Google verileri nasıl kullanır?'
        paragraph.clear()
        paragraph.append('İzninizle bu site, ziyaretleri anlamak ve içeriği geliştirmek için Google Tag Manager üzerinden Google Analytics kullanır. İzin vermeyebilir veya tercihinizi dilediğiniz zaman Çerez ayarları bölümünden değiştirebilirsiniz. ')
        paragraph.append(google_link)
        paragraph.append('.')
        banner.select_one('#bo-cookie-reject').string = 'Reddet'
        banner.select_one('#bo-cookie-accept').string = 'Kabul et'
    page_seo(english,route,'en')
    page_seo(tr,route,'tr')
    add_language_picker(english,route,'en')
    add_language_picker(tr,route,'tr')
    optimize_home(english,route,'en')
    optimize_home(tr,route,'tr')
    finalize_cover_metadata(english,route,'en')
    finalize_cover_metadata(tr,route,'tr')
    if route == '/insights/':
        archive_cover_cards(english, 'en')
        archive_cover_cards(tr, 'tr')
    if route.startswith('/insights/') and route != '/insights/':
        apply_article_readability(english,'en')
        apply_article_readability(tr,'tr')
    path.write_text(str(english),encoding='utf-8')
    out=root / 'tr' / turkish_route(route).strip('/') / 'index.html'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(str(tr),encoding='utf-8')
    # Keep previously shared English-slug Turkish URLs working. Static hosting
    # cannot issue a server-side 301, so use a canonical immediate redirect.
    if turkish_route(route) != route:
        legacy = root / 'tr' / route.strip('/') / 'index.html'
        legacy.parent.mkdir(parents=True, exist_ok=True)
        target = tr_host + turkish_route(route)
        escaped = escape(target, quote=True)
        legacy.write_text(f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Sayfa taşındı</title><link rel="canonical" href="{escaped}"><meta http-equiv="refresh" content="0;url={escaped}"><script>location.replace({json.dumps(target)}+location.search+location.hash)</script></head><body><p>Sayfa taşındı. <a href="{escaped}">Yeni adrese gidin.</a></p></body></html>''', encoding='utf-8')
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
        ET.SubElement(entry,'{'+ns+'}loc').text=host+(turkish_route(route) if host==tr_host else route)
        for lang,dest in [('en',en_host),('tr',tr_host),('x-default',en_host)]:
            ET.SubElement(entry,'{'+xhtml+'}link',rel='alternate',hreflang=lang,href=dest+(turkish_route(route) if lang=='tr' else route))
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
            ET.SubElement(entry,'{'+xhtml+'}link',rel='alternate',hreflang=lang,href=dest+(turkish_route(route) if lang=='tr' else route))
    tree.write(en_path,encoding='utf-8',xml_declaration=True)
assert len(ET.fromstring(tr_xml))==len(routes)
print(f'Generated {len(routes)} Turkish pages with unique bilingual SEO metadata, profile and article schemas, related links and complete sitemap.')
