"""Page shell shared by every page: header, analytics, consent notice, signup form."""
from html import escape as h
from urllib.parse import urlparse

CSS = """
:root{--bg:#fff;--card:#f5f5f3;--line:#e4e4e0;--ink:#161616;--dim:#66665f;--link:#1a3fb0;--seen:#6b5a86;--add:#17713f;--rem:#b3261e;
--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#141414;--card:#1e1e1d;--line:#30302e;--ink:#ededea;--dim:#a2a29b;--link:#a9bdff;--seen:#b9a8d6;--add:#6ccf96;--rem:#ff9a91}}
*{box-sizing:border-box}html{color-scheme:light dark}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 var(--sans)}
a{color:var(--link);text-underline-offset:3px}
:focus-visible{outline:2px solid var(--link);outline-offset:3px;border-radius:2px}
.wrap,.top{max-width:1060px;margin:0 auto;padding:0 20px}
.top{display:flex;flex-wrap:wrap;gap:4px 28px;align-items:baseline;padding-top:20px;padding-bottom:12px;border-bottom:2px solid var(--ink)}
.top a{color:var(--dim);text-decoration:none;font-size:15px;padding:4px 0}.top a:hover{color:var(--ink);text-decoration:underline}
.top a[aria-current]{color:var(--ink);font-weight:600}
.top .home{font-weight:600;font-size:21px;letter-spacing:-.01em;color:var(--ink);margin-right:auto}
.top nav{display:flex;flex-wrap:wrap;gap:4px 18px}
h1{font-size:clamp(26px,4.4vw,38px);line-height:1.15;letter-spacing:-.018em;font-weight:600;max-width:24ch;margin:38px 0 12px;text-wrap:balance}
h2{font-size:17px;font-weight:600;margin:0 0 4px}
.sub{color:var(--dim);max-width:62ch;margin:0 0 22px}
.sign{display:flex;flex-wrap:wrap;gap:8px;max-width:460px}
input,textarea{font:16px var(--sans);padding:9px 12px;border-radius:4px;border:1px solid var(--dim);background:var(--bg);color:var(--ink);min-width:0}
.sign input[type=email]{flex:1 1 180px}
button{font:600 15px var(--sans);padding:10px 16px;border:1px solid var(--ink);border-radius:4px;background:var(--ink);color:var(--bg);cursor:pointer}
.note{font-size:14px;color:var(--dim);margin:8px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:52px;margin:44px 0}
@media(max-width:860px){.cols{grid-template-columns:minmax(0,1fr);gap:40px}}
#q{width:100%;margin:12px 0 4px}
.day h3{font-size:14px;font-weight:600;color:var(--dim);margin:28px 0 0;padding-bottom:7px;border-bottom:1px solid var(--line)}
.ev{border-bottom:1px solid var(--line)}
.ev summary,.ev .flat{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:8px;padding:10px 0;align-items:baseline;list-style:none}
.ev summary{cursor:pointer}.ev summary::-webkit-details-marker{display:none}.ev summary:hover .say{text-decoration:underline}
.g{font:600 16px var(--mono);text-align:center}.g.a{color:var(--add)}.g.r{color:var(--rem)}.g.c{color:var(--dim)}
.tag{font:12px var(--mono);color:var(--dim);white-space:nowrap}
.ev pre{margin:0 0 12px 28px;padding:10px 12px;background:var(--card);overflow-x:auto;font:13px/1.7 var(--mono)}
.who{margin:0 0 14px 28px;font-size:14px;color:var(--dim)}
pre .a{color:var(--add)}pre .r{color:var(--rem)}pre .n{color:var(--dim)}
table{width:100%;border-collapse:collapse;margin-top:10px;font-size:15px}
th{font-weight:500;font-size:13px;color:var(--dim);text-align:right;padding:6px 0;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
td{padding:6px 0;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums}
td:first-child{overflow-wrap:anywhere;padding-right:10px}
.bar{display:block;height:2px;margin-top:3px;background:var(--dim)}
.up{color:var(--add)}.dn{color:var(--rem)}
.empty{color:var(--dim);margin-top:14px;max-width:60ch}
.how{border-top:1px solid var(--line);padding:36px 0 50px;color:var(--dim)}
.how h2{color:var(--ink);margin-bottom:10px}.how p{max-width:68ch;margin:0 0 12px}.how summary{cursor:pointer;color:var(--ink)}
.form{display:grid;gap:16px;max-width:520px;margin-bottom:60px}.form label{display:grid;gap:5px;font-size:15px}.form button{justify-self:start}
.ck{position:fixed;inset:auto 12px 12px;z-index:50;max-width:600px;margin:0 auto;padding:14px 16px;background:var(--bg);border:1px solid var(--ink);font-size:14px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.ck[hidden]{display:none}.ck p{margin:0;flex:1 1 250px}.ck button{background:var(--bg);color:var(--ink);padding:7px 14px;font-size:14px}
"""

