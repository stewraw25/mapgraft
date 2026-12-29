#!/usr/bin/env python3
"""Local verification for the MapGraft static site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
import html as htmllib
import json
import re
import sys

ROOT = Path("/workspace")
JOBBER = (
    "https://clienthub.getjobber.com/client_hubs/"
    "95b7c38d-bead-4cf4-9866-6d5ef1b0e25e/public/work_request/new"
)
WORKER = "https://mapgraft-leads.srelectrical.workers.dev/"
CANON_HOST = "https://mapgraft.co.uk"

errors = []
warnings = []


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.h1 = 0
        self.title = ""
        self.in_title = False
        self.canonical = ""
        self.description = ""
        self.jsonld = []
        self.in_ld = False
        self.ld_buf = []
        self.ids = set()
        self.skip = False
        self.main = False
        self.og = {}
        self.twitter = {}
        self.crumbs = False
        self.short_answer = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a" and "href" in d:
            self.links.append(d["href"])
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.in_title = True
        if tag == "link" and d.get("rel") == "canonical":
            self.canonical = d.get("href", "")
        if tag == "meta" and d.get("name") == "description":
            self.description = d.get("content", "")
        if tag == "meta" and d.get("property", "").startswith("og:"):
            self.og[d["property"]] = d.get("content", "")
        if tag == "meta" and d.get("name", "").startswith("twitter:"):
            self.twitter[d["name"]] = d.get("content", "")
        if tag == "nav" and "crumbs" in d.get("class", "").split():
            self.crumbs = True
        if tag == "p" and "short-answer" in d.get("class", "").split():
            self.short_answer = True
        if tag == "script" and d.get("type") == "application/ld+json":
            self.in_ld = True
            self.ld_buf = []
        if "id" in d:
            self.ids.add(d["id"])
        if tag == "a" and "skip" in d.get("class", "").split():
            self.skip = True
        if tag == "main" and d.get("id") == "main":
            self.main = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script" and self.in_ld:
            self.in_ld = False
            self.jsonld.append("".join(self.ld_buf))

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_ld:
            self.ld_buf.append(data)


def html_pages():
    pages = [ROOT / "index.html", ROOT / "404.html"]
    pages += sorted(ROOT.glob("*.html"))
    pages += sorted(ROOT.glob("*/index.html"))
    seen = []
    out = []
    for p in pages:
        if p.exists() and p not in seen:
            seen.append(p)
            out.append(p)
    return out


def resolve_href(href, page):
    if href.startswith(("mailto:", "tel:", "https://", "http://")):
        return None
    if href.startswith("#"):
        return page
    path = href.split("#", 1)[0].split("?", 1)[0]
    if not path:
        return page
    if path.startswith("/"):
        target = ROOT / path.lstrip("/")
    else:
        target = (page.parent / path).resolve()
    if target.is_dir() or str(path).endswith("/"):
        target = target / "index.html" if target.suffix == "" else target
        if path.endswith("/") or target.is_dir():
            cand = ROOT / path.lstrip("/") / "index.html" if path.startswith("/") else (page.parent / path / "index.html")
            if cand.exists():
                return cand
    if target.exists():
        return target
    # directory URL without trailing slash
    if (ROOT / path.lstrip("/") / "index.html").exists():
        return ROOT / path.lstrip("/") / "index.html"
    return target


def main():
    pages = html_pages()
    titles = {}
    h1s = {}
    canons = {}
    for page in pages:
        rel = str(page.relative_to(ROOT))
        text = page.read_text()
        parser = PageParser()
        parser.feed(text)
        if rel != "404.html":
            if parser.h1 != 1:
                errors.append(f"{rel}: expected 1 H1, found {parser.h1}")
            if not parser.title.strip():
                errors.append(f"{rel}: missing title")
            if not parser.description.strip():
                errors.append(f"{rel}: missing meta description")
            if not parser.canonical.startswith(CANON_HOST):
                errors.append(f"{rel}: canonical must use {CANON_HOST}, got {parser.canonical!r}")
            if parser.canonical in canons:
                errors.append(f"{rel}: duplicate canonical {parser.canonical}")
            canons[parser.canonical] = rel
            title = htmllib.unescape(parser.title.strip())
            description = htmllib.unescape(parser.description.strip())
            if not (20 <= len(title) <= 60):
                errors.append(f"{rel}: title length {len(title)} is outside 20-60")
            if not (70 <= len(description) <= 160):
                errors.append(f"{rel}: description length {len(description)} is outside 70-160")
            if parser.title in titles:
                errors.append(f"{rel}: duplicate title also on {titles[parser.title]}")
            titles[parser.title] = rel
            if htmllib.unescape(parser.og.get("og:title", "")) != title:
                errors.append(f"{rel}: og:title does not match the page title")
            if htmllib.unescape(parser.og.get("og:description", "")) != description:
                errors.append(f"{rel}: og:description does not match the meta description")
            if parser.og.get("og:url") != parser.canonical:
                errors.append(f"{rel}: og:url does not match the canonical URL")
            if not parser.og.get("og:image"):
                errors.append(f"{rel}: missing og:image")
            if htmllib.unescape(parser.twitter.get("twitter:title", "")) != title:
                errors.append(f"{rel}: twitter:title does not match the page title")
            if htmllib.unescape(parser.twitter.get("twitter:description", "")) != description:
                errors.append(f"{rel}: twitter:description does not match the meta description")
            if parser.twitter.get("twitter:card") != "summary_large_image":
                errors.append(f"{rel}: twitter card should be summary_large_image")
            if rel != "index.html" and not parser.crumbs:
                errors.append(f"{rel}: missing visible breadcrumbs")
            if rel != "index.html" and "BreadcrumbList" not in text:
                errors.append(f"{rel}: missing BreadcrumbList schema")
            skip_short = {
                "404.html",
            }
            if rel not in skip_short and not parser.short_answer:
                errors.append(f"{rel}: missing short answer near the top")
            if rel in ("privacy.html", "terms.html") and '"Service"' in text:
                errors.append(f"{rel}: Service schema does not belong on this page")
            if not parser.jsonld:
                errors.append(f"{rel}: missing JSON-LD")
            for blob in parser.jsonld:
                try:
                    data = json.loads(blob)
                except json.JSONDecodeError as e:
                    errors.append(f"{rel}: invalid JSON-LD ({e})")
                    continue
                dumped = json.dumps(data)
                if rel not in ("privacy.html", "terms.html", "signup.html", "pricing.html", "how-it-works.html", "index.html"):
                    if "FAQPage" not in dumped and rel not in ("404.html",):
                        # older pages should still have FAQ where they did
                        pass
            if not parser.skip:
                errors.append(f"{rel}: missing skip link")
            if not parser.main:
                errors.append(f"{rel}: missing main#main")
            if 'href="/contact.html"' not in text and rel != "contact.html":
                errors.append(f"{rel}: missing contact link")
            if "Local SEO by Trade" not in text and rel not in ("404.html",):
                # homepage and others should have trade links
                if "/local-seo-for-electricians/" not in text:
                    errors.append(f"{rel}: missing trade landing links")
        else:
            if parser.h1 != 1:
                errors.append("404.html: expected 1 H1")
            if not parser.skip or not parser.main:
                errors.append("404.html: missing skip/main")

        for href in parser.links:
            if href.startswith(("mailto:", "tel:", "#")):
                if href.startswith("#") and href[1:] and href[1:] not in parser.ids:
                    errors.append(f"{rel}: missing id for {href}")
                continue
            if href.startswith("https://") or href.startswith("http://"):
                continue
            target = resolve_href(href, page)
            if target is None:
                continue
            if not Path(target).exists():
                errors.append(f"{rel}: broken link {href}")

    # required files and constraints
    site_js = (ROOT / "site.js").read_text()
    if WORKER not in site_js:
        errors.append("site.js: Worker endpoint missing")
    if "data-category-picker" not in site_js or "data-post-drafts" not in site_js:
        errors.append("site.js: new tool handlers missing")
    if "data-service-list" not in site_js or "data-review-replies" not in site_js or "data-description-drafts" not in site_js:
        errors.append("site.js: reply or description draft handlers missing")
    if "data-rank-log" not in site_js:
        errors.append("site.js: rank log handler missing")
    if "localStorage" not in site_js or "data-download-result" not in site_js:
        errors.append("site.js: local save or download missing")
    hub = (ROOT / "local-seo-guides/index.html").read_text()
    for href in [
        "/google-business-profile-categories-for-trades/",
        "/google-business-profile-photos-and-posts/",
        "/local-citations-for-trades/",
        "/bing-places-for-trades/",
        "/gbp-category-picker/",
        "/gbp-post-drafts/",
        "/apple-business-connect-for-trades/",
        "/duplicate-google-business-listings/",
        "/gbp-suspension-and-reinstatement/",
        "/local-business-schema-for-trades/",
        "/google-business-profile-verification/",
        "/google-business-profile-business-name/",
        "/google-business-profile-services/",
        "/google-business-profile-hours/",
        "/gbp-service-list/",
        "/google-review-replies-for-trades/",
        "/google-business-profile-insights/",
        "/google-business-profile-description/",
        "/local-landing-pages-for-trades/",
        "/google-business-profile-questions/",
        "/gbp-review-reply-drafts/",
        "/gbp-description-drafts/",
        "/multi-location-google-profiles-for-trades/",
        "/local-links-for-trades/",
        "/track-map-pack-rankings-honestly/",
        "/map-pack-rank-log/",
        "/google-business-profile-website-and-phone/",
        "/google-business-profile-owners-and-managers/",
        "/google-review-link-and-qr-code/",
        "/ai-search-for-local-trades/",
        "/christmas-new-year-google-business-profile/",
        "/local-seo-tools/",
    ]:
        if href not in hub:
            errors.append(f"local-seo-guides missing {href}")
    tools_hub = (ROOT / "local-seo-tools/index.html").read_text()
    for href in [
        "/gbp-health-check/",
        "/gbp-category-picker/",
        "/google-review-request-templates/",
        "/gbp-post-drafts/",
        "/gbp-service-list/",
        "/gbp-review-reply-drafts/",
        "/gbp-description-drafts/",
        "/map-pack-rank-log/",
    ]:
        if href not in tools_hub:
            errors.append(f"local-seo-tools missing {href}")
    if "data-guide-search" not in hub or "data-guide-search" not in tools_hub:
        errors.append("guide or tool search missing")
    home = (ROOT / "index.html").read_text()
    if "/gbp-category-picker/" not in home or "/bing-places-for-trades/" not in home:
        errors.append("index.html missing new guide or tool links")
    if "/apple-business-connect-for-trades/" not in home or "/gbp-suspension-and-reinstatement/" not in home:
        errors.append("index.html missing Apple or suspension guide links")
    if "/google-business-profile-verification/" not in home or "/gbp-service-list/" not in home:
        errors.append("index.html missing verification or service-list links")
    if "/google-review-replies-for-trades/" not in home or "/google-business-profile-insights/" not in home:
        errors.append("index.html missing review-reply or insights links")
    if "/gbp-description-drafts/" not in home or "/local-landing-pages-for-trades/" not in home:
        errors.append("index.html missing description drafts or landing-page links")
    if "/multi-location-google-profiles-for-trades/" not in home or "/map-pack-rank-log/" not in home:
        errors.append("index.html missing multi-location or rank-log links")
    if "/local-links-for-trades/" not in home or "/track-map-pack-rankings-honestly/" not in home:
        errors.append("index.html missing local-links or honest ranking links")
    if "/google-business-profile-website-and-phone/" not in home:
        errors.append("index.html missing website and phone guide link")
    if "/google-business-profile-owners-and-managers/" not in home or "/google-review-link-and-qr-code/" not in home:
        errors.append("index.html missing owners or review-link guide links")
    if "/ai-search-for-local-trades/" not in home or "/christmas-new-year-google-business-profile/" not in home:
        errors.append("index.html missing AI search or holiday guide links")
    if "/local-seo-tools/" not in home:
        errors.append("index.html missing tools hub link")
    if 'id="start"' not in hub or 'id="advanced"' not in hub:
        errors.append("local-seo-guides missing beginner-to-advanced path sections")
    health = (ROOT / "gbp-health-check/index.html").read_text()
    if "/google-business-profile-categories-for-trades/" not in health:
        errors.append("gbp-health-check category link not updated")
    if "<form" in (ROOT / "contact.html").read_text().lower():
        errors.append("contact.html must not contain a site-owned form")
    signup = (ROOT / "signup.html").read_text()
    if "data-wizard" not in signup or "data-details" not in signup:
        errors.append("signup.html: wizard markup missing")
    contact = (ROOT / "contact.html").read_text()
    if JOBBER not in contact:
        errors.append("contact.html: Jobber request form URL missing")
    privacy = (ROOT / "privacy.html").read_text()
    if "Jobber" not in privacy:
        errors.append("privacy.html: Jobber mention missing")
    sitemap = (ROOT / "sitemap.xml").read_text()
    for loc in [
        "/local-seo-guides/",
        "/how-to-get-google-reviews-for-trades/",
        "/google-business-profile-service-areas/",
        "/nap-consistency-for-trades/",
        "/gbp-health-check/",
        "/google-review-request-templates/",
        "/google-business-profile-categories-for-trades/",
        "/google-business-profile-photos-and-posts/",
        "/local-citations-for-trades/",
        "/bing-places-for-trades/",
        "/gbp-category-picker/",
        "/gbp-post-drafts/",
        "/apple-business-connect-for-trades/",
        "/duplicate-google-business-listings/",
        "/gbp-suspension-and-reinstatement/",
        "/local-business-schema-for-trades/",
        "/google-business-profile-verification/",
        "/google-business-profile-business-name/",
        "/google-business-profile-services/",
        "/google-business-profile-hours/",
        "/gbp-service-list/",
        "/google-review-replies-for-trades/",
        "/google-business-profile-insights/",
        "/google-business-profile-description/",
        "/local-landing-pages-for-trades/",
        "/google-business-profile-questions/",
        "/gbp-review-reply-drafts/",
        "/gbp-description-drafts/",
        "/multi-location-google-profiles-for-trades/",
        "/local-links-for-trades/",
        "/track-map-pack-rankings-honestly/",
        "/map-pack-rank-log/",
        "/google-business-profile-website-and-phone/",
        "/google-business-profile-owners-and-managers/",
        "/google-review-link-and-qr-code/",
        "/ai-search-for-local-trades/",
        "/christmas-new-year-google-business-profile/",
        "/local-seo-tools/",
        "/contact.html",
        "/local-seo-for-electricians/",
        "/local-seo-for-roofers/",
        "/local-seo-for-locksmiths/",
    ]:
        if f"https://mapgraft.co.uk{loc}" not in sitemap:
            errors.append(f"sitemap.xml missing {loc}")
    llms = (ROOT / "llms.txt").read_text()
    if "gbp-health-check" not in llms or "Jobber" not in llms:
        errors.append("llms.txt missing new guides or Jobber contact")
    for slug in [
        "gbp-category-picker",
        "bing-places-for-trades",
        "local-citations-for-trades",
        "apple-business-connect-for-trades",
        "duplicate-google-business-listings",
        "gbp-suspension-and-reinstatement",
        "local-business-schema-for-trades",
        "google-business-profile-verification",
        "google-business-profile-business-name",
        "google-business-profile-services",
        "google-business-profile-hours",
        "gbp-service-list",
        "google-review-replies-for-trades",
        "google-business-profile-insights",
        "google-business-profile-description",
        "local-landing-pages-for-trades",
        "google-business-profile-questions",
        "gbp-review-reply-drafts",
        "gbp-description-drafts",
        "multi-location-google-profiles-for-trades",
        "local-links-for-trades",
        "track-map-pack-rankings-honestly",
        "map-pack-rank-log",
        "google-business-profile-website-and-phone",
        "google-business-profile-owners-and-managers",
        "google-review-link-and-qr-code",
        "ai-search-for-local-trades",
        "christmas-new-year-google-business-profile",
        "local-seo-tools",
        "local-seo-for-locksmiths",
    ]:
        if slug not in llms:
            errors.append(f"llms.txt missing {slug}")
    robots = (ROOT / "robots.txt").read_text()
    for bot in ["Bingbot", "BingPreview", "DuckDuckBot", "Googlebot", "OAI-SearchBot", "PerplexityBot"]:
        if bot not in robots:
            errors.append(f"robots.txt missing {bot}")
    cname = (ROOT / "CNAME").read_text().strip()
    if cname != "mapgraft.co.uk":
        errors.append(f"CNAME changed: {cname}")

    # new pages schema types
    required_schema = {
        "local-seo-guides/index.html": ["CollectionPage", "FAQPage", "BreadcrumbList"],
        "local-seo-tools/index.html": ["CollectionPage", "FAQPage", "BreadcrumbList"],
        "how-to-get-google-reviews-for-trades/index.html": ["FAQPage", "BreadcrumbList", "HowTo"],
        "google-business-profile-service-areas/index.html": ["FAQPage", "BreadcrumbList"],
        "nap-consistency-for-trades/index.html": ["FAQPage", "BreadcrumbList"],
        "gbp-health-check/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "google-review-request-templates/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "contact.html": ["FAQPage", "BreadcrumbList", "ContactPage"],
        "local-seo-for-electricians/index.html": ["Service", "FAQPage", "BreadcrumbList"],
        "local-seo-for-roofers/index.html": ["Service", "FAQPage", "BreadcrumbList"],
        "local-seo-for-locksmiths/index.html": ["Article", "HowTo", "FAQPage", "BreadcrumbList"],
        "google-business-profile-categories-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-photos-and-posts/index.html": ["FAQPage", "BreadcrumbList", "Article"],
        "local-citations-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article"],
        "bing-places-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "gbp-category-picker/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "gbp-post-drafts/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "apple-business-connect-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "duplicate-google-business-listings/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "gbp-suspension-and-reinstatement/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "local-business-schema-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-verification/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-business-name/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-services/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-hours/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "gbp-service-list/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "google-review-replies-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-insights/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-description/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "local-landing-pages-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-questions/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "gbp-review-reply-drafts/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "gbp-description-drafts/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "multi-location-google-profiles-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "local-links-for-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "track-map-pack-rankings-honestly/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "map-pack-rank-log/index.html": ["FAQPage", "BreadcrumbList", "WebApplication"],
        "google-business-profile-website-and-phone/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-business-profile-owners-and-managers/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "google-review-link-and-qr-code/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "ai-search-for-local-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
        "christmas-new-year-google-business-profile/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],
    }
    for rel, types in required_schema.items():
        text = (ROOT / rel).read_text()
        for t in types:
            if f'"{t}"' not in text and f"'{t}'" not in text:
                errors.append(f"{rel}: missing schema type {t}")

    # no invented ranking claims on new pages
    banned = [
        r"\b\d+\s*% more (calls|jobs|leads)",
        r"ranked #1",
        r"guaranteed (rank|ranking|position)",
        r"our clients saw",
    ]
    for rel in required_schema:
        text = (ROOT / rel).read_text().lower()
        for pat in banned:
            if re.search(pat, text):
                errors.append(f"{rel}: possible invented claim matching {pat}")

    sitemap = (ROOT / "sitemap.xml").read_text()
    llms = (ROOT / "llms.txt").read_text()
    robots = (ROOT / "robots.txt").read_text()
    if "Sitemap: https://mapgraft.co.uk/sitemap.xml" not in robots:
        errors.append("robots.txt: missing sitemap URL")
    for page in pages:
        rel = str(page.relative_to(ROOT))
        if rel == "404.html":
            continue
        if rel == "index.html":
            canon = "https://mapgraft.co.uk/"
        elif rel.endswith("/index.html"):
            canon = "https://mapgraft.co.uk/" + rel[: -len("index.html")]
        else:
            canon = "https://mapgraft.co.uk/" + rel
        if f"<loc>{canon}</loc>" not in sitemap:
            errors.append(f"sitemap.xml: missing {canon}")
        match = re.search(
            rf"<loc>{re.escape(canon)}</loc>\s*<lastmod>(.*?)</lastmod>",
            sitemap,
        )
        if not match:
            errors.append(f"sitemap.xml: missing lastmod for {canon}")
        elif match.group(1) != "2026-12-29":
            errors.append(f"sitemap.xml: stale lastmod for {canon}: {match.group(1)}")
        if canon not in llms:
            errors.append(f"llms.txt: missing {canon}")
        text = page.read_text()
        body = re.sub(r"<script[\s\S]*?</script>", " ", text)
        body = htmllib.unescape(re.sub(r"<[^>]+>", " ", body))
        body = re.sub(r"\s+", " ", body)
        for blob in re.findall(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            text,
            re.S,
        ):
            try:
                data = json.loads(blob)
            except json.JSONDecodeError:
                continue
            stack = [data]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    types = node.get("@type")
                    types = types if isinstance(types, list) else ([types] if types else [])
                    if "HowTo" in types:
                        for step in node.get("step") or []:
                            name = step.get("name", "") if isinstance(step, dict) else ""
                            if name and name not in body:
                                errors.append(f"{rel}: HowTo step not on the page: {name}")
                    if "FAQPage" in types:
                        for question in node.get("mainEntity") or []:
                            name = question.get("name", "") if isinstance(question, dict) else ""
                            if name and name not in body:
                                errors.append(f"{rel}: FAQ question not on the page: {name}")
                    stack.extend(node.values())
                elif isinstance(node, list):
                    stack.extend(node)
        if rel.endswith("/index.html") and any(
            tool in rel
            for tool in (
                "gbp-health-check/",
                "gbp-category-picker/",
                "gbp-post-drafts/",
                "gbp-service-list/",
                "gbp-review-reply-drafts/",
                "gbp-description-drafts/",
                "google-review-request-templates/",
                "map-pack-rank-log/",
            )
        ):
            if '"WebApplication"' not in text:
                errors.append(f"{rel}: tool page missing WebApplication schema")
            if '"WebSite"' not in text:
                errors.append(f"{rel}: tool page missing WebSite schema")

    print(f"Checked {len(pages)} HTML pages")
    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(" -", w)
    if errors:
        print("FAILURES:")
        for e in errors:
            print(" -", e)
        return 1
    print("All checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
