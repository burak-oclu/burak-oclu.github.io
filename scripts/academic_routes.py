"""Public Turkish page URLs. Add an explicit Turkish slug here for every new bilingual page."""
from urllib.parse import urlsplit, urlunsplit

TR_ROUTES = {
    "/insights/new-year-attention/": "/arastirma-notlari/2027-dikkatinizi-kime-vereceksiniz/",
    "/insights/permanent-sales/": "/arastirma-notlari/her-gun-indirim-varsa-gercek-fiyat-nedir/",
    "/insights/ai-spend-your-money/": "/arastirma-notlari/yapay-zekanin-paranizi-harcamasina-izin-verir-miydiniz/",
    "/insights/unused-christmas-gift-cards/": "/arastirma-notlari/unutulan-hediye-kartlari/",
    "/insights/marketing-and-infinite-scroll/": "/arastirma-notlari/pazarlama-ve-sonsuz-kaydirma/",
    "/insights/personal-data-receipt/": "/arastirma-notlari/kisisel-verilerimin-fisi-nerede/",
    "/insights/pay-it-forward/": "/arastirma-notlari/iyilik-zincirini-kiran-kisi/",
    "/insights/premium-brand-authenticity/": "/arastirma-notlari/volvo-noel-mesaji/",
    "/": "/",
    "/research/": "/arastirma/",
    "/publications/": "/yayinlar/",
    "/teaching/": "/dersler/",
    "/projects/": "/projeler/",
    "/cv/": "/ozgecmis/",
    "/updates/": "/guncellemeler/",
    "/contact/": "/iletisim/",
    "/media/": "/medya/",
    "/insights/": "/arastirma-notlari/",
    "/media-kit/": "/basin-kiti/",
    "/insights/video-meeting-fatigue/": "/arastirma-notlari/video-toplanti-yorgunlugu/",
    "/insights/hybrid-working/": "/arastirma-notlari/hibrit-calisma/",
    "/insights/impulse-buying/": "/arastirma-notlari/plansiz-satin-alma/",
    "/insights/social-media-purchasing/": "/arastirma-notlari/sosyal-medya-ve-satin-alma/",
    "/insights/digital-fatigue-at-work/": "/arastirma-notlari/is-yerinde-dijital-yorgunluk/",
    "/insights/online-discounts/": "/arastirma-notlari/internet-indirimleri/",
    "/insights/supermarket-shopping-paths/": "/arastirma-notlari/supermarket-alisveris-rotalari/",
    "/insights/black-friday-consumer-value/": "/arastirma-notlari/kara-cuma-ve-tuketici-degeri/",
    "/insights/ai-christmas-shopping/": "/arastirma-notlari/yapay-zeka-ve-yilbasi-alisverisi/",
    "/insights/january-consumer-behaviour/": "/arastirma-notlari/ocak-ayi-tuketici-davranislari/",
    "/insights/christmas-instalment-shopping/": "/arastirma-notlari/yilbasi-ve-taksitli-alisveris/",
    "/insights/christmas-delivery-scam-messages/": "/arastirma-notlari/sahte-kargo-mesajlari/",
    "/insights/why-we-advertise-spotify-for-free/": "/arastirma-notlari/spotify-reklamini-neden-ucretsiz-yapiyoruz/",
    "/insights/free-returns-and-consumer-behaviour/": "/arastirma-notlari/ucretsiz-iade-ve-tuketici-davranislari/",
    "/insights/is-zoom-fatigue-still-a-thing/": "/arastirma-notlari/zoom-yorgunlugu-hala-var-mi/",
    "/insights/subscription-cancellation/": "/arastirma-notlari/abonelik-iptali/",
    "/insights/after-hours-work-messages/": "/arastirma-notlari/mesai-disinda-is-mesajlari/",
    "/insights/buy-now-pay-later-consumer-behaviour/": "/arastirma-notlari/taksitli-alisveris-tuketici-davranisi/",
    "/insights/discount-psychology-reference-prices/": "/arastirma-notlari/indirim-psikolojisi/",
}

def turkish_route(route):
    return TR_ROUTES[route]

def turkish_target(target):
    """Translate a known site path, preserving its query and fragment."""
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return target
    return urlunsplit(('', '', TR_ROUTES.get(parts.path, parts.path), parts.query, parts.fragment))
