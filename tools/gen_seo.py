"""Generate crawler/LLM-friendly files from index.html.

Outputs (all regenerated on every deploy):
  equipment/index.html            English+Arabic inventory list
  equipment/<slug>/index.html     one static page per machine (Product JSON-LD)
  faq/index.html                  FAQ page (FAQPage JSON-LD)
  llms.txt, llms-full.txt         summaries for AI assistants
  inventory.json                  machine-readable inventory
  sitemap.xml, robots.txt
"""
import os, re, json, html, datetime, sys
sys.path.insert(0, os.path.dirname(__file__))
from extract import machines

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SITE = 'https://bat-uae.com'
NAME = 'BAT Construction Equipment Trading'
NAME_AR = 'بي إيه تي لتجارة معدات البناء'
TEL = '+971565566680'; TEL_H = '+971 56 556 6680'
TEL_DE = '+4917681178782'; TEL_DE_H = '+49 176 81178782'
WA = 'https://wa.me/971565566680'
EMAIL = 'bat.used.equipment@gmail.com'
IG = 'https://www.instagram.com/bat_equipment'
FB = 'https://www.facebook.com/share/1Eu3PqussQ/'
LOGO = SITE + '/img/9b9edc2f0322.jpg'
TODAY = datetime.date.today().isoformat()

CAT = {
    'piling':   ('Piling rigs (rotary drilling rigs)', 'معدات حفر الأساسات (حفارات الخوازيق الدورانية)', 'Rotary drilling rig'),
    'cranes':   ('Crawler cranes', 'الرافعات الزاحفة (كرينات الزنجير)', 'Crawler crane'),
    'drilling': ('Pile driving equipment', 'معدات دق الخوازيق', 'Piling rig'),
    'other':    ('Other equipment', 'معدات أخرى', 'Construction machine'),
}
ORDER = ['piling', 'cranes', 'drilling', 'other']

