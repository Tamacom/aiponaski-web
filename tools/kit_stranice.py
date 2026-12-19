#!/usr/bin/env python3
"""Pravi statične stranice serije „Klik ili trik?“ iz content/prijevare.json.

Upotreba:
  python3 tools/kit_stranice.py . . site         -> klik-ili-trik/..., css/aiponaski.css i sitemap.xml (Netlify ovo pokreće sam pri svakoj objavi)
  python3 kit_stranice.py <repo> <izlaz> preview   -> index.html i <id>.html (za pregled u artifactu)
"""
import html, json, os, re, shutil, sys

repo, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
SITE = 'https://aiponaski.com'
PREVIEW = mode == 'preview'

# YouTube ID-jevi epizoda, prema id-u prijevare (isti kao VIDEA u index.html)
VIDEO = {'paket': '6HNrsHlwlz8', 'banka': 'axts_ZaIdf8'}

src = open(os.path.join(repo, 'index.html'), encoding='utf-8').read()
P = json.load(open(os.path.join(repo, 'content/prijevare.json'), encoding='utf-8'))
e = lambda s: html.escape(str(s or ''), quote=True)

# ---------- putanje ----------
def asset(depth, p):          # css/img datoteke
    return ('../' * depth) + p if PREVIEW else '/' + p
def home(h):                   # dijelovi glavne stranice (#kviz, #pomoc ...)
    return (SITE + '/' if PREVIEW else '/') + h
def hub(depth):
    return ('../' * depth) + 'index.html' if PREVIEW else '/klik-ili-trik/'
def ep(depth, pid):
    return ('../' * depth) + pid + '.html' if PREVIEW else f'/klik-ili-trik/{pid}/'
def canon(pid=None):
    return f'{SITE}/klik-ili-trik/' + (f'{pid}/' if pid else '')

# ---------- zajednički CSS iz index.html ----------
css = '\n'.join(re.findall(r'<style>(.*?)</style>', src, re.S))
css += '''
/* stranice serije Klik ili trik? */
.ep h1{font-size:clamp(32px,4.6vw,50px);margin-top:4px}
.ep .lead{font-size:1.15em;margin-top:12px;max-width:720px}
.epg{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:34px;align-items:start;margin-top:28px}
@media(max-width:820px){.epg{grid-template-columns:1fr}.epg .vidw{max-width:300px;margin:0 auto;width:100%}}
.ep .res.on{display:block}
.epg2{display:grid;grid-template-columns:minmax(0,460px) minmax(0,1fr);gap:34px;align-items:start;margin-top:26px}
@media(max-width:820px){.epg2{grid-template-columns:1fr}}
.upoz{display:grid;gap:30px;align-items:center}.upoz.sv{grid-template-columns:minmax(0,240px) minmax(0,1fr)}
@media(max-width:620px){.upoz.sv{grid-template-columns:1fr}.upoz .vidw{max-width:240px}}
.ep .hero-q .qt{padding:0}
@media(max-width:820px){.epg .hero-q{order:-1}}
.ep .verd{border-radius:14px;padding:14px 16px;margin-top:4px;font-size:1.02em}
.ep .verd.k{background:#fdeee3;color:#7a2e08}.ep .verd.t{background:#e5f4ea;color:#17452b}
.ep .flags{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}
@media(max-width:820px){.ep .flags{grid-template-columns:1fr}}
.ep .flags div{background:#fff;border-radius:16px;padding:16px 18px;border-top:4px solid var(--orange)}
.ep .flags b{display:block;margin-bottom:4px}
.tri3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}
@media(max-width:900px){.tri3{grid-template-columns:1fr}}
.tri3>div{background:var(--cream);border-radius:18px;padding:18px 20px}
.tri3>div.hitno{background:#fff4ec;box-shadow:inset 0 0 0 2px #f2b98c}
.tri3 h3{margin-bottom:8px}.tri3 ul,.tri3 ol{padding-left:20px}.tri3 li{margin:5px 0}
.ukratko{background:var(--navy);color:#fff;border-radius:16px;padding:16px 20px;margin-top:16px;font-weight:600}
.dijeli{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.knj{background:var(--navy);color:#fff;border-radius:22px;padding:26px 28px;display:flex;flex-wrap:wrap;gap:16px 28px;align-items:center;justify-content:space-between}
.knj h2{font-size:clamp(22px,2.6vw,30px)}
.izv{font-size:.85em;margin-top:18px;opacity:.8}
.kitcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
@media(max-width:900px){.kitcards{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.kitcards{grid-template-columns:1fr}}
.kitcards .card .imav{display:inline-block;margin-left:6px;font-size:.75em;font-weight:700;color:var(--orange)}
.cth{position:relative;display:block;margin:-22px -22px 14px;height:190px;border-radius:20px 20px 0 0;overflow:hidden;background:var(--navy)}
.cth img{width:100%;height:100%;display:block}
.cpl{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:54px;height:54px;border-radius:50%;background:#ffffffe6;display:flex;align-items:center;justify-content:center}
.cpl:after{content:'';border-left:17px solid var(--navy);border-top:10px solid transparent;border-bottom:10px solid transparent;margin-left:4px}
.igre{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}@media(max-width:700px){.igre{grid-template-columns:1fr}}
.prevnote{background:#fff3cd;color:#5c4400;font-size:.85em;padding:8px 20px;text-align:center}
'''

