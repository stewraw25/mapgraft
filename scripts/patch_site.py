#!/usr/bin/env python3
"""Sitewide overnight patches: nav, footer, homepage hub, thinner trade pages, privacy, 404."""
from pathlib import Path
import re

ROOT = Path("/workspace")
JOBBER = (
    "https://clienthub.getjobber.com/client_hubs/"
    "95b7c38d-bead-4cf4-9866-6d5ef1b0e25e/public/work_request/new"
)

NAV_INSERT = (
    '      <a href="/local-seo-guides/">Guides</a>\n'
    '      <a href="/contact.html">Contact</a>\n'
)
NAV_INSERT_INLINE = '<a href="/local-seo-guides/">Guides</a><a href="/contact.html">Contact</a>'

FOOTER_GUIDES = """      <div>
        <h2>Guides and tools</h2>
        <ul>
          <li><a href="/local-seo-guides/">All local SEO guides</a></li>
          <li><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></li>
          <li><a href="/google-business-profile-service-areas/">GBP service areas</a></li>
          <li><a href="/nap-consistency-for-trades/">NAP consistency</a></li>
          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>
        </ul>
      </div>
"""

LOCAL_SEO_BLOCK = """      <div>
        <h2>Local SEO by Trade</h2>
        <ul>
          <li><a href="/local-seo-for-electricians/">Electricians</a></li>
          <li><a href="/local-seo-for-plumbers/">Plumbers</a></li>
          <li><a href="/local-seo-for-security-installers/">Security Installers</a></li>
          <li><a href="/local-seo-for-roofers/">Roofers</a></li>
          <li><a href="/local-seo-for-builders/">Builders</a></li>
          <li><a href="/local-seo-for-ev-solar-installers/">EV &amp; Solar</a></li>
        </ul>
      </div>
"""

SKIP_NEW = {
    "local-seo-guides/index.html",
    "how-to-get-google-reviews-for-trades/index.html",
    "google-business-profile-service-areas/index.html",
    "nap-consistency-for-trades/index.html",
    "gbp-health-check/index.html",
    "google-review-request-templates/index.html",
    "contact.html",
}


def html_files():
    files = [ROOT / "index.html", ROOT / "404.html"]
    files += list(ROOT.glob("*.html"))
    files += list(ROOT.glob("*/index.html"))
    out = []
    seen = set()
    for f in files:
        rel = str(f.relative_to(ROOT))
        if rel in seen or not f.exists():
            continue
        seen.add(rel)
        out.append(f)
    return out


def patch_nav(text):
    if 'href="/local-seo-guides/"' in text and 'href="/contact.html"' in text.split("<footer", 1)[0]:
        return text
    # multiline nav
    text2, n = re.subn(
        r'(<a href="/pricing.html"(?: aria-current="page")?>Pricing</a>\s*)',
        r"\1" + NAV_INSERT,
        text,
        count=1,
    )
    if n:
        return text2
    text2, n = re.subn(
        r'(<a href="/pricing.html">Pricing</a>)',
        r"\1" + NAV_INSERT_INLINE,
        text,
        count=1,
    )
    return text2


def patch_footer(text):
    if "Guides and tools" in text:
        # still add contact in pages list if missing
        if 'href="/contact.html"' not in text.split("<footer", 1)[-1]:
            text = text.replace(
                '<li><a href="/signup.html">Sign up</a></li>',
                '<li><a href="/signup.html">Sign up</a></li><li><a href="/contact.html">Contact</a></li>',
                1,
            )
        return text
    if "Local SEO by Trade" not in text and "<footer" in text:
        # insert Local SEO + guides before Small print
        text = re.sub(
            r'(<div>\s*<h2>Small print</h2>)',
            LOCAL_SEO_BLOCK + FOOTER_GUIDES + r"\1",
            text,
            count=1,
        )
    elif "<footer" in text:
        text = re.sub(
            r'(<div>\s*<h2>Small print</h2>)',
            FOOTER_GUIDES + r"\1",
            text,
            count=1,
        )
        # homepage uses different small print heading already handled
        if "Guides and tools" not in text:
            text = re.sub(
                r'(<h2>Small print</h2>)',
                FOOTER_GUIDES + r"        <h2>Small print</h2>",
                text,
                count=1,
            )
    if "<footer" in text and 'href="/contact.html"' not in text.split("<footer", 1)[-1]:
        if '<li><a href="/signup.html">Sign up</a></li>' in text.split("<footer", 1)[-1]:
            head, foot = text.split("<footer", 1)
            foot = foot.replace(
                '<li><a href="/signup.html">Sign up</a></li>',
                '<li><a href="/signup.html">Sign up</a></li>\n          <li><a href="/contact.html">Contact</a></li>',
                1,
            )
            text = head + "<footer" + foot
        elif '<li><a href="/signup.html">Sign up</a></li>' not in text:
            head, foot = text.split("<footer", 1)
            foot = foot.replace(
                "<h2>Pages</h2>",
                '<h2>Pages</h2>\n        <ul><li><a href="/contact.html">Contact</a></li></ul>',
                1,
            )
            text = head + "<footer" + foot
    return text


