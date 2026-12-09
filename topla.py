#!/usr/bin/env python3
"""ZokaPusula av haberi toplayıcı.
Google News (Türkçe) RSS'ten son 14 günün balık haberlerini çeker,
balık türünü ve yeri bulur, haberler.json'a yazar. Sadece standart kütüphane."""
import json, re, time, urllib.parse, urllib.request, urllib.error, html
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

BALIKLAR = {
 "Lüfer": ["lüfer", "çinekop", "sarıkanat", "kofana"], "Palamut": ["palamut", "torik"],
 "İstavrit": ["istavrit"], "Hamsi": ["hamsi"], "Mezgit": ["mezgit"], "Kalkan": ["kalkan balığı", "kalkan avı"],
 "Levrek": ["levrek"], "Çipura": ["çipura"], "Sarıgöz": ["sarıgöz"], "Kefal": ["kefal"],
 "Kalamar": ["kalamar"], "Sinarit": ["sinarit"], "Mercan": ["mercan balığı", "mercan avı"],
 "Barbunya": ["barbunya", "tekir"], "Zargana": ["zargana"], "Akya": ["akya"], "İskorpit": ["iskorpit"],
 "Karagöz": ["karagöz"], "Mırmır": ["mırmır"], "Orkinos": ["orkinos", "ton balığı"], "Kılıç": ["kılıç balığı"],
}
# yer adı -> (gösterilecek ad, bölge, enlem, boylam)
YERLER = {
 "değirmendere": ("Değirmendere", "Marmara", 40.72, 29.78), "gölcük": ("Gölcük", "Marmara", 40.72, 29.82),
 "karamürsel": ("Karamürsel", "Marmara", 40.69, 29.61), "izmit": ("İzmit Körfezi", "Marmara", 40.76, 29.92),
 "kocaeli": ("İzmit Körfezi", "Marmara", 40.76, 29.85), "darıca": ("Darıca", "Marmara", 40.76, 29.38),
 "kandıra": ("Kandıra", "Karadeniz", 41.17, 30.20), "kerpe": ("Kerpe", "Karadeniz", 41.17, 30.20),
 "sarıyer": ("Sarıyer", "Marmara", 41.17, 29.06), "rumeli feneri": ("Rumeli Feneri", "Karadeniz", 41.23, 29.11),
 "beykoz": ("Beykoz", "Marmara", 41.13, 29.10), "bebek": ("Bebek", "Marmara", 41.08, 29.04),
 "galata": ("Galata Köprüsü", "Marmara", 41.02, 28.97), "karaköy": ("Karaköy", "Marmara", 41.02, 28.98),
 "eminönü": ("Eminönü", "Marmara", 41.02, 28.97), "üsküdar": ("Üsküdar", "Marmara", 41.02, 29.01),
 "kadıköy": ("Kadıköy", "Marmara", 40.99, 29.02), "boğaz": ("İstanbul Boğazı", "Marmara", 41.10, 29.06),
 "silivri": ("Silivri", "Marmara", 41.07, 28.25), "tuzla": ("Tuzla", "Marmara", 40.82, 29.30),
 "istanbul": ("İstanbul", "Marmara", 41.03, 29.00), "şile": ("Şile", "Karadeniz", 41.18, 29.61),
 "yalova": ("Yalova", "Marmara", 40.66, 29.27), "mudanya": ("Mudanya", "Marmara", 40.38, 28.88),
 "gemlik": ("Gemlik", "Marmara", 40.43, 29.15), "bursa": ("Bursa kıyıları", "Marmara", 40.40, 28.90),
 "erdek": ("Erdek", "Marmara", 40.40, 27.79), "bandırma": ("Bandırma", "Marmara", 40.35, 27.97),
 "tekirdağ": ("Tekirdağ", "Marmara", 40.97, 27.51), "şarköy": ("Şarköy", "Marmara", 40.61, 27.11),
 "gelibolu": ("Gelibolu", "Marmara", 40.41, 26.67), "çanakkale": ("Çanakkale", "Marmara", 40.15, 26.40),
 "marmara": ("Marmara Denizi", "Marmara", 40.70, 28.20), "enez": ("Enez", "Ege", 40.72, 26.08), "iğneada": ("İğneada", "Karadeniz", 41.88, 27.99),
 "karasu": ("Karasu", "Karadeniz", 41.10, 30.69), "akçakoca": ("Akçakoca", "Karadeniz", 41.09, 31.12),
 "ereğli": ("Ereğli", "Karadeniz", 41.28, 31.42), "zonguldak": ("Zonguldak", "Karadeniz", 41.46, 31.79),
 "amasra": ("Amasra", "Karadeniz", 41.75, 32.39), "bartın": ("Bartın", "Karadeniz", 41.68, 32.25),
 "inebolu": ("İnebolu", "Karadeniz", 41.98, 33.76), "kastamonu": ("Kastamonu kıyıları", "Karadeniz", 41.98, 33.76),
 "sinop": ("Sinop", "Karadeniz", 42.02, 35.15), "samsun": ("Samsun", "Karadeniz", 41.30, 36.33),
 "ünye": ("Ünye", "Karadeniz", 41.13, 37.29), "fatsa": ("Fatsa", "Karadeniz", 41.03, 37.50),
 "ordu": ("Ordu", "Karadeniz", 40.99, 37.88), "giresun": ("Giresun", "Karadeniz", 40.92, 38.39),
 "akçaabat": ("Akçaabat", "Karadeniz", 41.02, 39.57), "trabzon": ("Trabzon", "Karadeniz", 41.00, 39.72),
 "rize": ("Rize", "Karadeniz", 41.03, 40.52), "hopa": ("Hopa", "Karadeniz", 41.41, 41.43),
 "artvin": ("Artvin kıyıları", "Karadeniz", 41.41, 41.43), "gökçeada": ("Gökçeada", "Ege", 40.20, 25.90),
 "bozcaada": ("Bozcaada", "Ege", 39.83, 26.05), "ayvalık": ("Ayvalık", "Ege", 39.32, 26.69),
 "dikili": ("Dikili", "Ege", 39.07, 26.89), "foça": ("Foça", "Ege", 38.67, 26.75), "urla": ("Urla", "Ege", 38.36, 26.77),
 "çeşme": ("Çeşme", "Ege", 38.32, 26.30), "seferihisar": ("Seferihisar", "Ege", 38.20, 26.84),
 "izmir": ("İzmir Körfezi", "Ege", 38.43, 27.10), "kuşadası": ("Kuşadası", "Ege", 37.86, 27.26),
 "didim": ("Didim", "Ege", 37.37, 27.26), "bodrum": ("Bodrum", "Ege", 37.03, 27.43),
 "datça": ("Datça", "Akdeniz", 36.73, 27.69), "marmaris": ("Marmaris", "Akdeniz", 36.85, 28.27),
 "fethiye": ("Fethiye", "Akdeniz", 36.62, 29.11), "kaş": ("Kaş", "Akdeniz", 36.20, 29.64),
 "kemer": ("Kemer", "Akdeniz", 36.60, 30.56), "antalya": ("Antalya", "Akdeniz", 36.88, 30.70),
 "side": ("Side", "Akdeniz", 36.77, 31.39), "alanya": ("Alanya", "Akdeniz", 36.54, 32.00),
 "anamur": ("Anamur", "Akdeniz", 36.07, 32.84), "taşucu": ("Taşucu", "Akdeniz", 36.32, 33.89),
 "mersin": ("Mersin", "Akdeniz", 36.80, 34.63), "karataş": ("Karataş", "Akdeniz", 36.57, 35.38),
 "iskenderun": ("İskenderun", "Akdeniz", 36.59, 36.17), "samandağ": ("Samandağ", "Akdeniz", 36.08, 35.93),
}
SORGULAR = ["{b} avı", "{b} yakalandı", "{b} oltaya", "{b} yakaladı"]
ARA_BALIK = ["lüfer", "palamut", "istavrit", "hamsi", "mezgit", "levrek", "çipura", "kalamar", "sarıgöz",
             "kefal", "barbunya", "orkinos", "akya", "zargana", "karagöz", "kalkan balığı"]