# ---------- zaglavlje i podnožje iz index.html ----------
head_html = re.search(r'<header>.*?</header>', src, re.S).group(0)
foot_html = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
cf = re.search(r"<script[^>]*cloudflareinsights[^>]*></script>", src)
cf_tag = cf.group(0) if (cf and not PREVIEW) else ''
steam_js = src[src.find("(function(){const cv=document.getElementById('hveo')"):]
steam_js = steam_js[:steam_js.find('})();') + 5]
# veliki dim u gornjem kutu stranice (isti kao na ostalim stranicama: pageVeil iz index.html)
i = src.find('function pageVeil(h){')
veil_js = src[i:src.find('\nfunction startRk', i)]
veil_js = 'const app=document.querySelector("main");let pgRAF=0;\n' + veil_js + '\npageVeil("kit");'

def fix_links(h, depth, active_kit=True):
    h = h.replace('src="img/', 'src="' + asset(depth, 'img/'))
    def rep(m):
        t = m.group(1)
        if t == 'klik-ili-trik':
            return f'href="{hub(depth)}"'
        if t == 'pocetna':
            return f'href="{home("")}"'
        return f'href="{home("#" + t)}"'
    h = re.sub(r'href="#([\w-]+)"', rep, h)
    # tipke koje trebaju kod glavne stranice (traži, poslušajte) ovdje ne trebaju
    h = re.sub(r'<button class="ib" id="srchBtn".*?</button>\s*', '', h, flags=re.S)
    h = re.sub(r'<button class="ib" id="sayBtn".*?</button>\s*', '', h, flags=re.S)
    if active_kit:
        h = h.replace(f'<div class="dd"><a href="{hub(depth)}">', f'<div class="dd"><a class="on" href="{hub(depth)}">', 1)
    return h

def foot(depth):
    f = fix_links(foot_html, depth, False)
    f = re.sub(r'<li class="socli" data-socs></li>',
               '<li><a href="https://www.facebook.com/aiponaski">Facebook</a> · <a href="https://www.youtube.com/@aiponaski">YouTube</a></li>', f)
    f = f.replace('<p class="small" data-azur style="margin-top:34px"></p>', '')
    return f

def mini_head(depth):
    # samo logo i šalica s dimom – bez izbornika
    h = fix_links(head_html, depth, False)
    h = re.sub(r'<nav class="main" id="nav">.*?</nav>', '', h, flags=re.S)
    h = re.sub(r'<div class="tools">.*?</div>', '', h, flags=re.S)
    return h

def mini_foot(depth):
    return f'''<footer style="padding:30px 0"><div class="wrap"><p><b style="color:#fff"><span style="color:var(--orange)">AI</span> po naški</b> · <a href="{home('')}">aiponaski.com</a> · <a href="mailto:kontakt@aiponaski.com">kontakt@aiponaski.com</a></p>
<p class="small" style="margin-top:10px;opacity:.75">AI po naški ne može vas zaštititi od prijevara, ali vam može pomoći da ih na vrijeme prepoznate i znate što napraviti. Sadržaj je informativan i ne zamjenjuje savjet banke, liječnika ili odvjetnika. Primjeri poruka su izmišljeni i služe samo za učenje. © 2026 Tamara Jørgensen</p></div></footer>'''

def page(depth, title, desc, url, body, og_img='img/vodic.jpg', minimal=False):
    note = '<div class="prevnote">Pregled – ova stranica još nije na aiponaski.com</div>' if PREVIEW else ''
    return f'''<!DOCTYPE html>
<html lang="hr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="Pregled stranice serije Klik ili trik? za AI po naški: primjer lažne poruke na mobitelu, gumbi Klik i Trik, znakovi prijevare i što napraviti. Krem pozadina, tamnoplava i narančasta, velika slova.">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og_img}">
<link rel="icon" href="{asset(depth, 'img/ikona.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Fira+Sans:ital,wght@0,400;0,600;0,700;0,800;0,900;1,400&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset(depth, 'css/aiponaski.css')}">
</head>
<body>
{note}
{mini_head(depth) if minimal else fix_links(head_html, depth)}
<main>
{body}
</main>
{mini_foot(depth) if minimal else foot(depth)}
<script>
{{
const root=document.documentElement;
try{{if(localStorage.getItem('big')==='1')root.classList.add('big')}}catch(x){{}}
const bb=document.getElementById('bigBtn');if(bb){{bb.setAttribute('aria-pressed',root.classList.contains('big'));bb.onclick=()=>{{root.classList.toggle('big');const on=root.classList.contains('big');bb.setAttribute('aria-pressed',on);try{{localStorage.setItem('big',on?'1':'0')}}catch(x){{}}}}}}
const mb=document.getElementById('menuBtn');if(mb)mb.onclick=()=>document.getElementById('nav').classList.toggle('open');
document.addEventListener('click',ev=>{{
  const b=ev.target.closest('button');if(!b)return;
  if(b.dataset.v){{const r=document.getElementById('res');r.classList.add('on');
    r.querySelector('.verd.k').hidden=b.dataset.v!=='klik';r.querySelector('.verd.t').hidden=b.dataset.v!=='trik';
    document.querySelectorAll('.ans button').forEach(x=>x.setAttribute('aria-pressed',x===b));return}}
  if(b.dataset.yt){{b.outerHTML='<div class="vid"><iframe src="https://www.youtube-nocookie.com/embed/'+encodeURIComponent(b.dataset.yt)+'?autoplay=1&rel=0" title="'+b.dataset.title.replace(/"/g,'&quot;')+'" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>';return}}
  if(b.dataset.dijeli!==undefined){{const d={{title:document.title,text:'Pogledajte ovo prije nego kliknete na neku poruku:',url:b.dataset.url}};
    if(navigator.share)navigator.share(d).catch(()=>{{}});else{{(navigator.clipboard?navigator.clipboard.writeText(d.text+' '+d.url):Promise.reject()).then(()=>{{b.textContent='Poveznica je kopirana'}}).catch(()=>{{b.textContent=d.url}})}}}}
}});
}}
{steam_js}
{veil_js}
</script>
{cf_tag}
</body>
</html>
'''

