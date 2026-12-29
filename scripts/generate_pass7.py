#!/usr/bin/env python3
"""Generate pass-7 MapGraft guides and the rank log tool."""
from pathlib import Path
import json
import re

ROOT = Path("/workspace")
SRC = (ROOT / "local-seo-guides/index.html").read_text()
HEADER_LOGO = re.search(
    r'(<a class="logo" href="/" aria-label="MapGraft home">.*?</a>)', SRC, re.S
).group(1)
FOOTER = re.search(r'(<footer class="site-footer">.*?</html>)', SRC, re.S).group(1)
JOBBER = (
    "https://clienthub.getjobber.com/client_hubs/"
    "95b7c38d-bead-4cf4-9866-6d5ef1b0e25e/public/work_request/new"
)
TODAY = "2026-12-29"

NAV = """    <nav class="nav" id="site-nav" aria-label="Main">
      <a href="/">Home</a>
      <a href="/how-it-works.html">How it works</a>
      <a href="/pricing.html">Pricing</a>
      <a href="/local-seo-guides/" aria-current="page">Guides</a>
      <a href="/contact.html">Contact</a>
      <a href="/signup.html">Sign up</a>
      <a class="btn btn-primary btn-sm" href="/signup.html">Get started</a>
    </nav>"""


def org_block():
    return {
        "@type": "Organization",
        "@id": "https://mapgraft.co.uk/#organization",
        "name": "MapGraft",
        "url": "https://mapgraft.co.uk/",
        "logo": {
            "@type": "ImageObject",
            "url": "https://mapgraft.co.uk/assets/mapgraft-logo.png",
            "width": 512,
            "height": 512,
        },
        "email": "hello@mapgraft.co.uk",
        "areaServed": {"@type": "Country", "name": "United Kingdom"},
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "hello@mapgraft.co.uk",
            "areaServed": "GB",
            "availableLanguage": "English",
        },
    }


def website_block():
    return {
        "@type": "WebSite",
        "@id": "https://mapgraft.co.uk/#website",
        "url": "https://mapgraft.co.uk/",
        "name": "MapGraft",
        "inLanguage": "en-GB",
        "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
    }


def webpage_block(url, name):
    return {
        "@type": "WebPage",
        "@id": url + "#webpage",
        "url": url,
        "name": name,
        "isPartOf": {"@id": "https://mapgraft.co.uk/#website"},
        "about": {"@id": "https://mapgraft.co.uk/#organization"},
        "dateModified": TODAY,
        "inLanguage": "en-GB",
    }


def page_html(title, description, canonical, crumbs, body, graph):
    ld = {"@context": "https://schema.org", "@graph": graph}
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#0d1117">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/flagship.css">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_GB">
<meta property="og:site_name" content="MapGraft">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://mapgraft.co.uk/assets/hero-poster.jpg">
<meta property="og:image:alt" content="MapGraft — Google Business Profile care for UK trades">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="https://mapgraft.co.uk/assets/hero-poster.jpg">
<script type="application/ld+json">
{json.dumps(ld, indent=1, ensure_ascii=False)}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    {HEADER_LOGO}
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
{NAV}
  </div>
</header>
<main id="main">
{body}
</main>
{FOOTER}"""


def faq_html(heading, items):
    blocks = "\n".join(f'    <div class="qa"><h3>{q}</h3><p>{a}</p></div>' for q, a in items)
    return f"""<section class="section-alt" aria-labelledby="faq-h">
  <div class="wrap faq-wrap" style="max-width:860px">
    <span class="kicker">Questions tradespeople ask</span>
    <h2 id="faq-h">{heading}</h2>
{blocks}
  </div>
</section>"""


def faq_schema(url, items):
    return {
        "@type": "FAQPage",
        "@id": url + "#faq",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }


def crumbs_schema(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": url}
            for i, (name, url) in enumerate(items, 1)
        ],
    }


def related(cards):
    inner = "\n".join(
        f'      <div class="card"><h3><a href="{href}">{title}</a></h3><p>{blurb}</p></div>'
        for href, title, blurb in cards
    )
    return f"""<section aria-labelledby="rel-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Keep going</span><h2 id="rel-h">Related guides and tools</h2></div>
    <div class="grid grid-3 related">
{inner}
    </div>
  </div>
