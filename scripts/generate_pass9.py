#!/usr/bin/env python3
"""Generate the pass-9 owners, managers and review-link guides."""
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


url = "https://mapgraft.co.uk/google-business-profile-owners-and-managers/"
faqs = [
    ("Should a trade share the Google password so someone else can manage the profile?",
     "No. Google says each user needs their own Google Account to manage a Business Profile without sharing a password. Invite that person as an owner or manager instead."),
    ("What can a manager not do on a Google Business Profile?",
     "Google says managers have mostly the same access as owners. The exception is that they cannot add or remove users or remove the profile. Only owners can add or remove users, and only the primary owner can transfer primary ownership."),
    ("Can a trade add a helper as a manager and stay the owner?",
     "Yes. Google's steps are More, Business Profile settings, People and access, then Add. Enter the email address, choose Owner or Manager, and select Invite. If the business already has a profile, Google's third-party guidance says to invite the helper as a manager, not as an owner."),
    ("Why might a new manager get an error in the first week?",
     "Google says a new owner or manager must wait 7 days before they can delete or undelete a profile, remove other owners or managers, or transfer primary ownership."),
    ("Does adding a manager guarantee a better Map Pack ranking?",
     "No. Access lets someone help with the profile. Google decides what appears in local results. MapGraft does not promise a ranking."),
]
body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Owners and managers')}</nav>
    <span class="kicker">Google Business Profile · Access</span>
    <h1>Google Business Profile owners and managers for UK trades</h1>
    <p>A trade can let someone help with the profile without handing over the Google password. This guide follows Google's published owner and manager rules. It does not promise rankings.</p>
  </div>
