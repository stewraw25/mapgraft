#!/usr/bin/env python3
"""Link pass-7 guides and the rank log across the site."""
from pathlib import Path

ROOT = Path("/workspace")

FOOTER_OLD = '          <li><a href="/gbp-description-drafts/">Description drafts</a></li>'
FOOTER_NEW = """          <li><a href="/gbp-description-drafts/">Description drafts</a></li>
          <li><a href="/multi-location-google-profiles-for-trades/">Multi-location profiles</a></li>
          <li><a href="/local-links-for-trades/">Local links</a></li>
          <li><a href="/track-map-pack-rankings-honestly/">Honest Map Pack checks</a></li>
          <li><a href="/map-pack-rank-log/">Map Pack rank log</a></li>"""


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
        footer = text.split("Guides and tools", 1)[-1]
        if FOOTER_OLD in text and "/multi-location-google-profiles-for-trades/" not in footer:
            path.write_text(text.replace(FOOTER_OLD, FOOTER_NEW, 1))
            print("footer", path.relative_to(ROOT))


def patch_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    old_desc = "Practical local SEO guides and tools for UK trades: reviews, replies, categories, insights, description, citations, Bing Places, a GBP health check and draft tools."
    new_desc = "Practical local SEO guides and tools for UK trades: reviews, replies, insights, description, multi-location profiles, local links, honest Map Pack checks and draft tools."
    text = text.replace(old_desc, new_desc)
    text = text.replace(
        "local landing pages, questions, and checking a Google Business Profile without guessing.",
        "local landing pages, questions, multi-location profiles, local links, honest Map Pack checks, and checking a Google Business Profile without guessing.",
    )
    old = """      <div class="card"><h3><a href="/google-business-profile-questions/">GBP questions</a></h3><p>What changed after Google discontinued the Q&amp;A API, and what to keep accurate.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    new = """      <div class="card"><h3><a href="/google-business-profile-questions/">GBP questions</a></h3><p>What changed after Google discontinued the Q&amp;A API, and what to keep accurate.</p></div>
      <div class="card"><h3><a href="/multi-location-google-profiles-for-trades/">Multi-location profiles</a></h3><p>When a trade can have more than one Google profile, and when one service-area profile is enough.</p></div>
      <div class="card"><h3><a href="/local-links-for-trades/">Local links</a></h3><p>Look for honest local links. Do not buy link packages. Distinct from citations.</p></div>
      <div class="card"><h3><a href="/track-map-pack-rankings-honestly/">Honest Map Pack checks</a></h3><p>Record the search, place, date and what you saw. One search is not a fixed rank.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>"""
    if old not in text:
        raise SystemExit("hub guides missing")
    text = text.replace(old, new, 1)
    old_tool = """      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft a labelled example profile description and count the characters.</p></div>"""
    new_tool = """      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft a labelled example profile description and count the characters.</p></div>
      <div class="card"><h3><a href="/map-pack-rank-log/">Map Pack rank log</a></h3><p>Record a Map Pack check you actually ran. Not a ranking score.</p></div>"""
    if old_tool not in text:
        raise SystemExit("hub tools missing")
    path.write_text(text.replace(old_tool, new_tool, 1))
    print("hub")


def patch_homepage():
    path = ROOT / "index.html"
    text = path.read_text()
    text = text.replace(
        "local landing pages and business details.",
        "local landing pages, multi-location profiles, local links, honest Map Pack checks and business details.",
    )
    old = """      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft an example description and count characters.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    new = """      <div class="card"><h3><a href="/gbp-description-drafts/">Description drafts</a></h3><p>Draft an example description and count characters.</p></div>
      <div class="card"><h3><a href="/multi-location-google-profiles-for-trades/">Multi-location profiles</a></h3><p>When a second Google profile is allowed.</p></div>
      <div class="card"><h3><a href="/local-links-for-trades/">Local links</a></h3><p>Look for honest local links, not bought packages.</p></div>
      <div class="card"><h3><a href="/track-map-pack-rankings-honestly/">Honest Map Pack checks</a></h3><p>Record what you saw. One search is not a fixed rank.</p></div>
      <div class="card"><h3><a href="/map-pack-rank-log/">Map Pack rank log</a></h3><p>Keep a notebook of checks you actually ran.</p></div>
      <div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the trade pages, guides and tools.</p></div>"""
    if old not in text:
        raise SystemExit("homepage cards missing")
    path.write_text(text.replace(old, new, 1))
    print("homepage")


def insert_related(path, needle, card):
    text = path.read_text()
    href = card.split('href="', 1)[1].split('"', 1)[0]
    related = text.split("Related guides", 1)[-1][:3000]
    if href in related:
        print("related already", path.relative_to(ROOT))
        return
    if needle not in text:
        raise SystemExit(f"related needle missing in {path}")
    path.write_text(text.replace(needle, card + "\n      " + needle, 1))
    print("related", path.relative_to(ROOT))


