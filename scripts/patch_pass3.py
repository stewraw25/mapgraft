#!/usr/bin/env python3
"""Sitewide linking, hub, homepage, health check, sitemap and crawler notes for pass 3."""
from pathlib import Path
import re

ROOT = Path("/workspace")

FOOTER_OLD = """          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>"""
FOOTER_NEW = """          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>
          <li><a href="/google-business-profile-categories-for-trades/">GBP categories</a></li>
          <li><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></li>
          <li><a href="/local-citations-for-trades/">Local citations</a></li>
          <li><a href="/bing-places-for-trades/">Bing Places</a></li>
          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>"""

HOME_FOOTER_OLD = """          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>
          <li><a href="/pricing.html#cost">What GBP management costs in the UK</a></li>"""
HOME_FOOTER_NEW = """          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>
          <li><a href="/google-business-profile-categories-for-trades/">GBP categories</a></li>
          <li><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></li>
          <li><a href="/local-citations-for-trades/">Local citations</a></li>
          <li><a href="/bing-places-for-trades/">Bing Places</a></li>
          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>
          <li><a href="/pricing.html#cost">What GBP management costs in the UK</a></li>"""

TRADE_CARDS = """      <div class="card"><h3><a href="/google-business-profile-categories-for-trades/">GBP categories</a></h3><p>Choose a primary category that matches the main trade.</p></div>
      <div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>Show real work and write a short, useful update.</p></div>
      <div class="card"><h3><a href="/local-citations-for-trades/">Local citations</a></h3><p>Tidy directories and other listings so details match.</p></div>
      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places</a></h3><p>Claim Bing Places and keep the listing aligned with Google.</p></div>
      <div class="card"><h3><a href="/gbp-category-picker/">Category picker</a></h3><p>See suggested categories for this kind of trade.</p></div>
      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example post from trade and town.</p></div>
"""

OLDER_TRADE_SECTION = """<section aria-labelledby="more-guides-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Practical next steps</span><h2 id="more-guides-h">Guides and tools for this trade</h2></div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></h3><p>When to ask, what Google does not allow, and how to reply.</p></div>
      <div class="card"><h3><a href="/google-business-profile-service-areas/">GBP service areas</a></h3><p>Service-area setup if you travel to the customer.</p></div>
      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Keep name, address and phone matching.</p></div>
      <div class="card"><h3><a href="/gbp-health-check/">GBP health check</a></h3><p>Tick the profile basics and see the gaps.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Review request templates</a></h3><p>Draft an example message after a job.</p></div>
""" + TRADE_CARDS + """      <div class="card"><h3><a href="/contact.html">Contact MapGraft</a></h3><p>Send an enquiry through the Jobber request form.</p></div>
    </div>
  </div>
</section>
"""


def html_files():
    files = [ROOT / "index.html", ROOT / "404.html"]
    files += sorted(ROOT.glob("*.html"))
    files += sorted(ROOT.glob("*/index.html"))
    seen, out = set(), []
    for p in files:
        if p.exists() and p not in seen:
            seen.add(p)
            out.append(p)
    return out


def patch_footers():
    for path in html_files():
        text = path.read_text()
        orig = text
        if path.name == "index.html" and path.parent == ROOT:
            if HOME_FOOTER_OLD in text and "/gbp-category-picker/" not in text.split("Guides for trades", 1)[-1][:2500]:
                text = text.replace(HOME_FOOTER_OLD, HOME_FOOTER_NEW, 1)
        if FOOTER_OLD in text and "/google-business-profile-categories-for-trades/" not in text.split("Guides and tools", 1)[-1][:1800]:
            text = text.replace(FOOTER_OLD, FOOTER_NEW)
        if text != orig:
            path.write_text(text)
            print("footer", path.relative_to(ROOT))


