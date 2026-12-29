#!/usr/bin/env python3
"""Link pass-6 guides and draft tools across the site."""
from pathlib import Path

ROOT = Path("/workspace")

FOOTER_OLD = '          <li><a href="/gbp-service-list/">Service list</a></li>'
FOOTER_NEW = """          <li><a href="/gbp-service-list/">Service list</a></li>
          <li><a href="/google-review-replies-for-trades/">Review replies</a></li>
          <li><a href="/google-business-profile-insights/">GBP insights</a></li>
          <li><a href="/google-business-profile-description/">GBP description</a></li>
          <li><a href="/local-landing-pages-for-trades/">Local landing pages</a></li>
          <li><a href="/google-business-profile-questions/">GBP questions</a></li>
          <li><a href="/gbp-review-reply-drafts/">Review reply drafts</a></li>
          <li><a href="/gbp-description-drafts/">Description drafts</a></li>"""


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
        if FOOTER_OLD in text and "/google-review-replies-for-trades/" not in text.split("Guides and tools", 1)[-1]:
            path.write_text(text.replace(FOOTER_OLD, FOOTER_NEW, 1))
            print("footer", path.relative_to(ROOT))


def patch_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    old_desc = "Practical local SEO guides and tools for UK trades: reviews, categories, photos, citations, Bing Places, a GBP health check and draft tools."
    new_desc = "Practical local SEO guides and tools for UK trades: reviews, replies, categories, insights, description, citations, Bing Places, a GBP health check and draft tools."
    text = text.replace(old_desc, new_desc)
    text = text.replace(
        "verification, the business name, services, hours, and checking a Google Business Profile without guessing.",
        "verification, the business name, services, hours, review replies, insights, the description, local landing pages, questions, and checking a Google Business Profile without guessing.",
    )
    text = text.replace('"dateModified": "2026-12-28"', '"dateModified": "2026-12-29"', 1)
    old = """      <div class="card"><h3><a href="/google-business-profile-hours/">GBP hours</a></h3><p>Publish the hours the phone is answered, including bank holidays.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    new = """      <div class="card"><h3><a href="/google-business-profile-hours/">GBP hours</a></h3><p>Publish the hours the phone is answered, including bank holidays.</p></div>
      <div class="card"><h3><a href="/google-review-replies-for-trades/">Review replies</a></h3><p>Reply on the profile, keep private details out, and flag reviews that break Google's rules.</p></div>
      <div class="card"><h3><a href="/google-business-profile-insights/">GBP insights</a></h3><p>Read views, searches, calls and website clicks from a verified profile. Use Google's figures only.</p></div>
      <div class="card"><h3><a href="/google-business-profile-description/">GBP description</a></h3><p>Write the From the business text within 750 characters, without links or sales lines.</p></div>
      <div class="card"><h3><a href="/local-landing-pages-for-trades/">Local landing pages</a></h3><p>Add a useful service or town page on the trade's own website. Do not clone town pages.</p></div>
      <div class="card"><h3><a href="/google-business-profile-questions/">GBP questions</a></h3><p>What changed after Google discontinued the Q&amp;A API, and what to keep accurate.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    if old not in text:
        raise SystemExit("hub guides missing")
    text = text.replace(old, new, 1)
    old_tool = """      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick the jobs you do and copy a labelled example service list.</p></div>"""
    new_tool = """      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick the jobs you do and copy a labelled example service list.</p></div>
      <div class="card"><h3><a href="/gbp-review-reply-drafts/">Review reply drafts</a></h3><p>Draft a labelled example reply to a positive, short or critical review.</p></div>
      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft a labelled example profile description and count the characters.</p></div>"""
    if old_tool not in text:
        raise SystemExit("hub tools missing")
    path.write_text(text.replace(old_tool, new_tool, 1))
    print("hub")


