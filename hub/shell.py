"""Page shell shared by every page: header, analytics, consent notice, signup form."""
from html import escape as h
from urllib.parse import urlparse

NAV_CSS = """.bar-top{background:hsl(222 47% 5%);border-bottom:1px solid hsl(217 33% 20%);font:16px/1.4 "IBM Plex Sans",system-ui,sans-serif}
.bar-top>div{max-width:1240px;margin:0 auto;padding:16px 20px;display:flex;flex-wrap:wrap;gap:8px 26px;align-items:baseline}
.bar-top a{color:hsl(215 20% 72%);text-decoration:none;font-size:15px;padding:4px 0}.bar-top a:hover{color:#fff}
.bar-top a[aria-current]{color:#fff;box-shadow:0 2px 0 hsl(263 85% 76%)}
.bar-top .home{font-weight:600;font-size:18px;color:#fff;margin-right:auto}
.bar-top nav{display:flex;flex-wrap:wrap;gap:4px 18px}
.ck{position:fixed;inset:auto 12px 12px;z-index:50;max-width:620px;margin:0 auto;padding:16px;border-radius:12px;background:hsl(217 33% 12%);border:1px solid hsl(217 33% 28%);color:hsl(210 40% 96%);font:14px/1.5 system-ui,sans-serif;display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.ck[hidden]{display:none}.ck p{margin:0;flex:1 1 260px}
.ck button{font:600 14px system-ui,sans-serif;padding:9px 16px;border-radius:8px;cursor:pointer;border:1px solid hsl(217 25% 42%);background:transparent;color:inherit}
"""

CSS = """:root{--bg:hsl(222 47% 5%);--card:hsl(217 33% 10%);--line:hsl(217 33% 20%);--ink:hsl(210 40% 96%);
--dim:hsl(215 20% 68%);--violet:hsl(263 85% 76%);--add:hsl(158 60% 58%);--rem:hsl(350 85% 72%);
--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
*{box-sizing:border-box}html{color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 var(--sans)}
a{color:var(--violet);text-underline-offset:3px}
:focus-visible{outline:2px solid var(--violet);outline-offset:3px;border-radius:3px}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}
h1{font-size:clamp(29px,5.4vw,50px);line-height:1.1;letter-spacing:-.022em;font-weight:600;max-width:19ch;margin:52px 0 16px;text-wrap:balance}
h2{font-size:21px;font-weight:600;margin:0 0 4px}
.sub{color:var(--dim);max-width:62ch;margin:0 0 26px}
.sign{display:flex;flex-wrap:wrap;gap:8px;max-width:500px}
.sign input[type=email]{flex:1 1 210px;min-width:0;font:16px var(--sans);padding:11px 14px;border-radius:8px;border:1px solid hsl(217 25% 42%);background:var(--card);color:var(--ink)}
.sign button{font:600 16px var(--sans);padding:11px 18px;border:0;border-radius:8px;background:var(--violet);color:hsl(222 47% 8%);cursor:pointer}
.note{font-size:14px;color:var(--dim);margin:9px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:56px;margin:60px 0}
@media(max-width:880px){.cols{grid-template-columns:minmax(0,1fr);gap:48px}}
#q{width:100%;font:16px var(--sans);padding:10px 14px;margin:14px 0 4px;border-radius:8px;border:1px solid hsl(217 25% 42%);background:transparent;color:var(--ink)}
.day h3{font:500 14px var(--mono);color:var(--dim);margin:28px 0 0;padding-bottom:8px;border-bottom:1px solid var(--line)}
.ev{border-bottom:1px solid var(--line)}
.ev summary,.ev .flat{display:grid;grid-template-columns:22px minmax(0,1fr) auto;gap:8px;padding:12px 0;align-items:baseline;list-style:none}
.ev summary{cursor:pointer}.ev summary::-webkit-details-marker{display:none}
.ev summary:hover .say{text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:4px}
.g{font:600 17px var(--mono);text-align:center}.g.a{color:var(--add)}.g.r{color:var(--rem)}.g.c{color:var(--violet)}
.tag{font:13px var(--mono);color:var(--dim);white-space:nowrap}
.ev pre{margin:0 0 14px 30px;padding:12px 14px;background:var(--card);border-radius:8px;overflow-x:auto;font:13px/1.7 var(--mono)}
pre .a{color:var(--add)}pre .r{color:var(--rem)}pre .n{color:var(--dim)}
table{width:100%;border-collapse:collapse;margin-top:12px;font-size:15px}
th{font-weight:500;font-size:13px;color:var(--dim);text-align:right;padding:6px 0;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
td{padding:7px 0;border-bottom:1px solid hsl(217 33% 15%);text-align:right;font-variant-numeric:tabular-nums}
td:first-child{overflow-wrap:anywhere;padding-right:10px}
.bar{display:block;height:3px;margin-top:4px;background:var(--violet);border-radius:2px}
.up{color:var(--add)}.dn{color:var(--rem)}
.empty{border:1px dashed var(--line);border-radius:10px;padding:20px;color:var(--dim);margin-top:16px}
.how{border-top:1px solid var(--line);padding:44px 0 60px;color:var(--dim)}
.how h2{color:var(--ink);margin-bottom:12px}.how p{max-width:68ch;margin:0 0 12px}
.how summary{cursor:pointer;color:var(--ink)}
"""