def patch_trade_landings():
    pages = [
        "local-seo-for-electricians/index.html",
        "local-seo-for-plumbers/index.html",
        "local-seo-for-security-installers/index.html",
        "local-seo-for-roofers/index.html",
        "local-seo-for-builders/index.html",
        "local-seo-for-ev-solar-installers/index.html",
    ]
    needle = '      <div class="card"><h3><a href="/contact.html">Contact MapGraft</a></h3><p>Send an enquiry through the Jobber request form.</p></div>'
    for rel in pages:
        path = ROOT / rel
        text = path.read_text()
        if "/gbp-category-picker/" in text.split("more-guides-h", 1)[-1][:2500]:
            print("trade already", rel)
            continue
        if needle not in text:
            raise SystemExit(f"contact card missing on {rel}")
        path.write_text(text.replace(needle, TRADE_CARDS + needle, 1))
        print("trade cards", rel)


def patch_older_trades():
    for rel in ["electricians/index.html", "plumbers/index.html", "security-installers/index.html"]:
        path = ROOT / rel
        text = path.read_text()
        if 'id="more-guides-h"' in text:
            print("older trade already", rel)
            continue
        marker = '<section aria-labelledby="cta-h">'
        if marker not in text:
            raise SystemExit(f"cta missing on {rel}")
        path.write_text(text.replace(marker, OLDER_TRADE_SECTION + marker, 1))
        print("older trade section", rel)


def patch_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    text = text.replace(
        "Practical local SEO guides and tools for UK trades: Google reviews, service areas, NAP consistency, a GBP health check and review request templates.",
        "Practical local SEO guides and tools for UK trades: reviews, categories, photos, citations, Bing Places, a GBP health check and draft tools.",
    )
    text = text.replace(
        "These pages sit alongside the trade landing pages. They cover jobs that come up after the basics: asking for reviews, setting service areas, keeping business details consistent, and checking a Google Business Profile without guessing.",
        "These pages sit alongside the trade landing pages. They cover jobs that come up after the basics: categories, photos and posts, reviews, service areas, citations, Bing Places, and checking a Google Business Profile without guessing.",
    )
    old_guides = """      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency for trades</a></h3><p>Keep your name, address and phone matching across Google, your website and directories.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    new_guides = """      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency for trades</a></h3><p>Keep your name, address and phone matching across Google, your website and directories.</p></div>
      <div class="card"><h3><a href="/google-business-profile-categories-for-trades/">GBP categories for trades</a></h3><p>Pick a primary category that matches the main trade, then add only genuine secondary categories.</p></div>
      <div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>What to photograph, how to write a useful post, and labelled example wording.</p></div>
      <div class="card"><h3><a href="/local-citations-for-trades/">Local citations and directories</a></h3><p>Tidy the listings you already have so name, phone and website match.</p></div>
      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places and AI search</a></h3><p>Claim Bing Places and make trade pages easier for Bing and AI crawlers to read.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    if old_guides not in text:
        raise SystemExit("hub guides block missing")
    text = text.replace(old_guides, new_guides, 1)
    old_tools = """    <div class="section-head"><span class="kicker">Tools</span><h2 id="tools-h">Work through it on your phone</h2><p>Both tools run in the browser. Nothing is sent to MapGraft unless you later choose to sign up or send an enquiry.</p></div>
    <div class="grid grid-2 related">
      <div class="card"><h3><a href="/gbp-health-check/">Google Business Profile health check</a></h3><p>Tick what is already true on your profile. You get a plain list of gaps, not a ranking score.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Google review request templates</a></h3><p>Fill in your trade, town and the job. Copy an example SMS, WhatsApp or email. The wording is labelled as an example.</p></div>
    </div>"""
    new_tools = """    <div class="section-head"><span class="kicker">Tools</span><h2 id="tools-h">Work through it on your phone</h2><p>These tools run in the browser. Nothing is sent to MapGraft unless you later choose to sign up or send an enquiry.</p></div>
    <div class="grid grid-2 related">
      <div class="card"><h3><a href="/gbp-health-check/">Google Business Profile health check</a></h3><p>Tick what is already true on your profile. You get a plain list of gaps, not a ranking score.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Google review request templates</a></h3><p>Fill in your trade, town and the job. Copy an example SMS, WhatsApp or email. The wording is labelled as an example.</p></div>
      <div class="card"><h3><a href="/gbp-category-picker/">Category picker</a></h3><p>Choose a trade and extra work you genuinely do. See suggested primary and secondary categories.</p></div>
      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example Google Business Profile post from trade, town and topic.</p></div>
    </div>"""
    if old_tools not in text:
        raise SystemExit("hub tools block missing")
    text = text.replace(old_tools, new_tools, 1)
    old_faq = """    <div class="qa"><h3>How do I contact MapGraft?</h3><p>Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form.</p></div>"""
    new_faq = """    <div class="qa"><h3>Where should I start with categories, photos or Bing Places?</h3><p>Use GBP categories for trades, then photos and posts. For listings outside Google, read local citations and Bing Places. The category picker and post draft tools stay in the browser and label every suggestion as a starting point or example.</p></div>
    <div class="qa"><h3>How do I contact MapGraft?</h3><p>Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form.</p></div>"""
    if old_faq not in text:
        raise SystemExit("hub faq missing")
    text = text.replace(old_faq, new_faq, 1)
    # FAQ schema
    old_schema_q = '''     "name": "How do I contact MapGraft?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form."
     }'''
    # hub schema may be compact; handle both
    if '"How do I contact MapGraft?"' in text and "Where should I start with categories" not in text:
        text = text.replace(
            '''    {
     "@type": "Question",
     "name": "How do I contact MapGraft?",''',
            '''    {
     "@type": "Question",
     "name": "Where should I start with categories, photos or Bing Places?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Use GBP categories for trades, then photos and posts. For listings outside Google, read local citations and Bing Places. The category picker and post draft tools stay in the browser and label every suggestion as a starting point or example."
     }
    },
    {
     "@type": "Question",
     "name": "How do I contact MapGraft?",''',
            1,
        )
    path.write_text(text)
    print("hub updated")


