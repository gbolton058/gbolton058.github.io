#!/usr/bin/env python3
"""Build Gary Bolton's website from the CV (pandoc markdown export).
Usage: build.py cv.md outdir [--preview]
--preview: index.html omits doctype/html/head wrapper (Artifact skeleton adds it)."""
import re, sys, html, os
from urllib.parse import urlparse

src, out = sys.argv[1], sys.argv[2]
preview = '--preview' in sys.argv
os.makedirs(out, exist_ok=True)
text = open(src, encoding='utf-8').read()

# ---- parse sections ----
sections, cur = {}, None
for block in re.split(r'\n\s*\n', text):
    b = ' '.join(l.strip() for l in block.strip().splitlines())
    b = b.replace('\\$', '$').replace("\\'", "'").replace('\\[', '[').replace('\\]', ']').replace('\\_', '_')
    m = re.match(r'\*\*\[(.+?)\]\{\.smallcaps\}\*\*$', b)
    if m:
        cur = m.group(1); sections[cur] = []; continue
    if cur and b:
        b = re.sub(r'^>\s*', '', b).replace(' > ', ' · ')
        sections[cur].append(b)

E = html.escape
def year_of(s):
    ys = re.findall(r'\b(19[89]\d|20[0-2]\d)\b', s)
    return ys[0] if ys else ''
def bold_me(s):
    s = E(s)
    s = re.sub(r'\bGary E\. Bolton\b', '<strong>Gary E. Bolton</strong>', s)
    return re.sub(r'(?<![\w.])Bolton(?![\w])', '<strong>Bolton</strong>', s, count=1)

TOPICS = [
    ('reputation', 'Reputation &amp; feedback', r'reputation|feedback|trust|ebay|online|internet|electronic|engineering'),
    ('fairness', 'Fairness &amp; social utility', r'fair|equity|reciproc|inequality|social|dictator|beneficent|motiv|kindness|crowding|image|norm|charit|betrayal'),
    ('bargaining', 'Bargaining &amp; negotiation', r'bargain|negotiat|arbitration|coalition|ultimatum|leverage|splitting|claim|dispute'),
    ('operations', 'Operations &amp; forecasting', r'newsvendor|forecast|operations|service level|risk|weather|numeracy|cost-loss|manager'),
]
def topics_of(s):
    t = [k for k, _, rx in TOPICS if re.search(rx, s, re.I)]
    return ' '.join(t)

import json as _json
DOIS = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dois.json'), encoding='utf-8'))
def doi_link(s):
    d = DOIS.get(s[:70])
    if not d: return ''
    if d.startswith('https://www.jstor.org/'):
        return f' <a class="doi" href="{E(d)}">JSTOR</a>'
    return f' <a class="doi" href="https://doi.org/{E(d)}">doi:{E(d)}</a>'

def entries(items, show_year=True, topics=False, dois=False):
    rows = []
    for s in items:
        y = year_of(s) if show_year else ''
        attr = f' data-topics="{topics_of(s)}"' if topics else ''
        yr = f'<span class="yr">{y}</span>' if show_year else ''
        rows.append(f'<li class="entry"{attr}>{yr}<span class="txt">{E(s)}{doi_link(s) if dois else ''}</span></li>')
    return '<ol class="entries' + ('' if show_year else ' flat') + '">' + '\n'.join(rows) + '</ol>'

def dated(items):
    rows = []
    for s in items:
        m = re.match(r'^(\d{4}(?:-\d{1,4})?-?)\s+(.*)$', s)
        y, t = (m.group(1), m.group(2)) if m else ('', s)
        rows.append(f'<li class="entry"><span class="yr">{E(y)}</span><span class="txt">{E(t)}</span></li>')
    return '<ol class="entries">' + '\n'.join(rows) + '</ol>'

def plain(items):
    return '\n'.join(f'<p>{E(s)}</p>' for s in items)

# ---- shared chrome ----
NAV = [('index.html', 'Home'), ('research.html', 'Research'), ('talks.html', 'Talks'),
       ('teaching.html', 'Teaching'), ('service.html', 'Service'), ('BoltonCV.pdf', 'CV (PDF)')]