JS = """const q=document.getElementById('q');if(q){q.addEventListener('input',()=>{const t=q.value.trim().toLowerCase();let n=0;
document.querySelectorAll('.day').forEach(d=>{let s=0;d.querySelectorAll('.ev').forEach(e=>{const m=e.dataset.k.includes(t);e.hidden=!m;s+=m});d.hidden=!s;n+=s});
document.getElementById('none').hidden=n>0})}
const f=document.querySelector('form[data-ajax]');if(f){f.addEventListener('submit',async e=>{e.preventDefault();const o=document.getElementById('msg'),b=f.querySelector('button');b.disabled=true;
try{const r=await fetch(f.action,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
if(!r.ok)throw 0;f.reset();o.textContent='You are on the list. The next weekly email will reach you.'}
catch{o.textContent='That did not go through. Check the address and try again.'}b.disabled=false})}
"""

CONSENT_JS = """(function(){var k='cookie-consent',b=document.getElementById('ck'),v=null;try{v=localStorage.getItem(k)}catch(e){}
if(!v)b.hidden=false;b.querySelectorAll('button').forEach(function(x){x.onclick=function(){try{localStorage.setItem(k,x.value)}catch(e){}
if(x.value==='accepted')gtag('consent','update',{analytics_storage:'granted'});b.hidden=true}})})()"""

NAV = [("", "Headlines"), ("ads-txt-tracker/", "Ads.txt"), ("directory/", "Directory"),
       ("tools/calculators/", "Tools"), ("contact/", "Contact")]


def root(cfg):
    return cfg["root_url"].rstrip("/")


def nav(cfg, active):
    links = "".join(f'<a href="{h(root(cfg))}/{p}"{" aria-current=page" if p == active else ""}>{n}</a>' for p, n in NAV)
    return (f'<header class="bar-top"><div><a class="home" href="{h(root(cfg))}/">{h(cfg["hub_name"])}</a>'
            f"<nav aria-label=\"Main\">{links}</nav></div></header>")


def consent(cfg):
    if not cfg.get("ga_id"):
        return ""
    return ('<div class="ck" id="ck" role="region" aria-label="Cookies" hidden><p>We use Google Analytics cookies to see which pages people read. '
            'You can accept or decline.</p><button value="denied">Decline</button><button value="accepted">Accept</button></div>'
            f"<script>{CONSENT_JS}</script>")


def head(cfg, title, desc, url, feed=None):
    ga = cfg.get("ga_id")
    tag = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={h(ga)}"></script><script>window.dataLayer=window.dataLayer||[];'
           "function gtag(){dataLayer.push(arguments)}var c=null;try{c=localStorage.getItem('cookie-consent')}catch(e){}"
           "gtag('consent','default',{analytics_storage:c==='accepted'?'granted':'denied'});"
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
<style>{NAV_CSS}</style>{tag}"""


def page(cfg, title, desc, path, body, active="ads-txt-tracker/", feed="/feed.xml", css="", js=""):
    url = cfg["site_url"].rstrip("/")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head(cfg, title, desc, url + path, url + feed)}<style>{CSS}{css}</style></head><body>{nav(cfg, active)}<div class="wrap">
{body}</div><script>{JS}{js}</script>{consent(cfg)}</body></html>
"""


def signup(cfg):
    note = '<p class="note" id="msg" role="status">One email a week, on Monday. Unsubscribe any time.</p>'
    field = '<input type="email" name="email" required autocomplete="email" placeholder="you@company.com" aria-label="Email address">'
    if cfg.get("newsletter_action"):
        return f'<form class="sign" method="post" action="{h(cfg["newsletter_action"])}">{field}<button>Get the weekly email</button></form>{note}'
    if cfg.get("web3forms_key"):
        return ('<form class="sign" data-ajax method="post" action="https://api.web3forms.com/submit">'
                f'<input type="hidden" name="access_key" value="{h(cfg["web3forms_key"])}">'
                f'<input type="hidden" name="subject" value="Weekly email: new signup">'
                '<input type="checkbox" name="botcheck" hidden tabindex="-1">'
                f'{field}<button>Get the weekly email</button></form>{note}')
    return f'<p class="note">Follow along by <a href="{h(root(cfg))}/ads-txt-tracker/feed.xml">weekly RSS</a>.</p>'