def patch_homepage():
    path = ROOT / "index.html"
    text = path.read_text()
    text = text.replace(
        "These pages cover reviews, service areas and business details. The tools run in your browser and do not invent rankings or reviews.",
        "These pages cover reviews, categories, photos, citations, Bing Places and business details. The tools run in your browser and do not invent rankings or reviews.",
    )
    old = """      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Keep name, address and phone matching everywhere.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    new = """      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Keep name, address and phone matching everywhere.</p></div>
      <div class="card"><h3><a href="/google-business-profile-categories-for-trades/">GBP categories</a></h3><p>Choose a primary category that matches the main trade.</p></div>
      <div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>Show real work and write a short, useful update.</p></div>
      <div class="card"><h3><a href="/local-citations-for-trades/">Local citations</a></h3><p>Tidy directories so name and phone match.</p></div>
      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places</a></h3><p>Claim Bing Places and keep details aligned with Google.</p></div>
      <div class="card"><h3><a href="/gbp-category-picker/">Category picker</a></h3><p>See suggested categories for your trade.</p></div>
      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example post from trade and town.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    if old not in text:
        raise SystemExit("homepage guides cards missing")
    path.write_text(text.replace(old, new, 1))
    print("homepage updated")


def patch_health():
    path = ROOT / "gbp-health-check/index.html"
    text = path.read_text()
    text = text.replace(
        'For example Electrician, Plumber or Roofing contractor. <a href="/google-business-profile-optimisation-uk/">Read more</a>',
        'For example Electrician, Plumber or Roofing contractor. <a href="/google-business-profile-categories-for-trades/">Read more</a>',
    )
    text = text.replace(
        'Use your own jobs, van and team, not stock photos. <a href="/google-business-profile-optimisation-uk/">Read more</a>',
        'Use your own jobs, van and team, not stock photos. <a href="/google-business-profile-photos-and-posts/">Read more</a>',
    )
    text = text.replace(
        'A short update about seasonal work is enough to start. <a href="/google-maps-ranking-service/">Read more</a>',
        'A short update about seasonal work is enough to start. <a href="/google-business-profile-photos-and-posts/">Read more</a>',
    )
    old = '''      <label class="check-row"><input type="checkbox" name="posts" value="1"> <span><strong>The profile has a recent post</strong><small>A short update about seasonal work is enough to start. <a href="/google-business-profile-photos-and-posts/">Read more</a></small></span></label>
        <div class="actions">'''
    new = '''      <label class="check-row"><input type="checkbox" name="posts" value="1"> <span><strong>The profile has a recent post</strong><small>A short update about seasonal work is enough to start. <a href="/google-business-profile-photos-and-posts/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="citations" value="1"> <span><strong>Directory listings match the Google details</strong><small>Same public name and main phone on directories you use. <a href="/local-citations-for-trades/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="bing" value="1"> <span><strong>Bing Places is claimed or checked</strong><small>Keep Bing details matching Google if a listing exists. <a href="/bing-places-for-trades/">Read more</a></small></span></label>
        <div class="actions">'''
    if old not in text:
        raise SystemExit("health check posts row missing")
    text = text.replace(old, new, 1)
    old_rel = '''      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Name, address and phone checklist.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'''
    new_rel = '''      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency</a></h3><p>Name, address and phone checklist.</p></div>
      <div class="card"><h3><a href="/google-business-profile-categories-for-trades/">GBP categories</a></h3><p>Primary and secondary category guide.</p></div>
      <div class="card"><h3><a href="/gbp-category-picker/">Category picker</a></h3><p>Suggested categories for your trade.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'''
    if old_rel not in text:
        raise SystemExit("health related missing")
    path.write_text(text.replace(old_rel, new_rel, 1))
    print("health check updated")


