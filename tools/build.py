"""Build the apoe4.science site.

Usage, from the repository root:
    python3 tools/build.py

Writes the HTML pages and style.css into the repository root.
"""
import datetime, pathlib, re, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
BASE_CSS = (HERE / "base.css").read_text()

EXTRA_CSS = """
nav a[aria-current="page"]{color:var(--ink);font-weight:600;text-decoration:underline;text-decoration-color:var(--e4);text-decoration-thickness:2px;text-underline-offset:6px}
.page-head{padding-block:56px 8px;display:grid;gap:12px}
.page-head h1{font-size:clamp(34px,5vw,52px)}
.page-head .lede{font-size:18px;color:var(--muted);max-width:62ch}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid var(--rule);border-left:1px solid var(--rule)}
.card{display:grid;gap:8px;align-content:start;padding:24px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);text-decoration:none;color:var(--ink);background:var(--surface)}
.card:hover h3{color:var(--e4)}
.card h3{font-size:22px}
.card p{color:var(--muted);font-size:15.5px}
.group{display:grid;gap:14px;margin-bottom:40px}
.group h2{font-size:26px}
ul.refs li p.why{color:var(--muted);font-size:14.5px;margin-top:4px}
table.data{border-collapse:collapse;width:100%;min-width:760px}
table.data th,table.data td{padding:14px 16px;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule);font-size:15px}
table.data th{font-family:var(--mono);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:400}
table.data td:first-child{font-weight:600;white-space:nowrap}
.pill{display:inline-block;font-family:var(--mono);font-size:11.5px;letter-spacing:.04em;padding:2px 8px;border:1px solid currentColor;white-space:nowrap}
.pill.recruit{color:var(--green)} .pill.done{color:var(--blue)} .pill.stop{color:var(--e4)} .pill.run{color:var(--e3)}
.signup{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,480px);gap:40px;align-items:center}
.signup iframe{width:100%;max-width:480px;height:320px;border:1px solid var(--rule);background:#fff}
@media (max-width:820px){.signup{grid-template-columns:minmax(0,1fr)}}
h2.res-kind{font-size:22px;padding:28px 0 4px;border-bottom:2px solid var(--e4);margin-bottom:8px}
.resources h2.res-kind:first-child{padding-top:0}
sup.ref{font-size:.7em;line-height:0;vertical-align:super;margin-left:.08em;font-weight:600;white-space:nowrap}
sup.ref a{text-decoration:none}
sup.ref a:hover,sup.ref a:focus-visible{text-decoration:underline}
ol.reflist{margin:0;padding-left:28px;display:grid;gap:8px;font-size:14.5px;color:var(--muted);max-width:80ch}
ol.reflist li{scroll-margin-top:24px}
ol.reflist li:target{color:var(--ink)}
ul.refs li a.paper{color:var(--ink);text-decoration-color:var(--rule)}
ul.refs li a.paper:hover{text-decoration-color:var(--e4)}
a.cite{text-decoration:none;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:.95em;font-weight:600;line-height:1;padding:0 .12em;margin-left:.08em;border-radius:3px;white-space:nowrap}
a.cite:hover,a.cite:focus-visible{background:var(--surface);text-decoration:none}
td.asof{font-family:var(--mono);font-size:13px;color:var(--muted);white-space:nowrap}
.resources{display:grid;gap:0}
.resource{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:32px;padding-block:32px;border-bottom:1px solid var(--rule);scroll-margin-top:24px}
.resource:first-child{padding-top:0}
.resource-head{display:grid;gap:8px;align-content:start}
.resource-head h2{font-size:28px}
.resource-head h2 a{color:var(--ink);text-decoration-color:var(--e4)}
.resource dl.facts div{grid-template-columns:110px minmax(0,1fr)}
@media (max-width:820px){.resource{grid-template-columns:minmax(0,1fr);gap:14px}.resource dl.facts div{grid-template-columns:minmax(0,1fr)}}
.skip{position:absolute;left:-9999px;top:0;background:var(--ink);color:var(--bg);padding:8px 14px;z-index:20}
.skip:focus{left:max(16px, env(safe-area-inset-left, 0px));top:8px}
dl.glossary div{grid-template-columns:260px minmax(0,1fr)}
dl.glossary dt{font-family:var(--body);text-transform:none;letter-spacing:0;font-size:14.5px;color:var(--ink);font-weight:600}
@media (max-width:820px){dl.glossary div{grid-template-columns:minmax(0,1fr)}}
@media (max-width:640px){
  header.top{flex-direction:column;align-items:flex-start;gap:12px;padding-block:16px;position:relative}
  header.top nav{flex-wrap:nowrap;overflow-x:auto;max-width:100%;gap:18px;padding-bottom:6px;-webkit-overflow-scrolling:touch;scrollbar-width:thin}
  header.top nav a{white-space:nowrap}
  header.top::after{content:"";position:absolute;top:0;right:0;bottom:0;width:28px;background:linear-gradient(to right,transparent,var(--bg));pointer-events:none;z-index:1}
}
@media (max-width:640px){
  table.data{min-width:0}
  table.data thead{position:absolute;left:-9999px}
  table.data tr{display:block;padding:14px 16px;border-bottom:1px solid var(--rule)}
  table.data td{display:grid;grid-template-columns:96px minmax(0,1fr);gap:10px;padding:5px 0;border:0;white-space:normal}
  table.data td::before{content:attr(data-label);font-family:var(--mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding-top:3px}
}
.bar-row{display:flex;align-items:center;gap:10px;min-width:160px}
a.report{font-size:12.5px;color:var(--muted);text-decoration:none;white-space:nowrap;margin-left:6px;border:1px solid var(--rule);border-radius:4px;padding:1px 6px}
a.report:hover,a.report:focus-visible{color:var(--ink);border-color:var(--muted)}
.fp{position:relative;margin-top:18px;--fp-1:#2a78d6;--fp-2:#eb6834;--fp-3:#1baf7a}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .fp{--fp-1:#3987e5;--fp-2:#d95926;--fp-3:#199e70}}
:root[data-theme="dark"] .fp{--fp-1:#3987e5;--fp-2:#d95926;--fp-3:#199e70}
.fp-controls{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin-bottom:12px}
.fp-seg{display:inline-flex;border:1px solid var(--rule);border-radius:6px;overflow:hidden;background:var(--surface)}
.fp-seg button{font:inherit;font-size:14px;padding:6px 12px;border:0;background:none;color:var(--muted);cursor:pointer}
.fp-seg button+button{border-left:1px solid var(--rule)}
.fp-seg button[aria-pressed="true"]{color:var(--ink);background:var(--bg);font-weight:600}
.fp-dl{font-size:14px}
.fp-legend{display:flex;flex-wrap:wrap;gap:6px 18px;margin-bottom:6px}
.fp-key{display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:14px;color:var(--ink);background:none;border:0;padding:4px 0;cursor:pointer}
.fp-key[aria-pressed="false"]{color:var(--muted);text-decoration:line-through}
.fp-key[aria-pressed="false"] svg{opacity:.3}
.fp-figure{background:var(--surface);border:1px solid var(--rule)}
.fp-figure svg{display:block;max-width:100%}
.fp-band{fill:var(--bg);opacity:.6}
.fp-grid{stroke:var(--rule);stroke-width:1}
.fp-ref{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 3}
.fp-tick,.fp-dir{font-family:var(--mono);font-size:11px;fill:var(--muted)}
.fp-axis{font-size:12px;fill:var(--muted)}
.fp-row{font-family:var(--mono);font-size:13px;fill:var(--ink)}
.fp-row-key{font-weight:600}
.fp-val{font-family:var(--mono);font-size:11px;fill:var(--ink)}
.fp-ci{stroke-width:2;stroke-linecap:round}
.fp-c1{stroke:var(--fp-1);background:var(--fp-1)}.fp-c2{stroke:var(--fp-2);background:var(--fp-2)}.fp-c3{stroke:var(--fp-3);background:var(--fp-3)}
.fp-m{stroke:var(--surface);stroke-width:2}
.fp-s1{fill:var(--fp-1)}.fp-s2{fill:var(--fp-2)}.fp-s3{fill:var(--fp-3)}
.fp-hit{fill:transparent}
.fp-pt{cursor:pointer;outline:none}
.fp-pt.is-on .fp-ci{stroke-width:3}
.fp-pt:focus-visible .fp-m{stroke:var(--ink)}
.fp-tip{position:absolute;z-index:2;pointer-events:none;background:var(--surface);border:1px solid var(--rule);box-shadow:0 4px 14px rgba(0,0,0,.12);padding:8px 10px;font-size:13px;line-height:1.4;white-space:nowrap}
.fp-tip strong{display:block;font-family:var(--mono);font-size:14px;color:var(--ink)}
.fp-tip span{color:var(--muted);display:flex;align-items:center;gap:6px}
.fp-tk{display:inline-block;width:12px;height:2px}
.fp-table td.num{font-family:var(--mono);font-size:13px;white-space:nowrap}
.fp-how{margin-top:12px;font-size:14.5px;color:var(--muted);max-width:80ch}
.fp-how summary{cursor:pointer;color:var(--ink)}
.fp-how p{margin-top:8px}
.fp [hidden]{display:none!important}
.bar{display:block;height:10px;background:var(--e4);min-width:4px}
.num{font-family:var(--mono);font-size:13px;font-variant-numeric:tabular-nums}
span.asof{font-family:var(--mono);font-size:13px;color:var(--muted)}
.maker{display:block;font-weight:400;font-size:13px;color:var(--muted);margin-top:2px}
table.data tr[id]{scroll-margin-top:24px}
table.data tr:target td{background:var(--e4-soft)}
td.e44{font-size:14px;white-space:normal;min-width:110px}
.dname{font-weight:600;display:block}
.xlinks{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 14px;margin-top:4px;font-size:13px;font-weight:400}
.xlinks .sep{color:var(--muted)}
.xlinks a{white-space:nowrap}
a.lnk-int{color:var(--e4);text-decoration:none}
a.lnk-int:hover{text-decoration:underline}
a.lnk-ext{color:var(--muted);text-decoration:none}
a.lnk-ext:hover{text-decoration:underline}
table.data tr[id]{scroll-margin-top:24px}
a.pill-link{text-decoration:none}
a.pill-link:hover .pill{background:var(--surface)}
.updated{font-size:13.5px;color:var(--muted)}
@media (max-width:1000px){.cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:560px){.cards{grid-template-columns:minmax(0,1fr)}}
"""

PAGES = [  # (file, nav label, title)
    ("index.html", "Home", "APOE4.science"),
    ("start.html", "Start here", "Start here: if you are ε4/ε4"),
    ("gene.html", "Gene and evidence", "The APOE gene and the evidence"),
    ("drugs.html", "Drugs", "Drugs"),
    ("trials.html", "Trials", "Clinical trials and studies"),
    ("resources.html", "Resources", "Resources"),
    ("papers.html", "Papers", "Key papers"),
    ("glossary.html", "Glossary", "Glossary"),
    ("newsletter.html", "Newsletter", "Newsletter"),
]


def pm(q):
    return "https://pubmed.ncbi.nlm.nih.gov/?term=" + urllib.parse.quote_plus(q)


def ct(q):
    return "https://clinicaltrials.gov/search?term=" + urllib.parse.quote_plus(q)


SITE = "https://apoe4.science/"
# Cloudflare Web Analytics site token (cookie-free). Leave empty to turn analytics off.
CF_ANALYTICS_TOKEN = ""
DESC = "A community resource on APOE ε4 homozygosity: evidence, data, trials and drugs."