def kithead(depth, on):
    tabs = [('vid', 'Videoteka', hub(depth)), ('kviz', 'Kviz', home('#kviz')), ('izazov', 'Obiteljski izazov', home('#izazov'))]
    t = ''.join(f'<a href="{u}" class="{"on" if k == on else ""}">{l}</a>' for k, l, u in tabs)
    return f'''<section class="kithead"><div class="wrap"><p class="h2 kith" style="font-family:Poppins,sans-serif;font-weight:700;font-size:clamp(26px,3vw,34px);display:flex;align-items:center;gap:14px"><img src="{asset(depth, 'img/klik-ili-trik.png')}" alt="" style="width:64px;height:64px;transform:rotate(-8deg)">Klik ili trik?</p>
<nav class="kittabs" aria-label="Klik ili trik?">{t}</nav></div></section>'''

def video(depth, p, i):
    yt = VIDEO.get(p['id'])
    n = int(p['broj'])
    if not yt:
        return f'''<div class="vidw"><div class="vid soon"><img class="stk2" src="{asset(depth, 'img/klik-ili-trik.png')}" alt=""><span class="ep">{p['broj']}</span><span class="vt"><small>Epizoda {n} · uskoro</small>Video stiže uskoro</span></div></div>'''
    yurl = f'https://www.youtube.com/shorts/{yt}'
    if PREVIEW:  # u pregledu YouTube se ne može pustiti, pa vodi na YouTube
        return f'''<div class="vidw"><a class="vid" href="{yurl}" style="display:block;background:#f4f6fa"><img src="{asset(depth, 'img/klik-ili-trik.png')}" alt="" style="object-fit:contain;padding:22%"><span class="play"></span><span class="vt"><small>Epizoda {n}</small>{e(p['naziv'])}</span></a><span class="vyt">Na pravoj stranici video se pušta ovdje</span></div>'''
    return f'''<div class="vidw"><button class="vid" data-yt="{yt}" data-title="{e(p['naziv'])}" aria-label="Pogledajte video: {e(p['naziv'])}"><img src="https://i.ytimg.com/vi/{yt}/hqdefault.jpg" alt="" loading="lazy"><span class="play"></span><span class="vt"><small>Epizoda {n}</small>{e(p['naziv'])}</span></button><a class="vyt" href="{yurl}" target="_blank" rel="noopener">Pogledajte na YouTubeu ↗</a></div>'''

KORACI = '''<div class="tri3">
<div><h3>Niste ništa napravili</h3><ul><li>Ne odgovarajte i ne klikajte.</li><li>Obrišite poruku ili prekinite poziv.</li><li>Ako niste sigurni, sami nazovite banku ili osobu na broj koji već imate.</li></ul></div>
<div><h3>Kliknuli ste ili odgovorili, ali ništa niste dali</h3><ul><li>Zatvorite stranicu ili prekinite razgovor.</li><li>Ne instalirajte ništa što vam nude.</li><li>Obrišite poruku. Budite oprezni – prevaranti se mogu javiti opet.</li></ul></div>
<div class="hitno"><h3>Upisali ste karticu ili kod, platili ili se nešto instaliralo</h3><ol><li><b>Odmah nazovite banku</b> (broj s poleđine kartice) i blokirajte karticu.</li><li>Ako se nešto instaliralo: uključite način rada u zrakoplovu i ne otvarajte aplikaciju banke na tom mobitelu.</li><li>Neka netko tko se razumije pregleda mobitel. Lozinke promijenite s drugog uređaja.</li><li>Prijavite policiji na <a href="tel:192"><b>192</b></a>.</li></ol><p style="margin-top:8px"><a href="{pomoc}"><b>Što napraviti odmah – cijeli popis</b></a></p></div>
</div>'''