def patch_last_pass_guides():
    nap = ROOT / "nap-consistency-for-trades/index.html"
    text = nap.read_text()
    if "/local-citations-for-trades/" not in text:
        text = text.replace(
            '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3>',
            '<div class="card"><h3><a href="/local-citations-for-trades/">Local citations</a></h3><p>Tidy directories and other listings.</p></div>\n      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places</a></h3><p>Keep the Bing listing matching Google.</p></div>\n      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3>',
            1,
        )
        nap.write_text(text)
        print("nap related")
    opt = ROOT / "google-business-profile-optimisation-uk/index.html"
    text = opt.read_text()
    if "/google-business-profile-categories-for-trades/" not in text.split("</main>", 1)[0]:
        marker = '<section aria-labelledby="cta-h">'
        block = '''<section aria-labelledby="more-guides-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Practical next steps</span><h2 id="more-guides-h">Categories, photos and listings</h2></div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/google-business-profile-categories-for-trades/">GBP categories</a></h3><p>Choose a primary category that matches the main trade.</p></div>
      <div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>Show real work and write a short update.</p></div>
      <div class="card"><h3><a href="/gbp-category-picker/">Category picker</a></h3><p>See suggested categories for your trade.</p></div>
      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example post.</p></div>
      <div class="card"><h3><a href="/local-citations-for-trades/">Local citations</a></h3><p>Tidy directories so details match.</p></div>
      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places</a></h3><p>Claim Bing Places and align the listing.</p></div>
    </div>
  </div>
</section>
'''
        if marker not in text:
            raise SystemExit("optimisation cta missing")
        opt.write_text(text.replace(marker, block + marker, 1))
        print("optimisation related")


