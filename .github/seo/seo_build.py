#!/usr/bin/env python3
"""weway.com.tr için taranabilir (SEO) açılış sayfaları üretir.
Girdi: seo_data.json (index.html'deki DEST/COUNTRY/VIZE/REHBER/HOTEL verisi)
Çıktı (repo içine):
  /<dest>-balayi/index.html      destinasyon sayfaları
  /otel/<slug>/index.html         otel sayfaları
  /balayi-destinasyonlari/index.html  merkez sayfa
  /sitemap.xml, /robots.txt
"""
import json, os, re, html, urllib.parse, datetime

import sys
REPO = sys.argv[1] if len(sys.argv)>1 else '.'
SITE = 'https://weway.com.tr'
D = json.load(open('/tmp/seo_data.json', encoding='utf8'))
DEST = D['DEST']; DI = D['D']; H = D['H']
DAD = {d['id']: d['ad'] for d in DEST}
TODAY = datetime.date.today().isoformat()
WA = '905444741277'

def e(s): return html.escape(str(s or ''), quote=True)
def cut(s, n=155):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    if len(s) <= n: return s
    return s[:n].rsplit(' ', 1)[0].rstrip(',;:·—-') + '…'
def dest_url(i): return f'/{i}-balayi/'
def otel_url(k): return f'/otel/{k}/'
def has_page(k): h = H[k]; return bool(h.get('kisa')) and bool(h.get('odalar'))
def img(src):
    if not src: return ''
    return '/' + src.lstrip('/')
def thumb(k):
    ks = H[k].get('kapak') or []
    if not ks: return ''
    s = ks[0]['src']
    kk = re.sub(r'\.jpg$', '-k.jpg', s)
    return img(kk if os.path.exists(os.path.join(REPO, kk)) else s)
def wa_link(text): return f'https://wa.me/{WA}?text=' + urllib.parse.quote(text)
def paras(x):
    if not x: return []
    return x if isinstance(x, list) else [x]

HEAD_GA = """<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){var c=null;try{c=localStorage.getItem('wwConsent');}catch(e){}
var g=c==='granted'?'granted':'denied';
gtag('consent','default',{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:g,wait_for_update:500});})();
gtag('js',new Date());
gtag('config','G-TMJ5FWZZDK');
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-TMJ5FWZZDK"></script>"""

FOOT_JS = """<div id="wwCk" role="dialog" aria-label="Çerez tercihi" style="display:none;position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:560px;margin:0 auto;background:#fff;color:#1c2430;border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,.18);padding:18px 20px;font:14px/1.6 Montserrat,system-ui,sans-serif">
<p style="margin:0 0 12px;text-align:justify">Sitemizi geliştirmek ve size uygun balayı önerilerini gösterebilmek için çerezler kullanıyoruz. Ziyaret istatistikleri (Google Analytics) ve reklam ölçümü (Google Ads) için onayınızı rica ederiz; dilediğiniz zaman tarayıcı ayarlarınızdan değiştirebilirsiniz.</p>
<div style="display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap"><button type="button" id="wwCkNo" style="padding:9px 16px;border-radius:999px;border:1px solid #c9a96a;background:#fff;color:#1c2430;font:600 13px Montserrat,system-ui,sans-serif;cursor:pointer">Reddet</button><button type="button" id="wwCkYes" style="padding:9px 18px;border-radius:999px;border:0;background:#c9a96a;color:#fff;font:600 13px Montserrat,system-ui,sans-serif;cursor:pointer">Kabul et</button></div></div>
<script>
(function(){
var b=document.getElementById('wwCk'),c=null;try{c=localStorage.getItem('wwConsent');}catch(e){}
function set(v){try{localStorage.setItem('wwConsent',v);}catch(e){}gtag('consent','update',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v});b.style.display='none';}
if(!c)b.style.display='block';
document.getElementById('wwCkYes').onclick=function(){set('granted');};
document.getElementById('wwCkNo').onclick=function(){set('denied');};
function ctx(){var p=location.pathname.replace(/^\\/|\\/$/g,'');return p.replace(/^otel\\//,'')||'anasayfa';}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var u=a.getAttribute('href')||'';
if(u.indexOf('wa.me/')>-1)gtag('event','whatsapp_click',{sayfa:ctx(),link_url:'wa.me'});
else if(u.indexOf('tel:')===0)gtag('event','phone_click',{sayfa:ctx()});
else if(u.indexOf('mailto:')===0)gtag('event','email_click',{sayfa:ctx()});},true);
})();
</script>"""