e = html.escape
def slug(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
def esc_json(o): return json.dumps(o, ensure_ascii=False).replace('</', '<\\/')

src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
EN = machines(src, 'en'); AR = {m['id']: m for m in machines(src, 'ar')}
_ord = {mid: n for n, mid in enumerate(re.findall(r'class="listingcard" href="#en-([a-z0-9]+)"', src))}
EN.sort(key=lambda m: _ord.get(m['id'], 999))
for m in EN:
    m['cat'] = m['cat'] if m['cat'] in CAT else 'other'
    m['slug'] = slug(m['title'])
    m['sub'] = m['sub'] or CAT[m['cat']][2]
    m['ar'] = AR.get(m['id'], {})
    m['brand'] = m['title'].split()[0]
    m['model'] = re.sub(r'\s+–.*$', '', m['title'])
    m['url'] = f"{SITE}/equipment/{m['slug']}/"
    m['sale'] = any('sale' in t.lower() for t in m['tags']) or not m['tags']
    m['rent'] = any('rent' in t.lower() for t in m['tags'])
    m['new'] = any(t.lower() == 'new' for t in m['tags'])
    yr = re.search(r'(20\d\d)', m['title']); m['year'] = yr.group(1) if yr else ''

def avail(m):
    a = []
    if m['sale']: a.append('for sale')
    if m['rent']: a.append('for rent')
    return ' & '.join(a) or 'for sale'

def summary(m):
    sp = '; '.join(f'{k}: {v}' for k, v in m['specs'])
    cond = 'new (zero hours)' if m['new'] else ''
    return f"{m['model']} ({m['year']}) – {m['sub']}, {avail(m)}{', ' + cond if cond else ''}. {sp}. Location: Dubai, UAE. Price on request."

CSS = '''body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;color:#16191e;background:#f4f5f7;line-height:1.55}
a{color:#0b57d0}header,footer{background:#16191e;color:#fff}header .w,footer .w{display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
header a,footer a{color:#fff;text-decoration:none}.w{max-width:1100px;margin:auto;padding:16px}h1{font-size:30px;margin:8px 0}
.crumb{font-size:14px;color:#555}.card{background:#fff;border-radius:12px;padding:20px;margin:16px 0;box-shadow:0 1px 3px #0001}
table{border-collapse:collapse;width:100%}td,th{padding:8px;border-bottom:1px solid #eee;text-align:start;vertical-align:top}th{width:40%;color:#555;font-weight:600}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}.gal img{width:100%;height:170px;object-fit:cover;border-radius:8px;background:#ddd}
.btn{display:inline-block;background:#f5c518;color:#16191e;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none;margin:4px 6px 4px 0}.wa{background:#25d366;color:#fff}
.tag{display:inline-block;background:#f5c518;border-radius:6px;padding:2px 8px;font-size:13px;font-weight:700;margin-inline-end:6px}.new{background:#1fa855;color:#fff}
.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}.list a{color:inherit;text-decoration:none}.list img{width:100%;height:190px;object-fit:cover;border-radius:8px}
[dir=rtl]{font-family:Cairo,Tahoma,Arial,sans-serif}video{width:100%;max-width:520px;border-radius:8px}'''

def page(title, desc, canon, body, ld, lang='en'):
    lds = ''.join(f'<script type="application/ld+json">{esc_json(x)}</script>' for x in ld)
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website">
<link rel="alternate" type="text/plain" title="llms.txt" href="/llms.txt"><style>{CSS}</style>{lds}</head><body>
<header><div class="w"><a href="/"><b>BAT</b> · Construction Equipment Trading – Dubai</a><nav><a href="/">Home</a> · <a href="/equipment/">Equipment</a> · <a href="/faq/">FAQ</a> · <a href="{WA}">WhatsApp</a></nav></div></header>
<main class="w">{body}</main>
<footer><div class="w"><div><b>{NAME}</b><br>Dubai, United Arab Emirates<br><a href="tel:{TEL}">{TEL_H}</a> · <a href="tel:{TEL_DE}">{TEL_DE_H}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><a href="{WA}">WhatsApp</a> · <a href="{IG}">Instagram</a> · <a href="{FB}">Facebook</a></div></div></footer></body></html>'''

ORG = {"@type": ["LocalBusiness", "Organization"], "@id": SITE + "/#org", "name": NAME, "alternateName": ["BAT Equipment", "BAT UAE", "BAT Heavy Equipment", NAME_AR],
       "url": SITE + "/", "logo": LOGO, "image": LOGO, "telephone": TEL, "email": EMAIL,
       "address": {"@type": "PostalAddress", "addressLocality": "Dubai", "addressCountry": "AE"},
       "areaServed": [{"@type": "Country", "name": "United Arab Emirates"}, "Worldwide"],
       "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59"},
       "contactPoint": [{"@type": "ContactPoint", "telephone": TEL, "contactType": "sales", "availableLanguage": ["Arabic", "English", "German", "Hindi", "Chinese", "French"]},
                        {"@type": "ContactPoint", "telephone": TEL_DE, "contactType": "sales", "areaServed": "DE", "availableLanguage": ["German", "Arabic", "English"]}],
       "knowsAbout": ["piling rigs", "rotary drilling rigs", "crawler cranes", "pile driving equipment", "construction equipment sale", "construction equipment rental", "BAUER", "SANY", "XCMG", "Zoomlion"],
       "description": "Sale and rental of construction equipment in Dubai, UAE: piling rigs (rotary drilling rigs), crawler cranes and pile driving equipment from BAUER, SANY, XCMG and Zoomlion.",
       "sameAs": [IG, FB]}

def product_ld(m):
    imgs = [SITE + '/' + i for i in m['imgs'][:8]]
    offers = []
    if m['sale']: offers.append({"@type": "Offer", "businessFunction": "http://purl.org/goodrelations/v1#Sell"})
    if m['rent']: offers.append({"@type": "Offer", "businessFunction": "http://purl.org/goodrelations/v1#LeaseOut"})
    for o in offers:
        o.update({"availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/" + ("NewCondition" if m['new'] else "UsedCondition"),
                  "seller": {"@id": SITE + "/#org"}, "url": m['url'], "areaServed": "AE", "description": "Price on request via WhatsApp " + TEL_H})
    return {"@context": "https://schema.org", "@type": "Product", "name": m['model'], "url": m['url'], "image": imgs,
            "brand": {"@type": "Brand", "name": m['brand']}, "model": m['model'].split(' ', 1)[-1], "category": CAT[m['cat']][0],
            "description": summary(m), "productionDate": m['year'] or None,
            "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in m['specs']], "offers": offers}

def tags_html(m):
    t = f'<span class="tag">{e(avail(m).capitalize())}</span>'
    return t + ('<span class="tag new">New</span>' if m['new'] else '')

os.makedirs(os.path.join(ROOT, 'equipment'), exist_ok=True)
# clean stale machine pages
for d in os.listdir(os.path.join(ROOT, 'equipment')):
    p = os.path.join(ROOT, 'equipment', d)
    if os.path.isdir(p) and d not in {m['slug'] for m in EN}:
        for f in os.listdir(p): os.remove(os.path.join(p, f))
        os.rmdir(p)

for m in EN:
    ar = m['ar']
    rows = ''.join(f'<tr><th>{e(k)}</th><td>{e(v)}</td></tr>' for k, v in m['specs'])
    rows_ar = ''.join(f'<tr><th>{e(k)}</th><td>{e(v)}</td></tr>' for k, v in ar.get('specs', []))
    gal = ''.join(f'<img loading="lazy" src="/{i}" alt="{e(m["model"])} photo {n+1}">' for n, i in enumerate(m['imgs']))
    vids = ''.join(f'<video controls preload="none" src="/{v}"></video>' for v in m['vids'])
    wa = f"{WA}?text={html.escape('Hello BAT, I am interested in ' + m['title'])}".replace(' ', '%20')
    body = f'''<p class="crumb"><a href="/">Home</a> › <a href="/equipment/">Equipment</a> › {e(CAT[m['cat']][0])}</p>
<h1>{e(m['title'])}</h1><p>{tags_html(m)} {e(m['sub'])} – {e(avail(m))} in Dubai, UAE.</p>
<div class="card"><p>{e(summary(m))}</p><table>{rows}<tr><th>Category</th><td>{e(CAT[m['cat']][0])}</td></tr><tr><th>Location</th><td>Dubai, United Arab Emirates</td></tr><tr><th>Price</th><td>On request</td></tr></table>
<p><a class="btn wa" href="{wa}">Ask on WhatsApp</a><a class="btn" href="tel:{TEL}">Call {TEL_H}</a><a class="btn" href="/#en-{m['id']}">View on main site</a></p></div>
<div class="card"><h2>Photos</h2><div class="gal">{gal}</div>{('<h2>Videos</h2>' + vids) if vids else ''}</div>
<div class="card" dir="rtl" lang="ar"><h2>{e(ar.get('title', m['title']))}</h2><p>{e(ar.get('sub', ''))} – {e(' · '.join(ar.get('tags', [])))} – دبي، الإمارات. السعر عند الطلب.</p><table>{rows_ar}</table>
<p><a class="btn wa" href="{wa}">تواصل عبر واتساب</a><a class="btn" href="/#ar-{m['id']}">عرض في الموقع</a></p></div>'''
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Equipment", "item": SITE + "/equipment/"},
        {"@type": "ListItem", "position": 3, "name": m['title'], "item": m['url']}]}
    title = f"{m['title']} {m['sub']} {avail(m)} in Dubai, UAE | BAT"
    d = os.path.join(ROOT, 'equipment', m['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
        page(title, summary(m)[:300], m['url'], body, [product_ld(m), bc, {"@context": "https://schema.org", **ORG}]))

# inventory page
sections = ''
for c in ORDER:
    ms = [m for m in EN if m['cat'] == c]
    if not ms: continue
    cards = ''.join(f'''<a class="card" href="/equipment/{m['slug']}/"><img loading="lazy" src="/{m['imgs'][0] if m['imgs'] else 'img/9b9edc2f0322.jpg'}" alt="{e(m['model'])}">
<h3>{e(m['title'])}</h3><p>{tags_html(m)}<br>{e(m['sub'])} · {e('; '.join(f'{k}: {v}' for k, v in m['specs'][:4]))}</p></a>''' for m in ms)
    sections += f'<h2>{e(CAT[c][0])} <span dir="rtl" lang="ar">– {e(CAT[c][1])}</span></h2><div class="list">{cards}</div>'
inv_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "BAT equipment inventory – Dubai", "numberOfItems": len(EN),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": m['url'], "name": m['title']} for i, m in enumerate(EN)]}
body = f'''<h1>Construction equipment for sale and rental in Dubai</h1>
<p>{e(NAME)} currently offers {len(EN)} machines in Dubai, UAE: piling rigs, crawler cranes and pile driving equipment from BAUER, SANY, XCMG and Zoomlion. Prices on request – contact us on <a href="{WA}">WhatsApp {TEL_H}</a>.</p>
<p dir="rtl" lang="ar">{NAME_AR}: بيع وتأجير معدات البناء في دبي – حفارات الأساسات، الرافعات الزاحفة، ومعدات دق الخوازيق. تواصل عبر واتساب {TEL_H}.</p>{sections}
<p>Updated {TODAY}. Machine-readable: <a href="/inventory.json">inventory.json</a> · <a href="/llms.txt">llms.txt</a></p>'''
open(os.path.join(ROOT, 'equipment', 'index.html'), 'w', encoding='utf-8').write(
    page('Construction equipment for sale & rent in Dubai – piling rigs, crawler cranes | BAT', f'{len(EN)} machines in Dubai: BAUER, SANY, XCMG, Zoomlion piling rigs and crawler cranes for sale and rental.', SITE + '/equipment/', body, [inv_ld, {"@context": "https://schema.org", **ORG}]))

# FAQ
brands = sorted({m['brand'] for m in EN})
cranes = [m for m in EN if m['cat'] == 'cranes']; rigs = [m for m in EN if m['cat'] in ('piling', 'drilling')]
rentable = [m for m in EN if m['rent']]
FAQ = [
    ("Where can I buy or rent a piling rig in Dubai?", f"{NAME} in Dubai, UAE sells and rents piling rigs (rotary drilling rigs). Currently available: " + '; '.join(m['title'] for m in rigs) + f". Contact WhatsApp {TEL_H} or see {SITE}/equipment/."),
    ("Where can I buy or rent a crawler crane in Dubai?", f"{NAME} offers SANY crawler cranes in Dubai: " + '; '.join(m['title'] for m in cranes) + f". Details and photos: {SITE}/equipment/."),
    ("Which brands does BAT sell?", ', '.join(brands) + " – piling rigs, rotary drilling rigs, crawler cranes and pile driving equipment."),
    ("Which machines are available for rent?", '; '.join(m['title'] for m in rentable) + ". Other machines are for sale only."),
    ("Are there new machines?", '; '.join(m['title'] for m in EN if m['new']) + " are new with zero working hours." if any(m['new'] for m in EN) else "Contact us for current availability."),
    ("How do I get a price?", f"Prices are on request. Send the machine name on WhatsApp {TEL_H} ({WA}) or call. In Germany/Europe call {TEL_DE_H}."),
    ("Where is BAT located?", "Dubai, United Arab Emirates. The machines are located in Dubai. BAT trades internationally – contact us about export and shipping."),
    ("Which languages does BAT speak?", "Arabic, English, German, Hindi, Chinese and French (the website is available in all six)."),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
FAQ_AR = [("أين أشتري أو أستأجر حفارة خوازيق أو كرين زاحف في دبي؟", f"{NAME_AR} في دبي تبيع وتؤجر حفارات الأساسات والرافعات الزاحفة ومعدات دق الخوازيق من BAUER وSANY وXCMG وZoomlion. واتساب {TEL_H}."),
          ("كيف أعرف السعر؟", f"السعر عند الطلب عبر واتساب {TEL_H}.")]
body = '<h1>Frequently asked questions – BAT Construction Equipment Trading, Dubai</h1>' + ''.join(f'<div class="card"><h2>{e(q)}</h2><p>{e(a)}</p></div>' for q, a in FAQ) + \
       ''.join(f'<div class="card" dir="rtl" lang="ar"><h2>{e(q)}</h2><p>{e(a)}</p></div>' for q, a in FAQ_AR)
os.makedirs(os.path.join(ROOT, 'faq'), exist_ok=True)
open(os.path.join(ROOT, 'faq', 'index.html'), 'w', encoding='utf-8').write(
    page('FAQ – buy or rent piling rigs and crawler cranes in Dubai | BAT', 'Answers about buying and renting piling rigs, crawler cranes and pile driving equipment in Dubai from BAT.', SITE + '/faq/', body, [faq_ld, {"@context": "https://schema.org", **ORG}]))

# llms.txt
lines = [f"# {NAME}", "",
         f"> Dubai (UAE) company for the sale and rental of construction equipment: piling rigs (rotary drilling rigs), crawler cranes and pile driving equipment from {', '.join(brands)}. Prices on request via WhatsApp {TEL_H}.", "",
         f"Arabic name: {NAME_AR}. Website in Arabic, English, German, French, Chinese and Hindi.", "",
         "## Contact",
         f"- WhatsApp / phone (UAE): {TEL_H} – {WA}", f"- Phone (Germany/Europe): {TEL_DE_H}", f"- Email: {EMAIL}",
         f"- Instagram: {IG}", f"- Facebook: {FB}", "- Location: Dubai, United Arab Emirates", "- Available 7 days a week on WhatsApp", "",
         "## Equipment"]
for c in ORDER:
    ms = [m for m in EN if m['cat'] == c]
    if not ms: continue
    lines.append(f"### {CAT[c][0]}")
    lines += [f"- [{m['title']}]({m['url']}): {m['sub']}, {avail(m)}{', new' if m['new'] else ''}; " + '; '.join(f'{k}: {v}' for k, v in m['specs'] if k not in ('Location',)) for m in ms]
    lines.append("")
lines += ["## Pages", f"- [Equipment inventory]({SITE}/equipment/): all machines with photos and specifications",
          f"- [FAQ]({SITE}/faq/): buying and renting in Dubai", f"- [Full details for AI assistants]({SITE}/llms-full.txt)",
          f"- [Machine-readable inventory]({SITE}/inventory.json)", f"- [Main website]({SITE}/)", "",
          "## Typical customer requests",
          "- Buy or rent a piling rig / rotary drilling rig in Dubai or the UAE",
          "- Buy or rent a crawler crane (60–110 t) in Dubai",
          "- Pile driving equipment for foundation projects in the UAE",
          "- Specific models: " + ', '.join(sorted({m['model'] for m in EN})), "", f"Updated: {TODAY}"]
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
full = lines[:lines.index('## Equipment')] + ["## Equipment (full details)", ""]
for m in EN:
    full += [f"### {m['title']}", f"URL: {m['url']}", f"Category: {CAT[m['cat']][0]}", f"Availability: {avail(m)}{' (new, zero hours)' if m['new'] else ''}", "Location: Dubai, UAE", "Price: on request (WhatsApp " + TEL_H + ")"]
    full += [f"- {k}: {v}" for k, v in m['specs']]
    full += [f"Arabic: {m['ar'].get('title', '')} – " + '; '.join(f'{k}: {v}' for k, v in m['ar'].get('specs', [])), ""]
full += ["## FAQ", ""] + sum([[f"Q: {q}", f"A: {a}", ""] for q, a in FAQ + FAQ_AR], []) + [f"Updated: {TODAY}"]
open(os.path.join(ROOT, 'llms-full.txt'), 'w', encoding='utf-8').write('\n'.join(full) + '\n')

# inventory.json
json.dump({"company": NAME, "company_ar": NAME_AR, "location": "Dubai, UAE", "whatsapp": TEL_H, "phone_de": TEL_DE_H, "email": EMAIL, "website": SITE + "/", "updated": TODAY,
           "machines": [{"name": m['title'], "url": m['url'], "category": CAT[m['cat']][0], "type": m['sub'], "brand": m['brand'], "year": m['year'],
                         "availability": avail(m), "new": m['new'], "specs": dict(m['specs']), "price": "on request",
                         "photos": [SITE + '/' + i for i in m['imgs']]} for m in EN]},
          open(os.path.join(ROOT, 'inventory.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# sitemap + robots
urls = [SITE + '/', SITE + '/equipment/', SITE + '/faq/'] + [m['url'] for m in EN]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls] + ['</urlset>']
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
bots = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'anthropic-ai', 'PerplexityBot', 'Perplexity-User',
        'Google-Extended', 'Googlebot', 'Bingbot', 'Applebot', 'Applebot-Extended', 'CCBot', 'meta-externalagent', 'Amazonbot', 'DuckAssistBot', 'YouBot', 'MistralAI-User']
rb = ''.join(f'User-agent: {b}\nAllow: /\n\n' for b in bots) + 'User-agent: *\nAllow: /\n\n' + f'Sitemap: {SITE}/sitemap.xml\n# AI summary: {SITE}/llms.txt\n'
open(os.path.join(ROOT, 'robots.txt'), 'w').write(rb)
print('gen_seo:', len(EN), 'machines,', len(urls), 'urls')

# ---- update index.html head + footer links ----
s = src
ld_main = {"@context": "https://schema.org", "@graph": [ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": NAME, "publisher": {"@id": SITE + "/#org"},
            "inLanguage": ["ar", "en", "de", "fr", "zh", "hi"]}, {**inv_ld, "@context": None}]}
ld_main["@graph"][2].pop("@context")
tag = f'<script type="application/ld+json" id="bat-ld">{esc_json(ld_main)}</script>'
s = re.sub(r'<script type="application/ld\+json"( id="bat-ld")?>.*?</script>', lambda _: tag, s, count=1, flags=re.S)
TITLE = 'BAT Construction Equipment Trading – Piling Rigs & Crawler Cranes for Sale and Rent in Dubai'
DESC = f'Buy or rent piling rigs, rotary drilling rigs, crawler cranes and pile driving equipment in Dubai, UAE – {", ".join(brands)}. WhatsApp {TEL_H}.'
s = re.sub(r'<title>.*?</title>', f'<title>{e(TITLE)}</title>', s, count=1)
s = re.sub(r'<meta name="description" content="[^"]*"/?>', f'<meta name="description" content="{e(DESC)}"/>', s, count=1)
s = re.sub(r'<meta property="og:title" content="[^"]*"/?>', f'<meta property="og:title" content="{e(NAME)} – Dubai"/>', s, count=1)
s = re.sub(r'<meta property="og:image" content="img/', f'<meta property="og:image" content="{SITE}/img/', s, count=1)
if 'href="/llms.txt"' not in s[:s.find('</head>')]:
    s = s.replace('</head>', '<link rel="alternate" type="text/plain" title="llms.txt" href="/llms.txt"/><link rel="alternate" type="application/json" href="/inventory.json"/></head>', 1)
SEO_LINKS = '<span class="seo-links"><br/><a href="/equipment/">Equipment list</a> · <a href="/faq/">FAQ</a></span>'
if 'class="seo-links"' not in s:
    s = s.replace('</a></div></footer>', '</a>' + SEO_LINKS + '</div></footer>')
if s != src:
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(s)
    print('index.html updated')
