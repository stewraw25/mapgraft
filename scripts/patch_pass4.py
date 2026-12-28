#!/usr/bin/env python3
"""Link pass-4 guides from hub, footer, related pages, sitemap and llms.txt."""
from pathlib import Path

ROOT = Path("/workspace")

FOOTER_OLD = """          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>"""
FOOTER_NEW = """          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>
          <li><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></li>
          <li><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></li>
          <li><a href="/gbp-suspension-and-reinstatement/">GBP suspension</a></li>
          <li><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></li>"""

HOME_FOOTER_OLD = """          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>
          <li><a href="/pricing.html#cost">What GBP management costs in the UK</a></li>"""
HOME_FOOTER_NEW = """          <li><a href="/gbp-category-picker/">Category picker</a></li>
          <li><a href="/gbp-post-drafts/">Post drafts</a></li>
          <li><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></li>
          <li><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></li>
          <li><a href="/gbp-suspension-and-reinstatement/">GBP suspension</a></li>
          <li><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></li>
          <li><a href="/pricing.html#cost">What GBP management costs in the UK</a></li>"""

TRADE_CARDS = """      <div class="card"><h3><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></h3><p>Claim an Apple Maps place card only when customers can visit.</p></div>
      <div class="card"><h3><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></h3><p>Keep one profile per business and deal with extras.</p></div>
      <div class="card"><h3><a href="/gbp-suspension-and-reinstatement/">GBP suspension</a></h3><p>What to do if Google suspends the profile.</p></div>
      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already shown on the website.</p></div>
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
        if path == ROOT / "index.html":
            if HOME_FOOTER_OLD in text:
                text = text.replace(HOME_FOOTER_OLD, HOME_FOOTER_NEW, 1)
        elif FOOTER_OLD in text and "/apple-business-connect-for-trades/" not in text.split("Guides and tools", 1)[-1][:2200]:
            text = text.replace(FOOTER_OLD, FOOTER_NEW)
        if text != orig:
            path.write_text(text)
            print("footer", path.relative_to(ROOT))


def patch_trade_pages():
    pages = list(ROOT.glob("local-seo-for-*/index.html")) + [
        ROOT / "electricians/index.html",
        ROOT / "plumbers/index.html",
        ROOT / "security-installers/index.html",
    ]
    needle = '      <div class="card"><h3><a href="/contact.html">Contact MapGraft</a></h3><p>Send an enquiry through the Jobber request form.</p></div>'
    for path in pages:
        if path.parent.name == "local-seo-for-tradesmen":
            continue
        text = path.read_text()
        if "/apple-business-connect-for-trades/" in text.split("more-guides-h", 1)[-1][:4000]:
            print("trade already", path.relative_to(ROOT))
            continue
        if needle not in text:
            print("skip no contact card", path.relative_to(ROOT))
            continue
        path.write_text(text.replace(needle, TRADE_CARDS + needle, 1))
        print("trade cards", path.relative_to(ROOT))


def patch_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    text = text.replace(
        "These pages sit alongside the trade landing pages. They cover jobs that come up after the basics: categories, photos and posts, reviews, service areas, citations, Bing Places, and checking a Google Business Profile without guessing.",
        "These pages sit alongside the trade landing pages. They cover jobs that come up after the basics: categories, photos and posts, reviews, service areas, citations, Bing Places, Apple Maps, duplicate listings, suspensions, website schema, and checking a Google Business Profile without guessing.",
    )
    old = """      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places and AI search</a></h3><p>Claim Bing Places and make trade pages easier for Bing and AI crawlers to read.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    new = """      <div class="card"><h3><a href="/bing-places-for-trades/">Bing Places and AI search</a></h3><p>Claim Bing Places and make trade pages easier for Bing and AI crawlers to read.</p></div>
      <div class="card"><h3><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></h3><p>Claim an Apple Maps place card, and when a home-based trade should not publish a residential address.</p></div>
      <div class="card"><h3><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></h3><p>Google allows one profile per business. How to deal with extras without creating another one.</p></div>
      <div class="card"><h3><a href="/gbp-suspension-and-reinstatement/">GBP suspension and reinstatement</a></h3><p>What to do if Google suspends the profile, using Google's appeals tool. No reinstatement promise.</p></div>
      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already shown on the website. No ranking promise.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    if old not in text:
        raise SystemExit("hub guides block missing")
    text = text.replace(old, new, 1)
    old_faq = """    <div class="qa"><h3>How do I contact MapGraft?</h3><p>Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form.</p></div>"""
    new_faq = """    <div class="qa"><h3>Where should I look if Maps is missing, duplicated or suspended?</h3><p>Start with the Maps troubleshooting list, then the duplicate listings and suspension guides. For Apple Maps, read Apple Business Connect. For website markup, read LocalBusiness schema. None of these pages promise a ranking or reinstatement.</p></div>
    <div class="qa"><h3>How do I contact MapGraft?</h3><p>Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form.</p></div>"""
    if old_faq not in text:
        raise SystemExit("hub faq missing")
    text = text.replace(old_faq, new_faq, 1)
    if "Where should I look if Maps is missing" not in text.split("FAQPage", 1)[-1][:2500]:
        text = text.replace(
            '''    {
     "@type": "Question",
     "name": "How do I contact MapGraft?",''',
            '''    {
     "@type": "Question",
     "name": "Where should I look if Maps is missing, duplicated or suspended?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Start with the Maps troubleshooting list, then the duplicate listings and suspension guides. For Apple Maps, read Apple Business Connect. For website markup, read LocalBusiness schema. None of these pages promise a ranking or reinstatement."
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
        "These pages cover reviews, categories, photos, citations, Bing Places and business details. The tools run in your browser and do not invent rankings or reviews.",
        "These pages cover reviews, categories, photos, citations, Bing Places, Apple Maps, duplicate listings, suspensions, schema and business details. The tools run in your browser and do not invent rankings or reviews.",
    )
    old = """      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example post from trade and town.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    new = """      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example post from trade and town.</p></div>
      <div class="card"><h3><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></h3><p>Claim an Apple Maps place card when customers can visit.</p></div>
      <div class="card"><h3><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></h3><p>Keep one profile per business.</p></div>
      <div class="card"><h3><a href="/gbp-suspension-and-reinstatement/">GBP suspension</a></h3><p>Appeal a suspended profile without creating a new one.</p></div>
      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    if old not in text:
        raise SystemExit("homepage cards missing")
    path.write_text(text.replace(old, new, 1))
    print("homepage updated")


def patch_related():
    maps = ROOT / "why-is-my-business-not-showing-on-google-maps/index.html"
    text = maps.read_text()
    text = text.replace(
        "Search your business name and old details on Maps and ask Google to deal with duplicates.",
        'Search your business name and old details on Maps and ask Google to deal with duplicates. See <a href="/duplicate-google-business-listings/">duplicate Google listings</a>.',
    )
    text = text.replace(
        "Check your email and the profile for notices from Google.",
        'Check your email and the profile for notices from Google. See <a href="/gbp-suspension-and-reinstatement/">GBP suspension and reinstatement</a>.',
    )
    old = '''      <div class="card"><h3><a href="/how-it-works.html">How MapGraft works</a></h3><p>Set-up, the monthly routine, how reviews are handled and the optional missed-call text-back.</p></div>'''
    new = '''      <div class="card"><h3><a href="/duplicate-google-business-listings/">Duplicate Google listings</a></h3><p>One profile per business, and how to deal with extras.</p></div>
      <div class="card"><h3><a href="/gbp-suspension-and-reinstatement/">GBP suspension</a></h3><p>Appeal a suspended profile without creating a new one.</p></div>
      <div class="card"><h3><a href="/how-it-works.html">How MapGraft works</a></h3><p>Set-up, the monthly routine, how reviews are handled and the optional missed-call text-back.</p></div>'''
    if old not in text:
        raise SystemExit("maps related missing")
    maps.write_text(text.replace(old, new, 1))
    print("maps related")

    bing = ROOT / "bing-places-for-trades/index.html"
    text = bing.read_text()
    old = '''      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'''
    new = '''      <div class="card"><h3><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></h3><p>Claim an Apple Maps place card when customers can visit.</p></div>
      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'''
    if old not in text:
        raise SystemExit("bing related missing")
    bing.write_text(text.replace(old, new, 1))
    print("bing related")

    cites = ROOT / "local-citations-for-trades/index.html"
    text = cites.read_text()
    if "/apple-business-connect-for-trades/" not in text.split("Related guides", 1)[-1][:2000]:
        text = text.replace(
            '<div class="card"><h3><a href="/bing-places-for-trades/">Bing Places for trades</a></h3><p>Claim and align a Bing listing.</p></div>',
            '<div class="card"><h3><a href="/bing-places-for-trades/">Bing Places for trades</a></h3><p>Claim and align a Bing listing.</p></div>\n      <div class="card"><h3><a href="/apple-business-connect-for-trades/">Apple Business Connect</a></h3><p>Claim an Apple Maps place card when customers can visit.</p></div>',
            1,
        )
        cites.write_text(text)
        print("citations related")

    health = ROOT / "gbp-health-check/index.html"
    text = health.read_text()
    old = '''      <label class="check-row"><input type="checkbox" name="bing" value="1"> <span><strong>Bing Places is claimed or checked</strong><small>Keep Bing details matching Google if a listing exists. <a href="/bing-places-for-trades/">Read more</a></small></span></label>
        <div class="actions">'''
    new = '''      <label class="check-row"><input type="checkbox" name="bing" value="1"> <span><strong>Bing Places is claimed or checked</strong><small>Keep Bing details matching Google if a listing exists. <a href="/bing-places-for-trades/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="duplicates" value="1"> <span><strong>There is only one live Google profile for the business</strong><small>Search the current and old name and phone on Maps. <a href="/duplicate-google-business-listings/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="apple" value="1"> <span><strong>Apple Maps is claimed only if customers can visit</strong><small>Do not publish a home address just to get a pin. <a href="/apple-business-connect-for-trades/">Read more</a></small></span></label>
        <div class="actions">'''
    if old not in text:
        raise SystemExit("health check bing row missing")
    health.write_text(text.replace(old, new, 1))
    print("health check updated")


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    old = '<a href="/bing-places-for-trades/">Bing Places</a>'
    new = '<a href="/bing-places-for-trades/">Bing Places</a>, <a href="/gbp-suspension-and-reinstatement/">GBP suspension</a>'
    if old in text and "gbp-suspension" not in text:
        path.write_text(text.replace(old, new, 1))
        print("404 updated")


def patch_seo_files():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/apple-business-connect-for-trades/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/duplicate-google-business-listings/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-suspension-and-reinstatement/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/local-business-schema-for-trades/</loc>
    <lastmod>2026-12-28</lastmod>
  </url>
"""
    if "apple-business-connect-for-trades" not in text:
        sitemap.write_text(text.replace("</urlset>", extra + "</urlset>"))
        print("sitemap updated")

    llms = ROOT / "llms.txt"
    text = llms.read_text()
    insert = """- [Apple Business Connect for trades](https://mapgraft.co.uk/apple-business-connect-for-trades/): claim an Apple Maps place card in Apple Business, formerly Apple Business Connect. Do not publish a home address just to get a pin.
- [Duplicate Google Business listings](https://mapgraft.co.uk/duplicate-google-business-listings/): Google allows one profile per business. How to deal with extras without creating another profile.
- [GBP suspension and reinstatement](https://mapgraft.co.uk/gbp-suspension-and-reinstatement/): what to do if Google suspends a profile, using Google's appeals tool. No reinstatement promise.
- [LocalBusiness schema for trades](https://mapgraft.co.uk/local-business-schema-for-trades/): mark up business facts already shown on the website. No ranking or rich-result promise.
"""
    if "apple-business-connect-for-trades" not in text:
        text = text.replace(
            "- [Post drafts](https://mapgraft.co.uk/gbp-post-drafts/): draft a labelled example Google Business Profile post from trade, town and topic. Nothing is posted to Google from the page.\n",
            "- [Post drafts](https://mapgraft.co.uk/gbp-post-drafts/): draft a labelled example Google Business Profile post from trade, town and topic. Nothing is posted to Google from the page.\n"
            + insert,
        )
        text = text.replace(
            "- Where can AI crawlers read a site summary?",
            "- Should a home-based trade put a home address on Apple Maps? Apple's location guidance treats residential and mobile businesses as not eligible for a location record. Do not publish a home address just to get a pin.\n"
            "- What if Google suspends a Business Profile? Follow Google's guidelines, do not create a new profile for the same business, and use Google's appeals tool. MapGraft does not guarantee reinstatement.\n"
            "- Where can AI crawlers read a site summary?",
        )
        llms.write_text(text)
        print("llms updated")


def main():
    patch_footers()
    patch_trade_pages()
    patch_hub()
    patch_homepage()
    patch_related()
    patch_404()
    patch_seo_files()


if __name__ == "__main__":
    main()
