#!/usr/bin/env python3
"""Generate the pass-8 website and phone guide."""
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


url = "https://mapgraft.co.uk/google-business-profile-website-and-phone/"
faqs = [
    ("What website address should a trade put on Google Business Profile?",
     "Google says to enter the full URL, including http:// or https://, and to make sure Googlebot is not blocked on the site. The website should represent the business, not a redirect to another firm's page."),
    ("How many phone numbers can a Business Profile show?",
     "Google says you can add up to 2 more phone numbers besides the primary number. They can be mobile or landline numbers. Fax numbers cannot be added. The number must be under the direct control of the business."),
    ("Can a trade hide the phone number on Google?",
     "Yes. Google's steps are More, Business Profile settings, Advanced settings, then turn on Don't show under Phone number. If you choose to show a number, it should be one the business controls."),
    ("Can every UK trade add WhatsApp or text chat on the profile?",
     "Not always. Google says chat options are available for select regions and might not be available for every Business Profile. A claimed and verified profile can add WhatsApp, text message or Facebook Messenger where the option is offered."),
    ("Does a correct website or phone number guarantee a Map Pack ranking?",
     "No. These fields help customers contact the business. Google decides what appears in local results. MapGraft does not promise a ranking."),
]
body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Website and phone')}</nav>
    <span class="kicker">Google Business Profile · Contact</span>
    <h1>Google Business Profile website and phone for UK trades</h1>
    <p>The website and phone fields are how a customer gets from the profile to the business. This guide follows Google's published contact rules. It does not promise calls or rankings.</p>
  </div>
</section>
<section aria-labelledby="why-w">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-w">Use the business's own contact details</h2>
      <p>Google's representation guidelines say to provide a phone number that connects to the individual business location, or a website that represents that location. Use a local phone number instead of a central call centre helpline whenever possible. The phone number must be under the direct control of the business. Premium numbers are not acceptable, regardless of the rate charged to the caller. Google also says not to use a number or URL that redirects people to a different business, including a page created on a social media site.</p>
      <p>Google's edit-profile help says to enter the full website URL, including http:// or https://, and to make sure Googlebot is not blocked on the site. To check for possible penalties to the site, Google says to use Search Console.</p>
    </div>
    <div>
      <span class="kicker">Keep the fields separate</span>
      <h2>Do not put contact details in the wrong place</h2>
      <ul class="ticks">
        <li>The website belongs in the website field, not in the <a href="/google-business-profile-description/">description</a>.</li>
        <li>The phone number belongs in the phone field, not in the <a href="/google-business-profile-business-name/">business name</a>.</li>
        <li>A custom service name should not include a phone number. See <a href="/google-business-profile-services/">services</a>.</li>
        <li>The same public number should match the website and directories. See <a href="/nap-consistency-for-trades/">NAP consistency</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-w">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="do-w">How to set the website and phone</h2></div>
    <ol class="checks">
      <li><h3>Claim the profile, and verify it if Google asks</h3><p>Google says some businesses must verify before they can change profile details. Chat options need a claimed and verified profile. See <a href="/google-business-profile-verification/">verification</a>.</p></li>
      <li><h3>Add the primary phone the business answers</h3><p>Google's steps are Edit profile, Contact, then Phone number. Use a mobile or landline. Do not add a fax number. Prefer a local number the business controls over a central call centre helpline.</p></li>
      <li><h3>Add extra numbers only if the business controls them</h3><p>Google allows up to 2 more numbers besides the primary number. You can hide the phone number in More, Business Profile settings, Advanced settings, then Don't show.</p></li>
      <li><h3>Add the full website address</h3><p>Include http:// or https:// and use a site that represents the business. Google says not to use a URL that sends people to a different business, including a social page used as a redirect.</p></li>
      <li><h3>Check that Google can open the site</h3><p>Google says Googlebot must not be blocked. Use Search Console to check for possible penalties to the site.</p></li>
      <li><h3>Add chat only if Google offers it</h3><p>Where available, a claimed and verified profile can add WhatsApp, text message or Facebook Messenger. Chat is not available in every region.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-w">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-w">Example contact details</h2><p>These are example scenarios, not real MapGraft clients. No real phone number is shown.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Matching details</h3><p>[Example] A plumber's profile shows the number the office answers and the firm's own website. The website contact page uses the same name and number.</p></div>
      <div class="card"><h3>[Example] Details to avoid</h3><p>[Example] The profile website points at a lead site that sends the customer to several firms, and the phone number is a premium line. Those details do not connect the customer to that plumber.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3039617?hl=en", "Google Business Profile Help: edit your Business Profile, including website and phone"),
    ("https://support.google.com/business/answer/16750496?hl=en", "Google Business Profile Help: add your phone number"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business, including website and phone"),
    ("https://support.google.com/business/answer/15013580?hl=en", "Google Business Profile Help: chat with customers from your Business Profile"),
])}
{faq_html("Website and phone: questions", faqs)}
{related([
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the public name and phone matching."),
    ("/google-business-profile-description/", "GBP description", "Do not put the website URL in the description."),
    ("/google-business-profile-hours/", "GBP hours", "Publish the hours the phone is answered."),
    ("/google-business-profile-insights/", "GBP insights", "Calls and website clicks are counted separately."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-website-and-phone/index.html",
    "GBP Website and Phone for UK Trades | MapGraft",
    "Set a Google Business Profile website and phone for a UK trade: use the business site and a number it controls. Chat is region-limited. No ranking promise.",
    url, "Website and phone", body, faqs,
    "How to set a Google Business Profile website and phone for a UK trade",
    ["Claim the profile, and verify it if Google asks", "Add the primary phone the business answers", "Add extra numbers only if the business controls them", "Add the full website address", "Check that Google can open the site", "Add chat only if Google offers it"],
)
print("pass-8 page done")