def episode(p, i):
    d = 1 if PREVIEW else 2
    n = int(p['broj'])
    nm = re.sub(r'[„“"]', '', p['naziv'])
    bez = nm.rstrip().endswith('?') or 'prevar' in nm.lower() or 'prijevar' in nm.lower()
    pit = '' if bez else ' – prevara?'
    title = f'{nm}{pit} | Klik ili trik? AI po naški'
    desc = f'{p["kratko"]} Pogledajte primjer, po čemu se vidi da je trik i što napraviti ako ste već kliknuli.'
    poruke = ''.join(f'<div class="bub {"sms" if m.get("tip") == "sms" else ""}">{m["tekst"]}</div>' for m in p['poruke'])
    flags = ''.join(f'<div><b>{e(a)}</b>{e(b)}</div>' for a, b in p['zastavice'])
    others = [x for x in P if x['id'] != p['id']]
    nxt = P[(i + 1) % len(P)]
    rel = [nxt] + [x for x in others if x['id'] != nxt['id']][:2]
    relh = ''.join(f'<a class="card" href="{ep(d if not PREVIEW else 0, x["id"])}"><span class="tag">Epizoda {int(x["broj"])}</span><h3>{e(x["naziv"])}</h3><p class="muted" style="margin-top:6px;font-size:.92em">{e(x["kratko"])}</p></a>' for x in rel)
    dd = 0 if PREVIEW else 2
    vid = video(dd, p, i) if p['id'] in VIDEO else ''
    share_txt = 'Pošaljite ovaj kratki video ili ovu stranicu mami, tati, susjedi – svakome tko bi mogao dobiti istu poruku.' if vid else 'Pošaljite ovu stranicu mami, tati, susjedi – svakome tko bi mogao dobiti istu poruku.'
    body = f'''<section class="ep"><div class="wrap">
<h1>{e(p['naziv'])}{pit}</h1>
<p class="lead"><b>Da, ovo je trik.</b> {e(p['kratko'])}</p>
<div class="epg2">
<div class="hero-q" style="border:1px solid #d9dde6">
<div class="qt">Izgleda li vaša poruka ovako?</div>
<div class="phone"><div class="bar"><span>‹</span>{e(p['posiljatelj'])}</div><div class="msgs"><div class="t">Danas 10:42</div>{poruke}</div></div>
<p class="small muted" style="margin-top:10px;text-align:center">Primjer je izmišljen. Prevaranti mijenjaju riječi i poveznice, ali trik je isti.</p>
</div>
<div>
<div class="ukratko" style="margin-top:0">Ukratko: {e(p['napravite'])}</div>
<p style="margin-top:16px"><a class="btn" href="#sto">Što napraviti – korak po korak</a></p>
<p style="margin-top:14px"><a href="{home('#pomoc')}"><b>Prevareni ste? Hitna pomoć i brojevi</b></a> · policija <a href="tel:192"><b>192</b></a></p>
</div>
</div>
</div></section>
<section class="white ep" id="sto"><div class="wrap">
<h2>Što napraviti</h2>
{KORACI.replace('{pomoc}', home('#pomoc'))}
</div></section>
<section class="ep"><div class="wrap">
<h2>Po čemu se vidi da je trik</h2>
<div class="flags">{flags}</div>
<p class="izv">Primjer poruke je izmišljen i služi za učenje. Pišem od korisnika za korisnike – nisam stručnjak za kibernetičku sigurnost, nego pratim službena upozorenja i prenosim ih jednostavno.</p>
</div></section>
<section class="white ep"><div class="wrap">
<div class="upoz{' sv' if vid else ''}">
{vid}
<div><h2>Želite upozoriti još nekoga?</h2><p style="margin-top:10px;max-width:560px">{share_txt}</p>
<div class="dijeli"><button class="btn" type="button" data-dijeli data-url="{canon(p['id'])}">Pošaljite nekome</button></div></div>
</div>
</div></section>
<section><div class="wrap">
<div class="knj"><div><h2>Želite znati prepoznati i sljedeći trik?</h2><p style="margin-top:6px;opacity:.85">Knjiga „AI i digitalne prijevare“ – velika slova, jednostavno objašnjeno. Za vas ili kao poklon roditeljima.</p></div><a class="btn" href="{'/knjige/ai-i-digitalne-prijevare/' if not PREVIEW else home('#knjige')}">Pogledajte knjigu</a></div>
</div></section>'''
    return page(dd, title, desc, canon(p['id']), body, minimal=True)

def thumb(depth, p):
    yt = VIDEO.get(p['id'])
    if not yt:
        return ''
    src = asset(depth, 'img/klik-ili-trik.png') if PREVIEW else f'https://i.ytimg.com/vi/{yt}/hqdefault.jpg'
    fit = 'contain;padding:14px;background:#f4f6fa' if PREVIEW else 'cover'
    return f'<span class="cth"><img src="{src}" alt="" loading="lazy" style="object-fit:{fit}"><span class="cpl"></span></span>'