</section>"""


CTA = f"""<section class="section-alt" aria-labelledby="cta-h">
  <div class="wrap">
    <div class="final-cta">
      <h2 id="cta-h">Want this looked after for you?</h2>
      <p>MapGraft looks after Google Business Profiles for UK trades from £49 a month. Sign-up uses the existing MapGraft form. For a general enquiry, use the Jobber request form.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/signup.html">Get started in 3 steps</a>
        <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>
        <a class="btn btn-ghost" href="{JOBBER}" rel="noopener noreferrer" target="_blank">Open the Jobber request form</a>
      </div>
    </div>
  </div>
</section>"""


def write(rel, html):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html)
    print("wrote", rel, len(html))


def crumbs(label):
    return [
        '<a href="/">Home</a>',
        '<a href="/local-seo-guides/">Local SEO guides</a>',
        f'<span aria-current="page">{label}</span>',
    ]


def crumb_nav(label):
    return ' <span aria-hidden="true">›</span> '.join(crumbs(label))


def sources(items):
    lis = "\n".join(f'      <li><a href="{href}" rel="noopener noreferrer">{text}</a></li>' for href, text in items)
    return f"""<section class="section-alt" aria-labelledby="src-h">
  <div class="wrap">
    <h2 id="src-h">Official sources used for this guide</h2>
    <p>These pages were checked on 29 December 2026. Product screens change, so follow the current official steps if a label has moved.</p>
    <ul>
{lis}
    </ul>
  </div>