CSS = """*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#0b1220;color:#e9e4d8;font:16px/1.75 Montserrat,system-ui,-apple-system,sans-serif}
a{color:#d9bd84}a:hover{color:#f0d9a6}
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 24px;border-bottom:1px solid rgba(201,169,106,.18)}
.top .logo{font:600 20px/1 'Playfair Display',Georgia,serif;letter-spacing:.06em;color:#f3ead8;text-decoration:none}
.top .logo span{font:500 11px/1 Montserrat,sans-serif;letter-spacing:.3em;color:#c9a96a;margin-left:8px}
.top nav a{font-size:13px;margin-left:18px;text-decoration:none;color:#cfc6b4}
main{max-width:1060px;margin:0 auto;padding:28px 22px 60px}
.crumb{font-size:12px;color:#9aa3b2;margin-bottom:10px}.crumb a{color:#9aa3b2;text-decoration:none}
.eyebrow{font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:#c9a96a;margin:0}
h1{font:500 clamp(32px,5vw,52px)/1.12 'Playfair Display',Georgia,serif;color:#f6efe1;margin:6px 0 14px}
h2{font:500 28px/1.25 'Playfair Display',Georgia,serif;color:#f6efe1;margin:44px 0 14px}
h3{font:600 17px/1.4 Montserrat,sans-serif;color:#f1e7d2;margin:0 0 6px}
.lead{font-size:19px;color:#ddd5c4;max-width:820px;text-align:left}
@media(max-width:640px){p{text-align:left}.lead{font-size:17px}}
p{margin:0 0 14px;text-align:justify}
.hero{width:100%;aspect-ratio:16/8;object-fit:cover;border-radius:16px;margin:18px 0 8px;background:#152036}
.cap{font-size:12px;color:#8892a3;margin:0 0 6px}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin:22px 0}
.facts div{background:rgba(255,255,255,.04);border:1px solid rgba(201,169,106,.16);border-radius:12px;padding:12px 14px}
.facts b{display:block;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#c9a96a;font-weight:600}
.facts span{font-size:15px;color:#efe8da}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:26px 0}
.btn{display:inline-block;padding:13px 22px;border-radius:999px;text-decoration:none;font-weight:600;font-size:14px}
.btn.gold{background:#c9a96a;color:#0b1220}.btn.gold:hover{background:#dcbf85;color:#0b1220}
.btn.line{border:1px solid #c9a96a;color:#e9d6ac}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
.card{background:rgba(255,255,255,.035);border:1px solid rgba(201,169,106,.14);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;display:flex;flex-direction:column}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover;background:#152036}
.card .in{padding:14px 16px 16px}.card .k{font-size:12px;color:#c9a96a;margin-bottom:4px}
.card p{font-size:14px;line-height:1.6;color:#cfc8b8;text-align:left;margin:0}
.card:hover{border-color:#c9a96a}
ul.list{padding-left:20px;margin:0 0 14px}ul.list li{margin:4px 0}
.rooms{columns:2 280px;padding-left:20px}.rooms li{break-inside:avoid;margin:3px 0}
.box{background:rgba(201,169,106,.08);border:1px solid rgba(201,169,106,.3);border-radius:14px;padding:18px 20px;margin:16px 0}
.months{display:grid;grid-template-columns:repeat(12,1fr);gap:4px;margin:10px 0 14px;font-size:11px;text-align:center}
.months div{padding:8px 0;border-radius:6px;background:#1b2639;color:#9aa3b2}.months .m3{background:#c9a96a;color:#0b1220}.months .m2{background:#6e5b38;color:#f4ead6}
details{border-bottom:1px solid rgba(201,169,106,.18);padding:12px 0}summary{cursor:pointer;font-weight:600;color:#f1e7d2}
details p{margin:10px 0 0}
.note{font-size:13px;color:#9aa3b2}
footer{border-top:1px solid rgba(201,169,106,.18);padding:30px 22px 90px;font-size:13px;color:#9aa3b2}
footer .w{max-width:1060px;margin:0 auto}footer a{color:#cdb68a;text-decoration:none}
.dl{columns:3 180px;padding:0;list-style:none}.dl li{margin:3px 0}
"""