CSS = """
/* Layout: a narrow name-and-nav column beside one reading column, like the CV's margin dates. Stacks on phones. */
:root{
  --paper:#fbfbf8; --ink:#1c2128; --muted:#5d6670; --rule:#dfe2e0; --accent:#1f5a73; --accent-soft:#e7eff2;
  --serif:"EB Garamond", Garamond, "Times New Roman", serif;
  --sc:"Cormorant SC", "EB Garamond", Garamond, serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --paper:#14181c; --ink:#e6e4de; --muted:#9aa3ab; --rule:#2c3339; --accent:#8cc3d8; --accent-soft:#1d2a31; color-scheme:dark}}
:root[data-theme="dark"]{--paper:#14181c; --ink:#e6e4de; --muted:#9aa3ab; --rule:#2c3339; --accent:#8cc3d8; --accent-soft:#1d2a31; color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--serif);font-size:19px;line-height:1.55;
  padding-left:max(16px, env(safe-area-inset-left, 0px));padding-right:max(16px, env(safe-area-inset-right, 0px))}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:2px}
a:focus-visible,button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.wrap{max-width:68rem;margin:0 auto;display:grid;grid-template-columns:15rem minmax(0,1fr);gap:4rem;padding-block:3.5rem 4rem}
.side{position:sticky;top:2.5rem;align-self:start}
.name{font-family:var(--sc);font-weight:600;font-size:1.9rem;line-height:1.1;letter-spacing:.02em;margin:0 0 .35rem;color:var(--accent)}
.name a{color:inherit;text-decoration:none}
.role{color:var(--muted);font-size:.95rem;line-height:1.35;margin:0 0 1.75rem}
nav ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:.35rem}
nav a{font-family:var(--sc);font-size:1.15rem;letter-spacing:.06em;text-decoration:none;color:var(--ink)}
nav a:hover{color:var(--accent)}
nav a[aria-current="page"]{color:var(--accent);border-bottom:1px solid var(--accent)}
main{min-width:0;max-width:42rem}
h1{font-family:var(--sc);font-weight:600;font-size:2.3rem;letter-spacing:.03em;line-height:1.15;margin:0 0 1.25rem;color:var(--accent);text-wrap:balance}
h2{font-family:var(--sc);font-weight:600;font-size:1.45rem;letter-spacing:.05em;color:var(--accent);margin:2.75rem 0 .9rem;
  padding-bottom:.25rem;border-bottom:1px solid var(--rule);text-wrap:balance}
h2 .count{font-family:var(--serif);font-size:1rem;color:var(--muted);letter-spacing:0;font-weight:400;margin-left:.4rem}
p{margin:0 0 1rem}
.lede{font-size:1.2rem;line-height:1.5}
.entries{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:.7rem}
.entry{display:grid;grid-template-columns:4.25rem minmax(0,1fr);gap:1rem}
.yr{color:var(--muted);font-variant-numeric:tabular-nums oldstyle-nums;font-size:.95rem;padding-top:.12rem}
.doi{font-size:.82em;color:var(--muted);text-decoration-color:var(--rule);white-space:nowrap}
.doi:hover{color:var(--accent)}
.entries.flat .entry{grid-template-columns:minmax(0,1fr)}
.txt{min-width:0;overflow-wrap:anywhere}
.txt strong{font-weight:600}
.hero{display:grid;grid-template-columns:9rem minmax(0,1fr);gap:2rem;align-items:start;margin-bottom:1rem}
.portrait{height:auto;object-fit:cover;width:9rem;aspect-ratio:258/306;max-width:100%;border-radius:2px;background:var(--accent-soft);display:grid;place-items:center;
  font-family:var(--sc);font-size:2.6rem;color:var(--accent);letter-spacing:.06em;border:1px solid var(--rule)}
.contact{display:flex;flex-direction:column;gap:.15rem;font-size:1rem;color:var(--muted);margin-top:1.5rem}
.contact b{font-weight:500;color:var(--ink)}
.filters{display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 1.25rem}
.chip{font:inherit;font-size:.95rem;padding:.2rem .8rem;border:1px solid var(--rule);border-radius:999px;background:transparent;color:var(--ink);cursor:pointer}
.chip[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--paper)}
.search{font:inherit;font-size:1rem;width:100%;padding:.45rem .7rem;border:1px solid var(--rule);border-radius:3px;background:transparent;color:var(--ink);margin-bottom:.75rem}
.note{color:var(--muted);font-size:.95rem}
.press{display:flex;flex-wrap:wrap;gap:.3rem .9rem;font-size:.95rem;margin:.25rem 0 0;padding:0;list-style:none}
.cvbox{border:1px solid var(--rule);padding:1rem 1.25rem;margin:1.5rem 0;display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;align-items:baseline}
footer{margin-top:4rem;padding-top:1rem;border-top:1px solid var(--rule);color:var(--muted);font-size:.9rem}
@media (max-width:820px){
  body{font-size:18px}
  .wrap{grid-template-columns:minmax(0,1fr);gap:1.5rem;padding-block:1.75rem 3rem}
  .side{position:static;border-bottom:1px solid var(--rule);padding-bottom:1rem}
  .role{margin-bottom:1rem}
  nav ul{flex-direction:row;flex-wrap:wrap;gap:.3rem 1.1rem}
  h1{font-size:1.9rem}
  .entry{grid-template-columns:3.6rem minmax(0,1fr);gap:.7rem}
  .hero{grid-template-columns:6.5rem minmax(0,1fr);gap:1.1rem}
  .portrait{width:6.5rem;font-size:1.9rem}
}
@media (max-width:420px){.hero{grid-template-columns:minmax(0,1fr)}}
@media (prefers-reduced-motion:no-preference){a,.chip{transition:color .15s,background-color .15s}}
"""

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+SC:wght@500;600&family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap">'