def patch_homepage():
    path = ROOT / "index.html"
    text = path.read_text()
    text = text.replace(
        "schema, verification, business name, services, hours and business details.",
        "schema, verification, business name, services, hours, review replies, insights, description, local landing pages and business details.",
    )
    old = """      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick jobs and copy an example service list.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    new = """      <div class="card"><h3><a href="/gbp-service-list/">Service list</a></h3><p>Tick jobs and copy an example service list.</p></div>
      <div class="card"><h3><a href="/google-review-replies-for-trades/">Review replies</a></h3><p>Reply to reviews without publishing private details.</p></div>
      <div class="card"><h3><a href="/google-business-profile-insights/">GBP insights</a></h3><p>Read the performance figures Google shows.</p></div>
      <div class="card"><h3><a href="/google-business-profile-description/">GBP description</a></h3><p>Describe the business within Google's 750-character limit.</p></div>
      <div class="card"><h3><a href="/local-landing-pages-for-trades/">Local landing pages</a></h3><p>Add useful service or town pages on your own website.</p></div>
      <div class="card"><h3><a href="/google-business-profile-questions/">GBP questions</a></h3><p>What to do after the Q&amp;A API was discontinued.</p></div>
      <div class="card"><h3><a href="/gbp-review-reply-drafts/">Review reply drafts</a></h3><p>Draft a labelled example review reply.</p></div>
      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft an example description and count characters.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    if old not in text:
        raise SystemExit("homepage cards missing")
    path.write_text(text.replace(old, new, 1))
    print("homepage")


def insert_related(path, needle, card):
    text = path.read_text()
    if card.split('href="', 1)[1].split('"', 1)[0] in text.split("Related guides", 1)[-1][:2500]:
        print("related already", path.relative_to(ROOT))
        return
    if needle not in text:
        raise SystemExit(f"related needle missing in {path}")
    path.write_text(text.replace(needle, card + "\n      " + needle, 1))
    print("related", path.relative_to(ROOT))


def patch_related():
    health = ROOT / "gbp-health-check/index.html"
    text = health.read_text()
    text = text.replace(
        'Thank people and keep private details out of public replies. <a href="/how-to-get-google-reviews-for-trades/">Read more</a>',
        'Thank people and keep private details out of public replies. <a href="/google-review-replies-for-trades/">Read more</a>',
    )
    old = """      <label class="check-row"><input type="checkbox" name="apple" value="1"> <span><strong>Apple Maps is claimed only if customers can visit</strong><small>Do not publish a home address just to get a pin. <a href="/apple-business-connect-for-trades/">Read more</a></small></span></label>"""
    new = """      <label class="check-row"><input type="checkbox" name="apple" value="1"> <span><strong>Apple Maps is claimed only if customers can visit</strong><small>Do not publish a home address just to get a pin. <a href="/apple-business-connect-for-trades/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="description" value="1"> <span><strong>The description says what the business does</strong><small>Stay within 750 characters and leave out links. <a href="/google-business-profile-description/">Read more</a></small></span></label>
      <label class="check-row"><input type="checkbox" name="insights" value="1"> <span><strong>You have checked Performance on the verified profile</strong><small>Use the calls and clicks Google shows. Do not guess a number. <a href="/google-business-profile-insights/">Read more</a></small></span></label>"""
    if old not in text:
        raise SystemExit("health apple row missing")
    if 'name="insights"' not in text:
        text = text.replace(old, new, 1)
    health.write_text(text)
    print("health")

    reviews = ROOT / "how-to-get-google-reviews-for-trades/index.html"
    text = reviews.read_text()
    text = text.replace(
        "<h2 id=\"reply-h\">How to reply</h2>",
        "<h2 id=\"reply-h\">How to reply</h2>\n      <p>The steps for posting a reply, and Google's reply rules, are on the <a href=\"/google-review-replies-for-trades/\">review replies guide</a>.</p>",
    )
    reviews.write_text(text)
    insert_related(
        reviews,
        '<div class="card"><h3><a href="/google-review-request-templates/">Review request templates</a></h3><p>Fill in trade, town and job, then copy an example message.</p></div>',
        '<div class="card"><h3><a href="/google-review-replies-for-trades/">Review replies</a></h3><p>How to post a public reply after the review arrives.</p></div>',
    )

    insert_related(
        ROOT / "nap-consistency-for-trades/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/local-landing-pages-for-trades/">Local landing pages</a></h3><p>Keep website pages matching the public name and phone.</p></div>',
    )
    insert_related(
        ROOT / "local-business-schema-for-trades/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/local-landing-pages-for-trades/">Local landing pages</a></h3><p>Mark up facts on a useful service or town page.</p></div>',
    )
    insert_related(
        ROOT / "google-business-profile-verification/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/google-business-profile-insights/">GBP insights</a></h3><p>Performance data is available after the profile is verified.</p></div>',
    )
    insert_related(
        ROOT / "google-business-profile-services/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/google-business-profile-description/">GBP description</a></h3><p>Describe the business separately from the service list.</p></div>',
    )

    opt = ROOT / "google-business-profile-optimisation-uk/index.html"
    text = opt.read_text()
    old = "Write a clear description of what you do, where you work and what makes you worth calling, without keyword stuffing."
    new = 'Write a clear description of what you do, where you work and what makes you worth calling, without keyword stuffing. See the <a href="/google-business-profile-description/">GBP description guide</a>.'
    if old in text and "GBP description guide" not in text:
        opt.write_text(text.replace(old, new, 1))
        print("optimisation")


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    old = '<a href="/google-business-profile-verification/">GBP verification</a>'
    new = '<a href="/google-business-profile-verification/">GBP verification</a>, <a href="/google-review-replies-for-trades/">review replies</a>, <a href="/google-business-profile-insights/">GBP insights</a>'
    if old in text and "google-review-replies-for-trades" not in text:
        path.write_text(text.replace(old, new, 1))
        print("404")


