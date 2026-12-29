#!/usr/bin/env python3
"""Link pass-5 guides and the service-list tool across the site."""
from pathlib import Path

ROOT = Path("/workspace")

FOOTER_OLD = '          <li><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></li>'
FOOTER_NEW = """          <li><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></li>
          <li><a href="/google-business-profile-verification/">GBP verification</a></li>
          <li><a href="/google-business-profile-business-name/">Business name</a></li>
          <li><a href="/google-business-profile-services/">GBP services</a></li>
          <li><a href="/google-business-profile-hours/">GBP hours</a></li>
          <li><a href="/gbp-service-list/">Service list</a></li>"""

TRADE_CARDS = """      <div class="card"><h3><a href="/google-business-profile-verification/">GBP verification</a></h3><p>Verify the profile with the method Google offers.</p></div>
      <div class="card"><h3><a href="/google-business-profile-business-name/">Business name</a></h3><p>Use the real trading name, not extra keywords.</p></div>
      <div class="card"><h3><a href="/google-business-profile-services/">GBP services</a></h3><p>List the jobs you actually do.</p></div>
      <div class="card"><h3><a href="/google-business-profile-hours/">GBP hours</a></h3><p>Publish the hours the phone is answered.</p></div>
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
        if FOOTER_OLD in text and "/google-business-profile-verification/" not in text.split("Guides", 1)[-1][-2500:]:
            path.write_text(text.replace(FOOTER_OLD, FOOTER_NEW))
            print("footer", path.relative_to(ROOT))
        elif FOOTER_OLD in text and path.name != "index.html":
            # homepage footer uses the same schema link; handle below if the first replace missed
            if "/google-business-profile-verification/" not in text:
                path.write_text(text.replace(FOOTER_OLD, FOOTER_NEW))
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
        if "/google-business-profile-verification/" in text.split("more-guides-h", 1)[-1][:5000]:
            print("trade already", path.relative_to(ROOT))
            continue
        if needle not in text:
            print("skip", path.relative_to(ROOT))
            continue
        path.write_text(text.replace(needle, TRADE_CARDS + needle, 1))
        print("trade", path.relative_to(ROOT))


def patch_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    text = text.replace(
        "Apple Maps, duplicate listings, suspensions, website schema, and checking a Google Business Profile without guessing.",
        "Apple Maps, duplicate listings, suspensions, website schema, verification, the business name, services, hours, and checking a Google Business Profile without guessing.",
    )
    old = """      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already shown on the website. No ranking promise.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    new = """      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already shown on the website. No ranking promise.</p></div>
      <div class="card"><h3><a href="/google-business-profile-verification/">GBP verification</a></h3><p>Verify the profile with the method Google offers. Do not create a second profile.</p></div>
      <div class="card"><h3><a href="/google-business-profile-business-name/">Business name</a></h3><p>Use the real trading name. Keep towns and keywords out of the name.</p></div>
      <div class="card"><h3><a href="/google-business-profile-services/">GBP services</a></h3><p>List the jobs customers can ask for. Distinct from categories.</p></div>
      <div class="card"><h3><a href="/google-business-profile-hours/">GBP hours</a></h3><p>Publish the hours the phone is answered, including bank holidays.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    if old not in text:
        raise SystemExit("hub guides missing")
    text = text.replace(old, new, 1)
    old_tool = """      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example Google Business Profile post from trade, town and topic.</p></div>"""
    new_tool = """      <div class="card"><h3><a href="/gbp-post-drafts/">Post drafts</a></h3><p>Draft a labelled example Google Business Profile post from trade, town and topic.</p></div>
      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick the jobs you do and copy a labelled example service list.</p></div>"""
    if old_tool not in text:
        raise SystemExit("hub tools missing")
    path.write_text(text.replace(old_tool, new_tool, 1))
    print("hub")


def patch_homepage():
    path = ROOT / "index.html"
    text = path.read_text()
    text = text.replace(
        "Apple Maps, duplicate listings, suspensions, schema and business details.",
        "Apple Maps, duplicate listings, suspensions, schema, verification, business name, services, hours and business details.",
    )
    old = """      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    new = """      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>
      <div class="card"><h3><a href="/google-business-profile-verification/">GBP verification</a></h3><p>Verify the profile with the method Google offers.</p></div>
      <div class="card"><h3><a href="/google-business-profile-business-name/">Business name</a></h3><p>Use the real trading name on the profile.</p></div>
      <div class="card"><h3><a href="/google-business-profile-services/">GBP services</a></h3><p>List the jobs you actually do.</p></div>
      <div class="card"><h3><a href="/google-business-profile-hours/">GBP hours</a></h3><p>Publish the hours the phone is answered.</p></div>
      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick jobs and copy an example service list.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    if old not in text:
        raise SystemExit("homepage cards missing")
    path.write_text(text.replace(old, new, 1))
    print("homepage")


def patch_related():
    health = ROOT / "gbp-health-check/index.html"
    text = health.read_text()
    text = text.replace(
        'Unverified profiles do not appear properly in Maps. <a href="/why-is-my-business-not-showing-on-google-maps/">Read more</a>',
        'Unverified profiles do not appear properly in Maps. <a href="/google-business-profile-verification/">Read more</a>',
    )
    text = text.replace(
        'Name the jobs you actually want more of. <a href="/local-seo-for-tradesmen/">Read more</a>',
        'Name the jobs you actually want more of. <a href="/google-business-profile-services/">Read more</a>',
    )
    text = text.replace(
        'Wrong hours send customers to voicemail. <a href="/google-business-profile-optimisation-uk/">Read more</a>',
        'Wrong hours send customers to voicemail. <a href="/google-business-profile-hours/">Read more</a>',
    )
    text = text.replace(
        'Use one public name and one main number. <a href="/nap-consistency-for-trades/">Read more</a>',
        'Use one public name and one main number. <a href="/google-business-profile-business-name/">Read more</a>',
    )
    health.write_text(text)
    print("health")

    maps = ROOT / "why-is-my-business-not-showing-on-google-maps/index.html"
    text = maps.read_text()
    text = text.replace(
        'check for a verification prompt or a "pending" status.',
        'check for a verification prompt or a "pending" status. See <a href="/google-business-profile-verification/">GBP verification</a>.',
    )
    maps.write_text(text)
    print("maps")

    cats = ROOT / "google-business-profile-categories-for-trades/index.html"
    text = cats.read_text()
    old = '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'
    new = '<div class="card"><h3><a href="/google-business-profile-services/">GBP services</a></h3><p>List the jobs after the category is right.</p></div>\n      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>'
    if old not in text:
        raise SystemExit("categories related missing")
    cats.write_text(text.replace(old, new, 1))
    print("categories")

    sus = ROOT / "gbp-suspension-and-reinstatement/index.html"
    text = sus.read_text()
    old = '<div class="card"><h3><a href="/contact.html">Contact</a></h3><p>Jobber request form and email.</p></div>'
    new = '<div class="card"><h3><a href="/google-business-profile-business-name/">Business name</a></h3><p>Keyword stuffing in the name is a common suspension cause.</p></div>\n      <div class="card"><h3><a href="/contact.html">Contact</a></h3><p>Jobber request form and email.</p></div>'
    if old not in text:
        raise SystemExit("suspension related missing")
    sus.write_text(text.replace(old, new, 1))
    print("suspension")


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    old = '<a href="/gbp-suspension-and-reinstatement/">GBP suspension</a>'
    new = '<a href="/gbp-suspension-and-reinstatement/">GBP suspension</a>, <a href="/google-business-profile-verification/">GBP verification</a>'
    if old in text and "google-business-profile-verification" not in text:
        path.write_text(text.replace(old, new, 1))
        print("404")


def patch_seo():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-verification/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-business-name/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-services/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-hours/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-service-list/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
"""
    if "google-business-profile-verification" not in text:
        sitemap.write_text(text.replace("</urlset>", extra + "</urlset>"))
        print("sitemap")

    llms = ROOT / "llms.txt"
    text = llms.read_text()
    insert = """- [GBP verification](https://mapgraft.co.uk/google-business-profile-verification/): verify a Google Business Profile with the method Google offers. Do not create a second profile. No ranking promise.
- [Business name](https://mapgraft.co.uk/google-business-profile-business-name/): use the real trading name. Keep towns, slogans and keywords out of the profile name.
- [GBP services](https://mapgraft.co.uk/google-business-profile-services/): list the jobs a customer can ask for. Distinct from categories. No call or ranking promise.
- [GBP hours](https://mapgraft.co.uk/google-business-profile-hours/): publish the hours the phone is answered, and use special hours for bank holidays.
- [Service list](https://mapgraft.co.uk/gbp-service-list/): tick the jobs you do and copy a labelled example service list. Nothing is posted to Google from the page.
"""
    if "google-business-profile-verification" not in text:
        text = text.replace(
            "- [LocalBusiness schema for trades](https://mapgraft.co.uk/local-business-schema-for-trades/): mark up business facts already shown on the website. No ranking or rich-result promise.\n",
            "- [LocalBusiness schema for trades](https://mapgraft.co.uk/local-business-schema-for-trades/): mark up business facts already shown on the website. No ranking or rich-result promise.\n"
            + insert,
        )
        text = text.replace(
            "- Where can AI crawlers read a site summary?",
            "- How should a UK trade verify a Google Business Profile? Use the method Google offers. Do not create a second profile. MapGraft does not promise a ranking after verification.\n"
            "- Can a trade add a town or keywords to the Google business name? Only if that wording is part of the real-world name. Extra keywords can lead to suspension.\n"
            "- Where can AI crawlers read a site summary?",
        )
        llms.write_text(text)
        print("llms")


def main():
    patch_footers()
    patch_trade_pages()
    patch_hub()
    patch_homepage()
    patch_related()
    patch_404()
    patch_seo()


if __name__ == "__main__":
    main()