GENEL = ["amatör balıkçı oltaya", "kıyıdan oltayla yakaladı", "olta balıkçıları akın etti", "dev balık yakaladı olta"]
PIYASA = [" tl", "fiyat", "tezgah", "tezgâh", "kilosu", "lira", "pazar"]
# sadece "şurada şu balık yakalandı" türü gerçek av haberleri tutulur; fiyat, festival, genel haber atılır
AV = ["olta", "yakaladı", "yakalandı", "amatör", "kıyıdan", "iskele", "avladı", "avlandı", "akın et", "rastgele", "tuttu", "balıkçıdan", "ağlara takıldı",
      "avı hız", "avı başladı", "avı başlad", "bereketi başladı", "sürüler", "sürüsü", "dev "]
BOLLUK = ["bolluğu", "bereketi", "bereketli", "bolluk", "bol çıkıyor", "bol çıktı"]
AV_DESEN = r"\b(dev|iri|rekor)\b.*\bav[ıi]\b"
GENEL_HABER = ["bekliyor", "düşürdü", "azal", "yerine", "yenir", "gönderildi", "istilacı", "festival", "ikram", "sofra", "porsiyon", "umut", "ne zaman", "tarih verildi", "unutun", "gözlüyor", "iptal", "tarif"]
OLUMSUZ = ["yasak", "ceza", "kaçak", "zehir", "ölü balık", "boğuldu", "denize düştü", "kayboldu", "ithal",
           "hasret", "cinayet", "kazası", "kazada", "öldü", "mahkeme", "denetim", "kota", "bekliyor", "malatya", "darende", "tarif", "yemeği", "nasıl pişirilir"]