def patch_seo():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/google-review-replies-for-trades/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-insights/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-description/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/local-landing-pages-for-trades/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/google-business-profile-questions/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-review-reply-drafts/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/gbp-description-drafts/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
"""
    if "google-review-replies-for-trades" not in text:
        sitemap.write_text(text.replace("</urlset>", extra + "</urlset>"))
        print("sitemap")

    llms = ROOT / "llms.txt"
    text = llms.read_text()
    insert = """- [Review replies](https://mapgraft.co.uk/google-review-replies-for-trades/): reply to Google reviews on a verified profile, keep private details out, and flag reviews that break Google's rules. No invented reviews.
- [GBP insights](https://mapgraft.co.uk/google-business-profile-insights/): read views, searches, calls, directions and website clicks on a verified profile. Use the figures Google shows.
- [GBP description](https://mapgraft.co.uk/google-business-profile-description/): write the From the business text within 750 characters. No URLs, HTML, promotions or prices.
- [Local landing pages](https://mapgraft.co.uk/local-landing-pages-for-trades/): add a useful service or town page on a trade website. Do not publish near-identical town pages.
- [GBP questions](https://mapgraft.co.uk/google-business-profile-questions/): the Q&A API was discontinued on 3 November 2025. Answer existing questions if the section is still there. Do not create a second profile.
- [Review reply drafts](https://mapgraft.co.uk/gbp-review-reply-drafts/): draft a labelled example reply to a positive, short or critical review. Nothing is posted to Google.
- [Description drafts](https://mapgraft.co.uk/gbp-description-drafts/): draft a labelled example profile description and count the characters. Nothing is posted to Google.
"""
    if "google-review-replies-for-trades" not in text:
        text = text.replace(
            "- [Service list](https://mapgraft.co.uk/gbp-service-list/): tick the jobs you do and copy a labelled example service list. Nothing is posted to Google from the page.\n",
            "- [Service list](https://mapgraft.co.uk/gbp-service-list/): tick the jobs you do and copy a labelled example service list. Nothing is posted to Google from the page.\n"
            + insert,
        )
        text = text.replace(
            "- Where can AI crawlers read a site summary?",
            "- How should a UK trade reply to a Google review? Verify the profile, keep the reply short, leave private details out, and flag a review that breaks Google's rules. Do not offer a reward.\n"
            "- How long can a Google Business Profile description be? Google says the description must not exceed 750 characters and must not include URLs or HTML.\n"
            "- Where can AI crawlers read a site summary?",
        )
        llms.write_text(text)
        print("llms")


def main():
    patch_footers()
    patch_hub()
    patch_homepage()
    patch_related()
    patch_404()
    patch_seo()


if __name__ == "__main__":
    main()