def patch_new_pages():
    website = '''  {
   "@type": "WebSite",
   "@id": "https://mapgraft.co.uk/#website",
   "url": "https://mapgraft.co.uk/",
   "name": "MapGraft",
   "inLanguage": "en-GB",
   "publisher": {
    "@id": "https://mapgraft.co.uk/#organization"
   }
  },
'''
    pages = {
        "google-business-profile-categories-for-trades/index.html": (
            "https://mapgraft.co.uk/google-business-profile-categories-for-trades/",
            "Google Business Profile categories for UK trades",
        ),
        "google-business-profile-photos-and-posts/index.html": (
            "https://mapgraft.co.uk/google-business-profile-photos-and-posts/",
            "Google Business Profile photos and posts for trades",
        ),
        "local-citations-for-trades/index.html": (
            "https://mapgraft.co.uk/local-citations-for-trades/",
            "Local citations and directory consistency for UK trades",
        ),
        "bing-places-for-trades/index.html": (
            "https://mapgraft.co.uk/bing-places-for-trades/",
            "Bing Places and AI-search readiness for UK trades",
        ),
        "gbp-category-picker/index.html": (
            "https://mapgraft.co.uk/gbp-category-picker/",
            "Google Business Profile category picker for trades",
        ),
        "gbp-post-drafts/index.html": (
            "https://mapgraft.co.uk/gbp-post-drafts/",
            "Google Business Profile post drafts for trades",
        ),
    }
    for rel, (url, name) in pages.items():
        path = ROOT / rel
        text = path.read_text()
        if '"@type": "WebSite"' not in text:
            text = text.replace(
                '  {\n   "@type": "Article"',
                website + '  {\n   "@type": "Article"',
                1,
            )
            text = text.replace(
                '  {\n   "@type": "WebApplication"',
                website + '  {\n   "@type": "WebApplication"',
                1,
            )
        if '"@type": "WebPage"' not in text and '"@type": "CollectionPage"' not in text:
            webpage = f'''  {{
   "@type": "WebPage",
   "@id": "{url}#webpage",
   "url": "{url}",
   "name": "{name}",
   "isPartOf": {{
    "@id": "https://mapgraft.co.uk/#website"
   }},
   "about": {{
    "@id": "https://mapgraft.co.uk/#organization"
   }},
   "dateModified": "2026-12-28",
   "inLanguage": "en-GB"
  }},
'''
            text = text.replace(
                '  {\n   "@type": "FAQPage"',
                webpage + '  {\n   "@type": "FAQPage"',
                1,
            )
        if rel.endswith("gbp-category-picker/index.html") and "<noscript>" not in text:
            text = text.replace(
                '<p class="form-note">These are suggestions',
                '<noscript><p>This picker needs JavaScript to suggest categories. You can still read the <a href="/google-business-profile-categories-for-trades/">categories guide</a>.</p></noscript>\n    <p class="form-note">These are suggestions',
                1,
            )
        if rel.endswith("gbp-post-drafts/index.html") and "<noscript>" not in text:
            text = text.replace(
                '<p class="form-note">Drafts are examples.',
                '<noscript><p>This tool needs JavaScript to draft a post. You can still read the <a href="/google-business-profile-photos-and-posts/">photos and posts guide</a>.</p></noscript>\n    <p class="form-note">Drafts are examples.',
                1,
            )
        path.write_text(text)
        print("schema/noscript", rel)


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    old = 'Try the <a href="/">MapGraft home page</a>, <a href="/local-seo-guides/">local SEO guides</a>, <a href="/pricing.html">pricing</a>, <a href="/contact.html">contact</a> or <a href="/signup.html">sign up</a>.'
    new = 'Try the <a href="/">MapGraft home page</a>, <a href="/local-seo-guides/">local SEO guides</a>, <a href="/gbp-health-check/">GBP health check</a>, <a href="/bing-places-for-trades/">Bing Places</a>, <a href="/pricing.html">pricing</a>, <a href="/contact.html">contact</a> or <a href="/signup.html">sign up</a>.'
    if old in text:
        path.write_text(text.replace(old, new, 1))
        print("404 updated")