ROLE = 'O. P. Jindal Chair Professor of Management Economics, University of Texas at Dallas'

def page(fname, title, body, is_index=False, script=''):
    navh = '\n'.join(
        f'<li><a href="{h}"' + (' aria-current="page"' if h == fname else '') + f'>{t}</a></li>' for h, t in NAV)
    desc = 'Gary E. Bolton, ' + ROLE + '. Research in behavioral economics, market design and negotiation.'
    head = (f'<title>{title}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<meta name="description" content="{E(desc)}">\n{FONTS}\n<style>{CSS}</style>')
    content = f"""<div class="wrap">
<aside class="side">
<p class="name"><a href="index.html">Gary E. Bolton</a></p>
<p class="role">{ROLE}</p>
<nav aria-label="Site"><ul>{navh}</ul></nav>
</aside>
<main>
{body}
<footer>Gary E. Bolton · Updated November 2026</footer>
</main>
</div>{script}"""
    if is_index and preview:
        return head + '\n' + content
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{head}\n</head>\n'
            f'<body>\n{content}\n</body>\n</html>\n')

S = sections
appts = S['Academic Appointments']
pubs = S['Research Publications in Refereed Journals']

# ---- Home ----
bio = """<p class="lede">Gary E. Bolton is the O. P. Jindal Chair Professor of Management Economics at the Jindal School of Management, University of Texas at Dallas, and an International Faculty Member at the University of Cologne.</p>
<p>His research uses laboratory experiments and game theory to study how people bargain, cooperate and build trust, and applies those findings to the design of markets, including the reputation and feedback systems that online marketplaces rely on. With Axel Ockenfels he developed ERC, a theory of equity, reciprocity and competition (<i>American Economic Review</i>, 2000). He was a member of the team that advised eBay on Feedback 2.0.</p>
<p>He co-directs the Laboratory of Behavioral Operations and Economics (LBOE), is Department Editor for Behavioral Operations at <i>Production and Operations Management</i>, and is an Associate Editor of <i>Management Science</i> and <i>Experimental Economics</i>. Before joining UT Dallas in 2012 he spent over twenty years at Penn State, most recently as Schwartz Professor of Business. He holds a Ph.D. in Economics from Carnegie Mellon University.</p>"""

SELECTED = ['Rate this transaction', 'Cry wolf or equivocate', 'Engineering Trust: Reciprocity',
            'Learning-by-doing in the newsvendor', 'ERC: A theory of equity', 'A comparative model of bargaining']
def find_pub(k):
    hits = [p for p in pubs if k in p]
    assert len(hits) == 1, (k, hits)
    return hits[0]
recent = entries([find_pub(k) for k in SELECTED], topics=False, dois=True)
home = f"""<div class="hero">
<img class="portrait" src="gary.png" width="258" height="306" alt="Gary E. Bolton">
<div>{bio}
<div class="contact"><span><b>Email</b> {E('gbolton@utdallas.edu')}</span></div>
</div></div>
<div class="cvbox"><span>Full curriculum vitae, November 2026</span><a href="BoltonCV.pdf">Download CV (PDF)</a></div>
<h2>Research interests</h2>
{plain(S['Research Expertise'])}
<h2>Selected publications</h2>
{recent}
<p style="margin-top:1rem"><a href="research.html">All publications</a></p>
<h2>Appointments</h2>
{dated(appts)}
<h2>Education</h2>
{dated(S['Education'])}"""

# ---- Research ----
chips = '<button class="chip" type="button" data-t="" aria-pressed="true">All</button>' + ''.join(
    f'<button class="chip" type="button" data-t="{k}" aria-pressed="false">{lab}</button>' for k, lab, _ in TOPICS)
press_intro, press_links, press_rest = [], [], []
for s in S['Broad Interest Outlets Where My Work Is Discussed']:
    if re.match(r'^https?://', s):
        d = urlparse(s).netloc.replace('www.', '')
        press_links.append(f'<li><a href="{E(s)}" rel="noopener">{E(d)}</a></li>')
    else:
        press_rest.append(s)