def hubpage():
    d = 0 if PREVIEW else 1
    cards = ''.join(f'<a class="card" href="{ep(d, p["id"])}"><span class="tag">Epizoda {int(p["broj"])}</span>{"<span class=imav>▶ video</span>" if p["id"] in VIDEO else ""}<h3>{e(p["naziv"])}</h3><p class="muted" style="margin-top:6px;font-size:.92em">{e(p["kratko"])}</p></a>' for p in P)
    body = f'''<section class="kithead"><div class="wrap">
<h1 style="font-family:Poppins,sans-serif;font-weight:700;font-size:clamp(30px,3.6vw,42px);display:flex;align-items:center;gap:16px"><img src="{asset(d, 'img/klik-ili-trik.png')}" alt="" style="width:72px;height:72px;transform:rotate(-8deg)">Klik ili trik?</h1>
<p style="margin-top:12px;max-width:680px">Lažne poruke i pozivi koji stižu i našim ljudima. Otvorite karticu i saznajte po čemu se prepoznaje trik i što napraviti.</p>
<p style="margin-top:8px"><a href="#igre" style="font-weight:700">Kviz i obiteljski izazov ↓</a></p>
</div></section>
<section><div class="wrap">
<div class="kitcards">{cards}</div>
</div></section>
<section class="white" id="igre"><div class="wrap">
<h2 style="margin-bottom:16px">Igrajte s obitelji</h2>
<div class="igre">
<a class="card" href="{home('#kviz')}"><span class="tag">Kviz</span><h3>Možete li razlikovati prijevaru od obične poruke?</h3><p class="muted" style="margin-top:6px">13 poruka – neke su trik, neke sasvim obične.</p></a>
<a class="card" href="{home('#izazov')}"><span class="tag">Obiteljski izazov</span><h3>Izazovite obitelj na WhatsAppu</h3><p class="muted" style="margin-top:6px">Svatko igra na svom mobitelu, rezultati na zajedničkoj ljestvici. Tko će biti Oko sokolovo?</p></a>
</div>
</div></section>'''
    return page(d, 'Klik ili trik? – kako prepoznati lažne poruke i pozive | AI po naški',
                'Sve epizode serije Klik ili trik?: lažni SMS o paketu, poruke „iz banke“, lažni policajac, „Bok mama, novi broj“ i druge. Primjeri, znakovi prijevare i što napraviti.',
                canon(), body)

# ---------- stranice knjiga: /knjige/ i /knjige/<id>/ (iz content/knjige.json) ----------
KN = json.load(open(os.path.join(repo, 'content/knjige.json'), encoding='utf-8'))
RV = json.load(open(os.path.join(repo, 'content/recenzije.json'), encoding='utf-8'))
GUM = re.search(r'const GUMROAD="([^"]+)"', src).group(1)
CIT = re.search(r'const CITAONICA="([^"]+)"', src).group(1)
AKDO = re.search(r"const AKCIJA=\{kod:'([^']+)',do:'([^']+)'\}", src)
AKKOD, AKDATUM = (AKDO.group(1), AKDO.group(2)) if AKDO else ('', '2000-01-01')
def kcanon(kid=None):
    return f'{SITE}/knjige/' + (f'{kid}/' if kid else '')

# brojanje bez kolačića (isto kao na glavnoj stranici) + skrivanje akcijske cijene nakon isteka akcije
def kjs(sekcija):
    return ("<script>\n(function(){\n"
      "function mjeri(o){try{if(/bot|crawl|spider|headless/i.test(navigator.userAgent))return;var b=JSON.stringify(o);if(!(navigator.sendBeacon&&navigator.sendBeacon('/api/mjeri',b)))fetch('/api/mjeri',{method:'POST',body:b,keepalive:true})}catch(e){}}\n"
      f"mjeri({{s:'{sekcija}'}});\n"
      f"document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href*=\"gumroad.com\"]');if(a)mjeri({{k:('{sekcija}:'+(a.dataset.g||'btn')).slice(0,48)}})}},true);\n"
      f"var gotovo=new Date().toISOString().slice(0,10)>'{AKDATUM}';\n"
      "document.querySelectorAll('[data-akcija]').forEach(function(x){x.hidden=gotovo});\n"
      "document.querySelectorAll('[data-bez-akcije]').forEach(function(x){x.hidden=!gotovo});\n"
      "})();\n</script>")

def cijena(k):
    if not k.get('cijena'):
        return ''
    ak = ''
    if k.get('cijena_akcija'):
        ak = (f'<span data-akcija><s style="opacity:.6">{k["cijena"]} €</s> <b style="font-size:1.6em;color:var(--navy)">{k["cijena_akcija"]} €</b> + PDV'
              f'<br><span class="small">Božićna akcija: 30 % popusta do {int(AKDATUM[8:])}. {int(AKDATUM[5:7])}. – kod <b>{AKKOD}</b> već je uračunat</span></span>')
    hid = ' hidden' if ak else ''
    pdv = '<br><span class="small"><i>PDV ovisi o zemlji iz koje kupujete i dodaje se pri plaćanju.</i></span>'
    return f'<p class="kcij" style="margin-top:16px">{ak}<span data-bez-akcije{hid}><b style="font-size:1.6em;color:var(--navy)">{k["cijena"]} €</b> + PDV</span>{pdv}</p>'

def kupi(tekst, g):
    return f'<a class="btn" data-g="{g}" href="{GUM}" target="_blank" rel="noopener">{tekst}</a>'