JS = """const cf=document.querySelector('.form');if(cf){cf.addEventListener('submit',async e=>{e.preventDefault();const o=document.getElementById('msg'),b=cf.querySelector('button');b.disabled=true;
try{const r=await fetch(cf.action,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(cf)))});
if(!r.ok)throw 0;cf.reset();o.textContent='Message sent.'}catch{o.textContent='That did not go through. Please try again.'}b.disabled=false})}
const q=document.getElementById('q');if(q){q.addEventListener('input',()=>{const t=q.value.trim().toLowerCase();let n=0;
document.querySelectorAll('.day').forEach(d=>{let s=0;d.querySelectorAll('.ev').forEach(e=>{const m=e.dataset.k.includes(t);e.hidden=!m;s+=m});d.hidden=!s;n+=s});
document.getElementById('none').hidden=n>0})}
"""

CONSENT_JS = """(function(){var k='cookie-consent',b=document.getElementById('ck'),v=null;try{v=localStorage.getItem(k)}catch(e){}
if(!v)b.hidden=false;b.querySelectorAll('button').forEach(function(x){x.onclick=function(){try{localStorage.setItem(k,x.value)}catch(e){}
if(x.value==='accepted')gtag('consent','update',{analytics_storage:'granted'});b.hidden=true}})})()"""

NAV = [("", "Top news"), ("latest/", "Latest"), ("ctv/", "CTV"), ("ads-txt-tracker/", "Ads.txt"), ("contact/", "Contact")]


def root(cfg):
    return cfg["root_url"].rstrip("/")


def nav(cfg, active):
    links = "".join(f'<a href="{h(root(cfg))}/{p}"{" aria-current=page" if p == active else ""}>{n}</a>' for p, n in NAV)
    return (f'<header class="top"><a class="home" href="{h(root(cfg))}/">{h(cfg["hub_name"])}</a>'
            f"<nav aria-label=\"Main\">{links}</nav></header>")


def consent(cfg):
    if not cfg.get("ga_id"):
        return ""
    return ('<div class="ck" id="ck" role="region" aria-label="Cookies" hidden><p>We use Google Analytics cookies to see which pages people read. '
            'You can accept or decline.</p><button value="denied">Decline</button><button value="accepted">Accept</button></div>'
            f"<script>{CONSENT_JS}</script>")


def head(cfg, title, desc, url, feed=None):
    ga = cfg.get("ga_id")
    tag = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={h(ga)}"></script><script>window.dataLayer=window.dataLayer||[];'
           "function gtag(){dataLayer.push(arguments)}var consent=null;try{consent=localStorage.getItem('cookie-consent')}catch(e){}"
           "gtag('consent','default',{analytics_storage:consent==='accepted'?'granted':'denied'});"
           f"gtag('js',new Date());gtag('config','{h(ga)}')</script>") if ga else ""
    # The trial address on github.io must not compete with the real domain in search.
    robots = '<meta name="robots" content="noindex">' if (urlparse(cfg["root_url"]).hostname or "").endswith("github.io") else ""
    rss = f'<link rel="alternate" type="application/rss+xml" title="{h(title)}" href="{h(feed)}">' if feed else ""
    return f"""<title>{h(title)}</title><meta name="description" content="{h(desc)}">{robots}
<link rel="canonical" href="{h(url)}"><meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{h(url)}">
<meta property="og:type" content="website"><meta name="twitter:card" content="summary">{rss}
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;display=swap">
{tag}"""


def page(cfg, title, desc, path, body, active="ads-txt-tracker/", feed="/feed.xml", css="", js=""):
    url = cfg["site_url"].rstrip("/")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head(cfg, title, desc, url + path, url + feed)}<style>{CSS}{css}</style></head><body>{nav(cfg, active)}<div class="wrap">
{body}</div><script>{JS}{js}</script>{consent(cfg)}</body></html>
"""


def signup(cfg):
    note = '<p class="note" id="msg" role="status">One email a week, on Monday. Unsubscribe any time. Sent with Buttondown.</p>'
    field = '<input type="email" name="email" required autocomplete="email" placeholder="you@company.com" aria-label="Email address">'
    if cfg.get("newsletter_action"):
        return f'<form class="sign" method="post" action="{h(cfg["newsletter_action"])}">{field}<input type="hidden" name="embed" value="1"><button>Subscribe</button></form>{note}'
    return f'<p class="note">Follow along by <a href="{h(root(cfg))}/ads-txt-tracker/feed.xml">weekly RSS</a>.</p>'