def kucuk(s):
    return s.replace("İ", "i").replace("I", "ı").lower()

def rss(sorgu, deneme=0):
    try:
        return list(_rss(sorgu))
    except urllib.error.HTTPError as e:
        if e.code == 429 and deneme < 2:
            time.sleep(30); return rss(sorgu, deneme + 1)
        raise

def _rss(sorgu):
    u = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": sorgu + " when:14d", "hl": "tr", "gl": "TR", "ceid": "TR:tr"})
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 ZokaPusula"})
    with urllib.request.urlopen(req, timeout=20) as r:
        d = r.read().decode("utf-8", "ignore")
    for blok in re.findall(r"<item>(.*?)</item>", d, re.S):
        g = lambda t: (re.search(rf"<{t}[^>]*>(.*?)</{t}>", blok, re.S) or [None, ""])[1]
        yield html.unescape(g("title")), g("link"), g("pubDate"), html.unescape(g("source"))

def bul(metin, sozluk):
    k = kucuk(metin); bulunan = []
    for anahtar, deger in sozluk.items():
        if re.search(r"(?<![a-zçğıöşü])" + re.escape(anahtar), k):
            bulunan.append((k.find(anahtar), anahtar, deger))
    return sorted(bulunan)

def main():
    simdi = datetime.now(timezone.utc); gorulen = set(); kayitlar = []
    sorgular = [s.format(b=b) for b in ARA_BALIK for s in SORGULAR] + GENEL
    for q in sorgular:
        try:
            for baslik, link, tarih, kaynak in rss(q):
                anahtar = kucuk(re.sub(r"\s+-\s+[^-]+$", "", baslik))[:80]
                if anahtar in gorulen: continue
                gorulen.add(anahtar)
                k = kucuk(re.sub(r"\s+-\s+[^-]+$", "", baslik))
                if any(o in k for o in OLUMSUZ): continue
                baliklar = []
                for _, _, ad in bul(baslik, {a: ad for ad, l in BALIKLAR.items() for a in l}):
                    if ad not in baliklar: baliklar.append(ad)
                yerler = bul(baslik, YERLER)
                belirsiz = {"Karagöz", "Kalkan", "Mercan", "Akya", "Barbunya", "Kılıç", "Kefal"}
                if baliklar and all(b in belirsiz for b in baliklar) and not re.search(r"balık|olta|avı|yakaladı|deniz", k):
                    continue
                if not baliklar or not yerler: continue
                try: t = parsedate_to_datetime(tarih)
                except Exception: continue
                if (simdi - t).days > 14: continue
                if any(g in k for g in GENEL_HABER): continue
                av = any(a in k for a in AV) or re.search(AV_DESEN, k)
                if any(p in k for p in PIYASA) and not av: continue   # fiyat haberi
                if not (av or any(b in k for b in BOLLUK)): continue
                tur = "av"
                ad, bolge, la, lo = yerler[0][2]
                temiz = re.sub(r"\s+-\s+[^-]+$", "", baslik).strip()
                kayitlar.append({"baliklar": baliklar, "yer": ad, "bolge": bolge, "lat": la, "lon": lo,
                                 "baslik": temiz, "kaynak": kaynak or "Haber", "link": link,
                                 "tarih": t.astimezone(timezone.utc).isoformat(), "tur": tur})
        except Exception as e:
            print("hata:", q, e)
        time.sleep(2.5)
    kayitlar.sort(key=lambda x: x["tarih"], reverse=True)
    # aynı yer + aynı balıklar için en fazla 2 haber (aynı olayın kopyaları)
    sayac = {}; tekil = []
    for x in kayitlar:
        a = (x["yer"], tuple(sorted(x["baliklar"])), x["tarih"][:10])
        sayac[a] = sayac.get(a, 0) + 1
        if sayac[a] <= 2: tekil.append(x)
    kayitlar = tekil
    with open("haberler.json", "w", encoding="utf-8") as f:
        json.dump({"guncellendi": simdi.isoformat(), "haberler": kayitlar[:150]}, f, ensure_ascii=False, indent=1)
    print(len(kayitlar), "haber yazıldı")

if __name__ == "__main__":
    main()