</section>
<section aria-labelledby="why-o">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-o">Keep ownership, invite help</h2>
      <p>Google says a profile owner can invite other users as owners or managers. Those users can edit info, respond to reviews and manage posts. Each user needs their own Google Account, so the password does not have to be shared.</p>
      <p>A profile can have more than one owner, but only one primary owner. Managers, formerly called site managers, cannot add or remove users or remove the profile. Google Groups cannot be added as owners or managers.</p>
    </div>
    <div>
      <span class="kicker">If someone else helps</span>
      <h2>Stay the owner</h2>
      <ul class="ticks">
        <li>Google's third-party policy says a business that already has a profile should invite the helper as a manager, not as an owner.</li>
        <li>The business must keep ownership or co-ownership of the profile.</li>
        <li>Google says to keep owner access if a third party manages the profile, and to remove access when someone no longer needs it.</li>
        <li>Do not approve an unexpected request to become an owner or manager.</li>
        <li>Google says third parties cannot promise a ranking, and cannot access the profile without permission.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-o">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="do-o">How to add a manager</h2></div>
    <ol class="checks">
      <li><h3>Verify the profile first</h3><p>Google says verification gives ownership so the business can manage the profile. See <a href="/google-business-profile-verification/">verification</a>.</p></li>
      <li><h3>Open People and access</h3><p>Google's steps are More, Business Profile settings, then People and access. If the option is missing in the browser, Google says to check the Google Maps app.</p></li>
      <li><h3>Invite the person's own email</h3><p>Select Add, enter the email address, choose Manager unless they genuinely need owner access, then select Invite.</p></li>
      <li><h3>Wait for them to accept</h3><p>Google says the invited user can accept and become a user. The owner gets an email when that happens. A pending invite can be cancelled from the same page.</p></li>
      <li><h3>Leave primary ownership with the business</h3><p>Only the primary owner can transfer primary ownership. Do not transfer it just to let someone edit hours, photos or review replies.</p></li>
      <li><h3>Remove access when the help ends</h3><p>Only owners can remove other users. Google says past replies, posts and comments stay on the profile after someone is removed.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-o">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-o">Example access</h2><p>These are example scenarios, not real MapGraft clients.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Manager invite</h3><p>[Example] An electrician stays the primary owner. A helper is invited as a manager with their own Google Account. The electrician can still remove that access later. The password is not shared.</p></div>
      <div class="card"><h3>[Example] Access to avoid</h3><p>[Example] The same firm gives a helper the owner's password, or transfers primary ownership so the helper can post updates. The business then depends on someone else's account to control the profile.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/3403100?hl=en", "Google Business Profile Help: manage owners and managers"),
    ("https://support.google.com/business/answer/3415281?hl=en", "Google Business Profile Help: transfer primary ownership"),
    ("https://support.google.com/business/answer/7163406?hl=en", "Google Business Profile Help: tips for working with third parties"),
    ("https://support.google.com/business/answer/7353941?hl=en", "Google Business Profile Help: third-party policies"),
    ("https://support.google.com/business/answer/14509283?hl=en", "Google Business Profile Help: help protect your Business Profile"),
])}
{faq_html("Owners and managers: questions", faqs)}
{related([
    ("/google-business-profile-verification/", "GBP verification", "Verify the profile before inviting help."),
    ("/google-review-replies-for-trades/", "Review replies", "Owners and managers can reply to reviews."),
    ("/google-business-profile-insights/", "GBP insights", "Owners and managers can read performance."),
    ("/gbp-suspension-and-reinstatement/", "GBP suspension", "Keep owner access if a profile is suspended."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-business-profile-owners-and-managers/index.html",
    "GBP Owners and Managers for UK Trades | MapGraft",
    "Invite a Google Business Profile manager without sharing the password. Stay the owner, and remove access when the help ends. No ranking promise.",
    url, "Owners and managers", body, faqs,
    "How to add a Google Business Profile manager without sharing the password",
    ["Verify the profile first", "Open People and access", "Invite the person's own email", "Wait for them to accept", "Leave primary ownership with the business", "Remove access when the help ends"],
)

url = "https://mapgraft.co.uk/google-review-link-and-qr-code/"
faqs = [
    ("Where does a trade get the Google review link?",
     "Google's steps are to open the Business Profile on a computer browser, select Read Reviews, then Get more reviews. Copy the review link from that screen."),
    ("Can a trade make the review QR code on a phone?",
     "Google says review QR codes can currently be generated only on a computer browser, not on mobile devices. To download the code, right-click it and choose Save image as."),
    ("Where can a trade put the review link or QR code?",
     "Google says the link or QR code can go on receipts, in thank-you emails, at the end of a chat, or printed in a shop. Google also says review requests can be sent by email, WhatsApp or a Facebook post."),
    ("Can a trade offer a discount for using the review link?",
     "No. Google says offering incentives, such as free or discounted goods or services, in exchange for a review is fake engagement and is prohibited. That includes posting, changing or removing reviews."),
    ("Does sharing a review link guarantee more reviews or a ranking?",
     "No. The link only makes it easier for a customer to open the review form. MapGraft does not promise reviews, calls or rankings."),
]
body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{crumb_nav('Review link and QR code')}</nav>
    <span class="kicker">Google reviews · Link</span>
    <h1>Google review link and QR code for UK trades</h1>
    <p>A review link or QR code lets a customer open the review form without searching for the business name. This guide follows Google's published steps. It does not promise reviews or rankings.</p>
  </div>
</section>
<section aria-labelledby="why-q">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What Google says</span>
      <h2 id="why-q">Share the official review link</h2>
      <p>Google says a business can create and share a link or QR code so customers can leave a review. Google also says customers must be signed in to a Google Account to leave a review. They can use a non-Gmail email address.</p>
      <p>Google says review QR codes can currently be generated only on a computer browser, not on mobile devices.</p>
    </div>
    <div>
      <span class="kicker">Ask honestly</span>
      <h2>Do not buy the review</h2>
      <ul class="ticks">
        <li>Ask for an honest review of a real job. See <a href="/how-to-get-google-reviews-for-trades/">how to get Google reviews</a>.</li>
        <li>Do not offer money, a discount or a gift for a review, a changed review, or a removed review.</li>
        <li>Google says merchants must not discourage negative reviews or selectively solicit positive reviews.</li>
        <li>Put the real Google link in the message. See <a href="/google-review-request-templates/">review request templates</a>.</li>
        <li>Reply after the review arrives. See <a href="/google-review-replies-for-trades/">review replies</a>.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="do-q">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="do-q">How to get the link and QR code</h2></div>
    <ol class="checks">
      <li><h3>Use a computer browser</h3><p>Google says the review QR code can currently be generated only on a computer browser, not on a mobile device.</p></li>
      <li><h3>Open the Business Profile</h3><p>Sign in with an account that manages the profile. See <a href="/google-business-profile-owners-and-managers/">owners and managers</a>.</p></li>
      <li><h3>Select Read Reviews, then Get more reviews</h3><p>Google's help page uses those labels. Follow the current screen if a label has moved.</p></li>
      <li><h3>Copy the review link</h3><p>Select Copy, then paste that link into the thank-you message. Do not invent a link.</p></li>
      <li><h3>Save the QR code if you need to print it</h3><p>Google says to right-click the QR code and choose Save image as.</p></li>
      <li><h3>Share it without an incentive</h3><p>Google says the link or QR code can go on a receipt, in a thank-you email, at the end of a chat, or on a printed sign. Ask for an honest review, not a particular star rating.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-q">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-q">Example use</h2><p>These are example scenarios, not real MapGraft clients. No real review link is shown.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] After a job</h3><p>[Example] A plumber copies the review link on a computer, then sends a short thank-you text with that link. The message asks for an honest review and does not offer a discount.</p></div>
      <div class="card"><h3>[Example] Request to avoid</h3><p>[Example] The same firm prints a QR code that says a five-star review earns money off the next visit. That offer is an incentive, which Google does not allow.</p></div>
    </div>
  </div>
</section>
{sources([
    ("https://support.google.com/business/answer/16816815?hl=en", "Google Business Profile Help: create a Google link or QR code to request reviews"),
    ("https://support.google.com/business/answer/3474122?hl=en", "Google Business Profile Help: tips to get more reviews"),
    ("https://support.google.com/business/answer/3474050?hl=en", "Google Business Profile Help: manage customer reviews"),
    ("https://support.google.com/contributionpolicy/answer/7400114?hl=en", "Google Maps User Generated Content Policy: fake engagement and rating manipulation"),
])}
{faq_html("Review link and QR code: questions", faqs)}
{related([
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask, and what Google does not allow."),
    ("/google-review-request-templates/", "Review request templates", "Draft a labelled example message."),
    ("/google-review-replies-for-trades/", "Review replies", "Reply after the review arrives."),
    ("/google-business-profile-owners-and-managers/", "Owners and managers", "Use an account that manages the profile."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""
guide(
    "google-review-link-and-qr-code/index.html",
    "Google Review Link and QR Code for UK Trades | MapGraft",
    "Get a Google review link or QR code for a UK trade. Google says the QR code is generated on a computer browser. Do not offer a reward. No ranking promise.",
    url, "Review link and QR code", body, faqs,
    "How to get a Google review link and QR code",
    ["Use a computer browser", "Open the Business Profile", "Select Read Reviews, then Get more reviews", "Copy the review link", "Save the QR code if you need to print it", "Share it without an incentive"],
)
print("pass-9 pages done")
