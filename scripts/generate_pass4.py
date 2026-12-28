#!/usr/bin/env python3
"""Generate pass-4 MapGraft guides from official Apple and Google documentation."""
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
TODAY = "2026-12-28"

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
    <p>These pages were checked on 28 December 2026. Product screens change, so follow the current official steps if a label has moved.</p>
    <ul>
{lis}
    </ul>
  </div>
</section>"""


# ----- Apple Business Connect -----
apple_url = "https://mapgraft.co.uk/apple-business-connect-for-trades/"
apple_faqs = [
    ("Is Apple Business Connect still the name to search for?",
     "Apple's UK support pages say Apple Business Connect is now part of Apple Business. Sign in at business.apple.com. Older bookmarks and articles may still use the Business Connect name."),
    ("Can a trade that works from home hide its address on Apple Maps?",
     "Apple's published location guidance requires a customer-facing physical place. Residential addresses and mobile businesses are listed as not eligible for a location record. Apple's add-a-location guide does not describe a hide-address or service-area setting like Google Business Profile."),
    ("Does claiming Apple Maps replace Google Business Profile?",
     "No. Google remains the main local search listing for most UK trades. Apple Maps, Siri and related Apple services are a separate place card. Keep the public name, phone and website matching if you do claim a place."),
    ("Does an Apple place card guarantee more calls?",
     "No. A claimed place card lets you correct the details Apple shows. MapGraft does not promise calls, jobs or rankings from Apple Maps."),
]
apple_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Apple Business Connect')}</nav>
    <span class="kicker">Apple Maps · Place cards</span>
    <h1>Apple Business Connect for UK trades</h1>
    <p>Apple Business Connect is now part of Apple Business. It is how a business claims or updates the place card that can appear in Apple Maps, Siri and related Apple services. This guide is for UK trades. It does not promise rankings or calls.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#apple-setup">Jump to setup steps</a>
      <a class="btn btn-ghost" href="/google-business-profile-service-areas/">Compare with Google service areas</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-apple">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What it is</span>
      <h2 id="why-apple">A separate listing from Google</h2>
      <p>Apple's support pages say that business details updated in Apple Business can appear in Maps, Siri, Safari, Calendar and more. If a place already appears in Maps, Apple says the owner can use Claim This Place, then sign in to Apple Business.</p>
      <p>Google Business Profile is still the listing most UK trade searches depend on. Treat Apple as another place customers may look, not as a replacement. See <a href="/bing-places-for-trades/">Bing Places</a> for the same idea on Bing.</p>
    </div>
    <div>
      <span class="kicker">Who should claim a place</span>
      <h2>Storefront first, home address last</h2>
      <ul class="ticks">
        <li>Claim or add a place if customers visit a shop, yard, showroom or staffed office.</li>
        <li>Apple's location-eligibility guidance says a location must have a distinct, customer-facing physical presence that a visitor can navigate to.</li>
        <li>The same guidance lists residential addresses, mobile businesses and places the public cannot visit as not eligible for a location record.</li>
        <li>If you work from home and hide the street address on Google, do not publish that home address on Apple Maps just to get a pin.</li>
        <li>Keep Google service-area setup as described in <a href="/google-business-profile-service-areas/">GBP service areas</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="apple-setup" aria-labelledby="setup-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="setup-h">How to claim or add an Apple place card</h2></div>
    <ol class="checks">
      <li><h3>Search Apple Maps for the business</h3><p>See whether a place card already exists before creating another one.</p></li>
      <li><h3>Sign in at business.apple.com</h3><p>Apple's current guides use Apple Business. You can also start from Claim This Place on an existing Maps card.</p></li>
      <li><h3>Add or claim the location</h3><p>In Apple Business, Apple's guide uses Brands, then Locations, then Add Location. Confirm the pin is on the correct building.</p></li>
      <li><h3>Match the public details</h3><p>Use the same public name, main phone and website as Google and the trade website. See <a href="/nap-consistency-for-trades/">NAP consistency</a>.</p></li>
      <li><h3>Choose an accurate category and hours</h3><p>Pick the category that matches the main trade. Set the hours when the phone is answered or when customers can visit.</p></li>
      <li><h3>Verify the organisation</h3><p>Apple says organisation verification uses two methods and can take up to five working days. An existing Maps location may also offer phone verification using the number Apple already holds.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-apple">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-apple">Example decisions</h2><p>These are example scenarios, not real MapGraft clients or Apple audits.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Trade counter with a yard</h3><p>[Example] Customers collect materials from a signed trade counter. The owner claims the existing Apple Maps card, matches the Google name and phone, and adds the website. The pin is moved onto the yard entrance building.</p></div>
      <div class="card"><h3>[Example] Plumber working from home</h3><p>[Example] The Google profile is a service-area listing with the home address hidden. The owner does not create an Apple Maps place at the house. Google, the website and directories stay the public listings.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.apple.com/en-gb/guide/apple-business-connect/welcome/web", "Apple Business Connect User Guide: Apple Business Connect is now Apple Business"),
    ("https://support.apple.com/en-gb/108924", "Apple Support: correct or add a business in Maps"),
    ("https://support.apple.com/en-gb/guide/business/abcb98816a34/web", "Apple Business: add a single location"),
    ("https://business.apple.com/docs/api/v1/guidance/location_eligibility", "Apple Business: location capture eligibility"),
])}
{faq_html("Apple Business Connect: questions", apple_faqs)}
{related([
    ("/bing-places-for-trades/", "Bing Places", "Claim the Bing listing and keep details matching Google."),
    ("/local-citations-for-trades/", "Local citations", "Tidy directories and other listings."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Hide a home address on Google when you travel to customers."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep name, address and phone matching."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write("apple-business-connect-for-trades/index.html", page_html(
    "Apple Business Connect for UK Trades | MapGraft",
    "How UK trades can claim an Apple Maps place card in Apple Business, formerly Apple Business Connect, and when a home-based trade should not publish a residential address.",
    apple_url,
    crumbs("Apple Business Connect"),
    apple_body,
    [
        org_block(), website_block(), webpage_block(apple_url, "Apple Business Connect for UK trades"),
        {"@type": "Article", "headline": "Apple Business Connect for UK trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}, "mainEntityOfPage": apple_url},
        {"@type": "HowTo", "name": "How to claim or add an Apple place card for a UK trade",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Search Apple Maps for the business"},
             {"@type": "HowToStep", "position": 2, "name": "Sign in at business.apple.com"},
             {"@type": "HowToStep", "position": 3, "name": "Add or claim the location"},
             {"@type": "HowToStep", "position": 4, "name": "Match the public details"},
             {"@type": "HowToStep", "position": 5, "name": "Choose an accurate category and hours"},
             {"@type": "HowToStep", "position": 6, "name": "Verify the organisation"},
         ]},
        faq_schema(apple_url, apple_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Apple Business Connect", apple_url),
        ]),
    ],
))

# ----- Duplicate listings -----
dup_url = "https://mapgraft.co.uk/duplicate-google-business-listings/"
dup_faqs = [
    ("How many Google Business Profiles should one trade have?",
     "Google's guidelines say there should be only one profile per business. A service-area trade should have one profile for the central office or location, with a service area. Separate staffed locations can each have a profile."),
    ("Can I create a second profile for a different service?",
     "No. Google says not to create separate profiles for different services. List the services on the existing profile instead."),
    ("What should I do if I moved premises?",
     "Edit the address on the existing profile. Do not create a new profile for the new address."),
    ("Will merging duplicates keep every review reply?",
     "Google says that when two profiles are merged, reviews are combined, but replies to reviews may be lost. MapGraft does not promise that a merge will restore every reply."),
]
dup_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Duplicate listings')}</nav>
    <span class="kicker">Google Business Profile · Duplicates</span>
    <h1>Duplicate Google Business listings for UK trades</h1>
    <p>Google allows one Business Profile for each business. Extra profiles for the same firm can hide the duplicate from Search and Maps, split reviews, or confuse customers. This guide follows Google's published duplicate and representation rules. It does not promise a ranking.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#dup-fix">Jump to what to do</a>
      <a class="btn btn-ghost" href="/why-is-my-business-not-showing-on-google-maps/">Maps troubleshooting list</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-dup">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why duplicates happen</span>
      <h2 id="why-dup">Common trade causes</h2>
      <ul class="ticks">
        <li>A new profile was created after a move, instead of editing the old one.</li>
        <li>A second profile was made for another service, such as boilers or EV chargers.</li>
        <li>An old trading name or phone number still has a live Maps listing.</li>
        <li>Someone else verified a profile for the same business.</li>
        <li>Two profiles share the same address.</li>
      </ul>
    </div>
    <div>
      <span class="kicker">Google's rule</span>
      <h2>One profile per business</h2>
      <p>Google's help page on duplicates says multiple profiles for the same business may mislead customers and are against its policies. A profile considered a duplicate will not show on Google Search or Maps.</p>
      <p>Google's representation guidelines also say not to create more than one page for each location, and that a service-area business should have one profile for the central office or location with a designated service area.</p>
    </div>
  </div>
</section>
<section class="section-alt" id="dup-fix" aria-labelledby="fix-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">What to do</span><h2 id="fix-h">How to deal with a duplicate listing</h2></div>
    <ol class="checks">
      <li><h3>Search the current and old details</h3><p>Look up the trading name, old name, current phone and old phone on Google Maps.</p></li>
      <li><h3>Keep the verified profile you control</h3><p>If you created a duplicate of a business you already verified, Google says you can remove the duplicate from the Google Account. Check you are removing the extra profile, because content and managers on that profile are removed.</p></li>
      <li><h3>Request access if someone else owns it</h3><p>If a verified profile exists and is owned by someone else, Google says to request access from the current owner. After three days with no response, a claim option may appear. That option is not always available.</p></li>
      <li><h3>Ask Maps to merge true duplicates</h3><p>If two Maps profiles are the same business, Google says to report a suggestion on Google Maps. Merges are reviewed. Reviews combine; replies may be lost.</p></li>
      <li><h3>Do not create a replacement profile</h3><p>A new profile for the same business is another duplicate. Fix or claim the existing one.</p></li>
      <li><h3>Appeal only if two distinct businesses were merged</h3><p>Google says an appeal needs both businesses to be eligible and distinct, with evidence such as permanent signage if they share an address.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-dup">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-dup">Example tidy-up</h2><p>This is an example scenario, not a real listing case.</p></div>
    <div class="card">
      <h3>[Example] Electrician after a rebrand</h3>
      <p>[Example] Maps still shows the old trading name at the same town, plus the current verified profile. The owner keeps the verified profile, asks Google to merge or remove the old card, and updates the website and directories to the current name. No third profile is created.</p>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/12756178?hl=en", "Google Business Profile Help: resolve duplicate profiles and ownership issues"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business on Google"),
])}
{faq_html("Duplicate listings: questions", dup_faqs)}
{related([
    ("/gbp-suspension-and-reinstatement/", "GBP suspension", "What to do if Google suspends the profile."),
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Broader troubleshooting list."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep one public name and phone."),
    ("/google-business-profile-service-areas/", "GBP service areas", "One service-area profile, not one per town."),
    ("/gbp-health-check/", "GBP health check", "Tick whether duplicate listings have been checked."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write("duplicate-google-business-listings/index.html", page_html(
    "Duplicate Google Business Listings for UK Trades | MapGraft",
    "How UK trades should deal with duplicate Google Business Profiles: one profile per business, no extra listings for each service, and Google's merge and access steps.",
    dup_url,
    crumbs("Duplicate listings"),
    dup_body,
    [
        org_block(), website_block(), webpage_block(dup_url, "Duplicate Google Business listings for UK trades"),
        {"@type": "Article", "headline": "Duplicate Google Business listings for UK trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}, "mainEntityOfPage": dup_url},
        {"@type": "HowTo", "name": "How to deal with a duplicate Google Business listing",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Search the current and old details"},
             {"@type": "HowToStep", "position": 2, "name": "Keep the verified profile you control"},
             {"@type": "HowToStep", "position": 3, "name": "Request access if someone else owns it"},
             {"@type": "HowToStep", "position": 4, "name": "Ask Maps to merge true duplicates"},
             {"@type": "HowToStep", "position": 5, "name": "Do not create a replacement profile"},
             {"@type": "HowToStep", "position": 6, "name": "Appeal only if two distinct businesses were merged"},
         ]},
        faq_schema(dup_url, dup_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Duplicate listings", dup_url),
        ]),
    ],
))

# ----- Suspension -----
sus_url = "https://mapgraft.co.uk/gbp-suspension-and-reinstatement/"
sus_faqs = [
    ("What should I do first if Google suspends my Business Profile?",
     "Read the notice, check Google's guidelines, and fix anything that does not match the real business. Google says not to create a new Business Profile for the same business."),
    ("How do I ask Google to reinstate a suspended profile?",
     "Google says to use the Business Profile appeals tool, signed in with the Google account related to the profile. You can add optional evidence and an explanation. Google says appeals can only be submitted once."),
    ("What evidence can help an appeal?",
     "Google lists official business registration, a business licence, tax certificates and utility bills. The business name and address on those documents should match the profile."),
    ("Does MapGraft guarantee reinstatement?",
     "No. Google decides appeals. MapGraft does not promise that a suspended profile will be reinstated, or that a ranking will return."),
]
sus_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP suspension')}</nav>
    <span class="kicker">Google Business Profile · Suspension</span>
    <h1>Google Business Profile suspension and reinstatement for trades</h1>
    <p>Google may suspend or disable a Business Profile that does not follow its guidelines. This guide follows Google's published reinstatement steps for UK trades. It does not promise that an appeal will succeed.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#appeal-steps">Jump to appeal steps</a>
      <a class="btn btn-ghost" href="/duplicate-google-business-listings/">Check for duplicate listings</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-sus">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why profiles get suspended</span>
      <h2 id="why-sus">Guidelines Google publishes</h2>
      <p>Google's representation guidelines say a profile should reflect the business as it is recognised in the real world, use an accurate address or service area, choose the fewest categories needed, and keep one profile per business.</p>
      <ul class="ticks">
        <li>Keywords or a town stuffed into the business name.</li>
        <li>A virtual office or mailbox that is not a real operating location.</li>
        <li>A home address shown when customers do not visit, or a fake shop address.</li>
        <li>Duplicate profiles for the same business.</li>
        <li>Prohibited content or other policy breaches named in the notice.</li>
      </ul>
    </div>
    <div>
      <span class="kicker">What not to do</span>
      <h2>Do not start again with a new profile</h2>
      <p>Google's suspension help page says: do not create a new Business Profile for the same business. A new profile can be treated as another duplicate and does not replace a proper appeal.</p>
      <p>If the profile is missing from Maps, also use the <a href="/why-is-my-business-not-showing-on-google-maps/">Maps troubleshooting list</a>. Suspension is one possible cause, not the only one.</p>
    </div>
  </div>
</section>
<section class="section-alt" id="appeal-steps" aria-labelledby="appeal-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Reinstatement</span><h2 id="appeal-h">How to appeal a suspended profile</h2></div>
    <ol class="checks">
      <li><h3>Read the notice and the guideline named</h3><p>Fix the profile so it matches the real business before you appeal.</p></li>
      <li><h3>Gather matching evidence</h3><p>Google lists registration documents, a licence, tax certificates and utility bills. The name and address should match the profile.</p></li>
      <li><h3>Open the appeals tool with the right Google account</h3><p>Google says to confirm the account related to the profile, select the profile, then select the decision to appeal.</p></li>
      <li><h3>Add evidence and a plain explanation if you have them</h3><p>Google says supporting evidence is optional, and that an appeal can only be submitted once. Do not send a second appeal for the same issue before a decision.</p></li>
      <li><h3>Wait for the email decision</h3><p>Google's UK and EEA appeal page says reviews can take up to five working days. Check status in the appeals tool.</p></li>
      <li><h3>If the appeal is denied, use the extra review path Google offers</h3><p>Google says a denied reinstatement request may be eligible for an additional review with evidence that was not in the first appeal. UK businesses may also have the redress options Google describes for the UK and EEA.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-sus">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-sus">Example appeal preparation</h2><p>This is an example scenario, not a real suspension case.</p></div>
    <div class="card">
      <h3>[Example] Heating engineer with keywords in the name</h3>
      <p>[Example] The profile name includes extra words that are not on the van or invoices. The owner changes the name back to the real trading name, gathers a utility bill and registration document that match that name, and submits one appeal. No second profile is created.</p>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/4569145?hl=en", "Google Business Profile Help: fix suspended or disabled profiles"),
    ("https://support.google.com/business/answer/13597551?hl=en", "Google Business Profile Help: appeal profile and content restrictions, including UK and EEA notes"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business on Google"),
])}
{faq_html("GBP suspension: questions", sus_faqs)}
{related([
    ("/duplicate-google-business-listings/", "Duplicate listings", "One profile per business, and how to deal with extras."),
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Broader troubleshooting list."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Address and service-area rules that often come up in reviews."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the public name matching documents and the website."),
    ("/gbp-health-check/", "GBP health check", "Tick the profile basics before problems grow."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write("gbp-suspension-and-reinstatement/index.html", page_html(
    "Google Business Profile Suspension and Reinstatement for UK Trades | MapGraft",
    "What UK trades should do if Google suspends a Business Profile: follow the guidelines, do not create a new profile, and use Google's appeals tool. No reinstatement guarantee.",
    sus_url,
    crumbs("GBP suspension"),
    sus_body,
    [
        org_block(), website_block(), webpage_block(sus_url, "Google Business Profile suspension and reinstatement for trades"),
        {"@type": "Article", "headline": "Google Business Profile suspension and reinstatement for trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}, "mainEntityOfPage": sus_url},
        {"@type": "HowTo", "name": "How to appeal a suspended Google Business Profile",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Read the notice and the guideline named"},
             {"@type": "HowToStep", "position": 2, "name": "Gather matching evidence"},
             {"@type": "HowToStep", "position": 3, "name": "Open the appeals tool with the right Google account"},
             {"@type": "HowToStep", "position": 4, "name": "Add evidence and a plain explanation if you have them"},
             {"@type": "HowToStep", "position": 5, "name": "Wait for the email decision"},
             {"@type": "HowToStep", "position": 6, "name": "If the appeal is denied, use the extra review path Google offers"},
         ]},
        faq_schema(sus_url, sus_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("GBP suspension", sus_url),
        ]),
    ],
))

# ----- LocalBusiness schema -----
sch_url = "https://mapgraft.co.uk/local-business-schema-for-trades/"
sch_faqs = [
    ("What is LocalBusiness schema for a trade website?",
     "It is structured data, usually JSON-LD, that labels the business name, address and other facts already shown on the page. Google's LocalBusiness documentation says the required properties are name and address."),
    ("Does schema guarantee a rich result or a Map Pack ranking?",
     "No. Google says structured data can make a page eligible for a search feature, and that Google does not guarantee the feature will show. MapGraft does not promise rankings from schema."),
    ("Should a home-based trade put a hidden home address in schema?",
     "No. Google's structured data guidelines say the markup must represent the page content and must not mislead. If the street address is hidden from customers, do not publish it in schema either."),
    ("Can I add review stars from Google into my own schema?",
     "Do not invent ratings. Google's LocalBusiness notes say aggregateRating is recommended for sites that capture reviews about other local businesses. A trade site should not mark up fake or copied review scores."),
]
example_json = """{
  "@context": "https://schema.org",
  "@type": "Electrician",
  "name": "[Your public business name]",
  "url": "https://[your-website]/",
  "telephone": "[Your main phone]",
  "areaServed": ["[Town you cover]", "[Another town you cover]"],
  "address": {
    "@type": "PostalAddress",
    "addressLocality": "[Town you publish on the page]",
    "addressCountry": "GB"
  }
}"""
sch_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('LocalBusiness schema')}</nav>
    <span class="kicker">Website · Structured data</span>
    <h1>LocalBusiness schema for UK trade websites</h1>
    <p>LocalBusiness schema is a labelled block of facts about the business, usually added as JSON-LD. It should match what customers can already read on the page. This guide follows Google Search Central's LocalBusiness documentation. It does not promise a rich result or a ranking.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#schema-example">Jump to the labelled example</a>
      <a class="btn btn-ghost" href="/nap-consistency-for-trades/">Read the NAP guide</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-sch">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google asks for</span>
      <h2 id="why-sch">Name and address first</h2>
      <p>Google's LocalBusiness structured data page says the required properties are <code>name</code> and <code>address</code>. Recommended properties include telephone, url, geo coordinates and opening hours. Google also says to use the most specific LocalBusiness subtype that fits, such as Electrician or Plumber where that type exists.</p>
      <p>Put the markup on a page that already shows those business details, such as the contact page or homepage. The facts in the markup must also be visible on the page.</p>
    </div>
    <div>
      <span class="kicker">What schema does not do</span>
      <h2>No ranking promise</h2>
      <ul class="ticks">
        <li>Google says structured data enables a feature; it does not guarantee that the feature will appear.</li>
        <li>Markup that is hidden, misleading or unrelated to the page can be ignored or treated as spam.</li>
        <li>Do not invent reviews, ratings, awards or statistics in schema.</li>
        <li>Do not add a street address in schema if that address is not shown to customers.</li>
        <li>Validate with Google's Rich Results Test after publishing, then fix errors.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="how-sch">
  <div class="wrap">
    <div class="section-head"><span class="kicker">How to add it</span><h2 id="how-sch">A practical schema routine for trades</h2></div>
    <ol class="checks">
      <li><h3>Write the public facts on the page first</h3><p>Name, phone, website, hours if you publish them, and either a visitable address or the towns you cover.</p></li>
      <li><h3>Choose the most specific type</h3><p>Use Electrician, Plumber or another matching schema.org type when it fits. If the site covers several trades, Google's documentation allows an array of types.</p></li>
      <li><h3>Add only an address you are willing to publish</h3><p>Google requires an address for LocalBusiness rich-result eligibility. For a service-area trade, do not put a hidden home street address in the markup. See <a href="/google-business-profile-service-areas/">service areas</a>.</p></li>
      <li><h3>Match NAP details</h3><p>The name and phone in schema should match the website and Google profile. See <a href="/nap-consistency-for-trades/">NAP consistency</a>.</p></li>
      <li><h3>Leave out fake ratings</h3><p>Do not copy Google review stars into schema unless the page genuinely shows those reviews and Google's review guidelines are met. Never invent a score.</p></li>
      <li><h3>Test the live page</h3><p>Use the Rich Results Test and fix missing required fields. Recheck after any change to name, phone or address.</p></li>
    </ol>
  </div>
</section>
<section id="schema-example" aria-labelledby="ex-sch">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-sch">Example JSON-LD for a service-area electrician</h2><p>This is an example template, not markup from a real client. Replace every square-bracket placeholder with facts that are visible on the page. Do not paste a hidden home address into this block.</p></div>
    <pre class="tool-result" tabindex="0"><code>{example_json}</code></pre>
    <p class="note">Google's rich-result documentation lists address as required. If you only publish a town, say so on the page and do not invent a street. Schema.org also allows <code>areaServed</code> for the places you cover.</p>
  </div>
</section>
{sources([
    ("https://developers.google.com/search/docs/appearance/structured-data/local-business", "Google Search Central: LocalBusiness structured data"),
    ("https://developers.google.com/search/docs/appearance/structured-data/sd-policies", "Google Search Central: general structured data guidelines"),
    ("https://schema.org/LocalBusiness", "Schema.org LocalBusiness"),
])}
{faq_html("LocalBusiness schema: questions", sch_faqs)}
{related([
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep name, address and phone matching."),
    ("/google-business-profile-service-areas/", "GBP service areas", "What to publish when you travel to customers."),
    ("/bing-places-for-trades/", "Bing Places and AI search", "Make trade pages easier for crawlers to read."),
    ("/local-seo-for-electricians/", "Local SEO for electricians", "Trade landing page."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write("local-business-schema-for-trades/index.html", page_html(
    "LocalBusiness Schema for UK Trade Websites | MapGraft",
    "How UK trades can add LocalBusiness schema that matches the website: Google's required name and address fields, no hidden home address, and no invented review stars.",
    sch_url,
    crumbs("LocalBusiness schema"),
    sch_body,
    [
        org_block(), website_block(), webpage_block(sch_url, "LocalBusiness schema for UK trade websites"),
        {"@type": "Article", "headline": "LocalBusiness schema for UK trade websites", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}, "mainEntityOfPage": sch_url},
        {"@type": "HowTo", "name": "How to add LocalBusiness schema to a UK trade website",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Write the public facts on the page first"},
             {"@type": "HowToStep", "position": 2, "name": "Choose the most specific type"},
             {"@type": "HowToStep", "position": 3, "name": "Add only an address you are willing to publish"},
             {"@type": "HowToStep", "position": 4, "name": "Match NAP details"},
             {"@type": "HowToStep", "position": 5, "name": "Leave out fake ratings"},
             {"@type": "HowToStep", "position": 6, "name": "Test the live page"},
         ]},
        faq_schema(sch_url, sch_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("LocalBusiness schema", sch_url),
        ]),
    ],
))

print("all pass-4 guides done")