def add_og_alt(text):
    if 'property="og:image"' in text and 'property="og:image:alt"' not in text:
        text = text.replace(
            '<meta property="og:image" content="https://mapgraft.co.uk/assets/hero-poster.jpg">',
            '<meta property="og:image" content="https://mapgraft.co.uk/assets/hero-poster.jpg">\n<meta property="og:image:alt" content="MapGraft — Google Business Profile care for UK trades">',
            1,
        )
    return text


def enrich_org(text):
    old = '{"@type": "Organization", "@id": "https://mapgraft.co.uk/#organization", "name": "MapGraft", "url": "https://mapgraft.co.uk/", "email": "hello@mapgraft.co.uk"}'
    new = (
        '{"@type": "Organization", "@id": "https://mapgraft.co.uk/#organization", "name": "MapGraft", '
        '"url": "https://mapgraft.co.uk/", "logo": {"@type": "ImageObject", "url": "https://mapgraft.co.uk/assets/mapgraft-logo.png", "width": 512, "height": 512}, '
        '"email": "hello@mapgraft.co.uk", "areaServed": {"@type": "Country", "name": "United Kingdom"}, '
        '"contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": "hello@mapgraft.co.uk", "areaServed": "GB", "availableLanguage": "English"}}'
    )
    return text.replace(old, new)


def add_related_guides(text, trade_name):
    block = f"""
<section aria-labelledby="more-guides-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Practical next steps</span><h2 id="more-guides-h">Guides and tools for {trade_name}</h2></div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></h3><p>When to ask, what Google does not allow, and how to reply.</p></div>
      <div class="card"><h3><a href="/google-business-profile-service-areas/">GBP service areas</a></h3><p>Service-area setup if you travel to the customer.</p></div>
      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Keep name, address and phone matching.</p></div>
      <div class="card"><h3><a href="/gbp-health-check/">GBP health check</a></h3><p>Tick the profile basics and see the gaps.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Review request templates</a></h3><p>Draft an example message after a job.</p></div>
      <div class="card"><h3><a href="/contact.html">Contact MapGraft</a></h3><p>Send an enquiry through the Jobber request form.</p></div>
    </div>
  </div>
</section>
"""
    if "more-guides-h" in text:
        return text
    return text.replace('<section class="section-alt" aria-labelledby="cta-h">', block + '<section class="section-alt" aria-labelledby="cta-h">', 1)


def add_jobber_cta(text):
    if JOBBER in text:
        return text
    needle = '<a class="btn btn-ghost" href="/pricing.html">See prices</a>'
    insert = needle + f'\n        <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>'
    if needle in text:
        # only last occurrence in final CTA
        idx = text.rfind(needle)
        text = text[:idx] + insert + text[idx + len(needle) :]
    return text