</section>"""



def guide(rel, title, description, url, crumb, body, faqs, howto_name, howto_steps):
    graph = [
        org_block(), website_block(), webpage_block(url, crumb),
        {"@type": "Article", "headline": crumb, "dateModified": TODAY, "inLanguage": "en-GB",
         "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}, "mainEntityOfPage": url},
        {"@type": "HowTo", "name": howto_name,
         "step": [{"@type": "HowToStep", "position": i, "name": name} for i, name in enumerate(howto_steps, 1)]},
        faq_schema(url, faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            (crumb, url),
        ]),
    ]
    write(rel, page_html(title, description, url, crumbs(crumb), body, graph))


def tool_page(rel, title, description, url, crumb, body, faqs):
    write(rel, page_html(title, description, url, crumbs(crumb), body, [
        org_block(), website_block(), webpage_block(url, crumb),
        {"@type": "WebApplication", "name": title.split(" | ")[0], "url": url,
         "applicationCategory": "BusinessApplication", "operatingSystem": "Any",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}},
        faq_schema(url, faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            (crumb, url),
        ]),
    ]))


# Multi-location
m_url = "https://mapgraft.co.uk/multi-location-google-profiles-for-trades/"
m_faqs = [
    ("Can a travelling trade create a Google profile for every town it covers?",
     "No. Google says a service-area business that travels to customers is allowed one service-area profile, unless it has different locations with separate service areas and separate staff at each location."),
    ("When can a trade have more than one Business Profile?",
     "Google says a service business with different locations, separate service areas and separate staff at each location is allowed one profile for each location. A virtual office is not eligible unless it is staffed during business hours."),
    ("Should every location of the same trade use the same name?",
     "Google's chain guidelines say locations of the same business should use the same name and the same main category, unless the real-world name consistently differs."),
    ("Does a second profile guarantee more Map Pack coverage?",
     "No. Google decides what appears in local results. MapGraft does not promise a ranking from an extra profile."),
]
m_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Multi-location profiles')}</nav>
    <span class="kicker">Google Business Profile · Locations</span>
    <h1>Multi-location Google profiles for UK trades</h1>
    <p>A second van is not automatically a second Google profile. This guide follows Google's published rules for service-area businesses and locations with separate staff. It does not promise extra Map Pack coverage.</p>
  </div>
</section>
<section aria-labelledby="why-m">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-m">One profile unless the locations are real</h2>
      <p>Google says a service-area business should have one profile for the central office or location, with a designated service area. If the business travels to customers and has no storefront with clear signage, it is allowed one service-area profile.</p>
      <p>Google also says that if a service business has different locations, with separate service areas and separate staff at each location, it is allowed one profile for each location.</p>
    </div>
    <div>
      <span class="kicker">What does not qualify</span>
      <h2>Do not invent a branch</h2>
      <ul class="ticks">
        <li>A town on the service-area list is not a second location.</li>
        <li>A virtual office is not eligible unless it is staffed during business hours.</li>
        <li>A mailbox or P.O. box is not an acceptable address.</li>
        <li>A second profile for the same location is a duplicate. See <a href="/duplicate-google-business-listings/">duplicate listings</a>.</li>
        <li>Service-area setup for one travelling business is covered in the <a href="/google-business-profile-service-areas/">service areas guide</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-m">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Decision</span><h2 id="do-m">How to decide whether a second profile is allowed</h2></div>
    <ol class="checks">
      <li><h3>List the real places the business operates from</h3><p>Write down each yard, office or shop that has its own staff. Do not list towns you only visit.</p></li>
      <li><h3>Check whether each place has separate staff</h3><p>Google allows one profile per location when the locations have separate service areas and separate staff.</p></li>
      <li><h3>Keep one profile if the business only travels from one base</h3><p>Add the towns you cover on that one profile. Google currently allows up to 20 service areas.</p></li>
      <li><h3>Use the same name and main category at each real location</h3><p>Google's chain guidelines say locations of the same business should keep the name and main category consistent, unless the real-world name differs.</p></li>
      <li><h3>Give each location its own accurate phone, hours and website page if those differ</h3><p>Do not point every location at a page for a different branch.</p></li>
      <li><h3>Verify each eligible profile</h3><p>See <a href="/google-business-profile-verification/">GBP verification</a>. Do not create a profile just to try another verification method.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-m">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-m">Example decisions</h2><p>These are example scenarios, not real MapGraft clients.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] One base, several towns</h3><p>[Example] An electrician works from one yard in Wrexham and covers Chester and Flintshire. There is one staffed base. The firm keeps one service-area profile and lists the towns it covers.</p></div>
      <div class="card"><h3>[Example] Two staffed bases</h3><p>[Example] A heating firm has a staffed office in Wrexham and a separate staffed office in Chester, each with its own team and service area. Google's guidelines allow one profile for each of those locations.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business, including service-area and multi-location rules"),
    ("https://support.google.com/business/answer/9157481?hl=en", "Google Business Profile Help: manage service areas"),
])}
{faq_html("Multi-location profiles: questions", m_faqs)}
{related([
    ("/google-business-profile-service-areas/", "GBP service areas", "Set towns on one travelling profile."),
    ("/duplicate-google-business-listings/", "Duplicate listings", "Do not create a second profile for the same location."),
    ("/google-business-profile-verification/", "GBP verification", "Verify each eligible profile."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep each location's public details accurate."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "multi-location-google-profiles-for-trades/index.html",
    "Multi-Location Google Profiles for UK Trades | MapGraft",
    "When a UK trade can have more than one Google Business Profile: one service-area profile unless locations have separate staff and service areas. No ranking promise.",
    m_url, "Multi-location profiles", m_body, m_faqs,
    "How to decide whether a UK trade can have more than one Google Business Profile",
    ["List the real places the business operates from", "Check whether each place has separate staff", "Keep one profile if the business only travels from one base", "Use the same name and main category at each real location", "Give each location its own accurate phone, hours and website page if those differ", "Verify each eligible profile"],
)

# Local links
k_url = "https://mapgraft.co.uk/local-links-for-trades/"
k_faqs = [
    ("Are local links the same as directory citations?",
     "No. A citation is a listing of the business name, address or phone. A link is another website pointing to yours. The citations guide covers listing tidy-up."),
    ("Does Google say links can affect local ranking?",
     "Google says prominence is based on information such as how many websites link to a business and how many reviews it has. Google also says there is no way to request or pay for a better local ranking."),
    ("Can a trade buy local links?",
     "Google's spam policies treat buying or selling links for ranking purposes as link spam. Paid or sponsored links should be qualified with rel=\"nofollow\" or rel=\"sponsored\"."),
    ("Do local links guarantee a Map Pack place?",
     "No. MapGraft does not promise a ranking from links, sponsorships or directories."),
]
k_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Local links')}</nav>
    <span class="kicker">Website · Local links</span>
    <h1>Local links for UK trade websites</h1>
    <p>A link from another website is different from a directory listing. This guide follows Google's published notes on prominence and link spam. It does not promise rankings, and it does not invent link counts.</p>
  </div>
</section>
<section aria-labelledby="why-k">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-k">Prominence can include links</h2>
      <p>Google says local results are mainly based on relevance, distance and prominence. It says prominence is also based on information such as how many websites link to a business and how many reviews it has.</p>
      <p>Google also says there is no way to request or pay for a better local ranking, and that the ranking system details stay confidential.</p>
    </div>
    <div>
      <span class="kicker">What not to buy</span>
      <h2>Link spam is not a local tactic</h2>
      <ul class="ticks">
        <li>Do not buy or sell links to manipulate rankings.</li>
        <li>Do not join excessive link exchanges.</li>
        <li>Do not use automated programs to create links.</li>
        <li>Do not pay for low-quality directory or bookmark links.</li>
        <li>If a link is paid or sponsored, Google says it should use <code>rel="nofollow"</code> or <code>rel="sponsored"</code>.</li>
        <li>Directory name and phone tidy-up belongs in <a href="/local-citations-for-trades/">local citations</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-k">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Practical sources</span><h2 id="do-k">How to look for honest local links</h2></div>
    <ol class="checks">
      <li><h3>Start with pages that already mention the business</h3><p>A trade body, supplier, merchant or local organisation may already name the firm without linking to the website.</p></li>
      <li><h3>Ask only where a link would help a reader</h3><p>A member page, a completed-job credit, or a sponsorship page can reasonably point to the business website.</p></li>
      <li><h3>Use the real website address</h3><p>Link to the homepage or a useful service page, not a tracking redirect that hides the destination.</p></li>
      <li><h3>Keep the business name matching the profile</h3><p>See <a href="/nap-consistency-for-trades/">NAP consistency</a>.</p></li>
      <li><h3>Decline packages that promise a number of links</h3><p>A promised link count is not a Google ranking factor you can buy.</p></li>
      <li><h3>Do not treat a new link as a ranking result</h3><p>Record calls and profile actions from <a href="/google-business-profile-insights/">GBP insights</a>. Do not invent a before-and-after position.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-k">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-k">Example links</h2><p>These are example scenarios, not real websites or client results.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Useful local mention</h3><p>[Example] A trade association member page names the firm and links to its website so a customer can check the business. The name and phone match the Google profile.</p></div>
      <div class="card"><h3>[Example] Link to avoid</h3><p>[Example] A seller offers 50 directory links for a fee and promises a Map Pack place. That is a paid link package, not a customer-facing mention.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/7091?hl=en", "Google Business Profile Help: tips to improve local ranking, including prominence"),
    ("https://developers.google.com/search/docs/essentials/spam-policies", "Google Search Central: spam policies, including link spam"),
])}
{faq_html("Local links: questions", k_faqs)}
{related([
    ("/local-citations-for-trades/", "Local citations", "Tidy listings. Distinct from links."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the name and phone matching."),
    ("/local-landing-pages-for-trades/", "Local landing pages", "Give a useful page for a link to point at."),
    ("/google-business-profile-insights/", "GBP insights", "Use Google's own performance figures."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "local-links-for-trades/index.html",
    "Local Links for UK Trade Websites | MapGraft",
    "How UK trades can look for honest local links without buying link packages. Google says prominence can include links, and link spam is against its policies. No ranking promise.",
    k_url, "Local links", k_body, k_faqs,
    "How to look for honest local links for a UK trade website",
    ["Start with pages that already mention the business", "Ask only where a link would help a reader", "Use the real website address", "Keep the business name matching the profile", "Decline packages that promise a number of links", "Do not treat a new link as a ranking result"],
)

# Honest rank tracking
r_url = "https://mapgraft.co.uk/track-map-pack-rankings-honestly/"
r_faqs = [
    ("Can a trade pay Google for a better local ranking?",
     "No. Google says there is no way to request or pay for a better local ranking on Google."),
    ("Why can the same search show a different Map Pack on two phones?",
     "Google says distance is how far each business is from the customer searching. If the customer does not share a location, Google uses what it knows about their location. Results can also differ by time and device."),
    ("Is a screenshot from one search a ranking report?",
     "No. One search from one place is a single observation. It is not a fixed position for every customer."),
    ("Does MapGraft publish invented ranking positions?",
     "No. This guide and the rank log use only what you actually saw. MapGraft does not invent positions, calls or client results."),
]
r_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Honest Map Pack checks')}</nav>
    <span class="kicker">Google Maps · Ranking checks</span>
    <h1>How to track Map Pack rankings honestly</h1>
    <p>A Map Pack check is only useful if it records where, when and what was searched. This guide follows Google's published notes on local ranking. It does not invent positions or promise a place in the results.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/map-pack-rank-log/">Open the rank log</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-r">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-r">Relevance, distance and prominence</h2>
      <p>Google says local results are mainly based on relevance, distance and prominence. Distance is how far each business is from the person searching. If that person does not share a location, Google uses what it knows about their location.</p>
      <p>Google also says there is no way to request or pay for a better local ranking. Support teams cannot manually change a ranking.</p>
    </div>
    <div>
      <span class="kicker">What a check is not</span>
      <h2>One search is not a fixed rank</h2>
      <ul class="ticks">
        <li>A search from the office is not the same as a search from a customer's street.</li>
        <li>A signed-in phone can show different results from a signed-out phone.</li>
        <li>Profile calls and website clicks belong in <a href="/google-business-profile-insights/">GBP insights</a>, not in a guessed position.</li>
        <li>Do not write down a position you did not see.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-r">
  <div class="wrap">
    <div class="section-head"><span class="kicker">A simple check</span><h2 id="do-r">How to record a Map Pack check</h2></div>
    <ol class="checks">
      <li><h3>Choose one real search a customer might type</h3><p>Use a job and a town, such as a boiler repair in a town you cover. Do not invent a search volume.</p></li>
      <li><h3>Write down the place you searched from</h3><p>Record the town or area of the phone or computer, not a hoped-for ranking town.</p></li>
      <li><h3>Note the date and whether you were signed in</h3><p>Those details explain why a later check may differ.</p></li>
      <li><h3>Record only what you saw</h3><p>Note whether the business appeared in the local results, did not appear, or you could not tell.</p></li>
      <li><h3>Repeat the same search from the same place later</h3><p>Compare like with like. Do not compare a town-centre search with a search from another county and call it a ranking change.</p></li>
      <li><h3>Use the log as a notebook, not a score</h3><p>The <a href="/map-pack-rank-log/">rank log</a> stays in the browser and does not calculate a ranking.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-r">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-r">Example log line</h2><p>This is an example note, not a real ranking result. No position number is given.</p></div>
    <div class="card"><h3>[Example] Plumber checking one search</h3><p>[Example] On 29 December, from Wrexham, signed out, the owner searched “boiler repair Wrexham”. The business appeared in the local results. The note does not claim the same result for every street in Wrexham.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/7091?hl=en", "Google Business Profile Help: tips to improve local ranking"),
    ("https://support.google.com/business/answer/2911778?hl=en", "Google Business Profile Help: add or claim a Business Profile, including that support cannot manually change ranking"),
])}
{faq_html("Honest Map Pack checks: questions", r_faqs)}
{related([
    ("/map-pack-rank-log/", "Map Pack rank log", "Record what you actually saw. Not a ranking score."),
    ("/google-business-profile-insights/", "GBP insights", "Use calls and clicks Google reports."),
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Troubleshooting if the profile is missing."),
    ("/google-maps-ranking-service/", "Google Maps ranking service", "How MapGraft describes Map Pack work."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "track-map-pack-rankings-honestly/index.html",
    "How to Track Map Pack Rankings Honestly | MapGraft",
    "How UK trades can record a Google Map Pack check honestly: note the search, place, date and what you saw. Google says local results depend on relevance, distance and prominence. No invented rankings.",
    r_url, "Honest Map Pack checks", r_body, r_faqs,
    "How to record a Map Pack check honestly",
    ["Choose one real search a customer might type", "Write down the place you searched from", "Note the date and whether you were signed in", "Record only what you saw", "Repeat the same search from the same place later", "Use the log as a notebook, not a score"],
)

# Rank log tool
t_url = "https://mapgraft.co.uk/map-pack-rank-log/"
t_faqs = [
    ("Does the rank log check Google for me?",
     "No. You search yourself, then record what you saw. The tool does not query Google and does not invent a position."),
    ("Is the log a ranking score?",
     "No. It is a notebook of checks. Google says local results depend on relevance, distance and prominence, so one check is not a fixed rank."),
    ("Where are the log entries stored?",
     "They stay in this browser for the current visit. MapGraft does not receive them. Copy the log if you want to keep it."),
]
t_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Map Pack rank log')}</nav>
    <span class="kicker">Practical tool · Ranking checks</span>
    <h1>Map Pack rank log for trades</h1>
    <p>Record a search you actually ran. The log stays in this browser. It does not check Google, and it does not turn a note into a ranking score.</p>
  </div>
</section>
<section aria-labelledby="log-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="log-h">Add a check you ran</h2>
    <form class="tool-form" data-rank-log>
      <label for="rl-query">Search you typed</label>
      <input id="rl-query" name="query" type="text" maxlength="80" placeholder="boiler repair Wrexham" required>
      <label for="rl-place">Town or area you searched from</label>
      <input id="rl-place" name="place" type="text" maxlength="60" placeholder="Wrexham" required>
      <label for="rl-date">Date of the check</label>
      <input id="rl-date" name="date" type="text" maxlength="20" placeholder="29 December 2026" required>
      <label for="rl-seen">What you saw</label>
      <select id="rl-seen" name="seen" required>
        <option value="">Choose one</option>
        <option value="appeared">The business appeared in the local results</option>
        <option value="missing">The business did not appear in the local results</option>
        <option value="unsure">I could not tell</option>
      </select>
      <label for="rl-note">Note (optional)</label>
      <input id="rl-note" name="note" type="text" maxlength="120" placeholder="Signed out, phone">
      <div class="actions">
        <button class="btn btn-primary" type="submit">Add to the log</button>
        <button class="btn btn-ghost" type="reset">Clear the log</button>
      </div>
    </form>
    <div class="tool-result" data-rank-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <noscript><p>This tool needs JavaScript. You can still read <a href="/track-map-pack-rankings-honestly/">how to track Map Pack rankings honestly</a>.</p></noscript>
    <p class="form-note">Record only what you saw. See <a href="/track-map-pack-rankings-honestly/">honest Map Pack checks</a>.</p>
  </div>
</section>
{faq_html("Map Pack rank log: questions", t_faqs)}
{related([
    ("/track-map-pack-rankings-honestly/", "Honest Map Pack checks", "Why one search is not a fixed rank."),
    ("/google-business-profile-insights/", "GBP insights", "Use the calls and clicks Google shows."),
    ("/gbp-health-check/", "GBP health check", "Tick profile basics. Not a ranking score."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
tool_page(
    "map-pack-rank-log/index.html",
    "Map Pack Rank Log for UK Trades | MapGraft",
    "Record a Google Map Pack check you actually ran: the search, the place, the date and what you saw. The log stays in the browser and is not a ranking score.",
    t_url, "Map Pack rank log", t_body, t_faqs,
)

print("pass-7 pages done")
