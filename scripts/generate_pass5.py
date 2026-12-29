#!/usr/bin/env python3
"""Generate pass-5 MapGraft guides and the service-list tool."""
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
    <p>These pages were checked on 28 December 2026. Product screens change, so follow the current official steps if a label has moved.</p>
    <ul>
{lis}
    </ul>
  </div>
</section>"""



def guide(rel, title, description, url, crumb, body, faqs, howto_name, howto_steps, extra=None):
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
    if extra:
        graph.append(extra)
    write(rel, page_html(title, description, url, crumbs(crumb), body, graph))


# Verification
v_url = "https://mapgraft.co.uk/google-business-profile-verification/"
v_faqs = [
    ("Can I choose how Google verifies my Business Profile?",
     "No. Google says verification methods are chosen automatically and cannot be changed. The options depend on the business type, public information, region and hours. Some businesses must use more than one method."),
    ("What should a service-area trade show in a verification video?",
     "Google says a service-area video should show where the business operates, proof that the business exists such as tools or a branded van, and proof that you manage it. Do not film bank, tax or ID numbers, or other people's faces."),
    ("Should I edit the profile while waiting for a postcard?",
     "Google says not to edit the business name, address or category while waiting, and not to request a new code, because that invalidates the code already posted. Codes expire after 30 days."),
    ("Does verification guarantee a Map Pack ranking?",
     "No. Verification lets you manage the profile. Google still decides what appears in local results. MapGraft does not promise a ranking."),
]
v_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP verification')}</nav>
    <span class="kicker">Google Business Profile · Verification</span>
    <h1>Google Business Profile verification for UK trades</h1>
    <p>Google says you need to verify a Business Profile before you can fully manage it. This guide follows Google's published verification steps for UK trades. It does not promise that a verified profile will rank.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#verify-steps">Jump to the steps</a>
      <a class="btn btn-ghost" href="/why-is-my-business-not-showing-on-google-maps/">Maps troubleshooting list</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-v">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why it matters</span>
      <h2 id="why-v">Unverified profiles are hard to manage</h2>
      <p>Google's verification help page says verification gives you ownership of the profile so you can edit details and deal with customers. The Maps troubleshooting page on this site already lists an unverified profile as a common reason a business does not show. This page covers the verification job itself.</p>
    </div>
    <div>
      <span class="kicker">Methods Google may offer</span>
      <h2>You cannot pick the method</h2>
      <ul class="ticks">
        <li>Phone or text, if you can answer the business number. An automated phone menu will not receive the code.</li>
        <li>A video recording, which Google recommends if the profile is eligible.</li>
        <li>A live video call, only during the business hours on the profile, and not for every business.</li>
        <li>A postcard, if mail verification is available. Most codes arrive within 14 days.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="verify-steps" aria-labelledby="steps-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Steps</span><h2 id="steps-h">How to verify a trade profile</h2></div>
    <ol class="checks">
      <li><h3>Open the profile and choose Get verified</h3><p>Use the Google account that should own the business. Do not create a second profile if one already exists. See <a href="/duplicate-google-business-listings/">duplicate listings</a>.</p></li>
      <li><h3>Use the method Google offers</h3><p>Follow the on-screen option. Do not try to force a method Google has not offered.</p></li>
      <li><h3>If video is offered, record it live on a phone</h3><p>Google says the video must be unedited, at least 30 seconds, no longer than 5 minutes, and recorded and uploaded from a mobile device through the profile. Pre-recorded videos are not allowed.</p></li>
      <li><h3>Match the video to how the business works</h3><p>A shop or yard with permanent signage is treated differently from a plumber or electrician who travels to customers. If customers do not visit the address, Google says to list the business as a service-area business and not to add that address for customers to see.</p></li>
      <li><h3>If a postcard is sent, wait and do not edit core details</h3><p>Do not change the name, address or category, and do not request another code. Enter the 5-digit code when it arrives. Google says it will never ask you for that code.</p></li>
      <li><h3>Wait for Google's review</h3><p>Google says verification reviews take up to 5 business days, and sometimes longer. Some profiles verify sooner, for example after a website is verified in Search Console.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-v">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-v">Example service-area video</h2><p>This is an example scenario, not a real verification.</p></div>
    <div class="card"><h3>[Example] Electrician working from home</h3><p>[Example] The profile hides the home address. The video shows nearby street signs, the tools and tester used on jobs, and the branded van being unlocked. It does not show a bank statement, a passport or a customer's face. The business name on the van matches the profile.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/7107242?hl=en", "Google Business Profile Help: verify your business on Google"),
    ("https://support.google.com/business/answer/14271705?hl=en", "Google Business Profile Help: verify your business with a video recording"),
])}
{faq_html("GBP verification: questions", v_faqs)}
{related([
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Broader troubleshooting list."),
    ("/duplicate-google-business-listings/", "Duplicate listings", "Do not create a second profile to get verified."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Hide a home address when customers do not visit."),
    ("/gbp-suspension-and-reinstatement/", "GBP suspension", "What to do if the profile is later suspended."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-verification/index.html",
    "Google Business Profile Verification for UK Trades | MapGraft",
    "How UK trades verify a Google Business Profile: Google chooses the method, video and postcard rules, and why you should not create a second profile. No ranking promise.",
    v_url, "GBP verification", v_body, v_faqs,
    "How to verify a Google Business Profile for a UK trade",
    ["Open the profile and choose Get verified", "Use the method Google offers", "If video is offered, record it live on a phone", "Match the video to how the business works", "If a postcard is sent, wait and do not edit core details", "Wait for Google's review"],
)

# Business name
n_url = "https://mapgraft.co.uk/google-business-profile-business-name/"
n_faqs = [
    ("Can I add my town or trade to the Google business name?",
     "Only if that wording is part of the real-world name used on signage, the website and stationery. Google says extra location, service or marketing words in the name are not permitted and can lead to suspension."),
    ("What name should a sole trader use?",
     "Use the name customers already know from the van, invoices and website. Do not add a town, phone number or slogan that is not part of that name."),
    ("Does a keyword in the business name help ranking?",
     "Google's guidelines say unnecessary information in the name is not permitted. MapGraft does not recommend keyword stuffing and does not promise a ranking from the name."),
    ("What if the name on Google does not match the van?",
     "Change the profile name back to the real trading name. A mismatch is also a NAP problem. See the NAP guide."),
]
n_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Business name')}</nav>
    <span class="kicker">Google Business Profile · Business name</span>
    <h1>Google Business Profile business name for UK trades</h1>
    <p>Google says the Business Profile name should be the real-world name used on the storefront, website and stationery. Extra keywords, towns or slogans can lead to a suspension. This guide follows Google's published name rules. It does not promise a ranking.</p>
  </div>
</section>
<section aria-labelledby="why-n">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">The rule</span>
      <h2 id="why-n">Use the name customers already see</h2>
      <p>Google's representation guidelines say to represent the business as it is recognised in the real world. Put the address, service area, hours and category in those fields, not in the name.</p>
      <p>Google's examples of what not to add include marketing taglines, phone numbers, website URLs, hours, service information and location information that is not part of the real name.</p>
    </div>
    <div>
      <span class="kicker">Where the extra words belong</span>
      <h2>Use the other profile fields</h2>
      <ul class="ticks">
        <li>Trade: <a href="/google-business-profile-categories-for-trades/">categories</a> and <a href="/google-business-profile-services/">services</a>.</li>
        <li>Towns you cover: <a href="/google-business-profile-service-areas/">service areas</a>.</li>
        <li>When you answer: <a href="/google-business-profile-hours/">hours</a>.</li>
        <li>Matching name, phone and address: <a href="/nap-consistency-for-trades/">NAP consistency</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="ex-n">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-n">Example names</h2><p>These are example names, not real MapGraft clients.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Acceptable</h3><p>[Example] The van, invoices and website all say North Wales Electrical. The profile name is North Wales Electrical.</p></div>
      <div class="card"><h3>[Example] Not acceptable</h3><p>[Example] The same firm sets the profile name to North Wales Electrical Emergency Electrician Chester 24/7. Those extra words are not the real name. They belong in services, areas and hours if they are true.</p></div>
    </div>
  </div>
</section>
<section aria-labelledby="fix-n">
  <div class="wrap">
    <div class="section-head"><span class="kicker">If the name is already stuffed</span><h2 id="fix-n">How to correct the business name</h2></div>
    <ol class="checks">
      <li><h3>Write down the real trading name</h3><p>Use the name on the van, invoices, website and any permanent signage.</p></li>
      <li><h3>Remove extra keywords, towns and slogans</h3><p>Leave only the real name, unless those extra words are consistently part of the branding.</p></li>
      <li><h3>Move true details into the right fields</h3><p>Services, service areas and hours have their own sections.</p></li>
      <li><h3>Update the website and directories to the same name</h3><p>See <a href="/nap-consistency-for-trades/">NAP consistency</a> and <a href="/local-citations-for-trades/">local citations</a>.</p></li>
      <li><h3>If Google has already suspended the profile, appeal the existing profile</h3><p>Do not create a new profile. See <a href="/gbp-suspension-and-reinstatement/">suspension and reinstatement</a>.</p></li>
    </ol>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business on Google"),
    ("https://support.google.com/business/answer/3039617?hl=en", "Google Business Profile Help: edit your Business Profile"),
])}
{faq_html("Business name: questions", n_faqs)}
{related([
    ("/gbp-suspension-and-reinstatement/", "GBP suspension", "Keyword stuffing is a common suspension cause."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the public name matching everywhere."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Put the trade in the category, not the name."),
    ("/google-business-profile-services/", "GBP services", "List the jobs you actually do."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-business-name/index.html",
    "Google Business Profile Business Name for UK Trades | MapGraft",
    "How UK trades should set a Google Business Profile name: use the real trading name, keep towns and keywords out of the name, and put those details in the right fields.",
    n_url, "Business name", n_body, n_faqs,
    "How to correct a Google Business Profile name for a UK trade",
    ["Write down the real trading name", "Remove extra keywords, towns and slogans", "Move true details into the right fields", "Update the website and directories to the same name", "If Google has already suspended the profile, appeal the existing profile"],
)

# Services
s_url = "https://mapgraft.co.uk/google-business-profile-services/"
s_faqs = [
    ("Are Google Business Profile services the same as categories?",
     "No. Categories describe what the business is, such as Electrician. Services list the jobs customers can book, such as a consumer unit replacement. Use both, and only for work you actually do."),
    ("Can I add a custom service?",
     "Google says you can add a custom service if it is not in the suggested list. Custom service names that include profanity, gibberish, personal information, prices or phone numbers are automatically rejected."),
    ("Should I put prices in the service name?",
     "No. Google says prices in a custom service name are rejected. If you add a price, use the price field on the service, and only if the price is real."),
    ("Does a longer service list guarantee more calls?",
     "No. A clear list of real jobs helps customers understand the business. MapGraft does not promise calls or rankings from the services list."),
]
s_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP services')}</nav>
    <span class="kicker">Google Business Profile · Services</span>
    <h1>Google Business Profile services for UK trades</h1>
    <p>Categories say what the business is. Services list the jobs a customer can ask for. This guide follows Google's published services editor steps. It does not promise calls or rankings.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-service-list/">Build an example service list</a>
      <a class="btn btn-ghost" href="/google-business-profile-categories-for-trades/">Read the categories guide</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-s">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-s">List the work customers search for</h2>
      <p>Google's services help page says that when local customers search for an offering you provide, that service may be highlighted on the profile. On the Maps app, customers can view the full list under Services.</p>
      <p>You can choose suggested services for the business type, or add a custom service. You can also add a description and, if you want, a price.</p>
    </div>
    <div>
      <span class="kicker">Keep it honest</span>
      <h2>Only list work you do</h2>
      <ul class="ticks">
        <li>Match services to the primary category and any genuine secondary categories.</li>
        <li>Do not add emergency callouts unless the phone is actually answered for them.</li>
        <li>Do not put a phone number or price in a custom service name.</li>
        <li>Do not invent jobs to cover more searches.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="add-s">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="add-s">How to add services on the profile</h2></div>
    <ol class="checks">
      <li><h3>Open the verified profile</h3><p>Google says you need to verify the profile before you can fully manage it. See <a href="/google-business-profile-verification/">verification</a>.</p></li>
      <li><h3>Select Edit services</h3><p>Choose the suggested services you actually offer, then save.</p></li>
      <li><h3>Add a custom service only if it is missing</h3><p>Use a plain job name. Do not include a price or phone number in that name.</p></li>
      <li><h3>Add a short description if it helps</h3><p>Say what the job includes. Do not invent guarantees, reviews or rankings.</p></li>
      <li><h3>Add another category only for genuine extra work</h3><p>Google lets you add a business category from the services editor. See the <a href="/google-business-profile-categories-for-trades/">categories guide</a>.</p></li>
      <li><h3>Check the list against the website</h3><p>The jobs on the profile should match the jobs the website says you do.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-s">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-s">Example service list</h2><p>This is an example, not a list from a real client.</p></div>
    <div class="card"><h3>[Example] Electrician</h3><p>[Example] EICR, consumer unit replacement, fault finding and EV charger installation. Emergency callouts are left off because the phone is not answered overnight.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/9455399?hl=en", "Google Business Profile Help: manage your services"),
    ("https://support.google.com/business/answer/3039617?hl=en", "Google Business Profile Help: edit your Business Profile"),
])}
{faq_html("GBP services: questions", s_faqs)}
{related([
    ("/gbp-service-list/", "Service list tool", "Tick the jobs you do and copy an example list."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Categories describe the business. Services list the jobs."),
    ("/gbp-category-picker/", "Category picker", "Suggest a starting category before you list services."),
    ("/local-seo-for-electricians/", "Local SEO for electricians", "Trade landing page."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-services/index.html",
    "Google Business Profile Services for UK Trades | MapGraft",
    "How UK trades should list Google Business Profile services: keep them separate from categories, add only real jobs, and do not put prices or phone numbers in custom service names.",
    s_url, "GBP services", s_body, s_faqs,
    "How to add Google Business Profile services for a UK trade",
    ["Open the verified profile", "Select Edit services", "Add a custom service only if it is missing", "Add a short description if it helps", "Add another category only for genuine extra work", "Check the list against the website"],
)

# Hours
h_url = "https://mapgraft.co.uk/google-business-profile-hours/"
h_faqs = [
    ("What hours should a trade publish on Google?",
     "Google says to provide regular customer-facing hours. For a trade, that usually means the hours the phone is answered or customers can visit. Do not publish 24-hour hours unless someone actually answers."),
    ("How do I set Christmas or bank holiday hours?",
     "Google says to use special hours for holidays or temporary changes. Special hours can cover a closure of up to 6 days in a row. Confirm holiday hours even if they match the usual week."),
    ("What if the business is closed for a week or more?",
     "Google says that if the business is closed for 7 or more days in a row, or for an unknown period, it should be marked temporarily closed."),
    ("Do accurate hours guarantee more calls?",
     "No. Accurate hours stop customers calling when nobody will answer. MapGraft does not promise calls or rankings from hours."),
]
h_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP hours')}</nav>
    <span class="kicker">Google Business Profile · Hours</span>
    <h1>Google Business Profile hours for UK trades</h1>
    <p>Hours tell customers when they can reach the business. This guide follows Google's published hours and special-hours steps. It does not promise calls or rankings.</p>
  </div>
</section>
<section aria-labelledby="why-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Main hours</span>
      <h2 id="why-h">Publish the hours you actually keep</h2>
      <p>Google's hours help page says main hours show the usual week on Maps and Search. Google's representation guidelines say to provide regular customer-facing hours, and that special hours can cover holidays or events.</p>
      <p>If the van is out and nobody answers the phone, those hours are not customer-facing. Match the profile to when a person or a booked process actually responds.</p>
    </div>
    <div>
      <span class="kicker">Holiday and temporary changes</span>
      <h2>Use special hours, not a new profile</h2>
      <ul class="ticks">
        <li>Special hours are for a temporary change or a closure of up to 6 days in a row.</li>
        <li>Google says to confirm official holiday hours even if they match the usual hours.</li>
        <li>A closure of 7 or more days, or an unknown period, should be marked temporarily closed.</li>
        <li>More hours are for a service with different times, not for a one-off holiday.</li>
        <li>Special hours show only if main hours are set to open with main hours.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="set-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="set-h">How to set trade hours</h2></div>
    <ol class="checks">
      <li><h3>Write the hours a customer can actually get through</h3><p>Include the days and times the phone is answered, or when a yard or office is open.</p></li>
      <li><h3>Set main hours on the profile</h3><p>Google's steps are Edit business information, then Hours, then Open with main hours.</p></li>
      <li><h3>Add a lunch or split shift as two periods</h3><p>Google says to create two entries for the same day if the business closes and opens again.</p></li>
      <li><h3>Set special hours for bank holidays</h3><p>Mark the day closed, or enter the shorter hours. Do not change the whole week for one holiday.</p></li>
      <li><h3>Mark a longer closure as temporarily closed</h3><p>Use this for 7 or more days, or when the reopening date is unknown. Set the regular hours again when you reopen.</p></li>
      <li><h3>Keep the website hours the same</h3><p>If the website shows hours, they should match the profile.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-h">Example hours</h2><p>This is an example, not a real firm's hours.</p></div>
    <div class="card"><h3>[Example] Heating engineer</h3><p>[Example] Main hours are Monday to Friday, 8:00 to 17:00, because that is when the phone is answered. Christmas Day and Boxing Day are set as special hours and marked closed. The profile is not set to 24 hours.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/15300403?hl=en", "Google Business Profile Help: edit your business hours"),
    ("https://support.google.com/business/answer/6303076?hl=en", "Google Business Profile Help: how to set special hours"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business on Google"),
])}
{faq_html("GBP hours: questions", h_faqs)}
{related([
    ("/google-business-profile-optimisation-uk/", "GBP optimisation UK", "Hours are one part of keeping the profile accurate."),
    ("/google-business-profile-photos-and-posts/", "Photos and posts", "A post can mention a real holiday change after the hours are set."),
    ("/gbp-health-check/", "GBP health check", "Tick whether hours match when the phone is answered."),
    ("/local-business-schema-for-trades/", "LocalBusiness schema", "If the website shows hours, schema should match them."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-hours/index.html",
    "Google Business Profile Hours for UK Trades | MapGraft",
    "How UK trades should set Google Business Profile hours: publish when the phone is answered, use special hours for bank holidays, and mark a longer closure as temporarily closed.",
    h_url, "GBP hours", h_body, h_faqs,
    "How to set Google Business Profile hours for a UK trade",
    ["Write the hours a customer can actually get through", "Set main hours on the profile", "Add a lunch or split shift as two periods", "Set special hours for bank holidays", "Mark a longer closure as temporarily closed", "Keep the website hours the same"],
)

# Service list tool
t_url = "https://mapgraft.co.uk/gbp-service-list/"
t_faqs = [
    ("Does the service list tool log in to Google?",
     "No. It builds a labelled example list in the browser from the jobs you tick. You copy the list and add it yourself if it is accurate."),
    ("Are the suggested jobs a complete list for my trade?",
     "No. They are a starting list of common jobs. Add or remove items so the list matches the work you actually do."),
    ("Can I paste prices into the copied list?",
     "You can add a real price in Google's price field. Do not put a price or phone number in a custom service name, because Google says those names are rejected."),
]
service_checks = {
    "Electrician": ["EICR", "Consumer unit replacement", "Rewire", "Fault finding", "EV charger installation", "Lighting installation"],
    "Plumber": ["Boiler repair", "Boiler service", "Leak repair", "Bathroom installation", "Radiator installation", "Emergency callout"],
    "Roofer": ["Roof repair", "Re-roof", "Flat roofing", "Guttering", "Leadwork", "Storm damage repair"],
    "Builder": ["Extension", "Loft conversion", "Renovation", "New build", "Brickwork", "Plastering"],
    "Security installer": ["CCTV installation", "Intruder alarm", "Access control", "Door entry", "Alarm service"],
    "EV or solar installer": ["EV charger installation", "Solar PV", "Battery storage", "Inverter work"],
}
fieldsets = []
for trade, jobs in service_checks.items():
    rows = "\n".join(
        f'        <label class="check-row"><input type="checkbox" name="job" value="{job}"> {job}</label>'
        for job in jobs
    )
    fieldsets.append(f'      <fieldset data-trade-jobs="{trade}" hidden>\n        <legend>{trade} jobs you actually do</legend>\n{rows}\n      </fieldset>')
t_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Service list')}</nav>
    <span class="kicker">Practical tool · Services</span>
    <h1>Google Business Profile service list for trades</h1>
    <p>Choose a trade and tick only the jobs you actually do. The tool builds a labelled example list you can copy. Nothing is sent to Google or MapGraft.</p>
  </div>
</section>
<section aria-labelledby="list-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="list-h">Build an example service list</h2>
    <form class="tool-form" data-service-list>
      <label for="svc-trade">Main trade</label>
      <select id="svc-trade" name="trade" required>
        <option value="">Choose a trade</option>
        <option value="Electrician">Electrician</option>
        <option value="Plumber">Plumber</option>
        <option value="Roofer">Roofer</option>
        <option value="Builder">Builder</option>
        <option value="Security installer">Security installer</option>
        <option value="EV or solar installer">EV or solar installer</option>
      </select>
{chr(10).join(fieldsets)}
      <div class="actions">
        <button class="btn btn-primary" type="submit">Build example list</button>
        <button class="btn btn-ghost" type="reset">Reset</button>
      </div>
    </form>
    <div class="tool-result" data-service-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <noscript><p>This tool needs JavaScript to build a list. You can still read the <a href="/google-business-profile-services/">services guide</a>.</p></noscript>
    <p class="form-note">The list is an example starting point. Add or remove jobs so it matches the work you do. See <a href="/google-business-profile-services/">GBP services</a>.</p>
  </div>
</section>
{faq_html("Service list: questions", t_faqs)}
{related([
    ("/google-business-profile-services/", "GBP services guide", "How to add services on the profile."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Choose the category before the service list."),
    ("/gbp-category-picker/", "Category picker", "Suggest a starting category."),
    ("/gbp-health-check/", "GBP health check", "Tick whether services are already listed."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
write("gbp-service-list/index.html", page_html(
    "Google Business Profile Service List Tool for UK Trades | MapGraft",
    "Tick the trade jobs you actually do and copy a labelled example Google Business Profile service list. The tool stays in the browser and does not post to Google.",
    t_url, crumbs("Service list"), t_body,
    [
        org_block(), website_block(), webpage_block(t_url, "Service list"),
        {"@type": "WebApplication", "name": "Google Business Profile service list for trades",
         "url": t_url, "applicationCategory": "BusinessApplication", "operatingSystem": "Any",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}},
        faq_schema(t_url, t_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Service list", t_url),
        ]),
    ],
))

print("pass-5 pages done")