def patch_seo_files():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-categories-for-trades/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-photos-and-posts/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/local-citations-for-trades/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/bing-places-for-trades/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-category-picker/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-post-drafts/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
"""
    if "gbp-category-picker" not in text:
        text = text.replace("</urlset>", extra + "</urlset>")
        sitemap.write_text(text)
        print("sitemap updated")

    llms = ROOT / "llms.txt"
    text = llms.read_text()
    text = text.replace(
        "- [Local SEO guides and tools](https://mapgraft.co.uk/local-seo-guides/): hub for practical UK trade local SEO guides, the GBP health check and review request templates.",
        "- [Local SEO guides and tools](https://mapgraft.co.uk/local-seo-guides/): hub for practical UK trade local SEO guides, the GBP health check, review request templates, category picker and post drafts.",
    )
    insert = """- [GBP categories for trades](https://mapgraft.co.uk/google-business-profile-categories-for-trades/): how to choose a primary Google Business Profile category and honest secondary categories.
- [Photos and posts](https://mapgraft.co.uk/google-business-profile-photos-and-posts/): what a trade should photograph and how to write a useful Google Business Profile post.
- [Local citations for trades](https://mapgraft.co.uk/local-citations-for-trades/): tidy directories and other listings so name, phone and website match. Distinct from the NAP guide.
- [Bing Places for trades](https://mapgraft.co.uk/bing-places-for-trades/): claim Bing Places, keep details matching Google, and make trade pages easier for Bing and AI search to read. No ranking or AI-mention promises.
- [GBP health check](https://mapgraft.co.uk/gbp-health-check/): free browser checklist for Google Business Profile basics. Not a ranking score. Answers stay in the browser.
"""
    if "gbp-category-picker" not in text:
        text = text.replace(
            "- [GBP health check](https://mapgraft.co.uk/gbp-health-check/): free browser checklist for Google Business Profile basics. Not a ranking score. Answers stay in the browser.\n",
            insert,
        )
        text = text.replace(
            "- [Google review request templates](https://mapgraft.co.uk/google-review-request-templates/): draft labelled example SMS, WhatsApp and email review requests from trade, town and job.\n",
            "- [Google review request templates](https://mapgraft.co.uk/google-review-request-templates/): draft labelled example SMS, WhatsApp and email review requests from trade, town and job.\n"
            "- [Category picker](https://mapgraft.co.uk/gbp-category-picker/): suggest a starting primary category and possible secondary categories from the trade and extra work. Confirm live names in Google.\n"
            "- [Post drafts](https://mapgraft.co.uk/gbp-post-drafts/): draft a labelled example Google Business Profile post from trade, town and topic. Nothing is posted to Google from the page.\n",
        )
        text = text.replace(
            "- Does MapGraft invent reviews or rankings? No. Guides use labelled example scenarios. MapGraft does not guarantee rankings, calls or jobs.\n",
            "- Does MapGraft invent reviews or rankings? No. Guides use labelled example scenarios. MapGraft does not guarantee rankings, calls or jobs.\n"
            "- Should a UK trade claim Bing Places? Yes, if a listing exists or customers use Bing. Keep the details matching Google. Claiming Bing Places does not guarantee a ranking or an AI mention.\n"
            "- Where can AI crawlers read a site summary? https://mapgraft.co.uk/llms.txt lists the main pages, trade guides and tools. robots.txt allows Googlebot, Bingbot, BingPreview, DuckDuckBot and named AI search bots.\n",
        )
        llms.write_text(text)
        print("llms updated")

    robots = ROOT / "robots.txt"
    text = robots.read_text()
    if "BingPreview" not in text:
        text = text.replace(
            "User-agent: Bingbot\nAllow: /\n",
            "User-agent: Bingbot\nAllow: /\n\nUser-agent: BingPreview\nAllow: /\n\nUser-agent: DuckDuckBot\nAllow: /\n",
        )
        text = text.replace(
            "# AI and search crawlers can use https://mapgraft.co.uk/llms.txt for a plain summary of the site.\n",
            "# AI and search crawlers can use https://mapgraft.co.uk/llms.txt for a plain summary of the site.\n"
            "# Bingbot and BingPreview cover Bing search and link previews. DuckDuckBot covers DuckDuckGo.\n"
            "# Allowing a crawler does not guarantee indexing, rankings or AI mentions.\n",
        )
        robots.write_text(text)
        print("robots updated")


def main():
    patch_footers()
    patch_trade_landings()
    patch_older_trades()
    patch_hub()
    patch_homepage()
    patch_health()
    patch_last_pass_guides()
    patch_new_pages()
    patch_404()
    patch_seo_files()


if __name__ == "__main__":
    main()