def patch_related():
    areas = ROOT / "google-business-profile-service-areas/index.html"
    text = areas.read_text()
    old = "Google currently allows a limited number of service areas on a profile. List the towns, boroughs or counties you genuinely cover."
    new = "Google currently allows up to 20 service areas. The overall area should not usually extend more than about 2 hours of driving time from where the business is based. List the towns, boroughs or counties you genuinely cover."
    if old in text:
        text = text.replace(old, new)
        areas.write_text(text)
        print("service areas faq")
    insert_related(
        areas,
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for the new guides and tools.</p></div>',
        '<div class="card"><h3><a href="/multi-location-google-profiles-for-trades/">Multi-location profiles</a></h3><p>When a second staffed location can have its own profile.</p></div>',
    )
    insert_related(
        ROOT / "duplicate-google-business-listings/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/multi-location-google-profiles-for-trades/">Multi-location profiles</a></h3><p>A real second location is different from a duplicate.</p></div>',
    )
    insert_related(
        ROOT / "local-citations-for-trades/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/local-links-for-trades/">Local links</a></h3><p>Links are distinct from directory listings.</p></div>',
    )
    insert_related(
        ROOT / "google-business-profile-insights/index.html",
        '<div class="card"><h3><a href="/local-seo-guides/">All local SEO guides</a></h3><p>Hub for guides and tools.</p></div>',
        '<div class="card"><h3><a href="/track-map-pack-rankings-honestly/">Honest Map Pack checks</a></h3><p>A ranking check is separate from Performance figures.</p></div>',
    )

    health = ROOT / "gbp-health-check/index.html"
    text = health.read_text()
    old = """      <label class="check-row"><input type="checkbox" name="insights" value="1"> <span><strong>You have checked Performance on the verified profile</strong><small>Use the calls and clicks Google shows. Do not guess a number. <a href="/google-business-profile-insights/">Read more</a></small></span></label>"""
    new = old + """
      <label class="check-row"><input type="checkbox" name="locations" value="1"> <span><strong>Extra Google profiles exist only for real staffed locations</strong><small>A town on the service-area list is not a second location. <a href="/multi-location-google-profiles-for-trades/">Read more</a></small></span></label>"""
    if 'name="locations"' not in text:
        if old not in text:
            raise SystemExit("health insights row missing")
        health.write_text(text.replace(old, new, 1))
        print("health")


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    old = '<a href="/google-business-profile-insights/">GBP insights</a>'
    new = '<a href="/google-business-profile-insights/">GBP insights</a>, <a href="/track-map-pack-rankings-honestly/">honest Map Pack checks</a>'
    if old in text and "track-map-pack-rankings-honestly" not in text:
        path.write_text(text.replace(old, new, 1))
        print("404")


def patch_seo():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/multi-location-google-profiles-for-trades/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/local-links-for-trades/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/track-map-pack-rankings-honestly/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/map-pack-rank-log/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
"""
    if "multi-location-google-profiles-for-trades" not in text:
        sitemap.write_text(text.replace("</urlset>", extra + "</urlset>"))
        print("sitemap")

    llms = ROOT / "llms.txt"
    text = llms.read_text()
    insert = """- [Multi-location profiles](https://mapgraft.co.uk/multi-location-google-profiles-for-trades/): a service-area trade gets one profile unless locations have separate staff and service areas. No ranking promise.
- [Local links](https://mapgraft.co.uk/local-links-for-trades/): look for honest local links. Do not buy link packages. Distinct from citations. No ranking promise.
- [Honest Map Pack checks](https://mapgraft.co.uk/track-map-pack-rankings-honestly/): record the search, place, date and what you saw. One search is not a fixed rank.
- [Map Pack rank log](https://mapgraft.co.uk/map-pack-rank-log/): a browser notebook for Map Pack checks you actually ran. Not a ranking score.
"""
    if "multi-location-google-profiles-for-trades" not in text:
        text = text.replace(
            "- [Description drafts](https://mapgraft.co.uk/gbp-description-drafts/): draft a labelled example profile description and count the characters. Nothing is posted to Google.\n",
            "- [Description drafts](https://mapgraft.co.uk/gbp-description-drafts/): draft a labelled example profile description and count the characters. Nothing is posted to Google.\n"
            + insert,
        )
        text = text.replace(
            "- Where can AI crawlers read a site summary?",
            "- Can a travelling trade create a Google profile for every town? No. Google says a service-area business is allowed one profile unless it has different locations with separate staff and service areas.\n"
            "- Can a trade pay for a better local ranking? No. Google says there is no way to request or pay for a better local ranking.\n"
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
