#!/usr/bin/env python3
"""Generate pass-6 MapGraft guides and draft tools."""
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


# Review replies
r_url = "https://mapgraft.co.uk/google-review-replies-for-trades/"
r_faqs = [
    ("Do I need a verified profile to reply to Google reviews?",
     "Yes. Google says you must verify the business before you can reply to reviews on the Business Profile."),
    ("Should a trade reply to every review?",
     "Google's review tips say to reply to reviews and share your perspective. Keep replies short, polite and free of private details. MapGraft does not promise that replies will change a ranking."),
    ("What if a review looks fake?",
     "Google says you can flag a review that violates its content policies. Do not argue in public or publish the reviewer's private details."),
    ("Can I offer a discount in a review reply?",
     "Google says replies should be conversational, not promotional, and that incentives for reviews are prohibited. Do not use a reply to offer a deal."),
]
r_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Review replies')}</nav>
    <span class="kicker">Reviews · Replies</span>
    <h1>How to reply to Google reviews for trades</h1>
    <p>Asking for a review and replying to one are different jobs. The reviews guide covers when to ask. This page covers the public reply. It follows Google's published review-reply steps and does not include invented reviews.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-review-reply-drafts/">Draft an example reply</a>
      <a class="btn btn-ghost" href="/how-to-get-google-reviews-for-trades/">How to ask for reviews</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-r">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-r">A reply is public</h2>
      <p>Google's review help page says that when you reply, the response is posted under the customer's review as a response from the owner. Google reviews the reply first. Replies usually take up to 10 minutes to review, and sometimes longer.</p>
      <p>Google's tips say to keep replies short, professional and relevant, and not to use the reply to push a promotion.</p>
    </div>
    <div>
      <span class="kicker">Keep private details out</span>
      <h2>What not to put in a reply</h2>
      <ul class="ticks">
        <li>The customer's full address, phone number or invoice details.</li>
        <li>An argument, or a claim that the reviewer is lying, unless you are flagging the review through Google.</li>
        <li>A discount or reward for changing or removing a review.</li>
        <li>The same copied thank-you on every review, with no reference to what they actually said.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="reply-steps">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Steps</span><h2 id="reply-steps">How to reply on the profile</h2></div>
    <ol class="checks">
      <li><h3>Confirm the profile is verified</h3><p>Google says replies need a verified profile. See <a href="/google-business-profile-verification/">GBP verification</a>.</p></li>
      <li><h3>Open Read reviews and choose Reply</h3><p>Write the reply in the box, then select Reply.</p></li>
      <li><h3>Thank them and mention the job only in general terms</h3><p>If the review already names the job, you can acknowledge it. Do not add a street address.</p></li>
      <li><h3>For a critical review, stay factual</h3><p>Acknowledge the point, say what you will check, and invite them to continue by phone or email.</p></li>
      <li><h3>Flag a review that breaks Google's rules</h3><p>Use Google's report option rather than a public argument.</p></li>
      <li><h3>Edit or delete a reply if you need to</h3><p>Google lets you edit or delete your own reply from the same reviews section.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-r">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-r">Example replies</h2><p>These are example replies, not responses to real customers.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Short positive review</h3><p>[Example] Thanks for the review. Glad the consumer unit job went smoothly and the cupboard was left tidy.</p></div>
      <div class="card"><h3>[Example] Critical review</h3><p>[Example] Thanks for the feedback. Sorry the arrival window slipped. Please call or email so we can look at what happened.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3474050?hl=en", "Google Business Profile Help: manage customer reviews"),
    ("https://support.google.com/business/answer/3474122?hl=en", "Google Business Profile Help: tips to get more reviews, including reply tips"),
])}
{faq_html("Review replies: questions", r_faqs)}
{related([
    ("/gbp-review-reply-drafts/", "Review reply drafts", "Draft a labelled example reply."),
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask, and what Google does not allow."),
    ("/google-review-request-templates/", "Review request templates", "Draft the ask, not the reply."),
    ("/gbp-health-check/", "GBP health check", "Tick whether reviews get a reply."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-review-replies-for-trades/index.html",
    "How to Reply to Google Reviews for UK Trades | MapGraft",
    "How UK trades should reply to Google reviews: verify the profile, keep replies short and private details out, and flag reviews that break Google's rules. No invented reviews.",
    r_url, "Review replies", r_body, r_faqs,
    "How to reply to a Google review for a UK trade",
    ["Confirm the profile is verified", "Open Read reviews and choose Reply", "Thank them and mention the job only in general terms", "For a critical review, stay factual", "Flag a review that breaks Google's rules", "Edit or delete a reply if you need to"],
)

# Insights
i_url = "https://mapgraft.co.uk/google-business-profile-insights/"
i_faqs = [
    ("Who can see Google Business Profile performance?",
     "Google says performance data is available only for verified profiles, and you must be signed in to the Google account associated with the profile."),
    ("What do calls, directions and website clicks mean?",
     "Google says calls count clicks on the call button, directions count direction requests, and website clicks count clicks on the website link. Only metrics that apply to the business appear."),
    ("Does a drop in views prove the ranking fell?",
     "No. Google says views count unique visitors, a person is counted once a day, and the figure can differ from other view counts. MapGraft does not treat one week's numbers as a ranking result."),
    ("Can I invent missing insight numbers?",
     "No. Use the figures Google shows for your own profile. Do not fill gaps with guessed calls, jobs or rankings."),
]
i_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP insights')}</nav>
    <span class="kicker">Google Business Profile · Performance</span>
    <h1>Google Business Profile insights for UK trades</h1>
    <p>Performance shows how people find and use a verified profile. This guide follows Google's published performance help. It does not invent calls, jobs or rankings.</p>
  </div>
</section>
<section aria-labelledby="why-i">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What you can see</span>
      <h2 id="why-i">Views, searches and actions</h2>
      <p>Google says owners and managers can check views, clicks and other interactions on Search and Maps. You can set a date range. Only metrics that apply to the business appear.</p>
      <ul class="ticks">
        <li>Searches: the terms people used when the profile appeared. Google says this metric updates at the start of each month and can take up to 5 days to show.</li>
        <li>Views: unique visitors who viewed the profile. Google says a person can be counted once a day, and that this figure can be lower than other view counts on the profile or in emails.</li>
        <li>Calls: clicks on the call button. Add a phone number to track this.</li>
        <li>Directions: direction requests. Less useful if customers never visit a published address.</li>
        <li>Website clicks: clicks on the website link.</li>
      </ul>
    </div>
    <div>
      <span class="kicker">How to read them</span>
      <h2>Use your own figures only</h2>
      <p>Google says views can be lower than other view counts on the profile or in emails, because of how unique visitors are counted. A quiet week is not proof of a ranking change.</p>
      <p>Insights recommendations, where Google shows them, are based on public information such as reviews, photos and local search trends. They are not a promise of more work.</p>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="see-i">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Where to look</span><h2 id="see-i">How to open performance</h2></div>
    <ol class="checks">
      <li><h3>Verify the profile first</h3><p>Google says performance data is only available for verified profiles. See <a href="/google-business-profile-verification/">GBP verification</a>.</p></li>
      <li><h3>Sign in with the account that manages the profile</h3><p>Owners and managers can view performance.</p></li>
      <li><h3>Open Performance</h3><p>On Search, open the profile, click Performance, choose a time period and click Apply. In the Maps app, tap Business, then See more next to Performance.</p></li>
      <li><h3>Note calls, website clicks and the search terms</h3><p>Write down what Google shows. Do not guess a missing number.</p></li>
      <li><h3>Compare like with like</h3><p>Use the same length of date range. Do not compare one bank-holiday week with a normal month and call it a ranking result.</p></li>
      <li><h3>Fix the profile facts if the searches do not match the work</h3><p>If people find you for jobs you do not do, check <a href="/google-business-profile-categories-for-trades/">categories</a> and <a href="/google-business-profile-services/">services</a>.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-i">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-i">Example reading</h2><p>This is an example, not a real profile report. No figures are given, because invented numbers would be misleading.</p></div>
    <div class="card"><h3>[Example] Roofer checking a month</h3><p>[Example] The owner opens Performance, sets the same month last year and this year, and writes down the call clicks and website clicks Google shows. A lower view count is noted, not treated as proof that the profile dropped in the Map Pack.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/9918094?hl=en", "Google Business Profile Help: understand performance and insights"),
])}
{faq_html("GBP insights: questions", i_faqs)}
{related([
    ("/google-business-profile-verification/", "GBP verification", "Performance data needs a verified profile."),
    ("/google-business-profile-services/", "GBP services", "Check the jobs match the searches."),
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Troubleshooting if the profile is missing."),
    ("/gbp-health-check/", "GBP health check", "Tick the profile basics first."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-insights/index.html",
    "Google Business Profile Insights for UK Trades | MapGraft",
    "How UK trades can read Google Business Profile performance: views, searches, calls, directions and website clicks. Use the figures Google shows. No invented results.",
    i_url, "GBP insights", i_body, i_faqs,
    "How to read Google Business Profile performance for a UK trade",
    ["Verify the profile first", "Sign in with the account that manages the profile", "Open Performance on Search or in the Maps app", "Note calls, website clicks and the search terms", "Compare like with like", "Fix the profile facts if the searches do not match the work"],
)

# Description
d_url = "https://mapgraft.co.uk/google-business-profile-description/"
d_faqs = [
    ("How long can a Google Business Profile description be?",
     "Google says the description must not exceed 750 characters."),
    ("Can I put a website link or a sale in the description?",
     "No. Google says not to include URLs or HTML, and not to focus the description on promotions, prices or sales."),
    ("What should a trade description include?",
     "Google says to include what you offer, what makes the business distinct, how long you have been in business, and anything else helpful for customers. Keep it accurate."),
    ("Does a description guarantee a ranking?",
     "No. A clear description helps customers understand the business. MapGraft does not promise a ranking from the description."),
]
d_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP description')}</nav>
    <span class="kicker">Google Business Profile · Description</span>
    <h1>Google Business Profile description for UK trades</h1>
    <p>The description is the short “from the business” text on the profile. This guide follows Google's published description rules. It does not promise a ranking.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-description-drafts/">Draft an example description</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-d">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Google's rules</span>
      <h2 id="why-d">Useful facts, not a sales pitch</h2>
      <p>Google says the description can cover what you offer, what makes the business special, how long you have been trading, and anything else customers need to know. It must stay within 750 characters.</p>
      <p>Google says not to include URLs or HTML, and to focus on the business rather than promotions, prices or sales. The representation guidelines also say not to use misspellings, gimmicky characters or gibberish, and that links of any type are not allowed.</p>
      <p>Google also offers an AI “Suggest description” option in select regions and languages. Review any suggestion for accuracy before you save it.</p>
    </div>
    <div>
      <span class="kicker">Where other details belong</span>
      <h2>Do not stuff the description</h2>
      <ul class="ticks">
        <li>The real name stays in the <a href="/google-business-profile-business-name/">business name</a>.</li>
        <li>Jobs belong in <a href="/google-business-profile-services/">services</a>.</li>
        <li>Towns belong in <a href="/google-business-profile-service-areas/">service areas</a>.</li>
        <li>Hours belong in <a href="/google-business-profile-hours/">hours</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="write-d">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Writing it</span><h2 id="write-d">How to add the description</h2></div>
    <ol class="checks">
      <li><h3>Write what the business actually does</h3><p>Name the main trade and the jobs customers book. Do not invent accreditations.</p></li>
      <li><h3>Add only true history</h3><p>If you state how long you have traded, use a real start year or length of time.</p></li>
      <li><h3>Leave out links, prices and offers</h3><p>Put the website in the website field, not in the description.</p></li>
      <li><h3>Stay within 750 characters</h3><p>Count the characters before you save.</p></li>
      <li><h3>Open Edit profile, then Description</h3><p>Google's steps are Edit profile, edit Description, then Save.</p></li>
      <li><h3>Wait for the change to show</h3><p>Google says profile changes usually take about 10 minutes, and sometimes up to 30 days.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-d">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-d">Example description</h2><p>This is an example, not copy from a real client. It contains no link, price or ranking claim.</p></div>
    <div class="card"><h3>[Example] Plumber</h3><p>[Example] We are a local plumbing firm covering boiler repairs, servicing and leak repairs for homes. We explain the fault before we start, and we leave the work area tidy. Call during the hours on this profile to book a visit.</p></div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3039617?hl=en", "Google Business Profile Help: edit your Business Profile, including the description"),
    ("https://support.google.com/business/answer/13682007?hl=en", "Google Business Profile Help: manage your Business Profile description"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business on Google"),
])}
{faq_html("GBP description: questions", d_faqs)}
{related([
    ("/gbp-description-drafts/", "Description drafts", "Draft a labelled example under 750 characters."),
    ("/google-business-profile-services/", "GBP services", "List the jobs separately from the description."),
    ("/google-business-profile-business-name/", "Business name", "Keep keywords out of the name."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-description/index.html",
    "Google Business Profile Description for UK Trades | MapGraft",
    "How UK trades should write a Google Business Profile description: stay within 750 characters, leave out links and sales lines, and describe the real work.",
    d_url, "GBP description", d_body, d_faqs,
    "How to add a Google Business Profile description for a UK trade",
    ["Write what the business actually does", "Add only true history", "Leave out links, prices and offers", "Stay within 750 characters", "Open Edit profile, then Description", "Wait for the change to show"],
)

# Local landing pages
l_url = "https://mapgraft.co.uk/local-landing-pages-for-trades/"
l_faqs = [
    ("Should a trade make a separate page for every nearby town?",
     "Only if the page has useful, specific information for that place. Google's spam policies treat near-identical pages aimed at different towns as doorway abuse when they add little value."),
    ("What should a trade service page include?",
     "The job, who it is for, the area covered, how to enquire, and facts that are already true. Do not invent reviews, prices or rankings."),
    ("Is a MapGraft trade page the same as a page on the trade's own website?",
     "No. MapGraft's trade pages explain local SEO for that trade. A landing page on the trade's own website should help that firm's customers."),
    ("Do local landing pages guarantee rankings?",
     "No. Useful pages can help people understand the business. MapGraft does not promise rankings from extra pages."),
]
l_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Local landing pages')}</nav>
    <span class="kicker">Website · Local pages</span>
    <h1>Local landing pages for UK trade websites</h1>
    <p>A useful service or town page helps a customer decide whether to call. A near-copy of the same page for every nearby town does not. This guide follows Google's published spam policies on doorway pages and scaled content. It does not promise rankings.</p>
  </div>
</section>
<section aria-labelledby="why-l">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-l">Pages should help the visitor</h2>
      <p>Google's spam policies describe doorway abuse as pages created to rank for similar queries that send people to something less useful. One example is pages targeted at specific regions or cities that funnel users to one page.</p>
      <p>Scaled content abuse is many pages made mainly to manipulate rankings, with little value for users, including pages generated in bulk without adding useful detail.</p>
    </div>
    <div>
      <span class="kicker">A practical test</span>
      <h2>Would a customer need this page?</h2>
      <ul class="ticks">
        <li>A service page is useful if it explains a job the firm actually does.</li>
        <li>A town page is useful only if it says something true and specific about working there.</li>
        <li>Do not swap the town name on an otherwise identical page.</li>
        <li>Keep the business name, phone and area matching the Google profile. See <a href="/nap-consistency-for-trades/">NAP consistency</a>.</li>
        <li>If the page shows business facts, schema should match those visible facts. See <a href="/local-business-schema-for-trades/">LocalBusiness schema</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="make-l">
  <div class="wrap">
    <div class="section-head"><span class="kicker">How to add one</span><h2 id="make-l">How to publish a useful local page</h2></div>
    <ol class="checks">
      <li><h3>Pick one real service or one real area</h3><p>Start with work you want more of, or a town you actually cover.</p></li>
      <li><h3>Write facts a customer can use</h3><p>What the job involves, how booking works, and any genuine constraint such as hours.</p></li>
      <li><h3>Use your own photos if you show work</h3><p>Do not use stock photos presented as your jobs.</p></li>
      <li><h3>Link the page from the main site</h3><p>A page that cannot be reached from the rest of the site is a poor customer path.</p></li>
      <li><h3>Give the page a unique title and description</h3><p>Say what the page is about. Do not repeat the homepage title.</p></li>
      <li><h3>Stop if the next page would only change the town name</h3><p>Add the town to the service-area list instead.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-l">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-l">Example pages</h2><p>These are example outlines, not pages from a real trade website.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Useful service page</h3><p>[Example] An electrician publishes an EICR page that explains what the inspection covers, which properties it is for, and how to book. The phone number matches the Google profile.</p></div>
      <div class="card"><h3>[Example] Page to avoid</h3><p>[Example] The same firm copies one paragraph onto 20 town pages and changes only the town name. Those pages add no local detail and funnel every visitor to the same contact form.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://developers.google.com/search/docs/essentials/spam-policies", "Google Search Central: spam policies, including doorway abuse and scaled content abuse"),
])}
{faq_html("Local landing pages: questions", l_faqs)}
{related([
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the name and phone matching the profile."),
    ("/local-business-schema-for-trades/", "LocalBusiness schema", "Mark up facts already shown on the page."),
    ("/google-business-profile-service-areas/", "GBP service areas", "List towns you cover without a fake address."),
    ("/local-seo-for-electricians/", "Local SEO for electricians", "MapGraft trade page, not a customer landing page."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "local-landing-pages-for-trades/index.html",
    "Local Landing Pages for UK Trade Websites | MapGraft",
    "How UK trades can add useful service or town pages without doorway copies. Follow Google's spam policies, keep NAP details matching, and do not invent reviews or rankings.",
    l_url, "Local landing pages", l_body, l_faqs,
    "How to publish a useful local page on a UK trade website",
    ["Pick one real service or one real area", "Write facts a customer can use", "Use your own photos if you show work", "Link the page from the main site", "Give the page a unique title and description", "Stop if the next page would only change the town name"],
)

# Q&A status
q_url = "https://mapgraft.co.uk/google-business-profile-questions/"
q_faqs = [
    ("Can a trade still use the old Q&A API?",
     "No. Google discontinued the Business Profile Q&A API on 3 November 2025. Questions and answers can no longer be read or posted through that API."),
    ("Can a trade still answer questions on the profile?",
     "Google's December 2025 note says Business Profile users can continue to answer existing questions in the Q&A section. Google's current edit-profile help still mentions answering questions there. Check the live profile, because the public experience is changing."),
    ("Should I invent questions and answers on my website instead?",
     "You can answer real customer questions on your own website if the answers are true. Do not invent customer questions or reviews."),
    ("Does this page promise that Google will show an instant answer about the business?",
     "No. Google decides what appears in Maps and Search. MapGraft does not promise an instant answer, an AI mention or a ranking."),
]
q_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('GBP questions')}</nav>
    <span class="kicker">Google Business Profile · Questions</span>
    <h1>Google Business Profile questions and answers for trades</h1>
    <p>Google has changed how Business Profile questions work. This page records what Google has published and what a trade can still do. It does not promise that Google will show an answer about the business.</p>
  </div>
</section>
<section aria-labelledby="why-q">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What changed</span>
      <h2 id="why-q">The API has gone. The public feature is changing.</h2>
      <p>Google's developer changelog says the My Business Q&amp;A API was discontinued on 3 November 2025, and that questions and answers can no longer be read or posted through that API.</p>
      <p>On 3 December 2025, a Google employee post on the Business Profile community said customers would be able to ask a question in Maps and get an answer based on existing answers and reviews. The same note says Business Profile users can continue to answer existing questions in the Q&amp;A section. Google's current edit-profile help still says owners and managers can answer questions there, and that an enhanced Q&amp;A experience is being piloted for some verified US merchants.</p>
      <p>Check the live profile. Do not assume the old public Q&amp;A layout is still there, and do not create a second profile if it is missing.</p>
    </div>
    <div>
      <span class="kicker">What still helps customers</span>
      <h2>Keep the profile facts current</h2>
      <ul class="ticks">
        <li>List the real jobs in <a href="/google-business-profile-services/">services</a>.</li>
        <li>Publish the hours the phone is answered in <a href="/google-business-profile-hours/">hours</a>.</li>
        <li>Describe the business accurately in the <a href="/google-business-profile-description/">description</a>.</li>
        <li>Reply to genuine reviews. See <a href="/google-review-replies-for-trades/">review replies</a>.</li>
        <li>Answer real questions on your own website if customers keep asking them.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-q">
  <div class="wrap">
    <div class="section-head"><span class="kicker">What to do</span><h2 id="do-q">A short routine after the Q&amp;A change</h2></div>
    <ol class="checks">
      <li><h3>Check whether Q&amp;A still appears on the profile</h3><p>If it does, answer any existing question with a true, short reply. Google's December 2025 note says those answers may still be used.</p></li>
      <li><h3>Do not rely on the discontinued Q&amp;A API</h3><p>Google says questions and answers can no longer be read or posted through that API.</p></li>
      <li><h3>Do not create a new profile to restore Q&amp;A</h3><p>A second profile is a duplicate. See <a href="/duplicate-google-business-listings/">duplicate listings</a>.</p></li>
      <li><h3>Write down questions customers actually ask</h3><p>Use those questions on the website only if you can answer them truthfully.</p></li>
      <li><h3>Keep services, hours, the description and review replies current</h3><p>Those facts are still under the owner's control.</p></li>
      <li><h3>Do not invent FAQs or reviews</h3><p>A made-up question is not a customer question.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-q">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-q">Example response</h2><p>This is an example, not a real customer question.</p></div>
    <div class="card"><h3>[Example] Website answer</h3><p>[Example] A heating firm is often asked whether it services boilers it did not install. The website answers yes or no truthfully, and the Google services list matches that answer.</p></div>
  </div>
</section>
{sources([
    ("https://developers.google.com/my-business/content/qanda/change-log", "Google Business Profile APIs: Q&A API change log"),
    ("https://developers.google.com/my-business/content/sunset-dates", "Google Business Profile APIs: deprecation schedule"),
    ("https://support.google.com/business/thread/392024106/a-heads-up-about-the-upcoming-changes-to-the-q-a-feature?hl=en", "Google Business Profile Community: Google employee note on Q&A changes, 3 December 2025"),
    ("https://support.google.com/business/answer/3039617?hl=en", "Google Business Profile Help: edit your Business Profile, including answering questions in Q&A"),
])}
{faq_html("GBP questions: questions", q_faqs)}
{related([
    ("/google-business-profile-services/", "GBP services", "List the jobs customers ask about."),
    ("/google-business-profile-description/", "GBP description", "Describe the business in the profile field."),
    ("/google-review-replies-for-trades/", "Review replies", "Reply to genuine reviews."),
    ("/local-landing-pages-for-trades/", "Local landing pages", "Answer real questions on a useful page."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-questions/index.html",
    "Google Business Profile Questions and Answers for UK Trades | MapGraft",
    "What UK trades should know after Google discontinued the Business Profile Q&A API: answer existing questions if the section is still there, do not create a new profile, and keep services, hours, description and reviews accurate.",
    q_url, "GBP questions", q_body, q_faqs,
    "What to do after the Google Business Profile Q&A change",
    ["Check whether Q&A still appears on the profile", "Do not rely on the discontinued Q&A API", "Do not create a new profile to restore Q&A", "Write down questions customers actually ask", "Keep services, hours, the description and review replies current", "Do not invent FAQs or reviews"],
)

# Reply drafts tool
rd_url = "https://mapgraft.co.uk/gbp-review-reply-drafts/"
rd_faqs = [
    ("Does the reply draft tool post to Google?",
     "No. It drafts a labelled example in the browser. You copy it and post it yourself if it is accurate."),
    ("Are the drafts replies to real customers?",
     "No. They are example drafts. Change the wording so it matches the real review, and leave out private details."),
    ("Can I use the draft for a fake review?",
     "No. If a review breaks Google's rules, flag it in Google Business Profile rather than treating it as a normal customer review."),
]
rd_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Review reply drafts')}</nav>
    <span class="kicker">Practical tool · Review replies</span>
    <h1>Google review reply drafts for trades</h1>
    <p>Choose the kind of review and add the job if it is already public. The tool drafts a labelled example reply. Nothing is posted to Google.</p>
  </div>
</section>
<section aria-labelledby="rd-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="rd-h">Draft an example reply</h2>
    <form class="tool-form" data-review-replies>
      <label for="rr-kind">Kind of review</label>
      <select id="rr-kind" name="kind" required>
        <option value="">Choose one</option>
        <option value="positive">Positive review</option>
        <option value="short">Short review with little detail</option>
        <option value="critical">Critical review</option>
      </select>
      <label for="rr-job">Job mentioned in the review (optional)</label>
      <input id="rr-job" name="job" type="text" maxlength="80" placeholder="boiler service">
      <label for="rr-name">Reviewer first name (optional)</label>
      <input id="rr-name" name="name" type="text" maxlength="40" placeholder="Sam">
      <div class="actions">
        <button class="btn btn-primary" type="submit">Draft example reply</button>
        <button class="btn btn-ghost" type="reset">Reset</button>
      </div>
    </form>
    <div class="tool-result" data-reply-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <noscript><p>This tool needs JavaScript. You can still read <a href="/google-review-replies-for-trades/">how to reply to Google reviews</a>.</p></noscript>
    <p class="form-note">Drafts are examples. Do not include an address, phone number or invoice detail. See <a href="/google-review-replies-for-trades/">review replies</a>.</p>
  </div>
</section>
{faq_html("Review reply drafts: questions", rd_faqs)}
{related([
    ("/google-review-replies-for-trades/", "Review replies guide", "How to post a reply on the profile."),
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask for a review."),
    ("/google-review-request-templates/", "Review request templates", "Draft the ask, not the reply."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
tool_page(
    "gbp-review-reply-drafts/index.html",
    "Google Review Reply Drafts for UK Trades | MapGraft",
    "Draft a labelled example reply to a positive, short or critical Google review. The tool stays in the browser and does not post to Google.",
    rd_url, "Review reply drafts", rd_body, rd_faqs,
)

# Description drafts tool
dd_url = "https://mapgraft.co.uk/gbp-description-drafts/"
dd_faqs = [
    ("Does the description draft tool post to Google?",
     "No. It drafts a labelled example in the browser and counts the characters. You paste it yourself if it is accurate."),
    ("Will the draft stay within 750 characters?",
     "The tool shortens the draft if it would go over 750 characters, and shows the count. Check the live profile field as well."),
    ("Can I add a website link in the draft?",
     "No. Google says the description must not include URLs. Put the website in the website field."),
]
dd_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Description drafts')}</nav>
    <span class="kicker">Practical tool · Description</span>
    <h1>Google Business Profile description drafts for trades</h1>
    <p>Fill in the trade, the main jobs and the area you cover. The tool drafts a labelled example description and counts the characters. Nothing is posted to Google.</p>
  </div>
</section>
<section aria-labelledby="dd-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="dd-h">Draft an example description</h2>
    <form class="tool-form" data-description-drafts>
      <label for="dd-trade">Trade</label>
      <input id="dd-trade" name="trade" type="text" maxlength="40" placeholder="plumber" required>
      <label for="dd-jobs">Main jobs you actually do</label>
      <input id="dd-jobs" name="jobs" type="text" maxlength="120" placeholder="boiler repairs, servicing and leak repairs" required>
      <label for="dd-area">Town or area you cover</label>
      <input id="dd-area" name="area" type="text" maxlength="60" placeholder="Wrexham" required>
      <label for="dd-years">Years trading (optional, only if true)</label>
      <input id="dd-years" name="years" type="text" maxlength="20" placeholder="12">
      <div class="actions">
        <button class="btn btn-primary" type="submit">Draft example description</button>
        <button class="btn btn-ghost" type="reset">Reset</button>
      </div>
    </form>
    <div class="tool-result" data-description-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <noscript><p>This tool needs JavaScript. You can still read the <a href="/google-business-profile-description/">description guide</a>.</p></noscript>
    <p class="form-note">Drafts are examples. Leave out links, prices and offers. See <a href="/google-business-profile-description/">GBP description</a>.</p>
  </div>
</section>
{faq_html("Description drafts: questions", dd_faqs)}
{related([
    ("/google-business-profile-description/", "GBP description guide", "Google's 750-character and content rules."),
    ("/google-business-profile-services/", "GBP services", "List the jobs as well as describing them."),
    ("/gbp-post-drafts/", "Post drafts", "Draft a short profile post."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
tool_page(
    "gbp-description-drafts/index.html",
    "Google Business Profile Description Drafts for UK Trades | MapGraft",
    "Draft a labelled example Google Business Profile description from trade, jobs and area. The tool counts characters and does not post to Google.",
    dd_url, "Description drafts", dd_body, dd_faqs,
)

print("pass-6 pages done")