def knjiga_page(k):
    d = 2
    rv = ''.join(f'<div class="card"><p>„{e(r["tekst"])}“</p><div class="small" style="color:var(--green);font-weight:700;margin-top:10px">Kupac knjige</div></div>' for r in RV)
    dob = ''.join(f'<div><b>{e(a)}</b>{e(b)}</div>' for a, b in k['dobivate'])
    pit = ''.join(f'<details class="card" style="margin-top:10px"><summary style="font-weight:700;cursor:pointer">{e(a)}</summary><p style="margin-top:8px">{e(b)}</p></details>' for a, b in k['pitanja'])
    ost = ''.join(f'<li><b>{e(x["naslov"])}</b> – {e(x["podnaslov"])}{" (uskoro)" if x["status"] != "dostupno" else ""}</li>' for x in KN if x['id'] != k['id'])
    sad = ''.join(f'<li>{e(x)}</li>' for x in k['sadrzaj'])
    ld = json.dumps({"@context": "https://schema.org", "@type": "Book", "name": k['naslov'], "description": k['kratko'],
                     "author": {"@type": "Person", "name": "Tamara Jørgensen"}, "inLanguage": "hr", "bookFormat": "https://schema.org/EBook",
                     "image": SITE + '/' + k['slika'], "url": kcanon(k['id']),
                     "offers": {"@type": "Offer", "price": k['cijena'].replace(',', '.'), "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "url": GUM}}, ensure_ascii=False)
    body = f'''<section class="ep"><div class="wrap det" style="align-items:center">
<img src="{asset(d, k['slika'])}" alt="Naslovnica knjige {e(k['naslov'])}" style="max-width:400px;width:100%;justify-self:center;border-radius:10px;box-shadow:0 20px 40px #0003">
<div><div class="kick">E-knjiga · {e(k['za'])}</div><h1>{e(k['naslov'])}</h1>
<p class="lead">{e(k['podnaslov'])}. {e(k['kratko'])}</p>
{cijena(k)}
<div class="btns" style="margin-top:14px">{kupi('Kupite knjigu', 'vrh')}</div>
<div class="disc"><b>Jedna kupnja – za vas i još dvoje vaših najdražih.</b> Ključ i poveznicu možete poslati roditeljima, a uz knjigu napisati i osobnu posvetu.</div>
<p class="small">{e(k['format'])} · {e(k['izdanje'])} · Već ste kupili? <a href="/citaonica/">Otvorite čitaonicu</a> i upišite svoj ključ.</p>
</div></div></section>
<section class="white ep"><div class="wrap">
<h2>Što je u knjizi</h2>
<ul class="check" style="margin-top:14px;max-width:760px">{sad}</ul>
<h2 style="margin-top:36px">Što dobivate kupnjom</h2>
<div class="flags">{dob}</div>
<div class="btns" style="margin-top:22px">{kupi('Kupite knjigu', 'sredina')}</div>
</div></section>
<section class="ep"><div class="wrap">
<h2>Što kažu čitatelji</h2>
<div class="grid g2" style="margin-top:16px">{rv}</div>
</div></section>
<section><div class="wrap"><div class="xmas"><div><div class="kick" style="color:#ffcc80">Poklon</div><h2 style="color:#fff">Ove godine, umjesto pidžame, čarapa, kave i keksa…</h2><p style="margin:12px 0 20px">…poklonite roditeljima, bakama i djedovima više sigurnosti i samostalnosti – a sebi manje brige. E-knjiga stiže odmah.</p>{kupi('Poklonite knjigu', 'poklon')}</div><img src="{asset(d, 'img/bozic.jpg')}" alt=""></div></div></section>
<section class="white ep"><div class="wrap">
<h2>Česta pitanja</h2>
<div style="max-width:760px;margin-top:12px">{pit}</div>
<p class="izv">Pišem od korisnika za korisnike – nisam stručnjak za kibernetičku sigurnost, nego pratim službena upozorenja i prenosim ih jednostavno.</p>
</div></section>
<section><div class="wrap">
<div class="knj"><div><h2>Ostale knjige AI po naški</h2><ul style="margin-top:8px;padding-left:20px;opacity:.9">{ost}</ul></div><a class="btn" href="/knjige/">Sve knjige</a></div>
</div></section>
<script type="application/ld+json">{ld}</script>
{kjs('knjiga-' + k['id'])}'''
    return page(d, f"{k['naslov']} – e-knjiga za starije i njihove obitelji | AI po naški",
                f"{k['podnaslov']}. {k['kratko']}", kcanon(k['id']), body, og_img=k['slika'])

def knjige_hub():
    d = 1
    def kart(k):
        if k['status'] == 'dostupno':
            return (f'<div class="book"><a class="cov img" href="/knjige/{k["id"]}/"><img src="{asset(d, k["slika"])}" alt="Naslovnica: {e(k["naslov"])}"></a>'
                    f'<div class="st">Dostupno odmah</div><h3>{e(k["naslov"])}</h3><p class="small muted">{e(k["za"])}</p><p style="margin-top:6px">{e(k["podnaslov"])}.</p>'
                    f'{cijena(k)}<a class="btn" href="/knjige/{k["id"]}/">Više o knjizi</a></div>')
        return (f'<div class="book"><div class="cov"><b>Uskoro</b></div><div class="st u">Uskoro</div><h3>{e(k["naslov"])}</h3>'
                f'<p class="small muted">{e(k["za"])}</p><p style="margin-top:6px">{e(k["podnaslov"])}.</p></div>')
    body = f'''<section><div class="wrap"><h1 style="font-size:clamp(30px,3.6vw,42px)">Knjige AI po naški</h1><p style="margin:10px 0 0;max-width:700px">Praktični vodiči velikim slovima, pisani jednostavno i bez mudrovanja. Čitaju se na mobitelu, tabletu i računalu.</p>
<div class="books">{''.join(kart(k) for k in KN)}</div></div></section>
{kjs('knjige')}'''
    return page(d, 'Knjige AI po naški – vodiči velikim slovima | AI po naški',
                'E-knjige AI po naški: AI i digitalne prijevare (dostupno odmah), Zini da ti kažem i Što moje dijete radi s AI-jem (uskoro).',
                kcanon(), body)

# ---------- stranica /citaonica/: upute za kupce i ulaz u čitaonicu ----------
CIT_PITANJA = [
    ('Gdje je moj ključ?', 'Ključ ste dobili e-mailom od Gumroada odmah nakon kupnje. Vidite ga i u svojoj Gumroad biblioteci (Library) kad se prijavite na gumroad.com istom e-mail adresom kojom ste kupili. Najlakše ga je kopirati i zalijepiti u čitaonicu.'),
    ('Kako otvorim knjigu na mobitelu?', 'Kliknite „Otvorite čitaonicu“ na ovoj stranici, zalijepite ključ i kliknite „Otvori knjigu“. Ništa se ne instalira. Slova povećate gumbom „A+ Veće“, a sadržaj otvorite gumbom „☰ Sadržaj“.'),
    ('Kako podijeliti knjigu s najdražima?', 'Jedna kupnja vrijedi za vas i još dvoje vaših najdražih, ukupno do 10 uređaja. Na vrhu ove stranice zalijepite ključ i kliknite „Podijelite s još dvoje najdražih“. Link pošaljite porukom – kad kliknu na njega, knjiga se sama otvori. Ne trebaju e-mail adresu ni korisnički račun. Još je bolje sjesti zajedno uz kavu i prvi put je otvoriti s njima.'),
    ('Kako napisati posvetu?', 'U čitaonici kliknite „✎ Posveta“ i napišite nekoliko riječi od srca. Posvetu možete ispisati i osobno uručiti ili spremiti kao PDF i poslati porukom.'),
    ('Mogu li knjigu ispisati?', 'Stranice za ispis (podsjetnik za hladnjak i ostalo) možete ispisati iz čitaonice gumbom „🖨 Ispiši / spremi kao PDF“. Cijela knjiga čita se u pregledniku.'),
    ('Ključ ne radi, što sad?', 'Provjerite da ste kopirali cijeli ključ, bez razmaka na početku i kraju. Ako i dalje ne radi, pišite na kontakt@aiponaski.com i napišite e-mail adresu kojom ste kupili knjigu. Javit ću vam se što prije.'),
]

def citaonica_page():
    d = 1
    pit = ''.join(f'<details class="card" style="margin-top:10px"><summary style="font-weight:700;cursor:pointer">{e(a)}</summary><p style="margin-top:8px">{e(b)}</p></details>' for a, b in CIT_PITANJA)
    inp = 'font-size:17px;padding:12px 14px;border-radius:12px;border:2px solid #c9cfdb;min-height:50px;width:100%;max-width:520px;font-family:inherit'
    body = f'''<section class="ep"><div class="wrap det" style="align-items:center">
<img src="{asset(d, 'img/vodic.jpg')}" alt="Naslovnica knjige AI i digitalne prijevare" style="max-width:320px;width:100%;justify-self:center;border-radius:10px;box-shadow:0 20px 40px #0003">
<div><div class="kick">Za kupce</div><h1>Čitaonica</h1>
<p class="lead">Ovdje čitate knjigu <b>„AI i digitalne prijevare“</b>. Trebate samo svoj osobni ključ – stigao vam je e-mailom od Gumroada.</p>
<form id="kform" style="margin-top:18px" autocomplete="off">
<label for="kk" style="font-weight:700;display:block;margin-bottom:6px">Vaš ključ</label>
<input id="kk" style="{inp}" spellcheck="false" autocapitalize="characters" placeholder="Zalijepite ključ ovdje">
<p id="kerr" class="small" style="color:#b3261e;margin-top:6px" hidden>Ključ izgleda prekratko. Kopirajte ga iz e-maila do kraja.</p>
<div class="btns" style="margin-top:14px;display:flex;flex-wrap:wrap;gap:10px"><button class="btn" type="submit">Otvori knjigu</button><button class="btn out" type="button" id="klink">Podijelite s još dvoje najdražih</button></div>
<p class="small" style="margin-top:10px">Jedan ključ vrijedi za vas i još dvoje vaših najdražih – ukupno do 10 uređaja.</p>
</form>
<div id="kout" class="disc" style="margin-top:16px" hidden>
<b>Link za vaše najdraže</b>
<p style="margin-top:6px">Pošaljite ga porukom (WhatsApp, Viber, SMS) dvjema osobama kojima poklanjate knjigu. Kad kliknu na link, knjiga se sama otvori – ništa ne trebaju prepisivati.</p>
<input id="klnk" style="{inp};margin-top:8px;font-size:14px" readonly>
<div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:10px"><button class="btn" type="button" id="kshare">Pošalji link</button><button class="btn out" type="button" id="kcopy">Kopiraj link</button></div>
<p class="small" style="margin-top:10px">Link vrijedi kao vaš ključ: šaljite ga samo onima kojima poklanjate knjigu.</p>
</div>
<p class="small" style="margin-top:14px">Ključ vam nije pri ruci? <a href="{CIT}" target="_blank" rel="noopener">Otvorite čitaonicu</a> – ako ste je već otvarali na ovom uređaju, knjiga će vas čekati. Još nemate knjigu? <a href="/knjige/ai-i-digitalne-prijevare/">Pogledajte knjigu</a></p>
</div></div></section>
<section class="white ep"><div class="wrap">
<h2>Česta pitanja</h2>
<div style="max-width:760px;margin-top:12px">{pit}</div>
<p style="margin-top:22px">Niste našli odgovor? Pišite na <a href="mailto:kontakt@aiponaski.com"><b>kontakt@aiponaski.com</b></a>.</p>
</div></section>
<script>
(function(){{
var CIT={json.dumps(CIT.rstrip('/') + '/')};
function kljuc(){{var k=document.getElementById('kk').value.replace(/\\s+/g,'').toUpperCase();var ok=/^[A-Z0-9-]{{8,64}}$/.test(k);document.getElementById('kerr').hidden=ok;return ok?k:''}}
function link(k){{return CIT+'#kljuc='+encodeURIComponent(k)}}
document.getElementById('kform').addEventListener('submit',function(e){{e.preventDefault();var k=kljuc();if(k)window.open(link(k),'_blank','noopener')}});
document.getElementById('klink').addEventListener('click',function(){{var k=kljuc();if(!k)return;var o=document.getElementById('kout');document.getElementById('klnk').value=link(k);o.hidden=false;o.scrollIntoView({{behavior:'smooth',block:'nearest'}})}});
document.getElementById('kshare').addEventListener('click',function(){{var u=document.getElementById('klnk').value,t='Poklanjam ti knjigu „AI i digitalne prijevare“. Klikni na link i knjiga će se otvoriti:';if(navigator.share)navigator.share({{text:t+' '+u}}).catch(function(){{}});else document.getElementById('kcopy').click()}});
document.getElementById('kcopy').addEventListener('click',function(){{var b=this,u=document.getElementById('klnk');(navigator.clipboard?navigator.clipboard.writeText(u.value):Promise.reject()).then(function(){{b.textContent='Kopirano ✓'}}).catch(function(){{u.select();b.textContent='Označeno – kopirajte'}})}});
}})();
</script>
{kjs('citaonica')}'''
    return page(d, 'Čitaonica – upute za kupce knjige | AI po naški',
                'Kako otvoriti e-knjigu AI i digitalne prijevare: gdje je ključ, kako je poslati roditeljima jednim linkom, kako napisati posvetu i što ako ključ ne radi.',
                f'{SITE}/citaonica/', body)

# ---------- zapisivanje ----------
def w(path, txt):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(txt)

if PREVIEW:
    w(os.path.join(out, 'index.html'), hubpage())
    for i, p in enumerate(P):
        w(os.path.join(out, p['id'] + '.html'), episode(p, i))
else:
    w(os.path.join(out, 'klik-ili-trik/index.html'), hubpage())
    for i, p in enumerate(P):
        w(os.path.join(out, 'klik-ili-trik', p['id'], 'index.html'), episode(p, i))
    bezkit = lambda h: h.replace('<div class="dd"><a class="on" href="/klik-ili-trik/">', '<div class="dd"><a href="/klik-ili-trik/">')
    w(os.path.join(out, 'knjige/index.html'), bezkit(knjige_hub()))
    w(os.path.join(out, 'citaonica/index.html'), bezkit(citaonica_page()))
    for k in KN:
        if k['status'] == 'dostupno':
            w(os.path.join(out, 'knjige', k['id'], 'index.html'), bezkit(knjiga_page(k)))
w(os.path.join(out, 'css/aiponaski.css'), css)
if PREVIEW:
    for im in ('ikona.png', 'klik-ili-trik.png'):
        os.makedirs(os.path.join(out, 'img'), exist_ok=True)
        shutil.copy(os.path.join(repo, 'img', im), os.path.join(out, 'img', im))
else:
    urls = [SITE + '/', kcanon()] + [kcanon(k['id']) for k in KN if k['status'] == 'dostupno'] + [SITE + '/citaonica/'] + [canon()] + [canon(p['id']) for p in P]
    w(os.path.join(out, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
print('gotovo:', out)