def patch_homepage(text):
    text = text.replace(
        '<h2 id="trades-h">Built around how your customers search</h2>',
        '<h2 id="trades-h">Trades We Help</h2>',
    )
    text = text.replace(
        '<div class="trade"><h3>Roofers</h3><span class="lbl">High-intent Map Pack searches</span><ul class="chips"><li>roofer near me</li><li>roof repair + town</li><li>flat roof repair</li><li>guttering</li></ul><span class="lbl">Seasonal angles</span><p>Storm damage and slipped tiles through autumn and winter, gutter clearing after leaf fall, re-roofs in drier months.</p></div>',
        '<div class="trade"><h3><a href="/local-seo-for-roofers/">Roofers</a></h3><span class="lbl">High-intent Map Pack searches</span><ul class="chips"><li>roofer near me</li><li>roof repair + town</li><li>flat roof repair</li><li>guttering</li></ul><span class="lbl">Seasonal angles</span><p>Storm damage and slipped tiles through autumn and winter, gutter clearing after leaf fall, re-roofs in drier months.</p><a class="trade-more" href="/local-seo-for-roofers/">Local SEO for roofers →</a></div>',
    )
    text = text.replace(
        '<div class="trade"><h3>Builders &amp; Joiners</h3><span class="lbl">High-intent Map Pack searches</span><ul class="chips"><li>builder near me</li><li>extension builder + town</li><li>kitchen fitter</li><li>loft conversion</li></ul><span class="lbl">Seasonal angles</span><p>Planning extensions for spring, garden rooms and decking in summer, repairs after winter weather.</p></div>',
        '<div class="trade"><h3><a href="/local-seo-for-builders/">Builders &amp; Joiners</a></h3><span class="lbl">High-intent Map Pack searches</span><ul class="chips"><li>builder near me</li><li>extension builder + town</li><li>kitchen fitter</li><li>loft conversion</li></ul><span class="lbl">Seasonal angles</span><p>Planning extensions for spring, garden rooms and decking in summer, repairs after winter weather.</p><a class="trade-more" href="/local-seo-for-builders/">Local SEO for builders →</a></div>',
    )
    if "local-seo-for-ev-solar-installers" not in text.split('id="trades"', 1)[-1].split("</section>", 1)[0]:
        text = text.replace(
            '<div class="trade"><h3>Locksmiths &amp; Drain Engineers</h3>',
            '<div class="trade"><h3><a href="/local-seo-for-ev-solar-installers/">EV &amp; Solar installers</a></h3><span class="lbl">High-intent Map Pack searches</span><ul class="chips"><li>EV charger installer + town</li><li>solar panel installer near me</li><li>home battery storage</li><li>MCS solar installer</li></ul><span class="lbl">Seasonal angles</span><p>Spring and summer installs, grant and tariff questions, battery storage alongside solar.</p><a class="trade-more" href="/local-seo-for-ev-solar-installers/">Local SEO for EV &amp; solar →</a></div>\n      <div class="trade"><h3>Locksmiths &amp; Drain Engineers</h3>',
        )
    # link existing trade cards also to local SEO pages
    text = text.replace(
        '<a class="trade-more" href="/electricians/">For electricians →</a>',
        '<a class="trade-more" href="/electricians/">For electricians →</a> <a class="trade-more" href="/local-seo-for-electricians/">Local SEO guide →</a>',
    )
    text = text.replace(
        '<a class="trade-more" href="/plumbers/">For plumbers &amp; heating →</a>',
        '<a class="trade-more" href="/plumbers/">For plumbers &amp; heating →</a> <a class="trade-more" href="/local-seo-for-plumbers/">Local SEO guide →</a>',
    )
    text = text.replace(
        '<a class="trade-more" href="/security-installers/">For security installers →</a>',
        '<a class="trade-more" href="/security-installers/">For security installers →</a> <a class="trade-more" href="/local-seo-for-security-installers/">Local SEO guide →</a>',
    )
    hub = """
<section class="section-alt" id="guides-tools" aria-labelledby="guides-tools-h">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">Guides and tools</span>
      <h2 id="guides-tools-h">Practical local SEO help you can use today</h2>
      <p>These pages cover reviews, service areas and business details. The tools run in your browser and do not invent rankings or reviews.</p>
    </div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/gbp-health-check/">GBP health check</a></h3><p>Tick the profile basics and see the gaps. Not a ranking score.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Review request templates</a></h3><p>Draft an example SMS, WhatsApp or email after a job.</p></div>
      <div class="card"><h3><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></h3><p>When to ask, what Google does not allow, and how to reply.</p></div>
      <div class="card"><h3><a href="/google-business-profile-service-areas/">GBP service areas</a></h3><p>Service-area businesses, hidden addresses and towns you cover.</p></div>
      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Keep name, address and phone matching everywhere.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>
    </div>
    <div class="actions">
      <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>
    </div>
  </div>
</section>
"""
    if 'id="guides-tools"' not in text:
        text = text.replace('<section class="section-alt" id="roadmap"', hub + '<section class="section-alt" id="roadmap"', 1)
    # homepage footer guides
    if "How to get Google reviews" not in text:
        text = text.replace(
            '<li><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></li>',
            '<li><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></li>\n          <li><a href="/local-seo-guides/">All local SEO guides</a></li>\n          <li><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></li>\n          <li><a href="/gbp-health-check/">GBP health check</a></li>\n          <li><a href="/google-review-request-templates/">Review request templates</a></li>',
            1,
        )
    if 'href="/contact.html"' not in text.split("<footer", 1)[-1]:
        text = text.replace(
            '<li><a href="/signup.html">Sign up</a></li>\n          <li><a href="/#founding">Founding 20 deal</a></li>',
            '<li><a href="/signup.html">Sign up</a></li>\n          <li><a href="/contact.html">Contact</a></li>\n          <li><a href="/#founding">Founding 20 deal</a></li>',
            1,
        )
    return text