def shell(fname, title, body, extra_head=""):
    nav = "\n".join(
        f'      <a href="{f}"{" aria-current=\"page\"" if f == fname else ""}>{label}</a>'
        for f, label, _ in PAGES
    )
    doc_title = "APOE4.science" if fname == "index.html" else f"{title} · APOE4.science"
    jsonld = ""
    if fname == "index.html":
        jsonld = ('\n<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite",'
                  '"name":"APOE4.science","url":"' + SITE + '","description":"' + DESC + '",'
                  '"maintainer":{"@type":"Person","name":"Mahdi Moqri","honorificSuffix":"PhD","url":"https://www.linkedin.com/in/mahdi-moqri/"}}</script>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{doc_title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{DESC}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#b0234f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="APOE4.science">
<meta property="og:title" content="{doc_title}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{SITE}{'' if fname == 'index.html' else fname}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{SITE}{'' if fname == 'index.html' else fname}">{jsonld}{extra_head}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;0,600;1,400&family=Public+Sans:wght@400;600&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="style.css?v=5">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
  <header class="top">
    <a class="mark" href="index.html">apoe<span>4</span>.science</a>
    <nav aria-label="Pages">
{nav}
    </nav>
  </header>
  <main id="main">
{body}
  </main>
  <footer>
    <span>apoe4.science · Maintained by <a href="https://www.linkedin.com/in/mahdi-moqri/">Mahdi Moqri, PhD</a>, in a personal capacity. An educational resource, not medical advice. Sister site: <a href="https://alzprevent.org">alzprevent.org</a></span>
    <span class="updated">Last reviewed {LAST_REVIEWED} · <a href="about.html">About and sources</a> · <a href="https://github.com/Moqri-Lab/APOE4.science/issues">Suggest a correction</a></span>
  </footer>
</div>
{('<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=' + chr(39) + '{"token": "' + CF_ANALYTICS_TOKEN + '"}' + chr(39) + '></script>') if CF_ANALYTICS_TOKEN else ''}
<script>var c=document.querySelector('nav a[aria-current]');if(c&&c.scrollIntoView&&window.innerWidth<640)c.scrollIntoView({{inline:"center",block:"nearest"}});</script>
</body>
</html>
"""


def head(label, h1, lede):
    return f"""    <div class="page-head">
      <p class="label">{label}</p>
      <h1>{h1}</h1>
      <p class="lede">{lede}</p>
    </div>"""


# Papers that report on a trial, drug or data resource on this site get internal links to it.
PAPER_LINKS = [  # (text to look for in citation or note, internal href, label)
    ("APOLLOE4", "trials.html#trial-apolloe4", "Trial: APOLLOE4"),
    ("valiltramiprosate", "drugs.html#drug-valiltramiprosate", "Drug: valiltramiprosate"),
    ("Clarity AD", "trials.html#trial-clarity-ad", "Trial: Clarity AD"),
    ("Lecanemab in early", "trials.html#trial-clarity-ad", "Trial: Clarity AD"),
    ("lecanemab", "drugs.html#drug-lecanemab", "Drug: lecanemab"),
    ("TRAILBLAZER-ALZ 2", "trials.html#trial-trailblazer-alz-2", "Trial: TRAILBLAZER-ALZ 2"),
    ("TRAILBLAZER-ALZ 6", "trials.html#trial-trailblazer-alz-6", "Trial: TRAILBLAZER-ALZ 6"),
    ("TRAILBLAZER-ALZ 3", "trials.html#trial-trailblazer-alz-3", "Trial: TRAILBLAZER-ALZ 3"),
    ("donanemab", "drugs.html#drug-donanemab", "Drug: donanemab"),
    ("LX1001", "trials.html#trial-lx1001", "Trial: LX1001"),
    ("solanezumab", "trials.html#trial-a4-study", "Trial: A4 Study"),
    ("A4 Study", "trials.html#trial-a4-study", "Trial: A4 Study"),
    ("A4 Study", "resources.html#a4", "Resource: A4 data"),
    ("NACC", "resources.html#nacc", "Resource: NACC"),
    ("Alzheimer’s Disease Sequencing Project", "resources.html#adsp", "Resource: ADSP"),
    ("UK Biobank", "resources.html#ukb", "Resource: UK Biobank"),
    ("ADNI", "resources.html#adni", "Resource: ADNI"),
]


def paper_links(text):
    seen, out = set(), []
    low = text.lower()
    for key, href, label in PAPER_LINKS:
        if key.lower() in low and href not in seen and label not in {l for _, l in out}:
            seen.add(href)
            out.append((href, label))
    if not out:
        return ""
    return '<span class="xlinks">' + ''.join(f'<a class="lnk-int" href="{h}">See {l[0].lower() + l[1:]}</a>' for h, l in out) + "</span>"


def refs(items):
    out = []
    for cite, why, link in items:
        out.append(f'        <li><a class="paper" href="{link}">{cite}</a><p class="why">{why}</p>{paper_links(cite + " " + why)}</li>')
    return '      <ul class="refs">\n' + "\n".join(out) + "\n      </ul>"


DISCLAIMER = '      <p class="disclaimer">This site is for education and is not medical advice. Talk with your doctor or a genetic counselor about your own situation.</p>'


NEWSLETTER = """    <section id="newsletter">
      <div class="signup">
        <div class="prose">
          <p class="label">Newsletter</p>
          <h2>Get updates on APOE4 research</h2>
          <p>New findings, trials and data resources on APOE ε4 homozygosity, in your inbox. Enter your email to subscribe; no account or password is needed.</p>
          <p class="note">The newsletter is hosted on Substack, which stores your email. If you later create a Substack profile, you can hide your subscriptions in its settings. Unsubscribe from any email.</p>
          <p class="note">Prefer Substack directly? <a href="https://apoe4science.substack.com">apoe4science.substack.com</a></p>
        </div>
        <iframe src="https://apoe4science.substack.com/embed" title="Subscribe to the APOE4.science newsletter" loading="lazy" scrolling="no"></iframe>
      </div>
    </section>"""

pages = {}

# ---------- Home ----------
def report_link(text):
    """Small link that opens a GitHub issue prefilled with the item being reported."""
    import urllib.parse as _up
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()
    title = "Correction: " + (plain[:70] + "…" if len(plain) > 70 else plain)
    body = f"Item: {plain}\n\nWhat is wrong:\n\nCorrect information, with a source link if you have one:\n"
    url = "https://github.com/Moqri-Lab/APOE4.science/issues/new?" + _up.urlencode({"title": title, "body": body})
    return f'<a class="report" href="{url}" aria-label="Report a correction to this update">Report a correction</a>'


UPDATES = [  # newest first; the home page shows the latest six
    ("Dec 2026", 'Trials checked again: the <a href="trials.html#trial-apolloe4">APOLLOE4</a> open-label extension was terminated in March 2026; both Mass General Brigham APOE studies close to enrollment on 1 February 2027.'),
    ("Dec 2026", '<a href="trials.html#trial-wellderlybrain">WellderlyBrain</a>, a 1,200-person lifestyle coaching study in ε4 carriers, added to Trials; <a href="drugs.html">Drugs</a>: the first APOE-lowering drug, Roche’s RO7812653, is in a Phase 1 trial.'),
    ("Nov 2026", '<a href="trials.html#trial-preventron">PrevenTRON</a> (trontinemab, 1,600 people) added to Trials; <a href="drugs.html">Drugs</a> updated: lecanemab’s autoinjector can now be used from the start of treatment in the US.'),
    ("Nov 2026", '<a href="trials.html#trial-orion-e4">ORION-E4</a> added: a second Phase 3 trial of oral valiltramiprosate, in about 550 ε4/ε4 adults with mild cognitive impairment.'),
    ("Nov 2026", 'First interactive figure: <a href="gene.html#fig-belloy">risk by APOE genotype and ancestry</a>, redrawn from the source data of Belloy et al. 2023, with women/men views and a downloadable CSV.'),
    ("Nov 2026", 'New: <a href="trials.html#trial-alzevit">ALZEVIT</a>, a 50,000-person APOE study in France; two 2026 papers on how ε4 damages brain blood vessels in <a href="papers.html">Papers</a>; APOLLOE4 status updated.'),
    ("Nov 2026", 'Sister site <a href="https://alzprevent.org">alzprevent.org</a> launched, on preventing Alzheimer’s for everyone.'),
    ("Nov 2026", 'Trials checked again: TRAILBLAZER-ALZ 3 added, HT-4253 now recruiting, lecanemab ARIA rates by genotype (45% in ε4/ε4).'),
    ("Nov 2026", 'The site is now live at <a href="https://apoe4.science">apoe4.science</a>, with a monthly <a href="newsletter.html">newsletter</a>.'),
    ("Nov 2026", '<a href="drugs.html#access">Drugs</a>: where lecanemab and donanemab are approved for ε4/ε4, and US costs.'),
    ("Oct 2026", '<a href="trials.html">Trials and studies</a> now include observational studies enrolling by APOE genotype.'),
    ("Oct 2026", 'MGB Biobank added to <a href="resources.html">Resources</a>; sources now shown as ↗ links.'),
    ("Oct 2026", 'New <a href="start.html">Start here</a> page for people who have just learned they are ε4/ε4.'),
    ("Oct 2026", 'Trial statuses checked against registries; donanemab ARIA rates by genotype added to <a href="trials.html">Trials</a>.'),
    ("Oct 2026", 'New chart of APOE ε4 risk by ancestry on <a href="gene.html">Gene and evidence</a>.'),
    ("Oct 2026", 'AD Workbench, All of Us and SEA-AD added to <a href="resources.html">Resources</a>.'),
    ("Oct 2026", '<a href="glossary.html">Glossary</a> of genetics, biomarker and trial terms.'),
    ("Oct 2026", 'Site launched.'),
]

# The footer date follows the newest update above, so it can't fall behind.
LAST_REVIEWED = datetime.datetime.strptime(UPDATES[0][0], "%b %Y").strftime("%B %Y")

cards = [
    ("start.html", "Start here", "Just learned you are ε4/ε4? What it means, what it does not, and practical next steps."),
    ("gene.html", "Gene and evidence", "Three forms of APOE, one amino acid apart, and what two copies of ε4 do to timing, amyloid and blood vessels."),
    ("drugs.html", "Drugs", "Approved and investigational treatments, and what they mean for ε4/ε4."),
    ("trials.html", "Trials and studies", "Drug trials and observational studies in ε4/ε4 carriers, and trials that report results by genotype."),
    ("resources.html", "Resources", "Cohorts and repositories with ε4/ε4 data, and how to access them."),
    ("https://alzprevent.org", "Prevention ↗", "Sister site alzprevent.org: for everyone, with risk factors, what works and prevention trials."),
]
pages["index.html"] = f"""    <div class="hero">
      <div>
        <p class="label">A community resource</p>
        <h1 style="margin-top:14px">Two copies of APOE4: <em>about 15×</em> the risk of Alzheimer’s.</h1>
        <p class="lede">About 15 times the odds of Alzheimer’s compared with ε3/ε3, in people of European ancestry (<a href="https://doi.org/10.1001/jama.1997.03550160069041">Farrer, <i>JAMA</i> 1997</a>). Average age at first symptoms is 65 (<a href="https://doi.org/10.1038/s41591-024-02931-w">Fortea, <i>Nature Medicine</i> 2024</a>). Evidence, data, papers, trials and drugs on ε4/ε4, in one place.</p>
      </div>
      <div class="geno" aria-label="Genotype epsilon 4 slash epsilon 4">ε4/ε4<small><a href="https://www.eurekalert.org/news-releases/1043340">About 2–3% of people</a></small></div>
    </div>
    <section>
      <div class="cards">
""" + "\n".join(
    f'        <a class="card" href="{f}"><h3>{t}</h3><p>{d}</p></a>' for f, t, d in cards
) + """
      </div>
    </section>
    <section>
      <div class="sec-head">
        <p class="label">Recently updated</p>
        <h2>What’s new</h2>
      </div>
      <ul class="refs">
""" + "\n".join(f'        <li><span class="asof">{d}</span> · {t} {report_link(t)}</li>' for d, t in UPDATES[:6]) + """
      </ul>
    </section>
""" + NEWSLETTER


# ---------- Start here ----------
def src(url, text):
    return f'<a href="{url}">{text}</a>'


def cite(url, label):
    label = re.sub(r"<[^>]+>", "", label)
    return f'<a class="cite" href="{url}" title="{label}" aria-label="Source: {label}">↗</a>'

FORTEA = "https://doi.org/10.1038/s41591-024-02931-w"
pages["start.html"] = head("Start here", "If you have just learned you are ε4/ε4",
    "A plain-language first stop: what two copies of APOE4 mean, what they do not mean, and practical next steps.") + f"""
    <section>
      <div class="group prose">
        <h2>What it means</h2>
        <p>You inherited the ε4 form of the APOE gene from both parents. About 2–3% of people do{cite("https://www.eurekalert.org/news-releases/1043340", "Fortea et al. 2024, press release")}. It is the strongest common genetic risk factor for late-onset Alzheimer’s disease.</p>
        <p>In a large 2024 study, nearly all ε4/ε4 carriers had Alzheimer’s changes in the brain by older age, and symptoms began on average around age 65, earlier than in people with other genotypes{cite(FORTEA, "Fortea et al., <i>Nature Medicine</i> 2024")}. The authors proposed that ε4/ε4 be treated as a genetic form of Alzheimer’s.</p>
      </div>
      <div class="group prose">
        <h2>What it does not mean</h2>
        <ul class="measures">
          <li><b>It is not a diagnosis.</b> Brain changes can be present for years before any symptoms, and not everyone develops dementia. One study estimated lifetime risk by age 85 at about 51% for ε4/ε4 men and 60% for women, versus 11–14% overall{cite("https://doi.org/10.1038/mp.2011.52", "Genin et al., <i>Molecular Psychiatry</i> 2011")}.</li>
          <li><b>Risk differs between people.</b> It varies with age, sex and ancestry{cite("https://doi.org/10.1001/jamaneurol.2023.3599", "Belloy et al., <i>JAMA Neurology</i> 2023")}, and rare protective variants can offset ε4{cite("https://doi.org/10.1001/jamaneurol.2022.1166", "Le Guen et al., <i>JAMA Neurology</i> 2022")}.</li>
          <li><b>Your relatives’ risk is not the same as yours.</b> Each of your children inherits one of your two ε4 copies, so each is at least an ε4 carrier; what they inherit from their other parent also matters.</li>
        </ul>
      </div>
      <div class="group prose">
        <h2>Practical next steps</h2>
        <ul class="measures">
          <li><b>Talk to a genetic counselor.</b> They can explain your result, what it means for family members, and whether further testing makes sense. Search the {src("https://findageneticcounselor.nsgc.org/", "National Society of Genetic Counselors directory")}.</li>
          <li><b>Tell your doctors before any anti-amyloid treatment.</b> ε4/ε4 carries the highest risk of brain swelling and bleeding (ARIA) with lecanemab and donanemab. US labels advise APOE testing before treatment{cite("https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9d1ff786-e577-410a-a273-c4d7d0e4e975", "Leqembi label")}, and in the EU these drugs are not approved for ε4 homozygotes. See <a href="drugs.html">Drugs</a>.</li>
          <li><b>Work on the risk factors you can change.</b> The 2024 Lancet Commission estimated that nearly half of dementia cases are linked to 14 modifiable factors, including high blood pressure, hearing loss, high LDL cholesterol, physical inactivity, smoking, diabetes and social isolation{cite("https://doi.org/10.1016/S0140-6736(24)01296-0", "Livingston et al., <i>Lancet</i> 2024")}. These estimates are for the general population; how much they shift risk specifically in ε4/ε4 is less certain. Our sister site <a href="https://alzprevent.org/risk.html">alzprevent.org</a> covers each factor and what can help.</li>
          <li><b>Consider research.</b> Some trials enroll only ε4 carriers. See <a href="trials.html">Trials</a>, or the Alzheimer’s Association’s free {src("https://www.alz.org/alzheimers-dementia/research_progress/clinical-trials/trialmatch", "TrialMatch")} service. {src("https://www.endalznow.org/genematch", "GeneMatch")}, run by Banner Alzheimer’s Institute, matches adults aged 55–75 without dementia to studies by APOE genotype using a cheek swab; it does not tell you your result.</li>
          <li><b>Know your legal protections.</b> In the US, the Genetic Information Nondiscrimination Act protects you in health insurance and employment, but not for life or long-term care insurance{cite("https://www.genome.gov/genetics-glossary/Genetic-Information-Nondiscrimination-Act-GINA", "NHGRI")}. Consider this before sharing your result.</li>
          <li><b>Find others.</b> {src("https://www.apoe4.info/", "ApoE4.Info")} is a long-running nonprofit community of ε4 carriers.</li>
        </ul>
      </div>
""" + DISCLAIMER + """
    </section>"""

# ---------- Interactive figures ----------
import csv as _csv, json as _json, shutil as _shutil

def forest_figure():
    """Belloy et al. 2023, Table 1: odds of Alzheimer's by APOE genotype, group and sex."""
    src = OUT / "data" / "belloy-2023-table1.csv"
    rows = []
    for r in _csv.DictReader(src.open()):
        ref = r["ci_low"] == ""
        rows.append(dict(sex=r["sex"], genotype=r["genotype"], group=r["group"], carriers=int(r["carriers"]),
                         **({"or": 1.0, "lo": 1.0, "hi": 1.0} if ref else
                            {"or": float(r["odds_ratio"]), "lo": float(r["ci_low"]), "hi": float(r["ci_high"])})))
    cfg = dict(id="fig-belloy", csv="data/belloy-2023-table1.csv",
               title="Odds of Alzheimer’s by APOE genotype, compared with ε3/ε3",
               summary="Risk rises stepwise with each ε4 copy in every group, steepest in White participants (ε4/ε4 odds ratio 13.04) and smallest in Hispanic participants (3.62).",
               genotypes=["ε4/ε4", "ε3/ε4", "ε2/ε4", "ε3/ε3", "ε2/ε3", "ε2/ε2"], reference="ε3/ε3",
               groups=["White", "Black", "Hispanic"], domain=[0.015, 25],
               ticks=[0.02, 0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8, 16], ticksNarrow=[0.05, 0.25, 1, 4, 16], rows=rows)
    (OUT / "figs").mkdir(exist_ok=True)
    (OUT / "figs" / "belloy-2023.js").write_text("window.FOREST = " + _json.dumps(cfg, ensure_ascii=False) + ";\n")
    _shutil.copy(HERE / "figs" / "forest.js", OUT / "figs" / "forest.js")
    by = {(r["genotype"], r["group"]): r for r in rows if r["sex"] == "All"}
    cell = lambda gt, g: "1 (reference)" if gt == "ε3/ε3" else f'{by[(gt, g)]["or"]:.2f} ({by[(gt, g)]["lo"]:.2f}–{by[(gt, g)]["hi"]:.2f})'
    fallback = "".join(f'<tr><td data-label="Genotype">{gt}</td>' + "".join(f'<td data-label="{g}" class="num">{cell(gt, g)}</td>' for g in cfg["groups"]) + "</tr>" for gt in cfg["genotypes"])
    return f"""      <div class="group" style="margin-top:40px">
        <h2>Risk by genotype and ancestry</h2>
        <p class="note" style="margin-top:0">{cfg["title"]}, in White, Black and Hispanic participants (68,756 people in total, including East Asian cohorts). Each ε4 copy raises risk in every group, but by different amounts. Hover or tab to a point for exact values; switch to women or men, or to the table.</p>
        <div class="fp" id="fig-belloy">
          <noscript>
          <div class="alleles" role="region" aria-label="{cfg["title"]}" tabindex="0"><table class="data"><thead><tr><th>Genotype</th>{"".join(f"<th>{g}</th>" for g in cfg["groups"])}</tr></thead><tbody>{fallback}</tbody></table></div>
          </noscript>
        </div>
        <details class="fp-how">
          <summary>How this figure was made</summary>
          <p>Redrawn from Table 1 of <a href="https://doi.org/10.1001/jamaneurol.2023.3599">Belloy et al., <i>JAMA Neurology</i> 2023</a> (open access). Values were extracted from the published full text, not digitized from the figure, and checked against the numbers in the paper’s abstract (for example, ε3/ε4 in White participants: 3.46, 95% CI 3.27–3.65). Odds ratios compare each genotype with ε3/ε3 within the same group; lines show 95% confidence intervals. East Asian estimates for every genotype are in the paper’s supplement (eTable 6) and are not shown; for ε3/ε4 the odds ratio was 4.54 (3.99–5.17).</p>
          <p><a href="data/belloy-2023-table1.csv" download>Download the data (CSV)</a>: 54 rows, by sex, genotype and group, with carrier counts.</p>
        </details>
      </div>
<script src="figs/belloy-2023.js"></script>
<script src="figs/forest.js" defer></script>"""

FOREST_HTML = forest_figure()

# ---------- Gene ----------
pages["gene.html"] = head("The gene", "One letter apart",
    "Apolipoprotein E carries cholesterol and other lipids in the brain and blood. Everyone inherits two copies, one from each parent.") + """
    <section>
      <div class="alleles" role="region" aria-label="APOE alleles" tabindex="0">
        <table class="allele">
          <thead><tr><th>Allele</th><th>Residue 112</th><th>Residue 158</th><th>Alzheimer’s risk</th></tr></thead>
          <tbody>
            <tr><td class="al c-e2">ε2</td><td><span class="res c-e2"><b>C</b>Cys</span></td><td><span class="res c-e2"><b>C</b>Cys</span></td><td>Lower than ε3</td></tr>
            <tr><td class="al c-e3">ε3</td><td><span class="res c-e3"><b>C</b>Cys</span></td><td><span class="res c-e3"><b>R</b>Arg</span></td><td>Reference (most common)</td></tr>
            <tr class="is-e4"><td class="al c-e4">ε4</td><td><span class="res c-e4"><b>R</b>Arg</span></td><td><span class="res c-e4"><b>R</b>Arg</span></td><td><strong>Highest; strongest with two copies</strong></td></tr>
          </tbody>
        </table>
      </div>
      <p class="note">A single amino-acid change at residue 112 separates ε4 from ε3. Carrying one ε4 copy raises risk; carrying two (ε4/ε4, homozygous) raises it much further and shifts symptoms to an earlier, more predictable age. Risk by genotype also differs by age, sex and ancestry.</p>
    </section>
    <section id="evidence">
      <div class="sec-head">
        <p class="label">What we know</p>
        <h2>Evidence so far</h2>
      </div>
      <div class="findings">
        <article class="finding">
          <div class="fig">~65</div>
          <p>Typical age at symptom onset in ε4/ε4 carriers, with a narrower range than in ε3/ε3. Almost all show Alzheimer’s pathology at autopsy.</p>
          <p class="src"><a href="https://doi.org/10.1038/s41591-024-02931-w">Fortea et al., <i>Nature Medicine</i> 2024</a> (NACC brain donors and five biomarker cohorts)</p>
        </article>
        <article class="finding">
          <div class="fig">55</div>
          <p>Age from which Alzheimer’s biomarkers are already higher than in ε3/ε3. By 65, nearly all have abnormal spinal-fluid amyloid and about 75% have a positive amyloid scan.</p>
          <p class="src"><a href="https://doi.org/10.1038/s41591-024-02931-w">Fortea et al., <i>Nature Medicine</i> 2024</a></p>
        </article>
        <article class="finding">
          <div class="fig">~13×</div>
          <p>Higher odds of moderate to severe amyloid in brain blood vessel walls (cerebral amyloid angiopathy) at autopsy with two ε4 copies.</p>
          <p class="src"><a href="https://doi.org/10.1002/ana.410380219">Greenberg et al., <i>Annals of Neurology</i> 1995</a></p>
        </article>
        <article class="finding">
          <div class="fig">4.8×</div>
          <p>Higher odds of accumulating two or more small brain bleeds over follow-up in ε4/ε4 adults without symptoms. This matters for the safety of anti-amyloid drugs.</p>
          <p class="src"><a href="https://doi.org/10.1002/alz.70751">A4 Study, <i>Alzheimer’s &amp; Dementia</i> 2025</a></p>
        </article>
        <article class="finding">
          <div class="fig">84 → 68</div>
          <p>Mean age at onset fell from 84 to 68 as the number of ε4 copies rose, in 42 families with late-onset Alzheimer’s. Two copies were nearly sufficient to cause disease by age 80 in these families.</p>
          <p class="src"><a href="https://doi.org/10.1126/science.8346443">Corder et al., <i>Science</i> 1993</a></p>
        </article>
        <article class="finding">
          <div class="fig">51–60%</div>
          <p>Estimated lifetime risk of Alzheimer’s by age 85 for ε4/ε4 (about 51% in men and 60% in women), versus about 11–14% for the general population. Family studies give higher estimates.</p>
          <p class="src"><a href="https://doi.org/10.1038/mp.2011.52">Genin et al., <i>Molecular Psychiatry</i> 2011</a></p>
        </article>
      </div>
""" + FOREST_HTML + """
    </section>"""

# ---------- Resources ----------
RESOURCES = [
    dict(id="nacc", name="NACC", url="https://naccdata.org/",
         full="National Alzheimer’s Coordinating Center",
         host="University of Washington; funded by NIA",
         size="More than 54,000 participants followed since 2005 across Alzheimer’s Disease Research Centers",
         data="Yearly clinical and cognitive assessments, diagnoses, medications, neuropathology for brain donors, and linked imaging and biomarker data",
         apoe="APOE genotype for most participants. The Fortea 2024 study used 3,297 genotyped NACC brain donors to show near-full penetrance of pathology in ε4/ε4.",
         access="Online data request form; free; usually days to a few weeks. Also analysable in the AD Workbench",
         best="Clinical trajectories, age at onset and pathology"),
    dict(id="adni", name="ADNI", url="https://adni.loni.usc.edu/",
         full="Alzheimer’s Disease Neuroimaging Initiative",
         host="Multi-site North American study; data shared through LONI at the University of Southern California",
         size="Several thousand participants across study phases since 2004",
         data="Repeated MRI, amyloid and tau PET, spinal fluid and plasma biomarkers, cognition and genetics",
         apoe="Repeated imaging lets you compare when amyloid, tau and small bleeds appear in ε4/ε4 versus other genotypes.",
         access="Online application and data use agreement through LONI’s Image and Data Archive",
         best="Biomarker and imaging timelines"),
    dict(id="a4", name="A4 Study", url="https://www.a4studydata.org/",
         full="Anti-Amyloid Treatment in Asymptomatic Alzheimer’s study, with the companion LEARN study",
         host="Alzheimer’s Therapeutic Research Institute (USC)",
         size="More than 1,100 randomized amyloid-positive adults aged 65–85 without symptoms, plus amyloid-negative LEARN participants",
         data="Amyloid PET at screening, tau PET in a subset, repeated MRI including microbleeds, cognition, plasma biomarkers and APOE genotype",
         apoe="Shows how small brain bleeds accumulate in ε4/ε4 adults without symptoms (odds ratio 4.8 in a 2025 analysis).",
         access="Data use agreement through the A4 data portal",
         best="Preclinical ε4/ε4 biology and ARIA risk"),
    dict(id="niagads", name="NIAGADS", url="https://www.niagads.org/",
         full="NIA Genetics of Alzheimer’s Disease Data Storage Site",
         host="University of Pennsylvania; NIA’s designated repository for Alzheimer’s genetic data",
         size="Dozens of genetic datasets, including the Alzheimer’s Disease Genetics Consortium (ADGC) genome-wide studies",
         data="Genotype arrays, sequencing, summary statistics and associated phenotypes",
         apoe="Genetic records of NACC participants can be linked to their NACC clinical data on request, enabling genotype-stratified trajectories.",
         access="Formal data access request with a research use statement, institutional signing official and data use agreement; renewed yearly. NIH security standards apply.",
         best="Genetic modifiers, ancestry effects"),
    dict(id="adsp", name="ADSP", url="https://adsp.niagads.org/",
         full="Alzheimer’s Disease Sequencing Project",
         host="NIA and NHGRI; data distributed through NIAGADS",
         size="Whole-genome sequencing in tens of thousands of people, with growing African American, Hispanic and Asian representation",
         data="Whole genomes and exomes, plus harmonized cognition, diagnosis and biomarker data from the ADSP Phenotype Harmonization Consortium",
         apoe="Enough ε4/ε4 carriers across ancestries to look for variants that delay or hasten onset in homozygotes.",
         access="Through NIAGADS, with the same request process. ADSP also asks for a plan to return derived data.",
         best="Protective and risk variants within ε4/ε4"),
    dict(id="ncrad", name="NCRAD", url="https://ncrad.org/",
         full="National Centralized Repository for Alzheimer’s Disease and Related Dementias",
         host="Indiana University; funded by NIA",
         size="Biosamples from Alzheimer’s Disease Research Centers and many NIA-funded cohorts",
         data="DNA, plasma, serum, spinal fluid and cell lines, linked to clinical data",
         apoe="Stored samples from people with known genotype and outcomes, for measuring new biomarkers such as proteomic or epigenetic aging clocks.",
         access="Biosample request reviewed by NCRAD and the contributing studies",
         best="New biomarker measurements on existing cohorts"),
    dict(id="adkp", name="AD Knowledge Portal", url="https://adknowledgeportal.synapse.org/",
         full="AMP-AD and MODEL-AD data portal",
         host="Sage Bionetworks (Synapse); funded by NIA",
         size="Brain tissue from thousands of donors across ROSMAP, Mount Sinai Brain Bank, Mayo and diverse-cohort studies, plus mouse models",
         data="Brain genomics, transcriptomics, single-cell, proteomics, metabolomics and epigenomics; humanized APOE4 knock-in mice from MODEL-AD",
         apoe="Compare brain molecular changes by genotype in humans, and test APOE4 effects with age in mice.",
         access="Synapse account and certification, plus a data use certificate signed by your institution for controlled data",
         best="Brain molecular mechanisms"),
    dict(id="seaad", name="SEA-AD", url="https://portal.brain-map.org/explore/seattle-alzheimers-disease",
         full="Seattle Alzheimer’s Disease Brain Cell Atlas",
         host="Allen Institute, University of Washington and Kaiser Permanente Washington",
         size="Middle temporal gyrus from 84 donors spanning the Alzheimer’s spectrum, plus neurotypical reference brains",
         data="Single-nucleus RNA and chromatin data, spatial transcriptomics and quantitative neuropathology",
         apoe="Cell-type-resolved brain changes across disease stages; check donor metadata for APOE genotype.",
         access="Open access; also distributed through the AD Knowledge Portal and a public AWS bucket",
         best="Cell-type brain atlas"),
    dict(id="ukb", name="UK Biobank", url="https://www.ukbiobank.ac.uk/",
         full="UK Biobank",
         host="UK charity; data analysed on its cloud Research Analysis Platform",
         size="About 500,000 adults recruited 2006–2010; roughly 2% are ε4/ε4",
         data="Genotypes and whole genomes, plasma proteomics in about 53,000 people, brain MRI in a subset, and linked hospital, death and primary-care records",
         apoe="About 9,700 ε4/ε4 participants followed for over 15 years, many with proteomics, for prediction and risk-factor studies.",
         access="Project application with a fee; analysis on the cloud platform",
         best="Large-scale prediction and outcomes"),
    dict(id="aou", name="All of Us", url="https://www.researchallofus.org/",
         full="NIH All of Us Research Program",
         host="NIH; analysis in the Researcher Workbench",
         size="Hundreds of thousands of participants with whole-genome sequencing, with strong representation of groups underrepresented in research",
         data="Whole genomes, electronic health records, surveys and wearable data",
         apoe="APOE genotype can be derived from the genomes and studied across diverse ancestries alongside health records.",
         access="Institutional data use agreement, then individual registration and training; genomic data is in the controlled tier",
         best="Diverse ancestries and health records"),
    dict(id="mgbb", name="MGB Biobank", url="https://research.massgeneralbrigham.org/en/researchers-and-collaborators/personalized-medicine/biobank/for-researchers",
         full="Mass General Brigham Biobank",
         host="Mass General Brigham, Boston; established 2009",
         size='More than 160,000 consented patients<a class="cite" href="https://research.massgeneralbrigham.org/en/researchers-and-collaborators/personalized-medicine/biobank/for-researchers" title="MGB Biobank for researchers" aria-label="Source: MGB Biobank for researchers">↗</a>, with genomic data on more than 65,000 as of 2022<a class="cite" href="https://doi.org/10.3390/jpm12081323" title="Boutin et al., J Pers Med 2022" aria-label="Source: Boutin et al., J Pers Med 2022">↗</a>',
         data="Blood and tissue samples linked to electronic health records, curated phenotypes, and genomic, biomarker and survey data",
         apoe="Genotyped participants with years of linked health records. Could support studies that identify and recontact ε4/ε4 carriers, subject to participant consent and IRB approval.",
         access="Sample and data requests through the Biobank team; contact them about eligibility and approvals",
         best="Health-record outcomes and genotype-based recontact"),
    dict(id="addi", name="AD Workbench", url="https://www.alzheimersdata.org/ad-workbench",
         full="Alzheimer’s Disease Data Initiative (ADDI) AD Workbench",
         host="Alzheimer’s Disease Data Initiative, a nonprofit",
         size="Hundreds of datasets, browsable without login in the public AD Discovery Portal",
         data="Cohort, clinical trial and biomarker datasets from many contributors, including NACC and the ALFA study",
         apoe="One place to find and analyse several APOE-genotyped cohorts side by side in a secure cloud workspace.",
         access="Free workspace with R and Python; each dataset keeps its own access rules",
         best="Finding and combining datasets"),
]

RESOURCE_KINDS = [  # ordered from deepest ε4/ε4 phenotyping to broadest scale
    ("Clinical and imaging cohorts", ["nacc", "adni", "a4"]),
    ("Genetic data and biosamples", ["niagads", "adsp", "ncrad"]),
    ("Brain molecular data", ["adkp", "seaad"]),
    ("Population and health-system biobanks", ["ukb", "aou", "mgbb"]),
    ("Analysis platforms", ["addi"]),
]
_by_id = {r["id"]: r for r in RESOURCES}
assert sorted(_by_id) == sorted(i for _, ids in RESOURCE_KINDS for i in ids)
KIND_OF = {i: k for k, ids in RESOURCE_KINDS for i in ids}
RESOURCES = [_by_id[i] for _, ids in RESOURCE_KINDS for i in ids]
summary_rows = "\n".join(
    f'            <tr><td data-label="Resource"><a href="#{r["id"]}">{r["name"]}</a></td><td data-label="Type">{KIND_OF[r["id"]]}</td><td data-label="Best for">{r["best"]}</td><td data-label="Access">{r["access"].split(";")[0].split(",")[0]}</td></tr>'
    for r in RESOURCES)
def _res_article(r):
    return f"""      <article class="resource" id="{r['id']}">
        <div class="resource-head">
          <h2><a href="{r['url']}">{r['name']}</a></h2>
          <p class="label">{r['full']}</p>
        </div>
        <dl class="facts">
          <div><dt>Run by</dt><dd>{r['host']}</dd></div>
          <div><dt>Size</dt><dd>{r['size']}</dd></div>
          <div><dt>Data</dt><dd>{r['data']}</dd></div>
          <div><dt>For ε4/ε4</dt><dd>{r['apoe']}</dd></div>
          <div><dt>Access</dt><dd>{r['access']}</dd></div>
        </dl>
      </article>"""
detail = "\n".join(
    f'      <h2 class="res-kind">{k}</h2>\n' + "\n".join(_res_article(_by_id[i]) for i in ids)
    for k, ids in RESOURCE_KINDS)

pages["resources.html"] = head("Resources", "Where to find ε4/ε4 data",
    "Cohorts, repositories and biobanks with APOE genotype linked to clinical, imaging, omic or autopsy data. Grouped by type, from cohorts with the deepest clinical, imaging and pathology data on ε4/ε4, to genetic and biosample repositories, brain molecular data, large biobanks and analysis platforms. Sizes are approximate; check each resource for current numbers and terms.") + f"""
    <section>
      <div class="alleles" role="region" aria-label="Resources at a glance" tabindex="0">
        <table class="data">
          <thead><tr><th>Resource</th><th>Type</th><th>Best for</th><th>Access</th></tr></thead>
          <tbody>
{summary_rows}
          </tbody>
        </table>
      </div>
    </section>
    <section class="resources">
{detail}
    </section>
    <section>
      <div class="sec-head">
        <p class="label">Combining resources</p>
        <h2>Common pairings</h2>
      </div>
      <ul class="measures prose">
        <li><b>NACC + NIAGADS/ADSP:</b> clinical trajectories with whole-genome data, linked through NACC participant IDs.</li>
        <li><b>NACC + NCRAD:</b> outcomes plus stored blood or spinal fluid from the same people, for new biomarker assays.</li>
        <li><b>ADNI or A4 + UK Biobank:</b> deep imaging timelines alongside large-scale prediction and outcomes.</li>
      </ul>
      <p class="note">Each resource sets its own terms. NIH rules on controlled-access genomic data also limit the use of public generative AI tools with individual-level data, and require data to be held in approved secure environments.</p>
    </section>"""

# ---------- Papers ----------
groups = [
    ("Genetics and risk", [
        ("Corder EH, Saunders AM, Strittmatter WJ, et al. Gene dose of apolipoprotein E type 4 allele and the risk of Alzheimer’s disease in late onset families. <i>Science</i> 1993.",
         "First showed that risk rises and age at onset falls with each ε4 copy.", "https://doi.org/10.1126/science.8346443"),
        ("Strittmatter WJ, Saunders AM, Schmechel D, et al. Apolipoprotein E: high-avidity binding to β-amyloid and increased frequency of type 4 allele in late-onset familial Alzheimer disease. <i>PNAS</i> 1993.",
         "Linked APOE to Alzheimer’s and to amyloid binding.", "https://doi.org/10.1073/pnas.90.5.1977"),
        ("Farrer LA, Cupples LA, Haines JL, et al. Effects of age, sex, and ethnicity on the association between apolipoprotein E genotype and Alzheimer disease: a meta-analysis. <i>JAMA</i> 1997.",
         "Classic estimates of risk by genotype, age, sex and ancestry.", "https://doi.org/10.1001/jama.1997.03550160069041"),
        ("Genin E, Hannequin D, Wallon D, et al. APOE and Alzheimer disease: a major gene with semi-dominant inheritance. <i>Molecular Psychiatry</i> 2011.",
         "Lifetime risk estimates for ε4/ε4.", "https://doi.org/10.1038/mp.2011.52"),
        ("Belloy ME, Andrews SJ, Le Guen Y, et al. APOE genotype and Alzheimer disease risk across age, sex, and population ancestry. <i>JAMA Neurology</i> 2023.",
         "Large modern estimates across ancestries.", "https://doi.org/10.1001/jamaneurol.2023.3599"),
        ("Fortea J, Pegueroles J, Alcolea D, et al. APOE4 homozygosity represents a distinct genetic form of Alzheimer’s disease. <i>Nature Medicine</i> 2024.",
         "Near-full penetrance of pathology and predictable onset in ε4/ε4.", "https://doi.org/10.1038/s41591-024-02931-w"),
    ]),
    ("Amyloid, blood vessels and bleeding", [
        ("Greenberg SM, Rebeck GW, Vonsattel JP, Gomez-Isla T, Hyman BT. Apolipoprotein E ε4 and cerebral hemorrhage associated with amyloid angiopathy. <i>Annals of Neurology</i> 1995.",
         "About 13-fold higher odds of moderate to severe amyloid angiopathy with two ε4 copies.", "https://doi.org/10.1002/ana.410380219"),
        ("Jansen WJ, Ossenkoppele R, Knol DL, et al. Prevalence of cerebral amyloid pathology in persons without dementia: a meta-analysis. <i>JAMA</i> 2015.",
         "Amyloid positivity by age and APOE genotype in people without dementia.", "https://doi.org/10.1001/jama.2015.4668"),
        ("Montagne A, Nation DA, Sagare AP, et al. APOE4 leads to blood–brain barrier dysfunction predicting cognitive decline. <i>Nature</i> 2020.",
         "A vascular route for APOE4 effects, independent of amyloid and tau.", "https://doi.org/10.1038/s41586-020-2247-3"),
        ("Independent effects of white matter lesion volume and APOE ε4 on ARIA-H in the A4 Study. <i>Alzheimer’s &amp; Dementia</i> 2025.",
         "ε4/ε4 predicts accumulating small bleeds in people without symptoms.", "https://doi.org/10.1002/alz.70751"),
        ("Schuldt B, …, Blanchard JW. A pericyte-to-myofibroblast transition links APOE4 to cerebrovascular degeneration. <i>Cell</i> 2026.",
         "In APOE4 carriers, cells that support brain blood vessels turn into scar-forming cells that make fibronectin and promote amyloid around vessels; blocking TGF-β reversed this in aged mice.", "https://doi.org/10.1016/j.cell.2026.08.058"),
        ("Bhattarai P, …, Kizil C. Fibronectin mediates APOE4-driven blood–brain barrier dysfunction in Alzheimer’s disease. <i>Nature Aging</i> 2026.",
         "Excess fibronectin at the blood–brain barrier makes it leak in ε4 models; lowering it improved barrier function. Builds on people who stay healthy despite ε4.", "https://doi.org/10.1038/s43587-026-01204-0"),
    ]),
    ("Blood biomarkers", [
        ("APOE ε4 carriership determines a faster plasma p-tau217 progression in Aβ-positive individuals. <i>Alzheimer’s &amp; Dementia</i> 2025.",
         "In amyloid-positive people, p-tau217 rises faster in ε4 carriers (TRIAD and ADNI).", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12741900/"),
        ("APOE4 impact on soluble and insoluble tau pathology is mostly influenced by amyloid-β. <i>Brain</i> 2025.",
         "A contrasting view: in BioFINDER and WRAP, APOE4 effects on p-tau217 largely run through amyloid.", "https://doi.org/10.1093/brain/awaf016"),
    ]),
    ("Mechanisms", [
        ("Shi Y, Yamada K, Liddelow SA, et al. ApoE4 markedly exacerbates tau-mediated neurodegeneration in a mouse model of tauopathy. <i>Nature</i> 2017.",
         "APOE4 worsens tau damage, partly through microglia.", "https://doi.org/10.1038/nature24016"),
        ("Lin YT, Seo J, Gao F, et al. APOE4 causes widespread molecular and cellular alterations associated with Alzheimer’s disease phenotypes in human iPSC-derived brain cell types. <i>Neuron</i> 2018.",
         "Matched human cell models of APOE3 versus APOE4.", "https://doi.org/10.1016/j.neuron.2018.05.008"),
        ("Blanchard JW, Akay LA, Davila-Velderrain J, et al. APOE4 impairs myelination via cholesterol dysregulation in oligodendrocytes. <i>Nature</i> 2022.",
         "Cholesterol handling and myelin loss in human ε4 brains and cells.", "https://doi.org/10.1038/s41586-022-05439-w"),
        ("Haney MS, Pálovics R, Munson CN, et al. APOE4/4 is linked to damaging lipid droplets in Alzheimer’s disease microglia. <i>Nature</i> 2024.",
         "Lipid-laden microglia in ε4/ε4 brains.", "https://doi.org/10.1038/s41586-024-07185-7"),
        ("Akay L, …, Tsai LH. Genome-wide CRISPR screen reveals that Wnt signaling regulates lipid accumulation in APOE4 oligodendrocytes. <i>Cell Stem Cell</i> 2026.",
         "APOE4 suppresses Wnt signaling in myelin-making cells; blocking GSK3β cleared lipid droplets and increased myelination in human cells and brain organoids.", "https://doi.org/10.1016/j.stem.2026.09.012"),
    ]),
    ("Protection and resilience", [
        ("Arboleda-Velasquez JF, Lopera F, O’Hare M, et al. Resistance to autosomal dominant Alzheimer’s disease in an APOE3 Christchurch homozygote: a case report. <i>Nature Medicine</i> 2019.",
         "A rare APOE variant that appears to protect against early-onset disease, pointing to APOE as a drug target.", "https://doi.org/10.1038/s41591-019-0611-3"),
        ("Le Guen Y, et al. Association of rare APOE missense variants V236E and R251G with risk of Alzheimer disease. <i>JAMA Neurology</i> 2022.",
         "R251G, inherited together with ε4, roughly halves its risk effect, showing that ε4 risk can be offset.", "https://doi.org/10.1001/jamaneurol.2022.1166"),
        ("Nelson MR, et al. The APOE-R136S mutation protects against APOE4-driven Tau pathology, neurodegeneration and neuroinflammation. <i>Nature Neuroscience</i> 2023.",
         "The Christchurch change blocks APOE4-driven tau damage in mice, supporting APOE-directed therapies.", "https://doi.org/10.1038/s41593-023-01480-8"),
    ]),
    ("Targeting APOE", [
        ("Huynh TV, et al. Age-dependent effects of apoE reduction using antisense oligonucleotides in a model of β-amyloidosis. <i>Neuron</i> 2017.",
         "Lowering APOE before plaques form strongly reduces amyloid pathology in mice; later lowering changes plaque size and toxicity.", "https://doi.org/10.1016/j.neuron.2017.11.014"),
        ("Liao F, et al. Targeting of nonlipidated, aggregated apoE with antibodies inhibits amyloid accumulation. <i>Journal of Clinical Investigation</i> 2018.",
         "The HAE-4 antibody, which binds aggregated apoE, lowers plaque burden in APOE4 mice.", "https://doi.org/10.1172/JCI96429"),
    ]),
    ("Reviews", [
        ("Belloy ME, Napolioni V, Greicius MD. A quarter century of APOE and Alzheimer’s disease: progress to date and the path forward. <i>Neuron</i> 2019.",
         "Broad review of APOE genetics and biology.", "https://doi.org/10.1016/j.neuron.2019.01.056"),
        ("Yamazaki Y, Zhao N, Caulfield TR, Liu CC, Bu G. Apolipoprotein E and Alzheimer disease: pathobiology and targeting strategies. <i>Nature Reviews Neurology</i> 2019.",
         "Mechanisms and therapeutic approaches.", "https://doi.org/10.1038/s41582-019-0228-7"),
        ("Hampel H, Elhage A, Cho M, Apostolova LG, Nicoll JAR, Atri A. Amyloid-related imaging abnormalities (ARIA): radiological, biological and clinical characteristics. <i>Brain</i> 2023.",
         "What ARIA is, how it is detected, and why ε4/ε4 raises risk.", "https://doi.org/10.1093/brain/awad188"),
        ("The Alzheimer’s Disease Sequencing Project: progress and update. 2025.",
         "What ADSP has sequenced so far and how to use it, including diverse-ancestry data relevant to ε4/ε4.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11710089/"),
    ]),
    ("Community and policy", [
        ("UsAgainstAlzheimer’s. FDA Patient Listening Session: Alzheimer’s disease and APOE ε4 homozygotes. Summary, July 2025.",
         "APOE ε4 homozygotes describe their needs and the lack of treatment options to FDA staff.", "https://www.usagainstalzheimers.org/sites/default/files/2025-11/07222025-FDA_Patient_Listening_Session-APOE4_Homozygosity_Summary_Final.pdf"),
    ]),
    ("Trial results by genotype", [
        ("van Dyck CH, Swanson CJ, Aisen P, et al. Lecanemab in early Alzheimer’s disease. <i>New England Journal of Medicine</i> 2023.",
         "Clarity AD; ARIA rates reported by APOE genotype.", "https://doi.org/10.1056/NEJMoa2212948"),
        ("Sims JR, Zimmer JA, Evans CD, et al. Donanemab in early symptomatic Alzheimer disease: the TRAILBLAZER-ALZ 2 randomized clinical trial. <i>JAMA</i> 2023.",
         "ARIA rates reported by APOE genotype.", "https://doi.org/10.1001/jama.2023.13239"),
        ("Efficacy and safety of oral valiltramiprosate in APOE4/4 homozygotes with early AD: topline results from the APOLLOE4 Phase 3 trial. 2025.",
         "The first completed Phase 3 trial run only in ε4/ε4.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12726020/"),
        ("Safety and ARIA results of the oral anti-amyloid agent valiltramiprosate from the Phase 3 APOLLOE4 trial in APOE4/4 homozygotes with early AD. 2025.",
         "ARIA-E about 3% on drug and placebo, with no symptomatic ARIA over 78 weeks, in a group with high amyloid-angiopathy burden.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12724803/"),
        ("Real-world use of lecanemab in APOE ε4 homozygotes and in patients on antithrombotic therapy. 2025.",
         "Interim clinic data: ARIA-E in 17% of ε4/ε4 patients treated outside trials.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12724762/"),
        ("Abushakra S, …, Tolar M. Full peer-reviewed results of the APOLLOE4 Phase 3 trial of oral valiltramiprosate in APOE4/4 homozygotes with early Alzheimer’s disease. <i>Drugs</i> 2025.",
         "No significant clinical benefit at 78 weeks overall, but slower brain atrophy; MCI-subgroup benefits were not the primary analysis.", "https://doi.org/10.1007/s40265-025-02250-5"),
    ]),
]
body = head("Key papers", "The studies that define what we know",
    "Grouped by topic, from foundational genetics to treatment. Within each topic, papers are listed oldest first. Click a citation to open the paper.") + "\n    <section>\n"
PAPER_ORDER = ["Genetics and risk", "Amyloid, blood vessels and bleeding", "Blood biomarkers", "Mechanisms",
               "Protection and resilience", "Targeting APOE", "Trial results by genotype", "Reviews", "Community and policy"]
assert sorted(PAPER_ORDER) == sorted(g for g, _ in groups)
def _year(item):
    ys = re.findall(r"(?:19|20)\d\d", re.sub(r"<[^>]+>", "", item[0]))
    return int(ys[-1]) if ys else 0
groups = sorted(((g, sorted(items, key=_year)) for g, items in groups), key=lambda gi: PAPER_ORDER.index(gi[0]))
for g, items in groups:
    body += f'    <div class="group">\n      <h2>{g}</h2>\n{refs(items)}\n    </div>\n'
body += "    </section>"
pages["papers.html"] = body

# ---------- Glossary ----------
GLOSSARY = [('Allele', 'One version of a gene. APOE has three common alleles: ε2, ε3 and ε4.'), ('Homozygote / heterozygote', 'A homozygote carries two copies of the same allele (ε4/ε4). A heterozygote carries two different alleles (for example ε3/ε4).'), ('Penetrance', 'The share of people with a genotype who develop the disease. ε4/ε4 shows high but incomplete penetrance.'), ('Amyloid-β (Aβ)', 'A protein fragment that clumps into plaques between brain cells; the earliest known change in Alzheimer’s.'), ('Tau', 'A protein that forms tangles inside neurons. Tau spread tracks closely with symptoms.'), ('Cerebral amyloid angiopathy (CAA)', 'Amyloid deposited in the walls of brain blood vessels, which weakens them and raises the risk of bleeds. More common with ε4.'), ('Microbleed', 'A tiny, usually silent bleed in the brain, seen on certain MRI scans.'), ('ARIA', 'Amyloid-related imaging abnormalities: brain swelling (ARIA-E) or small bleeds and iron deposits (ARIA-H) seen on MRI, mainly with anti-amyloid antibodies. Risk is highest in ε4/ε4.'), ('Amyloid PET / tau PET', 'Brain scans that measure amyloid plaques or tau tangles in living people.'), ('Plasma biomarkers', 'Blood tests for Alzheimer’s-related proteins, such as p-tau217, Aβ42/40, NfL and GFAP.'), ('MCI', 'Mild cognitive impairment: measurable decline in memory or thinking that does not yet disrupt daily life.'), ('CDR-SB, ADAS-Cog, iADRS', 'Rating scales used as outcomes in Alzheimer’s trials to measure cognition and daily function.'), ('Preclinical Alzheimer’s', 'Alzheimer’s brain changes, such as amyloid, without symptoms. Prevention trials enroll at this stage.'), ('Natural history study', 'An observational study that follows people over time without an experimental treatment, to learn how a disease unfolds.'), ('Gene therapy', 'Delivering genetic material, often with a harmless virus (AAV), to change what cells produce, for example adding APOE2.'), ('APOE3 Christchurch', 'A rare APOE variant that appeared to protect a carrier of an early-onset Alzheimer’s mutation, pointing to APOE as a drug target.'), ('BACE inhibitor', 'A drug that blocks the enzyme BACE1, which cuts the amyloid precursor protein to make amyloid-β.'), ('Antisense oligonucleotide (ASO)', 'A short strand of synthetic genetic material that lowers production of a specific protein, such as APOE.'), ('LRRK2', 'A kinase enzyme involved in inflammation and cell trafficking; the target of the investigational drug HT-4253.'), ('Odds ratio', 'How much more likely an outcome is in one group than another; 1 means no difference.'), ('FDA Fast Track', 'A US designation that speeds review of drugs for serious conditions with unmet need. It is not an approval.')]
pages["glossary.html"] = head("Glossary", "Terms used on this site",
    "Short definitions of the genetics, biomarker and trial terms that come up in APOE4 research.") + """
    <section>
      <dl class="facts glossary">
""" + "\n".join(f'        <div><dt>{t}</dt><dd>{d}</dd></div>' for t, d in GLOSSARY) + """
      </dl>
    </section>"""

# ---------- Trials ----------
def pill(kind, text):
    return f'<span class="pill {kind}">{text}</span>'

trials = [
    ("WellderlyBrain", "Digital lifestyle coaching: 16 virtual sessions with a wellness coach over a year (Scripps Research)", "ε4 carriers aged 60–80 in the US, invited from 23andMe research participants",
     pill("recruit", "Enrolling by invitation") + " Started August 2026; home finger-prick blood tests at three time points; primary completion expected August 2028, full completion December 2028.", "https://clinicaltrials.gov/study/NCT07646054"),
    ("ORION-E4", "Valiltramiprosate (ALZ-801), oral (Alzheon)", "ε4/ε4 with mild cognitive impairment (Phase 3)",
     pill("run", "Launched") + " Announced November 2026 to confirm the benefit seen in the MCI subgroup of APOLLOE4: 265 mg twice daily or placebo for 78 weeks, at about 150 sites in about 12 countries. Not yet listed on ClinicalTrials.gov.",
     "https://www.biospace.com/press-releases/alzheon-highlights-orion-e4-phase-3-trial-launch-for-oral-valiltramiprosate-alz-801-and-expansion-of-its-oral-anti-amyloid-aggregation-inhibitor-portfolio-at-ctad-2026-conference-in-boston-november-16-19"),
    ("APOLLOE4", "Valiltramiprosate (ALZ-801), oral (Alzheon)", "ε4/ε4 with early Alzheimer’s (Phase 3)",
     pill("stop", "Missed primary endpoint") + " Prespecified MCI subgroup favored drug (nominal p-values). ARIA-E about 3% in both arms. In July 2026 the company reported a 53% net reduction in plasma p-tau217 versus placebo in the MCI subgroup. Trial completed; the confirmatory Phase 3, ORION-E4, launched in November 2026. <a class=\"cite\" href=\"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12726020/\" title=\"Topline results\" aria-label=\"Source: Topline results\">↗</a> Its open-label extension, in which 163 participants took the drug, was terminated in March 2026 for a sponsor business decision. <a class=\"cite\" href=\"https://clinicaltrials.gov/study/NCT06304883\" title=\"Open-label extension (NCT06304883)\" aria-label=\"Source: Open-label extension (NCT06304883)\">↗</a>",
     "https://clinicaltrials.gov/study/NCT04770220"),
    ("Generation Study 1", "Umibecestat (BACE inhibitor) or CAD106 (amyloid vaccine); Novartis and Amgen", "Cognitively unimpaired ε4/ε4, aged 60–75",
     pill("stop", "Stopped 2019") + " Umibecestat arms stopped for mild cognitive worsening, brain volume loss and weight loss; CAD106 arm also halted. In a later analysis, CAD106 produced antibodies in 41 of 42 participants and slowed amyloid build-up versus placebo, with three ARIA cases.",
     "https://clinicaltrials.gov/study/NCT02565511"),
    ("Generation Study 2", "Umibecestat", "Cognitively unimpaired ε4 carriers at high risk",
     pill("stop", "Stopped 2019") + " Ended with the rest of the Generation Program.",
     "https://clinicaltrials.gov/study/NCT03131453"),
    ("LX1001", "AAV gene therapy delivering APOE2 (Lexeo Therapeutics)", "ε4/ε4 with MCI or Alzheimer’s dementia (Phase 1/2)",
     pill("done", "Completed") + " Four dose cohorts. Rising APOE2 in spinal fluid, tau PET reduction in 5 of 6 evaluated, no ARIA. FDA Fast Track. Small, open-label.<a class=\"cite\" href=\"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12739747/\" title=\"Topline results\" aria-label=\"Source: Topline results\">↗</a>",
     "https://clinicaltrials.gov/study/NCT03634007"),
    ("Clarity AD", "Lecanemab (Eisai)", "Early Alzheimer’s, all genotypes (Phase 3)",
     pill("done", "Positive") + " Slowed decline. Symptomatic ARIA-E in 9% of ε4/ε4 versus 2% of heterozygotes and 1% of non-carriers; severe ARIA-E in 5% of ε4/ε4. Any ARIA in 45% of ε4/ε4 on lecanemab versus 22% on placebo (heterozygotes 19% vs 9%; non-carriers 13% vs 4%). <a class=\"cite\" href=\"https://doi.org/10.1056/NEJMoa2212948\" title=\"Results\" aria-label=\"Source: Results\">↗</a><a class=\"cite\" href=\"https://media-us.eisai.com/2025-12-03-Eisai-Presents-New-Data-on-the-Continued-and-Expanding-Benefit-of-LEQEMBI-R-lecanemab-irmb-Maintenance-Treatment-in-Early-Alzheimers-Disease-at-the-Clinical-Trials-on-Alzheimers-Disease-CTAD-Conference-2025\" title=\"Eisai CTAD 2025\" aria-label=\"Source: Eisai CTAD 2025\">↗</a>", "https://clinicaltrials.gov/study/NCT03887455"),
    ("TRAILBLAZER-ALZ 2", "Donanemab (Eli Lilly)", "Early Alzheimer’s, all genotypes (Phase 3)",
     pill("done", "Positive") + " Slowed decline. ARIA-E in 40.6% of ε4/ε4, 22.8% of heterozygotes and 15.7% of non-carriers on donanemab. <a class=\"cite\" href=\"https://doi.org/10.1001/jama.2023.13239\" title=\"Results\" aria-label=\"Source: Results\">↗</a>", "https://clinicaltrials.gov/study/NCT04437511"),
    ("TRAILBLAZER-ALZ 6", "Donanemab, modified dose titration (Eli Lilly)", "Early Alzheimer’s (Phase 3b)",
     pill("done", "Reported") + " ARIA-E 14% versus 24% with standard dosing; in ε4/ε4, 19% versus 57%. <a class=\"cite\" href=\"https://doi.org/10.1002/alz.70062\" title=\"Results\" aria-label=\"Source: Results\">↗</a>", "https://clinicaltrials.gov/study/NCT05738486"),
    ("A4 Study", "Solanezumab (Eli Lilly)", "Cognitively unimpaired with elevated amyloid",
     pill("stop", "No benefit") + " Rich natural-history data on ε4/ε4, including small bleeds over time. <a class=\"cite\" href=\"https://doi.org/10.1056/NEJMoa2305032\" title=\"Results\" aria-label=\"Source: Results\">↗</a>", "https://clinicaltrials.gov/study/NCT02008357"),
    ("TRAILBLAZER-ALZ 3", "Donanemab (Eli Lilly)", "Preclinical Alzheimer’s (cognitively unimpaired with Alzheimer’s pathology)",
     pill("run", "Fully enrolled") + " Primary completion expected November 2027. <a class=\"cite\" href=\"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12439032/\" title=\"Baseline data\" aria-label=\"Source: Baseline data\">↗</a>", "https://clinicaltrials.gov/study/NCT05026866"),
    ("PrevenTRON", "Trontinemab (Roche)", "Cognitively unimpaired adults aged 55–80 with raised blood p-tau217 (Phase 3)",
     pill("recruit", "Recruiting") + " Started October 2026; measures time to first symptoms. Trontinemab reaches the brain via a transferrin-receptor shuttle; early trials reported low ARIA rates.", "https://clinicaltrials.gov/study/NCT07717411"),
    ("AHEAD 3-45", "Lecanemab (Eisai)", "Preclinical Alzheimer’s (amyloid without symptoms)",
     pill("run", "Fully enrolled") + " Primary completion expected December 2028.", "https://clinicaltrials.gov/study/NCT04468659"),
    ("HT-4253", "HT-4253, oral LRRK2 inhibitor (Halia Therapeutics)", "Biomarker-positive ε4 carriers, prevention (Phase 2a)",
     pill("recruit", "Recruiting") + " Aged 50–75, at sites in Abu Dhabi, UAE. Carriers are identified through the <a href=\"https://www.emiratigenomeprogram.ae\">Emirati Genome Programme</a>. Started May 2026: 48 weeks of once-daily HT-4253 or placebo (placebo switches to the drug at week 24); aims to lower an amyloid risk score in blood. <a class=\"cite\" href=\"https://www.mediaoffice.abudhabi/en/health/m42s-insights-research-organization-and-solutions-launches-genomics-clinical-trial-to-prevent-alzheimers-disease/\" title=\"Announcement\" aria-label=\"Source: Announcement\">↗</a>", "https://clinicaltrials.gov/study/NCT07399171"),
    ("ALZEVIT", "None; APOE genotyping and digital follow-up (Firalis)", "Adults 45+ in France, all genotypes",
     pill("recruit", "Recruiting") + " Started September 2026. A nationwide, mostly online study led with CHU de Montpellier: aims to genotype up to 50,000 people, then follow a subset of every genotype in detail, building a pool ready for prevention trials. <a class=\"cite\" href=\"https://www.vidal.fr/actualites/38293-lancement-du-recrutement-de-50-000-volontaires-en-france-pour-une-etude-sur-la-prevention-de-la-maladie-d-alzheimer.html\" title=\"Announcement\" aria-label=\"Source: Announcement\">↗</a>", "https://clinicaltrials.gov/study/NCT07679906"),
    ("Mass General Brigham APOE Study", "None; blood samples and short surveys", "Adults 18+ with known APOE genotype",
     pill("recruit", "Open") + " Looks for early blood and survey signs that predict who is more or less likely to develop memory problems. Enrollment is expected to close on 1 February 2027.", "https://rally.massgeneralbrigham.org/study/R45S3lXvFDG"),
    ("Harvard Alzheimer’s Risk Study", "None; one extra 10 mL blood sample", "Adults 60+ with known APOE genotype enrolled in the Mass General Brigham APOE Study",
     pill("recruit", "Open") + " Measures blood phosphorylated tau by APOE genotype to clarify when Alzheimer’s changes begin. Enrollment is expected to close on 1 February 2027.", "https://rally.massgeneralbrigham.org/study/FTeDisxU8VR"),
]
TRIAL_ASOF = {'WellderlyBrain': 'Dec 2026', 'PrevenTRON': 'Nov 2026', 'ORION-E4': 'Nov 2026', 'APOLLOE4': 'Dec 2026', 'Generation Study 1': 'Dec 2019', 'Generation Study 2': '2019', 'LX1001': 'Jan 2026', 'Clarity AD': 'Dec 2025', 'TRAILBLAZER-ALZ 2': '2023', 'TRAILBLAZER-ALZ 6': '2025', 'A4 Study': '2023', 'AHEAD 3-45': 'Jun 2026', 'TRAILBLAZER-ALZ 3': 'Nov 2026', 'HT-4253': 'Oct 2026', 'ALZEVIT': 'Nov 2026', 'Mass General Brigham APOE Study': 'Dec 2026', 'Harvard Alzheimer’s Risk Study': 'Dec 2026'}
TRIAL_GROUPS = [  # ordered: ongoing first, then most recent results first
    ("Drug trials run only in ε4 carriers", ["HT-4253", "ORION-E4", "APOLLOE4", "LX1001", "Generation Study 1", "Generation Study 2"]),
    ("Lifestyle studies run only in ε4 carriers", ["WellderlyBrain"]),
    ("Observational studies in people with known APOE genotype", ["ALZEVIT", "Harvard Alzheimer’s Risk Study", "Mass General Brigham APOE Study"]),
    ("Major trials that report results by genotype", ["PrevenTRON", "TRAILBLAZER-ALZ 3", "AHEAD 3-45", "TRAILBLAZER-ALZ 6", "TRAILBLAZER-ALZ 2", "Clarity AD", "A4 Study"]),
]
TRIAL_BY_NAME = {t[0]: t for t in trials}

# Total participants, shown the same way for every study: "N randomized", "N enrolled" or "N planned".
TRIAL_N = {
    "ORION-E4": "About 550 planned",
    "APOLLOE4": "325 randomized",
    "LX1001": "15 enrolled",
    "Generation Study 1": "478 randomized",
    "Generation Study 2": "1,145 randomized",
    "HT-4253": "112 planned",
    "Clarity AD": "1,795 randomized",
    "TRAILBLAZER-ALZ 2": "1,736 randomized",
    "TRAILBLAZER-ALZ 6": "843 in the reported analysis (1,175 enrolled overall)",
    "TRAILBLAZER-ALZ 3": "About 3,000 enrolled",
    "PrevenTRON": "1,600 planned",
    "AHEAD 3-45": "About 1,400 enrolled",
    "A4 Study": "1,169 randomized",
    "WellderlyBrain": "1,200 planned",
    "ALZEVIT": "Up to 50,000 planned",
    "Mass General Brigham APOE Study": "Not stated",
    "Harvard Alzheimer’s Risk Study": "Not stated",
}

# Number of ε4/ε4 participants, shown in its own column for every study.
TRIAL_E44 = {
    "ORION-E4": "All (about 550 planned)",
    "APOLLOE4": "All 325",
    "LX1001": "All 15",
    "Generation Study 1": "All 478",
    "Generation Study 2": "Some (count not reported)",
    "HT-4253": "Not reported (enrolls ε4 carriers)",
    "Clarity AD": "About 16%; 141 on lecanemab",
    "TRAILBLAZER-ALZ 2": "Not reported",
    "TRAILBLAZER-ALZ 6": "Not reported",
    "TRAILBLAZER-ALZ 3": "Not reported",
    "PrevenTRON": "Not yet reported",
    "AHEAD 3-45": "Not reported",
    "A4 Study": "Not reported",
    "WellderlyBrain": "Some (ε4 carriers; count not stated)",
    "ALZEVIT": "About 750 planned for detailed follow-up",
    "Mass General Brigham APOE Study": "Enrolls by genotype; target not stated",
    "Harvard Alzheimer’s Risk Study": "Enrolls by genotype; target not stated",
}
assert sorted(TRIAL_E44) == sorted(TRIAL_BY_NAME) == sorted(TRIAL_N)


def trial_id(name):
    return "trial-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def drug_id(name):
    return "drug-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"\s*\(.*", "", name).lower()).strip("-")


# One internal link (to the matching row on the other page) and one external link per row.
DRUG_TO_TRIAL = {"Lecanemab (Leqembi)": "Clarity AD", "Donanemab (Kisunla)": "TRAILBLAZER-ALZ 2",
                 "Valiltramiprosate (ALZ-801)": "APOLLOE4", "HT-4253": "HT-4253", "LX1001": "LX1001",
                 "Umibecestat (CNP520)": "Generation Study 1", "CAD106": "Generation Study 1"}
TRIAL_TO_DRUG = {"Clarity AD": "Lecanemab (Leqembi)", "AHEAD 3-45": "Lecanemab (Leqembi)",
                 "TRAILBLAZER-ALZ 2": "Donanemab (Kisunla)", "TRAILBLAZER-ALZ 3": "Donanemab (Kisunla)",
                 "TRAILBLAZER-ALZ 6": "Donanemab (Kisunla)", "APOLLOE4": "Valiltramiprosate (ALZ-801)", "ORION-E4": "Valiltramiprosate (ALZ-801)",
                 "HT-4253": "HT-4253", "LX1001": "LX1001", "Generation Study 1": "Umibecestat (CNP520)",
                 "Generation Study 2": "Umibecestat (CNP520)"}


def link_pair(internal_href, internal_text, external_href, external_text):
    out = '<span class="xlinks">'
    if internal_href:
        out += f'<a class="lnk-int" href="{internal_href}">See {internal_text.lower()}</a>'
    if external_href:
        out += f'<a class="lnk-ext" href="{external_href}">{external_text} ↗</a>'
    return out + "</span>"


def link_drug_names(trial_name, text):
    """Link the drug named in a trial's intervention cell to its row on the Drugs page."""
    drug = TRIAL_TO_DRUG.get(trial_name)
    if not drug:
        return text
    base = re.sub(r"\s*\(.*", "", drug)
    targets = [(base, "drugs.html#" + drug_id(drug))]
    if trial_name == "Generation Study 1":
        targets.append(("CAD106", "drugs.html#drug-cad106"))
    for word, href in targets:
        text = re.sub(r"(?<![\w-])(" + re.escape(word) + r")(?![\w-])", lambda m: f'<a href="{href}">{m.group(1)}</a>', text, count=1, flags=re.I)
    return text


def pill_link(res, url):
    """Make the status label link to the trial's external registry or study page."""
    return re.sub(r'<span class="pill ([a-z]+)">([^<]*)</span>', lambda m: f'<a class="pill-link" href="{url}" title="Open external record"><span class="pill {m.group(1)}">{m.group(2)} ↗</span></a>', res, count=1)


def ext_label(url):
    if "clinicaltrials.gov" in url:
        return "Registry"
    if "dailymed" in url:
        return "FDA label"
    return "Study page" if "rally." in url else "Source"
assert sorted(TRIAL_BY_NAME) == sorted(n for _, ns in TRIAL_GROUPS for n in ns)
trial_sections = ""
for g, names in TRIAL_GROUPS:
    rows = "\n".join(
        f'            <tr id="{trial_id(name)}"><td data-label="Study"><span class="dname">{name}</span>{link_pair(None, "", link, ext_label(link))}</td><td data-label="Intervention">{link_drug_names(name, drug)}</td><td data-label="Who">{pop}</td><td data-label="Participants" class="e44">{TRIAL_N[name]}</td><td data-label="ε4/ε4" class="e44">{TRIAL_E44[name]}</td><td data-label="Status"><span>{pill_link(res, link)}</span></td><td class="asof" data-label="As of">{TRIAL_ASOF[name]}</td></tr>'
        for name, drug, pop, res, link in (TRIAL_BY_NAME[n] for n in names))
    trial_sections += f"""    <div class="group">
      <h2>{g}</h2>
      <div class="alleles" role="region" aria-label="{g}" tabindex="0">
        <table class="data">
          <thead><tr><th>Study</th><th>Intervention</th><th>Who</th><th>Participants</th><th>ε4/ε4</th><th>Status and result</th><th>As of</th></tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
    </div>
"""
pages["trials.html"] = head("Clinical trials and studies", "Trials and studies in ε4/ε4 carriers",
    "Drug trials run only in ε4 carriers, observational studies that enroll people by APOE genotype, and major trials that report safety and results by genotype. Within each group, ongoing studies come first, then the most recent results.") + f"""
    <section>
{trial_sections}      <p class="note">The two observational studies at Brigham and Women’s Hospital are led by this site’s maintainer. Study status changes often. “As of” is the date of the result or status shown; check each registry entry for the latest. To find studies enrolling now, search <a href="{ct('APOE4')}">ClinicalTrials.gov for APOE4</a>.</p>
    </section>"""

# ---------- Drugs ----------
drugs = [
    ("Approved for early Alzheimer’s", [
        ("<a href=\"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9d1ff786-e577-410a-a273-c4d7d0e4e975\">Lecanemab (Leqembi)</a><span class=\"maker\">Eisai and Biogen</span>", "Anti-amyloid antibody; IV, or a weekly under-the-skin autoinjector (Leqembi Iqlik) that in the US can be used from the start of treatment (approved July 2026) and for maintenance after 18 months <a class=\"cite\" href=\"https://www.alz.org/news/2026/alzheimers-association-welcomes-fda-approval-leqembi-subcutaneous-starter-dose\" title=\"FDA approval of starting dose\" aria-label=\"Source: FDA approval of starting dose\">↗</a>",
         "Higher risk of ARIA, including symptomatic and serious ARIA, in ε4/ε4. In the US, a boxed warning applies and APOE testing is advised before treatment; patients who decline testing can still be treated. In the EU (April 2025), approved only for people who are not ε4 homozygotes. <a class=\"cite\" href=\"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9d1ff786-e577-410a-a273-c4d7d0e4e975\" title=\"US prescribing label\" aria-label=\"Source: US prescribing label\">↗</a> <a class=\"cite\" href=\"https://www.alzheimer-europe.org/news/alzheimer-europe-welcomes-news-european-commission-has-authorised-lecanemab-treatment-early\" title=\"EU authorisation\" aria-label=\"Source: EU authorisation\">↗</a>"),
        ("<a href=\"https://dailymed.nlm.nih.gov/dailymed/search.cfm?query=kisunla\">Donanemab (Kisunla)</a><span class=\"maker\">Eli Lilly</span>", "Anti-amyloid antibody, IV",
         "Higher risk of ARIA in ε4/ε4. In the US, a boxed warning applies, APOE testing is advised before treatment, and extra vigilance for ARIA is advised in the first 24 weeks. The FDA approved a slower dose titration that lowered ARIA-E, most in ε4/ε4 (TRAILBLAZER-ALZ 6). In the EU (September 2025), approved only for people who are not ε4 homozygotes. <a class=\"cite\" href=\"https://dailymed.nlm.nih.gov/dailymed/search.cfm?query=kisunla\" title=\"US prescribing label\" aria-label=\"Source: US prescribing label\">↗</a> <a class=\"cite\" href=\"https://doi.org/10.1002/alz.70062\" title=\"TRAILBLAZER-ALZ 6 results\" aria-label=\"Source: TRAILBLAZER-ALZ 6 results\">↗</a> <a class=\"cite\" href=\"https://investor.lilly.com/node/52961\" title=\"EU authorisation\" aria-label=\"Source: EU authorisation\">↗</a>"),
        ("Donepezil, rivastigmine, galantamine<span class=\"maker\">Generic; three separate drugs</span>", "Cholinesterase inhibitors: boost acetylcholine, a memory chemical messenger",
         "Treat symptoms of mild to moderate Alzheimer’s (donepezil also severe); do not slow the disease. Used regardless of APOE genotype. <a class=\"cite\" href=\"https://www.nia.nih.gov/health/alzheimers-treatment/how-alzheimers-disease-treated\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
        ("Memantine<span class=\"maker\">Generic</span>", "NMDA receptor antagonist: regulates glutamate signalling",
         "Treats symptoms of moderate to severe Alzheimer’s, alone or with donepezil; does not slow the disease. Used regardless of APOE genotype. <a class=\"cite\" href=\"https://www.nia.nih.gov/health/alzheimers-treatment/how-alzheimers-disease-treated\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
    ]),
    ("Investigational, aimed at ε4/ε4", [
        ("<a href=\"https://clinicaltrials.gov/study/NCT04770220\">Valiltramiprosate (ALZ-801)</a><span class=\"maker\">Alzheon</span>", "Oral; blocks formation of toxic amyloid oligomers",
         "Phase 3 APOLLOE4 in ε4/ε4 missed its primary endpoint; a prespecified MCI subgroup favored drug. Low ARIA. A confirmatory Phase 3 in ε4/ε4 with MCI, ORION-E4, launched in November 2026. <a class=\"cite\" href=\"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12726020/\" title=\"Results\" aria-label=\"Source: Results\">↗</a>"),
        ("<a href=\"https://clinicaltrials.gov/study/NCT07399171\">HT-4253</a><span class=\"maker\">Halia Therapeutics</span>", "Oral LRRK2 inhibitor acting on the RAB10 pathway",
         "Phase 2a prevention trial in biomarker-positive ε4 carriers, <a href=\"https://clinicaltrials.gov/study/NCT07399171\">now recruiting</a> in Abu Dhabi, UAE."),
        ("<a href=\"https://clinicaltrials.gov/study/NCT03634007\">LX1001</a><span class=\"maker\">Lexeo Therapeutics</span>", "Gene therapy that adds the protective APOE2 form",
         "Phase 1/2 in ε4/ε4; early biomarker signals, no ARIA reported. FDA Fast Track. <a class=\"cite\" href=\"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12739747/\" title=\"Results\" aria-label=\"Source: Results\">↗</a>"),
    ]),
    ("Earlier-stage approaches", [
        ("Anti-APOE antibodies", "Antibodies against aggregated apoE, such as HAE-4",
         "Lower amyloid plaques in APOE4 mice; not yet in clinical trials as far as published reports show. <a class=\"cite\" href=\"https://doi.org/10.1172/JCI96429\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
        ("APOE4 lowering", "Antisense oligonucleotides and gene silencing",
         "Aim to reduce APOE production; lowering APOE before plaques form reduced amyloid in mice. <a class=\"cite\" href=\"https://doi.org/10.1016/j.neuron.2017.11.014\" title=\"Source\" aria-label=\"Source: Source\">↗</a> The first in humans, Roche’s RO7812653, designed to lower ApoE in the brain, began a small Phase 1 trial in early Alzheimer’s in 2026 (<a href=\"https://clinicaltrials.gov/study/NCT07234942\">NCT07234942</a>), open to all genotypes. <a class=\"cite\" href=\"https://www.uclh.nhs.uk/news/first-patient-recruited-phase-i-early-alzheimers-disease-study\" title=\"First patient recruited\" aria-label=\"Source: First patient recruited\">↗</a>"),
        ("APOE2 plus APOE4 silencing", "Gene therapy (for example Lexeo’s LX1020)",
         "Adds protective APOE2 while suppressing APOE4; preclinical. <a class=\"cite\" href=\"https://www.lexeotx.com/programs/cns-programs/\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
        ("Gene editing", "CRISPR-based conversion of APOE4",
         "Proof-of-concept studies only, such as prime editing of APOE4 in mice with brain-directed AAV; efficiency must improve before clinical use. <a class=\"cite\" href=\"https://doi.org/10.1177/10430342251401888\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
    ]),
    ("Stopped or withdrawn", [
        ("<a href=\"https://www.neurologylive.com/view/biogen-walks-away-from-aducanumab-prioritize-lecanemab-alzheimer-disease-pipeline\">Aducanumab (Aduhelm)</a><span class=\"maker\">Biogen, with Eisai</span>", "Anti-amyloid antibody", "Discontinued by the manufacturer in January 2024. <a class=\"cite\" href=\"https://www.neurologylive.com/view/biogen-walks-away-from-aducanumab-prioritize-lecanemab-alzheimer-disease-pipeline\" title=\"Source\" aria-label=\"Source: Source\">↗</a>"),
        ("<a href=\"https://clinicaltrials.gov/study/NCT02565511\">Umibecestat (CNP520)</a><span class=\"maker\">Novartis and Amgen</span>", "BACE inhibitor", "Stopped in 2019 in Generation Studies after mild cognitive worsening. <a class=\"cite\" href=\"https://clinicaltrials.gov/study/NCT02565511\" title=\"Trial registry\" aria-label=\"Source: Trial registry\">↗</a>"),
        ("<a href=\"https://clinicaltrials.gov/study/NCT02565511\">CAD106</a><span class=\"maker\">Novartis</span>", "Active amyloid vaccine", "Generation Study 1 arm halted in 2019 with the rest of the program. <a class=\"cite\" href=\"https://clinicaltrials.gov/study/NCT02565511\" title=\"Trial registry\" aria-label=\"Source: Trial registry\">↗</a>"),
    ]),
]
body = head("Drugs", "Treatments and what they mean for ε4/ε4",
    "APOE genotype matters most for the safety of anti-amyloid antibodies. Several newer approaches target APOE4 biology directly. Within each group, the most advanced or most recent come first.")
body += "\n    <section>\n"
for g, items in drugs:
    def _drug_cell(n, x=""):
        m = re.match(r'<a href="([^"]+)">([^<]+)</a>(.*)', n, re.S)
        if not m:
            name = re.split(r"<span", n)[0]
            src_m = re.search(r'href=\\?"([^"\\]+)\\?"', x)
            pair = link_pair(None, "", src_m.group(1), "Source") if src_m else ""
            return f'<span class="dname">{name}</span>{n[len(name):]}{pair}', drug_id(name)
        href, name, rest = m.groups()
        tr = DRUG_TO_TRIAL.get(name)
        return (f'<span class="dname">{name}</span>{rest}' + link_pair(("trials.html#" + trial_id(tr)) if tr else None, "Trial", href, ext_label(href)), drug_id(name))
    rows = "\n".join(
        (lambda c: f'            <tr{(" id=" + chr(34) + c[1] + chr(34)) if c[1] else ""}><td data-label="Drug">{c[0]}</td><td data-label="Type">{t}</td><td data-label="For ε4/ε4">{x}</td></tr>')(_drug_cell(n, x))
        for n, t, x in items)
    body += f"""    <div class="group">
      <h2>{g}</h2>
      <div class="alleles" role="region" aria-label="{g}" tabindex="0">
        <table class="data">
          <thead><tr><th>Drug</th><th>Type</th><th>For ε4/ε4</th></tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
    </div>
"""
body += """    <div class="group" id="access">
      <h2>Are lecanemab and donanemab approved for ε4/ε4?</h2>
      <p class="note" style="margin-top:0">Whether a person with two copies of APOE4 can be prescribed either anti-amyloid antibody depends on the country. Where approved, it is with a boxed warning about the higher risk of ARIA; where not, approval covers only people with zero or one copy.</p>
      <div class="alleles" role="region" aria-label="Approval for ε4/ε4 by region" tabindex="0">
        <table class="data">
          <thead><tr><th>Region</th><th>Lecanemab for ε4/ε4</th><th>Donanemab for ε4/ε4</th></tr></thead>
          <tbody>
            <tr><td data-label="Region">US</td><td data-label="Lecanemab">Approved</td><td data-label="Donanemab">Approved</td></tr>
            <tr><td data-label="Region">Japan, China</td><td data-label="Lecanemab">Approved (no genotype restriction reported)</td><td data-label="Donanemab">Approved</td></tr>
            <tr><td data-label="Region">EU</td><td data-label="Lecanemab">Not approved for ε4/ε4</td><td data-label="Donanemab">Not approved for ε4/ε4</td></tr>
            <tr><td data-label="Region">UK</td><td data-label="Lecanemab">Not approved for ε4/ε4</td><td data-label="Donanemab">Not approved for ε4/ε4</td></tr>
            <tr><td data-label="Region">Australia</td><td data-label="Lecanemab">Not approved for ε4/ε4 (approved September 2025 for others)""" + cite("https://www.tga.gov.au/news/news-articles/tga-approves-registration-lecanemab-leqembi", "TGA") + """</td><td data-label="Donanemab">Not approved for ε4/ε4</td></tr>
          </tbody>
        </table>
      </div>
      <p class="note">In the US, APOE testing is advised before treatment but not required; patients who decline testing can still be treated, without knowing their ARIA risk. Where the drugs are not approved for ε4/ε4, testing is effectively needed to establish eligibility. Confirmed amyloid on a PET scan or spinal fluid test is required everywhere. """ + cite("https://www.alzheimer-europe.org/news/donanemab-licensed-uks-mhra-drug-will-not-be-covered-nhs-according-draft-nice-guidance", "UK MHRA") + cite("https://www.pbs.gov.au/industry/listing/elements/pbac-meetings/psd/2025-07/files/donanemab-psd-july-2025.docx", "Australia PBS") + cite("https://investor.lilly.com/node/52961", "Lilly EU approval") + """</p>
    </div>
    <div class="group" id="cost">
      <h2>Cost in the US</h2>
      <ul class="measures prose">
        <li><b>Lecanemab:</b> about $26,500 a year by IV; the weekly autoinjector for maintenance is about $19,500 a year. """ + cite("https://www.cbsnews.com/news/leqembi-price-insurance-medicare-coverage-heres-how-it-works", "CBS News") + """</li>
        <li><b>Donanemab:</b> about $12,500 for 6 months, $32,000 for 12 months or $48,700 for 18 months at list price, since treatment can stop once amyloid clears. """ + cite("https://investor.lilly.com/news-releases/news-release-details/lillys-kisunlatm-donanemab-azbt-approved-fda-treatment-early", "Eli Lilly") + cite("https://beingpatient.com/?p=122644", "Being Patient") + """</li>
        <li><b>Medicare:</b> covered under Part B with 20% coinsurance and no annual out-of-pocket cap, over $5,000 a year for lecanemab at list price. Amyloid testing and repeated MRI scans add to the cost, more so for ε4/ε4. """ + cite("https://www.kff.org/policy-watch/new-alzheimers-drugs-spark-hope-for-patients-and-cost-concerns-for-medicare/", "KFF") + """</li>
      </ul>
    </div>
"""
body += DISCLAIMER + "\n    </section>"
body = body.replace('<a href="https://clinicaltrials.gov/study/NCT07399171">now recruiting</a>', 'now recruiting')
pages["drugs.html"] = body

pages["newsletter.html"] = head("Newsletter", "Stay up to date", "Research news on APOE ε4 homozygosity.") + "\n" + NEWSLETTER

# Full citations for numbered references (keyed by URL)
REFS = {
    'https://media-us.eisai.com/2025-12-03-Eisai-Presents-New-Data-on-the-Continued-and-Expanding-Benefit-of-LEQEMBI-R-lecanemab-irmb-Maintenance-Treatment-in-Early-Alzheimers-Disease-at-the-Clinical-Trials-on-Alzheimers-Disease-CTAD-Conference-2025': "Eisai. New data on LEQEMBI maintenance treatment presented at CTAD 2025. Press release, December 3, 2025.",
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12439032/": "Donanemab in preclinical Alzheimer’s disease: screening and baseline data from TRAILBLAZER-ALZ 3. 2025.",
    'https://www.alzheimer-europe.org/news/donanemab-licensed-uks-mhra-drug-will-not-be-covered-nhs-according-draft-nice-guidance': 'Alzheimer Europe. Donanemab is licensed by the UK’s MHRA, but will not be covered by the NHS, according to draft NICE guidance. News, October 2024.',
    'https://www.pbs.gov.au/industry/listing/elements/pbac-meetings/psd/2025-07/files/donanemab-psd-july-2025.docx': 'Pharmaceutical Benefits Scheme (Australia). Donanemab public summary document, July 2025.',
    'https://www.cbsnews.com/news/leqembi-price-insurance-medicare-coverage-heres-how-it-works': 'CBS News. Leqembi price, insurance and Medicare coverage: here’s how it works.',
    'https://beingpatient.com/?p=122644': 'Being Patient. Kisunla (donanemab) cost by length of treatment.',
    'https://www.kff.org/policy-watch/new-alzheimers-drugs-spark-hope-for-patients-and-cost-concerns-for-medicare/': 'KFF. New Alzheimer’s drugs spark hope for patients and cost concerns for Medicare.',
    "https://www.eurekalert.org/news-releases/1043340": "Sant Pau Research Institute. APOE4 homozygosity a distinct genetic form of Alzheimer’s disease. Press release, EurekAlert!, May 2024.",
    "https://doi.org/10.1038/s41591-024-02931-w": "Fortea J, et al. APOE4 homozygosity represents a distinct genetic form of Alzheimer’s disease. <i>Nature Medicine</i> 2024.",
    "https://doi.org/10.1038/mp.2011.52": "Genin E, et al. APOE and Alzheimer disease: a major gene with semi-dominant inheritance. <i>Molecular Psychiatry</i> 2011.",
    "https://doi.org/10.1001/jamaneurol.2023.3599": "Belloy ME, et al. APOE genotype and Alzheimer disease risk across age, sex, and population ancestry. <i>JAMA Neurology</i> 2023.",
    "https://doi.org/10.1001/jamaneurol.2022.1166": "Le Guen Y, et al. Association of rare APOE missense variants V236E and R251G with risk of Alzheimer disease. <i>JAMA Neurology</i> 2022.",
    "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9d1ff786-e577-410a-a273-c4d7d0e4e975": "Leqembi (lecanemab) US prescribing information. DailyMed, National Library of Medicine.",
    "https://dailymed.nlm.nih.gov/dailymed/search.cfm?query=kisunla": "Kisunla (donanemab) US prescribing information. DailyMed, National Library of Medicine.",
    "https://doi.org/10.1016/S0140-6736(24)01296-0": "Livingston G, et al. Dementia prevention, intervention, and care: 2024 report of the Lancet standing Commission. <i>Lancet</i> 2024.",
    "https://www.genome.gov/genetics-glossary/Genetic-Information-Nondiscrimination-Act-GINA": "National Human Genome Research Institute. Genetic Information Nondiscrimination Act (GINA). Genetics glossary.",
    "https://www.alzheimer-europe.org/news/alzheimer-europe-welcomes-news-european-commission-has-authorised-lecanemab-treatment-early": "Alzheimer Europe. European Commission authorises lecanemab for early Alzheimer’s disease. News, April 2025.",
    "https://investor.lilly.com/node/52961": "Eli Lilly and Company. European Commission approves Kisunla (donanemab). Press release, September 2025.",
    "https://clinicaltrials.gov/study/NCT05738486": "TRAILBLAZER-ALZ 6 (donanemab dosing regimens). ClinicalTrials.gov NCT05738486.",
    "https://clinicaltrials.gov/study/NCT06304883": "Long-term extension of the APOLLOE4 Phase 3 study of ALZ-801 in APOE4/4 early AD. ClinicalTrials.gov NCT06304883.",
    "https://doi.org/10.1002/alz.70062": "Modified titration of donanemab reduces ARIA risk and maintains amyloid reduction (TRAILBLAZER-ALZ 6). <i>Alzheimer’s &amp; Dementia</i> 2025.",
    "https://www.vidal.fr/actualites/38293-lancement-du-recrutement-de-50-000-volontaires-en-france-pour-une-etude-sur-la-prevention-de-la-maladie-d-alzheimer.html": "VIDAL. Lancement du recrutement de 50 000 volontaires en France pour une étude sur la prévention de la maladie d’Alzheimer (ALZEVIT). 2026.",
    "https://www.tga.gov.au/news/news-articles/tga-approves-registration-lecanemab-leqembi": "Therapeutic Goods Administration. TGA approves registration of lecanemab (LEQEMBI). September 2025.",
    "https://investor.lilly.com/news-releases/news-release-details/lillys-kisunlatm-donanemab-azbt-approved-fda-treatment-early": "Eli Lilly and Company. Lilly’s Kisunla (donanemab-azbt) approved by the FDA for the treatment of early symptomatic Alzheimer’s disease. Press release, July 2024.",
    "https://www.alz.org/news/2026/alzheimers-association-welcomes-fda-approval-leqembi-subcutaneous-starter-dose": "Alzheimer’s Association. Alzheimer’s Association welcomes FDA approval of Leqembi subcutaneous starter dose. July 2026.",
    "https://www.uclh.nhs.uk/news/first-patient-recruited-phase-i-early-alzheimers-disease-study": "University College London Hospitals. First patient recruited to Phase I early Alzheimer’s disease study. March 2026.",
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12726020/": "Efficacy and safety of oral valiltramiprosate in APOE4/4 homozygotes with early AD: topline results from the APOLLOE4 Phase 3 trial. 2025.",
    "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12739747/": "Topline results from Phase 1/2 AAV gene therapy (LX1001) in APOE4/4 homozygotes with Alzheimer’s disease. 2025.",
    "https://doi.org/10.1172/JCI96429": "Liao F, et al. Targeting of nonlipidated, aggregated apoE with antibodies inhibits amyloid accumulation. <i>Journal of Clinical Investigation</i> 2018.",
    "https://doi.org/10.1016/j.neuron.2017.11.014": "Huynh TV, et al. Age-dependent effects of apoE reduction using antisense oligonucleotides in a model of β-amyloidosis. <i>Neuron</i> 2017.",
    "https://www.lexeotx.com/programs/cns-programs/": "Lexeo Therapeutics. CNS programs: LX1020. Company website.",
    "https://doi.org/10.1177/10430342251401888": "Prime editing of Alzheimer’s disease high-risk APOE4 allele by brain-directed adeno-associated virus vectors. <i>Human Gene Therapy</i> 2026.",
    "https://www.neurologylive.com/view/biogen-walks-away-from-aducanumab-prioritize-lecanemab-alzheimer-disease-pipeline": "Biogen walks away from aducanumab to prioritize lecanemab. NeurologyLive, January 2024.",
    "https://clinicaltrials.gov/study/NCT02565511": "Generation Study 1 (umibecestat and CAD106). ClinicalTrials.gov NCT02565511.",
    "https://www.nia.nih.gov/health/alzheimers-treatment/how-alzheimers-disease-treated": "National Institute on Aging. How is Alzheimer’s disease treated?",
    "https://doi.org/10.1056/NEJMoa2212948": "van Dyck CH, et al. Lecanemab in early Alzheimer’s disease. <i>New England Journal of Medicine</i> 2023.",
    "https://doi.org/10.1001/jama.2023.13239": "Sims JR, et al. Donanemab in early symptomatic Alzheimer disease: the TRAILBLAZER-ALZ 2 randomized clinical trial. <i>JAMA</i> 2023.",
    "https://doi.org/10.1056/NEJMoa2305032": "Sperling RA, et al. Trial of solanezumab in preclinical Alzheimer’s disease. <i>New England Journal of Medicine</i> 2023.",
    "https://www.mediaoffice.abudhabi/en/health/m42s-insights-research-organization-and-solutions-launches-genomics-clinical-trial-to-prevent-alzheimers-disease/": "Abu Dhabi Media Office. M42’s IROS launches genomics clinical trial to prevent Alzheimer’s disease. June 2026.",
    "https://research.massgeneralbrigham.org/en/researchers-and-collaborators/personalized-medicine/biobank/for-researchers": "Mass General Brigham Biobank. For researchers. Website.",
    "https://doi.org/10.3390/jpm12081323": "Boutin NT, et al. The evolution of a large biobank at Mass General Brigham. <i>Journal of Personalized Medicine</i> 2022.",
}

CITE_RE = re.compile(r'\s*<a class="cite" href="([^"]+)"[^>]*>↗</a>')


def number_refs(html):
    """Turn ↗ cite links into numbered superscripts and append a References list."""
    order = []
    def repl(m):
        url = m.group(1)
        if url not in REFS:
            raise KeyError("No full citation for " + url)
        if url not in order:
            order.append(url)
        n = order.index(url) + 1
        return f'<sup class="ref"><a href="#ref-{n}" aria-label="Reference {n}">{n}</a></sup>'
    html = CITE_RE.sub(repl, html)
    html = re.sub(r'</sup>\s*<sup class="ref">', '<span aria-hidden="true">,</span>', html)
    if not order:
        return html
    items = "\n".join(f'        <li id="ref-{i}">{REFS[u]} <a href="{u}">Link</a></li>' for i, u in enumerate(order, 1))
    section = f"""    <section id="references">
      <div class="sec-head">
        <p class="label">Sources</p>
        <h2>References</h2>
      </div>
      <ol class="reflist">
{items}
      </ol>
    </section>
"""
    return html.replace("\n  </main>", "\n" + section + "  </main>", 1)


OUT.joinpath("style.css").write_text(BASE_CSS.strip() + "\n" + EXTRA_CSS)
ENTITY_LINKS = [  # term (matched case-insensitively, whole word), internal target
    ("Mass General Brigham APOE Study", "trials.html#" + trial_id("Mass General Brigham APOE Study")),
    ("Harvard Alzheimer’s Risk Study", "trials.html#" + trial_id("Harvard Alzheimer’s Risk Study")),
    ("Generation Study 1", "trials.html#trial-generation-study-1"), ("Generation Study 2", "trials.html#trial-generation-study-2"),
    ("TRAILBLAZER-ALZ 2", "trials.html#trial-trailblazer-alz-2"), ("TRAILBLAZER-ALZ 3", "trials.html#trial-trailblazer-alz-3"),
    ("TRAILBLAZER-ALZ 6", "trials.html#trial-trailblazer-alz-6"), ("AHEAD 3-45", "trials.html#trial-ahead-3-45"),
    ("Clarity AD", "trials.html#trial-clarity-ad"), ("ORION-E4", "trials.html#trial-orion-e4"), ("PrevenTRON", "trials.html#trial-preventron"), ("WellderlyBrain", "trials.html#trial-wellderlybrain"), ("APOLLOE4", "trials.html#trial-apolloe4"), ("ALZEVIT", "trials.html#trial-alzevit"), ("A4 Study", "trials.html#trial-a4-study"),
    ("LX1001", "trials.html#trial-lx1001"), ("HT-4253", "trials.html#trial-ht-4253"),
    ("lecanemab", "drugs.html#drug-lecanemab"), ("donanemab", "drugs.html#drug-donanemab"),
    ("valiltramiprosate", "drugs.html#drug-valiltramiprosate"), ("aducanumab", "drugs.html#drug-aducanumab"),
    ("umibecestat", "drugs.html#drug-umibecestat"), ("CAD106", "drugs.html#drug-cad106"),
    ("memantine", "drugs.html#drug-memantine"), ("donepezil", "drugs.html#drug-donepezil-rivastigmine-galantamine"),
    ("AD Knowledge Portal", "resources.html#adkp"), ("AD Workbench", "resources.html#addi"), ("UK Biobank", "resources.html#ukb"),
    ("All of Us", "resources.html#aou"), ("MGB Biobank", "resources.html#mgbb"), ("NIAGADS", "resources.html#niagads"),
    ("NCRAD", "resources.html#ncrad"), ("ADSP", "resources.html#adsp"), ("ADNI", "resources.html#adni"),
    ("SEA-AD", "resources.html#seaad"), ("NACC", "resources.html#nacc"),
]
_SKIP_TAGS = {"a", "h1", "h2", "h3", "th", "title", "head", "script", "style", "nav", "header", "footer", "ol"}


def wrap_cells(html):
    """Wrap each labelled table cell's content in one <div> so the phone grid layout keeps it together."""
    return re.sub(r'(<td data-label="[^"]*"[^>]*>)(.*?)(</td>)', lambda m: m.group(1) + ("<div>" + m.group(2) + "</div>" if not m.group(2).startswith(("<div>", "<span>")) or "</span><" in m.group(2) else m.group(2)) + m.group(3), html, flags=re.S)


def new_tabs(html, own="apoe4.science"):
    """Open links to other sites in a new tab."""
    def fix(m):
        tag, url = m.group(0), m.group(1)
        if own in url or "target=" in tag:
            return tag
        return tag[:-1] + ' target="_blank" rel="noopener">'
    return re.sub(r'<a\b[^>]*\bhref="(https?://[^"]+)"[^>]*>', fix, html)


def autolink(fname, html):
    """Link the first unlinked mention of each drug, trial, study or resource on a page to its entry."""
    if fname in ("index.html", "papers.html", "trials.html", "404.html"):  # home already links each item; keep it uncluttered
        return html
    parts = re.split(r"(<[^>]+>)", html)
    stack, done = [], set()
    for k, part in enumerate(parts):
        if part.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m and not part.endswith("/>"):
                tag = m.group(2).lower()
                if m.group(1):
                    if tag in stack:
                        while stack and stack.pop() != tag:
                            pass
                elif tag in _SKIP_TAGS:
                    stack.append(tag)
            continue
        if stack or not part.strip():
            continue
        for term, href in ENTITY_LINKS:
            if term in done or href.split("#")[0] == fname:
                continue
            mm = re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", part, re.I)
            if mm:
                part = part[:mm.start()] + f'<a href="{href}">{mm.group(0)}</a>' + part[mm.end():]
                done.add(term)
        parts[k] = part
    return "".join(parts)


for fname, label, title in PAGES:
    OUT.joinpath(fname).write_text(new_tabs(wrap_cells(autolink(fname, number_refs(shell(fname, title, pages[fname]))))))

NOT_FOUND = head("Page not found", "This page doesn’t exist",
    "It may have moved when the site was reorganized.") + """
    <section>
      <div class="prose">
        <p>Try the <a href="index.html">home page</a>, or go straight to <a href="gene.html">Gene and evidence</a>, <a href="drugs.html">Drugs</a>, <a href="trials.html">Trials</a>, <a href="resources.html">Resources</a> or <a href="papers.html">Papers</a>.</p>
      </div>
    </section>"""
OUT.joinpath("robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
OUT.joinpath("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}{'' if f == 'index.html' else f}</loc></url>\n" for f, _, _ in PAGES)
    + f"  <url><loc>{SITE}about.html</loc></url>\n</urlset>\n")

ABOUT = head("About", "About this site and its sources",
    "What APOE4.science is, who maintains it, and how information is chosen and checked.") + """
    <section>
      <div class="group prose">
        <h2>Who maintains it</h2>
        <p>APOE4.science is maintained by <a href="https://www.linkedin.com/in/mahdi-moqri/">Mahdi Moqri, PhD</a>, in a personal capacity. It is not an official resource of any employer or institution, and it is not medical advice.</p>
      </div>
      <div class="group prose">
        <h2>How sources are chosen</h2>
        <ul class="measures">
          <li>Every figure links to its source, preferring peer-reviewed papers, trial registries and official drug labels.</li>
          <li>Trial results are shown as reported; company announcements and subgroup findings are labeled as such.</li>
          <li>Trial statuses are checked against ClinicalTrials.gov. The “As of” date shows when each result or status applies.</li>
          <li>Where studies disagree, both are listed (for example, on blood biomarkers in <a href="papers.html">Papers</a>).</li>
        </ul>
      </div>
      <div class="group prose">
        <h2>Corrections and updates</h2>
        <p>Found an error or a missing study? <a href="https://github.com/Moqri-Lab/APOE4.science/issues">Suggest a correction</a> on GitHub, where the full source and change history are public. For research updates, subscribe to the <a href="newsletter.html">newsletter</a>.</p>
      </div>
    </section>"""
OUT.joinpath("about.html").write_text(new_tabs(autolink("about.html", number_refs(shell("about.html", "About", ABOUT)))))
OUT.joinpath("404.html").write_text(new_tabs(shell("404.html", "Page not found", NOT_FOUND, '\n<meta name="robots" content="noindex">')))
print("built", len(PAGES), "pages")
