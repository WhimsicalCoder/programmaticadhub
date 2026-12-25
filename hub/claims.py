"""The "DIRECT or not?" page: publishers say DIRECT, the SSP says intermediary."""
from collections import defaultdict
from html import escape as h

from .render import nice, plural
from .shell import page, root as root_url
from .systems import canonical

CSS = """
.cl{max-width:760px}.cl h2{margin-top:44px}
.find{width:100%;font:inherit;padding:10px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);margin:18px 0 6px}
.cl details{border-bottom:1px solid var(--line)}
.cl summary{display:flex;justify-content:space-between;gap:16px;padding:11px 0;cursor:pointer;list-style:none}
.cl summary::-webkit-details-marker{display:none}.cl summary b{font-weight:600;overflow-wrap:anywhere}
.cl summary b::before{content:"+";display:inline-block;width:18px;color:var(--dim);font-weight:400}.cl details[open] summary b::before{content:"\\2212"}
.cl summary span{color:var(--dim);white-space:nowrap}
.cl .in{padding:0 0 14px 18px;font-size:15px}.cl .in li{padding:3px 0;overflow-wrap:anywhere}.cl .in ul{margin:0;padding:0;list-style:none}
.cl .in p{margin:0 0 8px;color:var(--dim);font-size:14px}
.cl p{line-height:1.55}
"""
JS = """
{const f=document.getElementById('find');f&&f.addEventListener('input',()=>{const v=f.value.trim().toLowerCase();
document.querySelectorAll('.cl details').forEach(d=>{d.hidden=!d.dataset.k.includes(v)})})}
"""


def pct(a, b):
    x = 100 * a / max(1, b)
    return f"{x:.1f}%" if x < 10 else f"{x:.0f}%"


def ranked(d):
    """Worst first. Sister sites whose files name the same intermediaries are one entry."""
    out = {}
    for p in d["pubs"]:
        if p["rows"]:
            k = tuple(sorted((r[0], r[1]) for r in p["rows"]))
            if k in out and len(k) > 1:
                out[k]["same"] = [*out[k]["same"], p["domain"], *p["same"]]
            else:
                out[k if len(k) > 1 else (p["domain"],)] = {**p, "same": list(p["same"])}
    return sorted(out.values(), key=lambda p: (-len(p["rows"]), p["domain"]))


def box(cfg, d, n=3):
    if not d:
        return ""
    rows = "".join(f'<li>{h(p["domain"])} <span class="src">{len(p["rows"])} of {p["accounts"]}</span></li>' for p in ranked(d)[:n])
    return (f'<section><h2>DIRECT or not?</h2><p class="note" style="margin:8px 0 4px">CTV sellers marked DIRECT that the SSP itself lists as an intermediary.</p>'
            f'<ul class="new">{rows}</ul><p class="note"><a href="{h(root_url(cfg))}/direct-or-not/">See all companies</a></p></section>')


def company(p):
    by = defaultdict(list)
    for system, account, name, domain in p["rows"]:
        by[domain or name].append((system, account, name))
    items = "".join(
        f'<li><b>{h(x[0][2])}</b>{f" ({h(k)})" if k != x[0][2] else ""}: ' + ", ".join(f"{h(canonical(s))} {h(a)}" for s, a, _ in x) + "</li>"
        for k, x in sorted(by.items(), key=lambda t: (-len(t[1]), t[0])))
    same = p["same"]
    also = f'<p>The same accounts are listed by {plural(len(same), "other domain", "other domains")}: {h(", ".join(same[:8]))}{" and more" if len(same) > 8 else ""}.</p>' if same else ""
    keys = h(" ".join([p["domain"], *same]).lower())
    return (f'<details data-k="{keys}"><summary><b>{h(p["domain"])}</b><span>{len(p["rows"])} of {p["accounts"]}</span></summary>'
            f'<div class="in"><p><a href="https://{h(p["domain"])}/app-ads.txt" rel="nofollow">app-ads.txt</a></p>{also}<ul>{items}</ul></div></details>')


def write(site, cfg, d):
    if not d:
        return
    top = defaultdict(set)
    names = {}
    for p in d["pubs"]:
        for _, _, name, domain in p["rows"]:
            top[domain or name].add(p["domain"])
            names.setdefault(domain or name, name)
    common = "".join(f"<tr><td>{h(k)}</td><td>{len(v)}</td></tr>" for k, v in sorted(top.items(), key=lambda t: (-len(t[1]), t[0]))[:12])
    clean = sorted(p["domain"] for p in d["pubs"] if not p["rows"] and p["checked"] >= 20)
    body = f"""<main class="cl"><h1>DIRECT or not?</h1>
<p class="sub">CTV companies list who can sell their ads. Some sellers they mark DIRECT are intermediaries, according to the SSP\u2019s own list.</p>
<p>We compared {d["different"]} app-ads.txt files with the sellers.json files of {d["systems"]} ad systems on {nice(d["date"])}.
<b>{d["with"]} of the {d["different"]} files</b> have at least one such account. In total it is {d["flagged"]:,} of {d["accounts"]:,} DIRECT accounts, or {pct(d["flagged"], d["accounts"])}.</p>
<p>A mismatch is not proof of fraud. It can be an old line, a mistake or a normal management deal. It does mean that a buyer who filters for DIRECT may still pay a company in between.</p>
<h2>By company</h2><p class="note" style="margin:0">Accounts the SSP lists as an intermediary, out of all DIRECT accounts in the file. Open a company to see them.</p>
<input class="find" id="find" type="search" placeholder="Find a company, for example fubo.tv" aria-label="Find a company">
{"".join(company(p) for p in ranked(d))}
<h2>Intermediaries listed most often as DIRECT</h2><table><thead><tr><th>Company</th><th>Files</th></tr></thead><tbody>{common}</tbody></table>
<h2>No mismatch found</h2><p>{h(", ".join(clean))}</p><p class="note">Files where at least 20 DIRECT lines could be checked. It does not mean that every line is right.</p>
<h2>How we check</h2>
<p>We count an account only when the publisher\u2019s file says DIRECT and the SSP\u2019s sellers.json gives its type as INTERMEDIARY. We leave out accounts the SSP doesn\u2019t list,
accounts of the publisher\u2019s own group, of the SSP itself, or of an ad manager or inventory partner the file names, accounts that the file also lists as RESELLER, and the accounts SSPs open for Google\u2019s and Amazon\u2019s bidding services.
{d["systems_all"] - d["systems"]} of {d["systems_all"]} ad systems could not be checked, because their list was missing or did not use the same account numbers.</p>
<p>The check runs once a week. Is something wrong? <a href="{h(root_url(cfg))}/contact/">Tell us</a> and we will correct it.</p></main><p style="margin:50px 0"></p>"""
    (site / "direct-or-not").mkdir(parents=True, exist_ok=True)
    (site / "direct-or-not" / "index.html").write_text(page(
        cfg, f"DIRECT or not? CTV sellers checked | {cfg['hub_name']}",
        "Which CTV companies mark sellers as DIRECT in app-ads.txt that the SSP lists as intermediaries. Checked every week.",
        "/direct-or-not/", body, active="direct-or-not/", css=CSS, js=JS))