def patch_privacy(text):
    if "Jobber" in text:
        return text
    text = text.replace(
        "<li>Details about your business that you give us, such as services, areas covered, opening hours and accreditations.</li>",
        "<li>Details about your business that you give us, such as services, areas covered, opening hours and accreditations.</li>\n    <li>Enquiry details you send through the Jobber request form linked from the contact page. Jobber hosts that form. We use those details to reply to your enquiry.</li>",
    )
    text = text.replace(
        "Only with service providers needed to run the service, such as Google (where your profile is held), our email provider and our payment provider, and the text-back provider if you take the add-on. Each only receives what they need.",
        "Only with service providers needed to run the service, such as Google (where your profile is held), our email provider and our payment provider, Jobber (when you use the enquiry form linked from the contact page), and the text-back provider if you take the add-on. Each only receives what they need.",
    )
    return text


def write_404():
    src = (ROOT / "local-seo-for-plumbers/index.html").read_text()
    header_logo = re.search(
        r'(<a class="logo" href="/" aria-label="MapGraft home">.*?</a>)', src, re.S
    ).group(1)
    html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found — MapGraft</title>
<meta name="robots" content="noindex, follow">
<meta name="theme-color" content="#0d1117">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/flagship.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    {header_logo}
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    <nav class="nav" id="site-nav" aria-label="Main">
      <a href="/">Home</a>
      <a href="/how-it-works.html">How it works</a>
      <a href="/pricing.html">Pricing</a>
      <a href="/local-seo-guides/">Guides</a>
      <a href="/contact.html">Contact</a>
      <a href="/signup.html">Sign up</a>
      <a class="btn btn-primary btn-sm" href="/signup.html">Get started</a>
    </nav>
  </div>
</header>
<main id="main">
<section class="page-head">
  <div class="wrap">
    <h1>Page not found</h1>
    <p>That page doesn't exist. Try the <a href="/">MapGraft home page</a>, <a href="/local-seo-guides/">local SEO guides</a>, <a href="/pricing.html">pricing</a>, <a href="/contact.html">contact</a> or <a href="/signup.html">sign up</a>.</p>
  </div>
</section>
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="footer-bottom">Google and Google Business Profile are trade marks of Google LLC; MapGraft is not connected to or endorsed by Google. © 2026 MapGraft.</p>
  </div>
</footer>
<script src="/site.js" defer></script>
</body>
</html>
"""
    (ROOT / "404.html").write_text(html)
    print("rewrote 404.html")


THIN = {
    "local-seo-for-security-installers/index.html": "security installers",
    "local-seo-for-roofers/index.html": "roofers",
    "local-seo-for-builders/index.html": "builders",
    "local-seo-for-ev-solar-installers/index.html": "EV and solar installers",
}
FULLER = [
    "local-seo-for-electricians/index.html",
    "local-seo-for-plumbers/index.html",
]


def main():
    write_404()
    for path in html_files():
        rel = str(path.relative_to(ROOT))
        if rel in SKIP_NEW or rel == "404.html":
            continue
        text = path.read_text()
        orig = text
        text = patch_nav(text)
        if rel == "index.html":
            text = patch_homepage(text)
        else:
            text = patch_footer(text)
        text = add_og_alt(text)
        if rel in THIN:
            text = enrich_org(text)
            text = add_related_guides(text, THIN[rel])
            text = add_jobber_cta(text)
            # fuller OG descriptions
            text = text.replace(
                "Practical Google Business Profile advice.",
                "Practical Google Business Profile and Map Pack advice for UK trades.",
            )
        if rel in FULLER:
            text = add_related_guides(text, "this trade")
            text = add_jobber_cta(text)
        if rel == "privacy.html":
            text = patch_privacy(text)
        if rel in (
            "electricians/index.html",
            "plumbers/index.html",
            "security-installers/index.html",
        ):
            text = add_related_guides(text, "this trade")
            text = add_jobber_cta(text)
        if text != orig:
            path.write_text(text)
            print("patched", rel)
        else:
            print("unchanged", rel)


if __name__ == "__main__":
    main()
