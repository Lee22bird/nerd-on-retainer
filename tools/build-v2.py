#!/usr/bin/env python3
"""
Nerd On Retainer - v2 site generator.

The rail, topbar and footer live here once and are baked into every page as
static HTML, so crawlers see the internal links without running JavaScript.
Each page's existing <title>, description, canonical and og: tags are carried
over from the current file, and every page keeps loading script.js (GA4, the
consultation mailto handler, the service_page_view event).

    python3 tools/build-v2.py            # write the pages
    python3 tools/build-v2.py --check    # report, write nothing
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = "--check" in sys.argv

# --------------------------------------------------------------------------
# icons
# --------------------------------------------------------------------------
ICON = {
    "grid": '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
    "monitor": '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8h18"/><path d="M8 21h8"/><path d="M12 18v3"/>',
    "code": '<polyline points="8 7 3 12 8 17"/><polyline points="16 7 21 12 16 17"/>',
    "portal": '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/>',
    "phone": '<rect x="7" y="2" width="10" height="20" rx="2.5"/><path d="M11 5.5h2"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="2.5"/><path d="M2 10h20"/>',
    "gear": '<path d="M12 3v3"/><path d="M12 18v3"/><path d="M3 12h3"/><path d="M18 12h3"/><circle cx="12" cy="12" r="4"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/>',
    "spark": '<path d="M12 2l2.2 5.8L20 10l-5.8 2.2L12 18l-2.2-5.8L4 10l5.8-2.2z"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 1-5 5L5 16v3h3l4.7-4.7a4 4 0 0 1 5-5l2-2-3-3z"/>',
    "book": '<path d="M4 5h16v14H4z"/><path d="M8 9h8"/><path d="M8 13h5"/>',
    "user": '<path d="M20 21a8 8 0 0 0-16 0"/><circle cx="12" cy="8" r="4"/>',
    "cal": '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M8 3v4"/><path d="M16 3v4"/><path d="M3 11h18"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "tag": '<path d="M20.6 13.4L13.4 20.6a2 2 0 0 1-2.8 0l-7.2-7.2a2 2 0 0 1-.6-1.4V4a1 1 0 0 1 1-1h8a2 2 0 0 1 1.4.6l7.4 7.4a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.2"/>',
    "undo": '<polyline points="1 4 1 10 7 10"/><path d="M3.5 15a9 9 0 1 0 2.1-9.4L1 10"/>',
    "scale": '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M7 7l-3 7h6z"/><path d="M17 7l-3 7h6z"/>',
}

# key, label, href from site root, icon
RAIL = [
    ("all",          "All services",     "services.html",                             "grid"),
    ("websites",     "Complex websites", "services/complex-websites.html",            "monitor"),
    ("software",     "Custom software",  "services/custom-software-development.html", "code"),
    ("portals",      "Customer portals", "services/customer-portals.html",            "portal"),
    ("dashboards",   "Dashboards",       "services/internal-dashboards.html",         "chart"),
    ("mobile",       "Mobile apps",      "services/mobile-app-development.html",      "phone"),
    ("payments",     "Payments",         "services/payment-systems.html",             "card"),
    ("automation",   "Automation",       "services/business-automation.html",         "gear"),
    ("integrations", "Integrations",     "services/api-integrations.html",            "link"),
    ("ai",           "AI automation",    "services/ai-automation.html",               "spark"),
    ("care",         "Maintenance",      "services/website-maintenance.html",         "wrench"),
]
RAIL_BY_HREF = {href: key for key, _, href, _ in RAIL}

CHEV = ('<svg class="chev" viewBox="0 0 24 24" fill="none" stroke-width="2.2" '
        'stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>')


def svg(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24">{ICON[name]}</svg>'


# --------------------------------------------------------------------------
# chrome
# --------------------------------------------------------------------------
def rail(p, active, title):
    items = []
    for key, label, href, icon in RAIL:
        on = " on" if key == active else ""
        items.append(
            f'      <a class="rail-item{on}" href="{p}{href}">\n'
            f'        <span class="tile">{svg(icon)}</span>\n'
            f'        {label}\n'
            f'        {CHEV}\n'
            f'      </a>'
        )
    return f'''  <aside class="rail" id="rail">
    <a class="brand" href="{p}index.html">
      <span class="brand-mark"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#06222B" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><polyline points="8 7 3 12 8 17"/><polyline points="16 7 21 12 16 17"/></svg></span>
      <span class="brand-name">Nerd On Retainer<small>Wichita, Kansas</small></span>
    </a>

    <div class="rail-title">{title}</div>
    <div class="rail-rule"></div>

    <nav class="rail-nav" aria-label="Services">
{chr(10).join(items)}
    </nav>

    <div class="rail-promo">
      <div class="promo-card">
        <img src="{p}assets/mascot-deploying.png" alt="">
        <div class="promo-k">No contract</div>
        <div class="promo-h">Start this<br>week.</div>
        <a class="promo-b" href="{p}consultation.html">Book a call
          <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#06222B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>
        </a>
      </div>
    </div>
  </aside>'''


def topbar(p):
    return f'''    <header class="topbar">
      <button class="burger" data-open aria-label="Open menu"><svg viewBox="0 0 24 24" fill="none"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/></svg></button>

      <form class="search" action="{p}consultation.html" method="get">
        <input name="q" type="text" placeholder="What do you need built?" aria-label="What do you need built?">
        <button type="submit" aria-label="Start"><svg viewBox="0 0 24 24"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="13 6 19 12 13 18"/></svg></button>
      </form>

      <a class="ico hide-sm" href="{p}blog.html" aria-label="Blog" title="Blog">{svg("book")}</a>
      <a class="ico" href="{p}portal-login.html" aria-label="Client portal" title="Client portal">{svg("user")}</a>
      <a class="ico accent" href="{p}consultation.html" aria-label="Book a call" title="Book a call">{svg("cal")}</a>
    </header>'''


def cta(p, primary="Book a consultation", secondary="See everything", shref="services.html"):
    return f'''    <div class="cta">
      <a class="btn btn-fill" href="{p}consultation.html"><svg viewBox="0 0 24 24" stroke="#06222B">{ICON["cal"]}</svg>{primary}</a>
      <a class="btn btn-ghost" href="{p}{shref}">{secondary}</a>
    </div>'''


def foot(p):
    return f'''    <div class="foot">
      <span>&copy; <span id="yr">2026</span> Nerd On Retainer</span>
      <span class="sep">&middot;</span>
      <a href="{p}services.html">Services</a>
      <a href="{p}blog.html">Blog</a>
      <a href="{p}portal-login.html">Portal</a>
      <a href="{p}privacy.html">Privacy</a>
      <a href="{p}terms.html">Terms</a>
      <a href="{p}delete-account.html">Delete account</a>
    </div>'''


TRUST = '''    <section class="trust">
      <div>SVG_TAG<span><b>One flat fee</b><span>No hourly billing, ever.</span></span></div>
      <div>SVG_UNDO<span><b>Cancel anytime</b><span>Month to month. No contract.</span></span></div>
      <div>SVG_SHIELD<span><b>You own it</b><span>Code and accounts stay yours.</span></span></div>
    </section>'''.replace("SVG_TAG", svg("tag")).replace("SVG_UNDO", svg("undo")).replace("SVG_SHIELD", svg("shield"))


def document(p, head_extra, title, desc, active, rail_title, body, cls=""):
    bc = f' class="{cls}"' if cls else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
{head_extra}<link rel="stylesheet" href="{p}v2.css">
</head>
<body{bc}>

<div class="scrim" data-close></div>

<div class="shell">
{rail(p, active, rail_title)}

  <main class="main">
{topbar(p)}

{body}

{foot(p)}
  </main>
</div>

<script src="{p}v2.js"></script>
<script src="{p}script.js"></script>
</body>
</html>
'''


# --------------------------------------------------------------------------
# read the existing pages
# --------------------------------------------------------------------------
SRC = os.path.join(ROOT, "tools", "v1-source")
V1_REF = os.environ.get("V1_REF", "fd5f0c1")  # last commit holding the v1 pages

# Our own booking. BOOKING_API is the full URL of the `booking` Edge Function,
# e.g. "https://abcdefgh.supabase.co/functions/v1/booking". Set it and
# consultation.html grows a real calendar and booking.html starts working.
# Left empty, the page keeps the email-only form it has always had, so an
# unconfigured build never ships a calendar that cannot book anything.
BOOKING_API = os.environ.get("BOOKING_API", "").strip().rstrip("/")

# Guard against pasting the example straight through. A placeholder that builds
# cleanly is worse than one that fails: it ships a calendar that 404s.
if BOOKING_API:
    if "YOUR-PROJECT" in BOOKING_API or "abcdefgh" in BOOKING_API:
        raise SystemExit(
            f'BOOKING_API is still the example "{BOOKING_API}".\n'
            "Use your project's real Edge Function URL - Supabase Dashboard ->\n"
            "Edge Functions -> booking, e.g.\n"
            "  BOOKING_API=\"https://xxxx.supabase.co/functions/v1/booking\""
        )
    if not re.match(r"^https://[^\s/]+/.+", BOOKING_API) and \
       not BOOKING_API.startswith("http://localhost"):
        raise SystemExit(
            f'BOOKING_API "{BOOKING_API}" does not look like a function URL.\n'
            "Expected https://<project>.supabase.co/functions/v1/booking"
        )


def read(rel):
    """Always read the pre-v2 snapshot, so the generator can be re-run safely.

    The content extractors look for markup (.legal-card, .service-section-card)
    that the generated pages no longer contain, so reading the live files on a
    second run would quietly produce empty pages.
    """
    path = os.path.join(SRC, rel)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    # The snapshot is gitignored (it must not be deployed, or search engines
    # would index a second copy of every page). Fall back to the last commit
    # before the v2 rollout, so this stays runnable in a fresh clone.
    import subprocess
    out = subprocess.run(
        ["git", "show", f"{V1_REF}:{rel}"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise SystemExit(
            f"no source for {rel}: add tools/v1-source/{rel} "
            f"or set V1_REF to a commit that still has the v1 pages"
        )
    return out.stdout


def head_meta(src, p):
    """Carry over title, description, canonical and og: tags."""
    title = re.search(r"<title>(.*?)</title>", src, re.S)
    desc = re.search(r'<meta name="description" content="(.*?)"', src, re.S)
    keep = []
    canon = re.search(r'<link rel="canonical"[^>]*>', src)
    if canon:
        keep.append(canon.group(0))
    for og in re.findall(r'<meta (?:property="og:|name="twitter:)[^>]*>', src):
        keep.append(og)
    extra = ("\n".join(keep) + "\n") if keep else ""
    return (title.group(1).strip() if title else ""), (desc.group(1).strip() if desc else ""), extra


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def parse_service(rel):
    src = read(rel)
    title, desc, extra = head_meta(src, "../")
    badge = re.search(r'<div class="badge">.*?<span>([^<]*)</span>', src, re.S)
    h1 = re.search(r"<h1>(.*?)</h1>", src, re.S)
    lead = re.search(r"</h1><p>(.*?)</p>", src, re.S)
    cards = []
    for m in re.finditer(r'<article class="service-section-card">(.*?)</article>', src, re.S):
        blk = m.group(1)
        h2 = re.search(r"<h2>(.*?)</h2>", blk, re.S)
        lis = re.findall(r"<li>(.*?)</li>", blk, re.S)
        ps = re.findall(r"<p>(.*?)</p>", blk, re.S)
        cards.append({"h": h2.group(1).strip() if h2 else "", "li": lis, "p": ps})
    sb = re.search(r'<div class="service-sidebar-card"><h2>(.*?)</h2><p>(.*?)</p>', src, re.S)
    rel_links = re.findall(r'<div class="service-mini-nav">.*?</h3>(.*?)</div>', src, re.S)
    links = re.findall(r'<a href="(.*?)">(.*?)</a>', rel_links[0]) if rel_links else []
    return {
        "file": rel, "title": title, "desc": desc, "extra": extra,
        "badge": badge.group(1).strip() if badge else "",
        "h1": h1.group(1).strip() if h1 else "",
        "lead": lead.group(1).strip() if lead else "",
        "cards": cards,
        "cta_h": sb.group(1).strip() if sb else "Need this built?",
        "cta_p": sb.group(2).strip() if sb else "",
        "links": links,
    }


def panel_from(card):
    inner = f'<h2>{card["h"]}</h2>'
    if card["li"]:
        inner += '<ul class="ticks">' + "".join(f"<li>{x.strip()}</li>" for x in card["li"]) + "</ul>"
    for para in card["p"]:
        inner += f"<p>{para.strip()}</p>"
    return f'      <article class="panel">{inner}</article>'


# --------------------------------------------------------------------------
# page builders
# --------------------------------------------------------------------------
written = []


def write(rel, text):
    path = os.path.join(ROOT, rel)
    if CHECK:
        print(f"  would write {rel:52s} {len(text):>6d} bytes")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    written.append(rel)


SERVICES = [
    "services/complex-websites.html",
    "services/custom-software-development.html",
    "services/customer-portals.html",
    "services/internal-dashboards.html",
    "services/mobile-app-development.html",
    "services/payment-systems.html",
    "services/business-automation.html",
    "services/api-integrations.html",
    "services/ai-automation.html",
    "services/website-maintenance.html",
]

SVC_BLURB = {
    "services/complex-websites.html": ("monitor", "Logins, booking flows, admin tools."),
    "services/custom-software-development.html": ("code", "Tools built around your workflow."),
    "services/customer-portals.html": ("portal", "Requests, files, approvals, billing."),
    "services/internal-dashboards.html": ("chart", "Your numbers, in one place."),
    "services/mobile-app-development.html": ("phone", "iPhone and Android companions."),
    "services/payment-systems.html": ("card", "Stripe, subscriptions, invoices."),
    "services/business-automation.html": ("gear", "The busywork, handled nightly."),
    "services/api-integrations.html": ("link", "Your tools, finally talking."),
    "services/ai-automation.html": ("spark", "Practical AI, not a science project."),
    "services/website-maintenance.html": ("wrench", "Fixes, edits, uptime, support."),
}


def svc_card(p, href, name, icon, blurb):
    return (f'        <a class="svc" href="{p}{href}">\n'
            f'          <span class="svc-ico">{svg(icon)}</span>\n'
            f'          <h3>{name}</h3><p>{blurb}</p>\n'
            f'        </a>')


def build_service_pages():
    for rel in SERVICES:
        d = parse_service(rel)
        p = "../"
        key = RAIL_BY_HREF[rel]
        panels = "\n".join(panel_from(c) for c in d["cards"])
        related = "".join(f'<a href="{href}">{label}</a>' for href, label in d["links"])
        body = f'''    <section class="hero solo">
      <div class="hero-copy">
        <span class="kick"><i></i> {d["badge"]}</span>
        <h1>{d["h1"]}</h1>
        <p class="hero-sub">{d["lead"]}</p>
      </div>
    </section>

    <div class="cols">
      <div class="stack">
{panels}
      </div>

      <aside class="side">
        <div class="panel">
          <h2>{d["cta_h"]}</h2>
          <p>{d["cta_p"]}</p>
          <p style="margin-top:16px"><a class="btn btn-fill btn-sm" href="{p}consultation.html">Book a consultation</a></p>
        </div>
        <div class="panel">
          <h3>Related services</h3>
          <div class="pill-nav">{related}</div>
        </div>
      </aside>
    </div>

{TRUST}

{cta(p)}'''
        write(rel, document(p, d["extra"], d["title"], d["desc"], key, "Services", body))


def build_services_hub():
    src = read("services.html")
    title, desc, extra = head_meta(src, "")
    cards = []
    for rel in SERVICES:
        d = parse_service(rel)
        icon, blurb = SVC_BLURB[rel]
        name = strip_tags(d["badge"])
        if not name:
            raise SystemExit(f"no service label found in {rel}")
        cards.append(svc_card("", rel, name, icon, blurb))
    body = f'''    <section class="hero">
      <div class="hero-copy">
        <span class="kick"><i></i> Not just web design</span>
        <h1>What your<br>nerd can build.</h1>
        <p class="hero-sub">Simple websites are one lane. Websites with logins, billing, admin tools, dashboards, mobile apps and automation are where Nerd On Retainer fits best.</p>
      </div>
      <div class="hero-art">
        <img src="assets/mascot-automating.png" alt="The Nerd, automating">
      </div>
    </section>

    <section>
      <div class="sec-head"><h2>Ten lanes, one retainer</h2></div>
      <div class="svc-grid">
{chr(10).join(cards)}
      </div>
    </section>

{TRUST}

{cta("", secondary="Read the guides", shref="blog.html")}'''
    write("services.html", document("", extra, title, desc, "all", "Services", body))



# --------------------------------------------------------------------------
# legal pages (privacy, terms, delete-account)
# --------------------------------------------------------------------------
# Clauses added after the v1 snapshot. They live here rather than in
# tools/v1-source/ because that folder is gitignored, so an edit there would
# vanish for anyone rebuilding from a fresh clone.
EXTRA_LEGAL = {
    # (after_heading, html) - placed directly below that clause
    "terms.html": [("Payments and cancellation", """<h2>What the plan does not include</h2>