research = f"""<h1>Research</h1>
{plain(S['Research Expertise'])}
<h2 id="journals">Refereed journal articles <span class="count">{len(pubs)}</span></h2>
<label class="note" for="q">Search or pick a theme</label>
<input id="q" class="search" type="search" placeholder="Title, journal, coauthor or year">
<div class="filters" role="group" aria-label="Themes">{chips}</div>
<p class="note" id="shown" aria-live="polite"></p>
<div id="pubs">{entries(pubs, topics=True, dois=True)}</div>
<h2>Chapters in edited books</h2>
{entries(S['Papers in Edited Books'], dois=True)}
<h2>Refereed conference publications</h2>
{entries(S['Refereed Conference Publications'])}
<h2>Where the work is discussed</h2>
{entries(press_rest)}
<p class="note" style="margin-top:1rem">Coverage of Bolton, Ockenfels and Stauf (2015), <i>Social responsibility promotes conservative risk behavior</i>:</p>
<ul class="press">{''.join(press_links)}</ul>
<h2>Grants</h2>
{dated(S['Grants'])}"""

script = """
<script>
(function(){
  var q=document.getElementById('q'), chips=[].slice.call(document.querySelectorAll('.chip')),
      items=[].slice.call(document.querySelectorAll('#pubs .entry')), shown=document.getElementById('shown'), topic='';
  function apply(){
    var term=q.value.trim().toLowerCase(), n=0;
    items.forEach(function(li){
      var ok=(!topic||(' '+li.getAttribute('data-topics')+' ').indexOf(' '+topic+' ')>-1)&&(!term||li.textContent.toLowerCase().indexOf(term)>-1);
      li.hidden=!ok; if(ok)n++;
    });
    shown.textContent=(topic||term)?('Showing '+n+' of '+items.length+' articles'):'';
  }
  chips.forEach(function(c){c.addEventListener('click',function(){
    topic=c.getAttribute('data-t'); chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')}); apply();
  })});
  q.addEventListener('input',apply);
})();
</script>"""

# ---- Talks ----
talks = S['Speaking Engagements']
talks_html = f"""<h1>Talks</h1>
<p>Invited seminars, keynotes and conference presentations, listed by venue and date.</p>
<h2>Speaking engagements <span class="count">{len(talks)}</span></h2>
{entries(talks)}
<h2>Public outreach</h2>
{entries(S['Public Outreach'])}"""

# ---- Teaching ----
teach = S['Teaching Expertise']
teaching = f"""<h1>Teaching</h1>
<p>{E(teach[0])}</p>
<p>{E(next(t for t in teach if t.startswith('I do negotiation seminars')))}</p>
<h2>Awards</h2>
<p>{E(next(t for t in teach if 'Award' in t))}</p>
<h2>Negotiation courses and seminars</h2>
<p>I currently teach negotiation strategy classes to University of Texas at Dallas MBA and Executive MBA students. Recent short courses on negotiation strategy include the University of Cologne (October 2026) and the Hanken School of Economics, Helsinki (June 2026), along with the Cologne summer school course on Negotiation and Auctions. Full listings are on the <a href="talks.html">Talks</a> page.</p>
<h2>Work with Ph.D. students and Post Docs</h2>
<p>Academics I wrote published papers with while they were Ph.D. students or post docs (present position): Jeannette Brosig-Koch (University of Essen), Arnaud DeBruyn (ESSEC), Alina Ferecatu (Erasmus University), Ben Greiner (University of Vienna), Elena Katok (UT Dallas), David Kusterer (Erasmus University), Axel Ockenfels (University of Cologne, Max Planck Institute), Peter Werner (Maastricht University). Andrew Davis (Cornell University) was my teaching assistant when he was an MBA student.</p>
<h2>Consulting</h2>
{plain(S['Consulting'])}"""

# ---- Service ----
service = f"""<h1>Service</h1>
<h2>Editorial and professional service</h2>
{entries(S['Professional Service'][:-1], show_year=False)}
<h2>Referee</h2>
<p class="note">{E(S['Professional Service'][-1].replace('Referee for ', ''))}</p>
<h2>Professional affiliations</h2>
{plain(S['Professional Affiliations'])}"""

pages = [('index.html', 'Gary E. Bolton', home, True, ''),
         ('research.html', 'Research · Gary E. Bolton', research, False, script),
         ('talks.html', 'Talks · Gary E. Bolton', talks_html, False, ''),
         ('teaching.html', 'Teaching · Gary E. Bolton', teaching, False, ''),
         ('service.html', 'Service · Gary E. Bolton', service, False, '')]
for f, t, b, ix, sc in pages:
    open(os.path.join(out, f), 'w', encoding='utf-8').write(page(f, t, b, ix, sc))
print('built', [p[0] for p in pages], 'pubs', len(pubs), 'talks', len(talks))