def page(path, title, desc, body, ld, og_img=''):
    canon = SITE + path
    og = f'<meta property="og:image" content="{e(SITE + og_img)}">' if og_img else ''
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    dests = ''.join(f'<li><a href="{dest_url(d["id"])}">{e(d["ad"])} balayı</a></li>' for d in DEST)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
{HEAD_GA}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Weway Balayı">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canon)}">{og}
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500&family=Montserrat:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
{lds}
</head>
<body>
<header class="top"><a class="logo" href="/">WEWAY<span>BALAYI</span></a><nav><a href="/balayi-destinasyonlari/">Destinasyonlar</a><a href="{e(wa_link('Merhaba Weway Balayı, balayımız için bilgi almak istiyoruz.'))}" target="_blank" rel="noopener">WhatsApp</a></nav></header>
<main>
{body}
</main>
<footer><div class="w">
<p><b style="color:#e9d6ac">Weway Balayı</b> · Weway Turizm ve Seyahat Yatırımları Hizmetleri Ltd. Şti. · TÜRSAB Belge No: 11050<br>
Esentepe Mah. Yüzbaşı Kaya Aldoğan Sok. No: 4, Gayrettepe, Şişli / İstanbul · <a href="tel:+905444741277">+90 544 474 12 77</a> · <a href="mailto:balayi@weway.com.tr">balayi@weway.com.tr</a> · <a href="https://www.instagram.com/wewaybalayi/" rel="noopener" target="_blank">Instagram</a></p>
<p style="margin-top:14px">Balayı destinasyonları</p><ul class="dl">{dests}</ul>
</div></footer>
{FOOT_JS}
</body>
</html>
"""

ORG = {"@context": "https://schema.org", "@type": "TravelAgency", "@id": SITE + "/#weway",
       "name": "Weway Balayı", "legalName": "Weway Turizm ve Seyahat Yatırımları Hizmetleri Ltd. Şti.",
       "url": SITE + "/", "telephone": "+90-544-474-12-77", "email": "balayi@weway.com.tr",
       "address": {"@type": "PostalAddress", "streetAddress": "Esentepe Mah. Yüzbaşı Kaya Aldoğan Sok. No: 4, Gayrettepe",
                   "addressLocality": "Şişli", "addressRegion": "İstanbul", "addressCountry": "TR"},
       "sameAs": ["https://www.instagram.com/wewaybalayi/"],
       "description": "Lüks ve butik, kişiye özel balayı organizasyonu. TÜRSAB Belge No 11050.",
       "areaServed": "TR"}

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def crumb_html(items):
    return '<div class="crumb">' + ' › '.join(f'<a href="{u}">{e(n)}</a>' for n, u in items) + '</div>'


def _sv(w):
    for ch in reversed(w.lower()):
        if ch in 'aıou': return 'a'
        if ch in 'eiöü': return 'e'
    return 'e'
def LOC(w):
    v=_sv(w); last=w.lower()[-1]
    return w+'’'+('t' if last in 'çfhkpsşt' else 'd')+v
def DAT(w):
    v=_sv(w); last=w.lower()[-1]
    return w+'’'+('y'+v if last in 'aeıioöuü' else v)

AY = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara']

def facts_html(facts):
    if not facts: return ''
    return '<div class="facts">' + ''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in facts) + '</div>'

def hotel_card(k):
    h = H[k]; t = thumb(k)
    im = f'<img src="{e(t)}" alt="{e(h["ad"])}" loading="lazy" width="640" height="360">' if t else ''
    return (f'<a class="card" href="{otel_url(k)}">{im}<div class="in"><div class="k">{e(h.get("atol") or DAD.get(h["ulke"], ""))}</div>'
            f'<h3>{e(h["ad"])}</h3><p>{e(cut(h.get("kisa"), 170))}</p></div></a>')

urls = []

# ---------- destinasyon sayfaları ----------
for d in DEST:
    i, ad = d['id'], d['ad']
    c = (DI.get(i) or {}).get('c') or {}
    v = (DI.get(i) or {}).get('v') or {}
    r = (DI.get(i) or {}).get('r') or {}
    hk = [k for k in H if H[k]['ulke'] == i and has_page(k)]
    hl = [k for k in H if H[k]['ulke'] == i and not has_page(k)]  # sitede listelenen, ayrıntı sayfası henüz olmayan oteller
    path = dest_url(i)
    # Search Console (Ara 2026): "<yer> balayı otelleri", "<yer> bölgesindeki balayına uygun tatil köyleri", "<yer> vize istiyor mu" sorguları
    title = f'{ad} Balayı 2027 · Balayı Otelleri, Vize, En İyi Zaman | Weway'
    if len(title) > 70: title = f'{ad} Balayı 2027 · Balayı Otelleri ve Vize | Weway'
    vz = (v.get('b') or '').strip().rstrip('.') if v else ''
    otel_cumle = (f'{len(hk)} seçkin balayı oteli, oda tipleri ve balayı ikramları.' if hk else
                  (f'{", ".join(H[k]["ad"] for k in hl[:3])} gibi seçkin balayı otelleri.' if hl else 'balayı otelleri ve öneriler.'))
    desc = cut(f'{ad} balayı rehberi: {otel_cumle}' + (f' Vize: {vz}.' if vz else '') + f' {c.get("lead", "")}', 158)
    first_img = thumb(hk[0]) if hk else ''
    b = [crumb_html([('Weway Balayı', '/'), ('Destinasyonlar', '/balayi-destinasyonlari/'), (f'{ad} balayı', path)])]
    if c.get('eyebrow'): b.append(f'<p class="eyebrow">{e(c["eyebrow"])}</p>')
    b.append(f'<h1>{e(ad)} Balayı</h1>')
    if c.get('lead'): b.append(f'<p class="lead">{e(c["lead"])}</p>')
    b.append(f'<div class="cta"><a class="btn gold" href="{e(wa_link(f"Merhaba Weway Balayı, {ad} balayı için fiyat ve öneri almak istiyoruz."))}" target="_blank" rel="noopener">WhatsApp’tan {e(ad)} balayı teklifi alın</a>'
             f'<a class="btn line" href="/#{e(i)}">İnteraktif {e(ad)} sayfası</a></div>')
    b.append(facts_html(c.get('facts')))
    if c.get('about'):
        b.append(f'<h2>{e(LOC(ad))} balayı</h2>' + ''.join(f'<p>{e(p)}</p>' for p in paras(c['about'])))
    if c.get('months') or c.get('bestNote'):
        b.append(f'<h2>{e(ad)} balayı için en iyi zaman</h2>')
        if c.get('months') and len(c['months']) == 12:
            b.append('<div class="months">' + ''.join(f'<div class="m{m}">{AY[j]}</div>' for j, m in enumerate(c['months'])) + '</div>')
        if c.get('bestNote'): b.append(f'<p>{e(c["bestNote"])}</p>')
    if v:
        b.append(f'<h2>{e(ad)} vizesi (Türk vatandaşları)</h2><div class="box"><b>{e(v.get("b"))}</b><br>{e(v.get("d"))}</div>')
    if c.get('routes'):
        b.append(f'<h2>{e(DAT(ad))} nasıl gidilir?</h2><ul class="list">' + ''.join(f'<li><b>{e(x[0])}:</b> {e(x[1])}</li>' for x in c['routes'] if len(x) >= 2) + '</ul>')
    if r.get('gor'):
        b.append(f'<h2>{e(LOC(ad))} görülecek yerler</h2><ul class="list">' + ''.join(f'<li><b>{e(x[0])}:</b> {e(x[1])}</li>' for x in r['gor'] if len(x) >= 2) + '</ul>')
    if hk:
        b.append(f'<h2>{e(ad)} balayı otelleri</h2><p>Weway olarak her oteli resmi kaynaklarından inceledik: oda ve villa tipleri, restoranlar, spa, aktiviteler ve otellerin balayı ikramları otel sayfalarında.</p>')
        b.append('<div class="cards">' + ''.join(hotel_card(k) for k in hk) + '</div>')
    if hl:
        b.append((f'<h2>{e(ad)} balayı otelleri</h2>' if not hk else f'<h3>{e(LOC(ad))} önerdiğimiz diğer oteller</h3>')
                 + '<ul class="list">' + ''.join(f'<li>{e(H[k]["ad"])}</li>' for k in hl) + '</ul>'
                 + f'<p>Bu otellerin oda tipleri ve güncel fiyatları için <a href="/#{e(i)}">interaktif {e(ad)} sayfamıza</a> bakabilir ya da WhatsApp’tan bize yazabilirsiniz.</p>')
    # SSS
    faq = []
    if v: faq.append((f'{ad} vize istiyor mu? (Türk vatandaşları için balayı vizesi)', f'{v.get("b", "")}. {v.get("d", "")}'.strip()))
    fd = dict(tuple(x) for x in (c.get('facts') or []) if len(x) == 2)
    if fd.get('Uçuş'): faq.append((f'İstanbul’dan {DAT(ad)} uçuş kaç saat?', f'{fd["Uçuş"]}.'))
    if c.get('bestNote'): faq.append((f'{DAT(ad)} balayına ne zaman gidilmeli?', c['bestNote']))
    if fd.get('Saat farkı'): faq.append((f'{ad} ile Türkiye arasındaki saat farkı ne kadar?', fd['Saat farkı'] + '.'))
    if not hk and hl: faq.append((f'{ad} balayı için hangi otelleri öneriyorsunuz?', f'{ad} için önerdiğimiz oteller: ' + ', '.join(H[k]['ad'] for k in hl[:6]) + (' ve diğerleri.' if len(hl) > 6 else '.')))
    if hk: faq.append((f'{ad} balayı için hangi otelleri öneriyorsunuz?', f'Sitemizde {ad} için {len(hk)} seçkin otel bulunuyor: ' + ', '.join(H[k]['ad'] for k in hk[:6]) + (' ve diğerleri.' if len(hk) > 6 else '.')))
    faq.append((f'{ad} balayı fiyatları ne kadar?', 'Fiyat; otel, oda/villa tipi, tarih, gece sayısı ve uçuşa göre değişir. Tarihlerinizi WhatsApp’tan ya da formdan iletin, size özel fiyatı aynı gün gönderelim.'))
    b.append(f'<h2>{e(ad)} balayı hakkında sık sorulanlar</h2>' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq))
    b.append(f'<div class="cta"><a class="btn gold" href="{e(wa_link(f"Merhaba Weway Balayı, {ad} balayı için fiyat ve öneri almak istiyoruz."))}" target="_blank" rel="noopener">{e(ad)} balayı için fiyat alın</a></div>')
    ld = [ORG, crumbs([('Weway Balayı', '/'), ('Destinasyonlar', '/balayi-destinasyonlari/'), (f'{ad} balayı', path)]),
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "TouristDestination", "name": ad, "description": c.get('lead', ''), "url": SITE + path}]
    os.makedirs(REPO + path, exist_ok=True)
    open(REPO + path + 'index.html', 'w', encoding='utf8').write(page(path, title, desc, '\n'.join(b), ld, first_img))
    urls.append((path, '0.9'))

# ---------- otel sayfaları ----------
n_otel = 0
for k, h in H.items():
    if not has_page(k): continue
    ad, i = h['ad'], h['ulke']; dad = DAD.get(i, '')
    path = otel_url(k)
    # Otel adında ülke zaten geçiyorsa tekrar etme (ör. "Castaway Island, Fiji")
    base = ad if dad and dad.lower() in ad.lower() else (f'{ad}, {dad}' if dad else ad)
    title = f'{base} Balayı · Odalar ve İkramlar | Weway Balayı'
    if len(title) > 70: title = f'{base} Balayı | Weway Balayı'
    if len(title) > 70: title = f'{ad} Balayı | Weway'
    desc = cut(f'{base} balayı: {h.get("kisa", "")}', 158)
    ks = h.get('kapak') or []
    b = [crumb_html([('Weway Balayı', '/'), (f'{dad} balayı', dest_url(i)), (ad, path)])]
    b.append(f'<p class="eyebrow">{e(dad)} · {e(h.get("atol") or "")}</p><h1>{e(ad)}</h1><p class="lead">{e(h.get("kisa"))}</p>')
    if ks:
        b.append(f'<img class="hero" src="{e(img(ks[0]["src"]))}" alt="{e(ks[0].get("yer") or ad)}" width="1280" height="640" fetchpriority="high">')
        if ks[0].get('kredi'): b.append(f'<p class="cap">{e(ks[0].get("yer", ""))} · {e(ks[0]["kredi"])}</p>')
    wtxt = f'Merhaba Weway Balayı, {ad} ({dad}) için balayı fiyatı almak istiyoruz.'
    b.append(f'<div class="cta"><a class="btn gold" href="{e(wa_link(wtxt))}" target="_blank" rel="noopener">WhatsApp’tan fiyat alın</a>'
             f'<a class="btn line" href="/#otel-{e(k)}">Fotoğraflar, menüler ve videolar</a></div>')
    b.append(facts_html(h.get('facts')))
    if h.get('tanitim'):
        b.append(f'<h2>{e(ad)} hakkında</h2>' + ''.join(f'<p>{e(p)}</p>' for p in paras(h['tanitim'])))
    bl = h.get('balayi')
    if isinstance(bl, dict) and (bl.get('liste') or bl.get('sart')):
        b.append(f'<h2>{e(ad)} balayı ikramları</h2><div class="box">')
        if bl.get('liste'): b.append('<ul class="list">' + ''.join(f'<li>{e(x)}</li>' for x in bl['liste']) + '</ul>')
        if bl.get('sart'): b.append(f'<p class="note">{e(bl["sart"])}</p>')
        if bl.get('not'): b.append(f'<p class="note">{e(bl["not"])}</p>')
        b.append('</div>')
    if h.get('odalar'):
        b.append(f'<h2>Oda ve villa tipleri</h2><p>{e(LOC(ad))} {len(h["odalar"])} konaklama tipi bulunuyor. Fotoğraflar, metrekare ve kat planları <a href="/#otel-{e(k)}">interaktif otel sayfasında</a>.</p>')
        b.append('<ul class="rooms">' + ''.join(f'<li>{e(o)}</li>' for o in h['odalar']) + '</ul>')
    if isinstance(h.get('yemek'), list) and h['yemek']:
        b.append('<h2>Restoranlar ve barlar</h2>')
        for y in h['yemek']:
            if isinstance(y, list) and y:
                b.append(f'<h3>{e(y[0])}</h3>' + (f'<p>{e(y[1])}</p>' if len(y) > 1 and y[1] else ''))
    for key, lab in (('spa', 'Spa'), ('aktivite', 'Aktiviteler')):
        x = h.get(key)
        if isinstance(x, dict) and (x.get('metin') or x.get('alt')):
            b.append(f'<h2>{e(x.get("baslik") or lab)}</h2>')
            if x.get('alt'): b.append(f'<p><i>{e(x["alt"])}</i></p>')
            for p in paras(x.get('metin'))[:2]: b.append(f'<p>{e(p)}</p>')
    od = h.get('oduller')
    if isinstance(od, list) and od:
        b.append('<h2>Ödüller</h2><ul class="list">' + ''.join(f'<li><b>{e(o.get("ad"))}</b> · {e(o.get("kurum"))} {e(o.get("yil"))}</li>' for o in od if isinstance(o, dict)) + '</ul>')
    if len(ks) > 1:
        b.append('<div class="cards" style="margin-top:30px">' + ''.join(f'<div class="card"><img src="{e(img(x["src"]))}" alt="{e(x.get("yer") or ad)}" loading="lazy" width="640" height="360"><div class="in"><p>{e(x.get("yer", ""))}</p></div></div>' for x in ks[1:5]) + '</div>')
    others = [x for x in H if H[x]['ulke'] == i and x != k and has_page(x)][:6]
    if others:
        b.append(f'<h2>{e(LOC(dad))} diğer balayı otelleri</h2><div class="cards">' + ''.join(hotel_card(x) for x in others) + '</div>')
    b.append(f'<div class="cta"><a class="btn gold" href="{e(wa_link(wtxt))}" target="_blank" rel="noopener">{e(ad)} için fiyat alın</a><a class="btn line" href="{dest_url(i)}">{e(dad)} balayı rehberi</a></div>')
    if h.get('not'): b.append(f'<p class="note">{e(h["not"])}</p>')
    hotel_ld = {"@context": "https://schema.org", "@type": "Resort", "name": ad, "description": h.get('kisa', ''),
                "url": SITE + path, "address": {"@type": "PostalAddress", "addressRegion": h.get('atol') or dad, "addressCountry": dad}}
    if ks: hotel_ld["image"] = [SITE + img(x['src']) for x in ks[:4]]
    if isinstance(od, list) and od: hotel_ld["award"] = [f'{o.get("ad")} ({o.get("kurum")}, {o.get("yil")})' for o in od if isinstance(o, dict)]
    ld = [ORG, crumbs([('Weway Balayı', '/'), (f'{dad} balayı', dest_url(i)), (ad, path)]), hotel_ld]
    os.makedirs(REPO + path, exist_ok=True)
    open(REPO + path + 'index.html', 'w', encoding='utf8').write(page(path, title, desc, '\n'.join(b), ld, img(ks[0]['src']) if ks else ''))
    urls.append((path, '0.7')); n_otel += 1

# ---------- merkez sayfa ----------
path = '/balayi-destinasyonlari/'
b = [crumb_html([('Weway Balayı', '/'), ('Destinasyonlar', path)]),
     '<p class="eyebrow">Kişiye özel · lüks · butik</p><h1>Balayı Destinasyonları</h1>',
     '<p class="lead">Maldivler’in su üstü villalarından Bora Bora’ya, Bali’nin orman resortlarından Santorini’nin kaldera manzarasına: Weway Balayı’nın seçtiği balayı rotaları ve otelleri. Grup turu yok; uçak, transfer, otel ve deneyimler size özel planlanır.</p>',
     '<div class="cards">']
for d in DEST:
    c = (DI.get(d['id']) or {}).get('c') or {}
    hk = [k for k in H if H[k]['ulke'] == d['id'] and has_page(k)]
    t = thumb(hk[0]) if hk else ''
    im = f'<img src="{e(t)}" alt="{e(d["ad"])} balayı" loading="lazy" width="640" height="360">' if t else ''
    b.append(f'<a class="card" href="{dest_url(d["id"])}">{im}<div class="in"><div class="k">{e(c.get("eyebrow", ""))} · {len(hk)} otel</div><h3>{e(d["ad"])} balayı</h3><p>{e(cut(c.get("lead"), 160))}</p></div></a>')
b.append('</div>')
os.makedirs(REPO + path, exist_ok=True)
open(REPO + path + 'index.html', 'w', encoding='utf8').write(page(path, 'Balayı Destinasyonları 2027 · Lüks ve Kişiye Özel Balayı | Weway Balayı',
     'Maldivler, Bali, Bora Bora, Seyşeller, Mauritius, Santorini ve daha fazlası: Weway Balayı’nın seçtiği balayı destinasyonları ve otelleri. TÜRSAB 11050.',
     '\n'.join(b), [ORG, crumbs([('Weway Balayı', '/'), ('Destinasyonlar', path)])]))
urls.insert(0, (path, '0.9'))
urls.insert(0, ('/', '1.0'))

# ---------- sitemap / robots ----------
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
import subprocess
def lastmod(u):
    # Sayfa dosyası çalışma ağacında değiştiyse bugün; değilse son commit tarihi (Google'a doğru tarih verilsin)
    f = 'index.html' if u == '/' else u.strip('/') + '/index.html'
    try:
        if subprocess.run(['git', '-C', REPO, 'diff', '--quiet', 'HEAD', '--', f]).returncode != 0: return TODAY
        if subprocess.run(['git', '-C', REPO, 'ls-files', '--error-unmatch', f], capture_output=True).returncode != 0: return TODAY
        d = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%cs', '--', f], capture_output=True, text=True).stdout.strip()
        return d or TODAY
    except Exception:
        return TODAY
for u, pr in urls:
    sm.append(f'<url><loc>{SITE}{u}</loc><lastmod>{lastmod(u)}</lastmod><priority>{pr}</priority></url>')
sm.append('</urlset>')
open(REPO + '/sitemap.xml', 'w', encoding='utf8').write('\n'.join(sm) + '\n')
open(REPO + '/robots.txt', 'w', encoding='utf8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print('destinasyon', len(DEST), 'otel', n_otel, 'url', len(urls))