<p>Your plan covers the work &mdash; the building, fixing, improving and maintaining. It does not cover what your project runs on.</p>
<p>Those costs stay in your name and are billed to you directly by whoever provides them, not marked up through us:</p>
<ul>
<li>Your domain name and its yearly renewal.</li>
<li>Hosting, databases and file storage.</li>
<li>Card processing fees on money you take.</li>
<li>Paid services your project connects to, including AI usage.</li>
<li>App store developer accounts, where you need an app published.</li>
<li>Paid fonts, images, plugins or licences you ask for.</li>
<li>Advertising spend.</li>
</ul>
<p>For most small projects this lands somewhere between a few dollars and a few tens of dollars a month, and we will walk through the specific list for your build on your consultation call before anything is set up. We will also tell you when a free tier covers you, because it often does.</p>
<div class="note">Setting these up in your own name is deliberate. If you ever leave, the domain, the accounts and the data are already yours &mdash; there is nothing to transfer and nobody to ask.</div>""")],
}


def build_legal(rel, rail_title, active=None):
    src = read(rel)
    title, desc, extra = head_meta(src, "")
    updated = re.search(r'class="legal-updated">(.*?)</div>', src, re.S)
    h1 = re.search(r"<h1>(.*?)</h1>", src, re.S)
    lead = re.search(r"</h1>\s*<p>(.*?)</p>", src, re.S)
    heading = re.sub(r"</?span[^>]*>", "", h1.group(1)).strip() if h1 else ""

    panels = []
    for m in re.finditer(r'<div class="legal-card reveal">(.*?)</div>\s*(?=<div class="legal-card|</div>\s*</section>)', src, re.S):
        blk = m.group(1)
        blk = blk.replace('class="legal-callout"', 'class="note"')
        blk = blk.replace('class="plan-list good"', 'class="steps"')
        blk = blk.replace('class="legal-actions"', 'class="row"')
        blk = blk.replace('class="btn btn-primary"', 'class="btn btn-fill btn-sm"')
        blk = blk.replace('class="btn btn-secondary"', 'class="btn btn-ghost btn-sm"')
        panels.append(f'      <article class="panel">{blk.strip()}</article>')

    for after, extra in EXTRA_LEGAL.get(rel, []):
        panel = f'      <article class="panel">{extra}</article>'
        at = next((i + 1 for i, p_ in enumerate(panels) if f"<h2>{after}</h2>" in p_), None)
        if at is None:
            raise SystemExit(f'{rel}: no clause titled "{after}" to place the new one after')
        panels.insert(at, panel)

    body = f'''    <section class="hero solo">
      <div class="hero-copy">
        <span class="kick"><i></i> {updated.group(1).strip() if updated else "Legal"}</span>
        <h1>{heading}</h1>
        <p class="hero-sub">{lead.group(1).strip() if lead else ""}</p>
      </div>
    </section>

    <div class="stack">
{chr(10).join(panels)}
    </div>

{cta("")}'''
    write(rel, document("", extra, title, desc, active, rail_title, body))


# --------------------------------------------------------------------------
# blog index + article
# --------------------------------------------------------------------------
def build_blog():
    src = read("blog.html")
    title, desc, extra = head_meta(src, "")
    cards = []
    for m in re.finditer(r'<a class="blog-card reveal" href="(.*?)">\s*<div class="blog-meta">(.*?)</div>\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>', src, re.S):
        href, meta, h3, p_ = (x.strip() for x in m.groups())
        cards.append(f'''      <a class="panel card-link" href="{href}">
        <div class="meta">{meta}</div>
        <h2>{h3}</h2>
        <p>{p_}</p>
        <span class="more">Read article &rarr;</span>
      </a>''')
    body = f'''    <section class="hero">
      <div class="hero-copy">
        <span class="kick"><i></i> No fog machine</span>
        <h1>The Nerd<br>Notebook.</h1>
        <p class="hero-sub">Plain-English guides for owners who need websites, apps, automations, payment systems and dashboards without hiring a full-time developer.</p>
      </div>
      <div class="hero-art">
        <img src="assets/mascot-caffeinating.png" alt="The Nerd, caffeinating">
      </div>
    </section>

    <section>
      <div class="sec-head"><h2>Latest</h2></div>
      <div class="stack">
{chr(10).join(cards)}
      </div>
    </section>

{cta("", secondary="Browse services", shref="services.html")}'''
    write("blog.html", document("", extra, title, desc, None, "Journal", body))


def build_article():
    rel = "blog/developer-retainer-vs-freelancer.html"
    src = read(rel)
    title, desc, extra = head_meta(src, "../")
    eyebrow = re.search(r'<div class="eyebrow">(.*?)</div>', src, re.S)
    h1 = re.search(r"<h1>(.*?)</h1>", src, re.S)
    lead = re.search(r"</h1>\s*<p>(.*?)</p>", src, re.S)
    meta = re.search(r'<div class="article-meta">(.*?)</div>', src, re.S)
    body_m = re.search(r'<div class="article-body reveal">(.*?)</div>\s*</article>', src, re.S)
    prose = body_m.group(1).strip() if body_m else ""
    prose = re.sub(r'<a class="btn[^"]*"([^>]*)>', r'<a class="btn btn-fill btn-sm"\1>', prose)
    body = f'''    <section class="hero solo">
      <div class="hero-copy">
        <a class="back" href="../blog.html">&larr; Back to the notebook</a>
        <span class="kick"><i></i> {eyebrow.group(1).strip() if eyebrow else "Guide"}</span>
        <h1>{h1.group(1).strip() if h1 else ""}</h1>
        <p class="hero-sub">{lead.group(1).strip() if lead else ""}</p>
        <p class="stamp" style="margin-top:18px">{meta.group(1).strip() if meta else ""}</p>
      </div>
    </section>

    <article class="panel prose">
{prose}
    </article>

{cta("../", secondary="Browse services", shref="services.html")}'''
    write(rel, document("../", extra, title, desc, None, "Journal", body))


# --------------------------------------------------------------------------
# consultation + portal login
# --------------------------------------------------------------------------
def build_consultation():
    src = read("consultation.html")
    title, desc, extra = head_meta(src, "")
    options = re.findall(r"<option(?: value=\"\")?>(.*?)</option>", src)
    options = [o for o in options if o != "Choose one"]
    opts = "".join(f"<option>{o}</option>" for o in options)
    steps = []
    for m in re.finditer(r'<div class="step-num">(\d+)</div><h3>(.*?)</h3><p>(.*?)</p>', src, re.S):
        steps.append(f'<li><b style="color:var(--ink)">{m.group(2).strip()}</b><br>{m.group(3).strip()}</li>')

    if BOOKING_API:
        # The picker is server-fed and renders in the visitor's own timezone.
        # No third-party script, no iframe, no cookie - the page stays ours.
        book_panel = f'''
        <div class="panel bk-panel" data-booking data-api="{BOOKING_API}">
          <div class="bk-head">
            <h2>Pick a time</h2>
            <p>Free, about 20 minutes, on video. No card, no commitment.</p>
          </div>
          <div class="bk-body" data-bk-body>
            <noscript><p class="bk-empty">Turn on JavaScript to see times, or use the form below.</p></noscript>
          </div>
        </div>'''
        book_script = '<script src="booking.js"></script>'
    else:
        book_panel = ""
        book_script = ""
        print("  note: BOOKING_API unset - consultation.html ships the email form only")

    body = f'''    <section class="hero solo">
      <div class="hero-copy">
        <span class="kick"><i></i> Free fit check</span>
        <h1>Book a<br>consultation.</h1>
        <p class="hero-sub">Tell us what you need built, fixed, automated or connected. We&rsquo;ll talk through scope, priority and timeline &mdash; and whether Nerd On Retainer is the right fit &mdash; before you pay for anything.</p>
      </div>
    </section>

    <div class="cols">
      <div class="stack">
        <article class="panel">
          <h2>How the call goes</h2>
          <ol class="steps">{"".join(steps)}</ol>
        </article>
      </div>

      <aside class="side">{book_panel}
        <div class="panel">
          <h2>{"Rather just email?" if BOOKING_API else "Tell us the job"}</h2>
          <form class="lead-form" data-consultation-form style="margin-top:16px">
            <div class="field"><label for="name">Name</label><input id="name" name="name" type="text" autocomplete="name" required></div>
            <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div>
            <div class="field"><label for="company">Company</label><input id="company" name="company" type="text" autocomplete="organization"></div>
            <div class="field"><label for="need">What do you need?</label><select id="need" name="need" required><option value="">Choose one</option>{opts}</select></div>
            <div class="field"><label for="message">Quick context</label><textarea id="message" name="message" rows="5" placeholder="What are you trying to build, fix or automate?" required></textarea></div>
            <button class="btn btn-fill" type="submit">Send consultation request</button>
            <p class="stamp" style="margin-top:12px;text-transform:none;letter-spacing:0;font-weight:400;font-size:12px">Opens your email app with the details filled in.</p>
          </form>
        </div>
      </aside>
    </div>

{TRUST}'''
    write("consultation.html",
          document("", extra, title, desc, None, "Talk", body).replace(
              "</body>", f"{book_script}\n</body>" if book_script else "</body>"))


def build_portal_login():
    src = read("portal-login.html")
    title, desc, extra = head_meta(src, "")
    body = f'''    <section class="hero">
      <div class="hero-copy">
        <span class="kick"><i></i> Client access</span>
        <h1>Your project<br>command center.</h1>
        <p class="hero-sub">The portal is where active clients track requests, review updates, send notes and keep the build moving &mdash; without digging through old email threads.</p>
        <div class="lbl">Inside</div>
        <div class="chips">
          <span class="chip">Request queue</span>
          <span class="chip">Project updates</span>
          <span class="chip">Messages</span>
          <span class="chip">Billing</span>
        </div>
      </div>
      <div class="hero-art">
        <img src="assets/mascot-debugging.png" alt="The Nerd, debugging">
      </div>
    </section>

    <div class="cols">
      <article class="panel">
        <h2>Portal login</h2>
        <p>For active Nerd On Retainer clients. Sign in with your email to send requests, message your nerd and track progress. The portal uses secure magic-link email sign-in &mdash; no password to forget.</p>
        <p>Need access now? Email <a href="mailto:hello@nerdonretainer.com">hello@nerdonretainer.com</a>.</p>
      </article>
      <aside class="side">
        <div class="panel">
          <h3>Open the portal</h3>
          <p>Already a client?</p>
          <p style="margin-top:16px"><a class="btn btn-fill btn-sm" href="portal/">Open client portal</a></p>
          <p style="margin-top:10px"><a class="btn btn-ghost btn-sm" href="consultation.html">Not a client yet</a></p>
        </div>
      </aside>
    </div>'''
    write("portal-login.html", document("", extra, title, desc, None, "Portal", body))


# --------------------------------------------------------------------------
# home
# --------------------------------------------------------------------------
def build_home():
    src = read("index.html")
    title, desc, extra = head_meta(src, "")
    cards = []
    for rel in SERVICES[:8]:
        d = parse_service(rel)
        icon, blurb = SVC_BLURB[rel]
        cards.append(svc_card("", rel, d["badge"], icon, blurb))
    body = f'''    <section class="hero">
      <div class="hero-copy">
        <span class="kick"><i></i> Taking clients</span>
        <h1>Your software<br>department.</h1>
        <p class="hero-sub" id="blurb">Apps, portals, dashboards and payments &mdash; your whole software department, without hiring one.</p>

        <div class="price"><span class="amt" id="amt">$4,499</span><span class="per" id="per">/month &middot; cancel anytime</span></div>

        <div class="lbl">Pick your lane</div>
        <div class="chips" role="tablist">
          <button class="chip" role="tab" data-plan data-amt="$2,500" data-per="/month &middot; cancel anytime" data-blurb="Sites, tools and light automation &mdash; real custom work, sized right.">Lite</button>
          <button class="chip on" role="tab" aria-selected="true" data-plan data-amt="$4,499" data-per="/month &middot; cancel anytime" data-blurb="Apps, portals, dashboards and payments &mdash; your whole software department, without hiring one.">Retainer</button>
          <button class="chip" role="tab" data-plan data-amt="One-time" data-per="quoted on your call" data-blurb="Just need a website? A one-time build, with an optional $149/mo care plan.">Website</button>
        </div>

        <p class="fineprint"><b>Running costs aren&rsquo;t included.</b> Your plan covers the work. The things your project runs on &mdash; domain, hosting, and any paid services it connects to &mdash; stay in your name and are billed to you directly. <a href="terms.html" style="color:var(--mute)">What that means</a></p>
      </div>

      <div class="hero-art">
        <img src="assets/mascot-coding.png" alt="The Nerd, coding at a laptop">
        <a class="fav" href="#builds" aria-label="See what we build"><svg viewBox="0 0 24 24"><polyline points="6 9 12 15 18 9"/></svg></a>
      </div>
    </section>

    <section id="film">
      <div class="sec-head"><h2>Under a minute on how this works</h2></div>
      <article class="panel film-panel">
        <video class="film" controls preload="none" playsinline
               poster="assets/nor-poster.jpg" width="1920" height="1080">
          <source src="assets/nor-explainer-720.mp4" type="video/mp4" media="(max-width:768px)">
          <source src="assets/nor-explainer.mp4" type="video/mp4">
          <track kind="captions" src="assets/nor-explainer.vtt" srclang="en" label="English" default>
          <p class="film-fallback">Your browser can&rsquo;t play this one. <a href="assets/nor-explainer.mp4">Download the film</a> instead.</p>
        </video>
      </article>
    </section>

    <section id="builds">
      <div class="sec-head">
        <h2>What your nerd builds</h2>
        <div class="arrows">
          <button class="arrow" data-scroll="-1" data-target="scroller" aria-label="Scroll left"><svg viewBox="0 0 24 24"><polyline points="15 18 9 12 15 6"/></svg></button>
          <button class="arrow" data-scroll="1" data-target="scroller" aria-label="Scroll right"><svg viewBox="0 0 24 24"><polyline points="9 18 15 12 9 6"/></svg></button>
        </div>
      </div>
      <div class="scroller" id="scroller">
{chr(10).join(cards)}
      </div>
    </section>

    <section>
      <div class="sec-head"><h2>How it works</h2></div>
      <article class="panel">
        <ol class="steps">
          <li><b style="color:var(--ink)">Subscribe</b><br>Pick your plan and get instant access to your own request board.</li>
          <li><b style="color:var(--ink)">Request</b><br>Add as many requests as you like. Your queue is bottomless.</li>
          <li><b style="color:var(--ink)">We build</b><br>Your nerd works them one at a time and sends updates as things ship.</li>
          <li><b style="color:var(--ink)">Review &amp; repeat</b><br>Love it? Queue the next one. Tweaks? Send it back. Forever.</li>
        </ol>
        <div class="note" style="margin-top:18px">One request at a time. Finish one, the next starts automatically &mdash; reprioritize the queue whenever you want.</div>
      </article>
    </section>

{TRUST}

{cta("")}'''
    write("index.html", document("", extra, title, desc, None, "Build", body))


# --------------------------------------------------------------------------
# booking.html - where the link in the confirmation email lands
# --------------------------------------------------------------------------
def build_booking_manage():
    """Move or cancel a call. Nothing here is guessable: the page is useless
    without the 64-hex token from the email, and the token is the only
    credential, so there is no account to make and no password to forget."""
    if not BOOKING_API:
        return
    title = "Your call &mdash; Nerd On Retainer"
    desc = ("Move or cancel your free Nerd On Retainer consultation. "
            "No account needed.")
    extra = '<meta name="robots" content="noindex,nofollow">\n'
    body = f'''    <section class="hero solo">
      <div class="hero-copy">
        <span class="kick"><i></i> Your booking</span>
        <h1>Your call.</h1>
        <p class="hero-sub">Move it or cancel it. Takes one click, costs nothing, and beats a no-show every time.</p>
      </div>
    </section>

    <div class="cols cols-main-first">
      <article class="panel bk-panel bk-manage-panel" data-booking-manage data-api="{BOOKING_API}">
        <p class="bk-loading">Looking up your call&hellip;</p>
      </article>
      <aside class="side">
        <div class="panel">
          <h3>Something else?</h3>
          <p>If you need to talk before then, just reply to the confirmation email &mdash; a human reads it.</p>
          <p style="margin-top:16px"><a class="btn btn-ghost btn-sm" href="consultation.html">Back to consultations</a></p>
        </div>
      </aside>
    </div>'''
    write("booking.html",
          document("", extra, title, desc, None, "Talk", body).replace(
              "</body>", '<script src="booking.js"></script>\n</body>'))


print("Building v2 pages...")
build_home()
build_services_hub()
build_service_pages()
build_consultation()
build_booking_manage()
build_blog()
build_article()
build_portal_login()
build_legal("privacy.html", "Legal")
build_legal("terms.html", "Legal")
build_legal("delete-account.html", "Legal")
if not CHECK:
    print(f"wrote {len(written)} pages")
