"""Shared bilingual guide taxonomy and independent research-note topic filters."""
import re

# Keep published category slugs stable. Display titles may be refined.
CATEGORIES = [
    ('research-methods', 'arastirma-yontemleri', 'Research Methods', 'Araştırma Yöntemleri',
     'Study design, data analysis and examples of how research evidence is collected.',
     'Araştırma tasarımı, veri analizi ve bilimsel kanıtların nasıl elde edildiğine ilişkin örnekler.'),
    ('consumer-behaviour', 'tuketici-davranislari', 'Consumer Behaviour', 'Tüketici Davranışları',
     'Buying decisions, pricing psychology, perceived value and consumer habits.',
     'Satın alma kararları, fiyatlandırma psikolojisi, algılanan değer ve tüketici alışkanlıkları.'),
    ('digital-marketing', 'dijital-pazarlama', 'Digital Marketing', 'Dijital Pazarlama',
     'Brand authenticity, social media, retail marketing and digital commerce.',
     'Marka özgünlüğü, sosyal medya, perakende pazarlaması ve dijital ticaret.'),
    ('digital-wellbeing', 'dijital-yorgunluk', 'Digital Wellbeing', 'Bilinçli Dijital Yaşam',
     'Video meeting fatigue, digital strain, attention and working practices.',
     'Video konferans yorgunluğu, dijital zorlanma, dikkat ve çalışma alışkanlıkları.'),
    ('ai-digital-economy', 'yapay-zeka-ve-dijital-ekonomi', 'AI and the Digital Economy', 'Yapay Zekâ ve Dijital Ekonomi',
     'AI-assisted decisions, personal data, online platforms and digital trust.',
     'Yapay zekâ destekli kararlar, kişisel veriler, çevrimiçi platformlar ve dijital güven.'),
]

# Editorial placement can override automatic suggestions below.
# Notes can belong to more than one category without duplicating their article.
NOTE_CATEGORIES = {
    'new-year-attention': ('digital-wellbeing', 'ai-digital-economy'),
    'permanent-sales': ('consumer-behaviour', 'digital-marketing'),
    'ai-spend-your-money': ('ai-digital-economy', 'consumer-behaviour'),
    'personal-data-receipt': ('ai-digital-economy', 'digital-marketing'),
    'marketing-and-infinite-scroll': ('digital-marketing', 'digital-wellbeing'),
    'unused-christmas-gift-cards': ('consumer-behaviour',),
    'pay-it-forward': ('consumer-behaviour',),
    'premium-brand-authenticity': ('digital-marketing', 'ai-digital-economy'),
    'discount-psychology-reference-prices': ('consumer-behaviour', 'digital-marketing'),
    'buy-now-pay-later-consumer-behaviour': ('consumer-behaviour',),
    'subscription-cancellation': ('consumer-behaviour', 'digital-marketing', 'ai-digital-economy'),
    'after-hours-work-messages': ('digital-wellbeing',),
    'free-returns-and-consumer-behaviour': ('consumer-behaviour', 'digital-marketing'),
    'is-zoom-fatigue-still-a-thing': ('digital-wellbeing',),
    'why-we-advertise-spotify-for-free': ('digital-marketing', 'ai-digital-economy'),
    'christmas-instalment-shopping': ('consumer-behaviour',),
    'christmas-delivery-scam-messages': ('ai-digital-economy', 'digital-wellbeing'),
    'ai-christmas-shopping': ('ai-digital-economy', 'consumer-behaviour'),
    'january-consumer-behaviour': ('consumer-behaviour',),
    'supermarket-shopping-paths': ('consumer-behaviour', 'digital-marketing', 'research-methods'),
    'black-friday-consumer-value': ('consumer-behaviour', 'digital-marketing'),
    'video-meeting-fatigue': ('digital-wellbeing', 'research-methods'),
    'hybrid-working': ('digital-wellbeing', 'research-methods'),
    'impulse-buying': ('consumer-behaviour',),
    'social-media-purchasing': ('digital-marketing', 'consumer-behaviour'),
    'digital-fatigue-at-work': ('digital-wellbeing', 'research-methods'),
    'online-discounts': ('consumer-behaviour', 'digital-marketing'),
}

RULES = {
    'research-methods': r'\b(methods?|sample size|survey design|data analysis|statistics|reliability|validity|experiment|literature review|research ethics)\b',
    'consumer-behaviour': r'\b(consumer|purchase|purchasing|buying|shopping|price|pricing|discount|discounts|spending|retail|customer|decision making)\b',
    'digital-marketing': r'\b(marketing|advertising|advertisement|ads|brand|branding|social media|e commerce|influencer|campaign|seo|retail)\b',
    'digital-wellbeing': r'\b(fatigue|wellbeing|well being|stress|burnout|video conference|videoconferencing|video meeting|hybrid work|remote work|screen time|attention|workplace)\b',
    'ai-digital-economy': r'\b(ai|artificial intelligence|algorithm|algorithms|personal data|privacy|platform|platforms|digital economy|automation|chatbot|fraud|scam|subscription)\b',
}

def categories_for(slug, title='', description=''):
    """Known notes use explicit placement; future notes use English topic keywords."""
    if slug in NOTE_CATEGORIES:
        return NOTE_CATEGORIES[slug]
    text = re.sub(r'[^a-z0-9]+', ' ', (slug + ' ' + title + ' ' + description).lower())
    matches = tuple(category for category, pattern in RULES.items() if re.search(pattern, text))
    if not matches:
        print(f'Knowledge Hub: review automatic category for {slug}; using Digital Marketing')
    return matches or ('digital-marketing',)

def category_routes(category):
    return ['/knowledge/' + category[0] + '/', '/bilgi-merkezi/' + category[1] + '/']
