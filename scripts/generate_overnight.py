#!/usr/bin/env python3
"""Generate overnight MapGraft guides, tools and contact page from existing chrome."""
from pathlib import Path
import json
import re

ROOT = Path("/workspace")
SRC = (ROOT / "local-seo-for-plumbers/index.html").read_text()
HEADER_LOGO = re.search(
    r'(<a class="logo" href="/" aria-label="MapGraft home">.*?</a>)', SRC, re.S
).group(1)
FOOTER_LOGO = re.search(
    r'<footer class="site-footer">.*?(<a class="logo" href="/" aria-label="MapGraft home">.*?</a>)',
    SRC,
    re.S,
).group(1)
JOBBER = (
    "https://clienthub.getjobber.com/client_hubs/"
    "95b7c38d-bead-4cf4-9866-6d5ef1b0e25e/public/work_request/new"
)
TODAY = "2026-12-28"

NAV = """    <nav class="nav" id="site-nav" aria-label="Main">
      <a href="/"{home}>Home</a>
      <a href="/how-it-works.html">How it works</a>
      <a href="/pricing.html">Pricing</a>
      <a href="/local-seo-guides/"{guides}>Guides</a>
      <a href="/contact.html"{contact}>Contact</a>
      <a href="/signup.html">Sign up</a>
      <a class="btn btn-primary btn-sm" href="/signup.html">Get started</a>
    </nav>"""

FOOTER = f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        {FOOTER_LOGO}
        <p>Google Business Profile care for trades. Run by a working electrician in North Wales.</p>
        <span class="footer-guarantee"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3 6 9.5v12.2C6 32.6 13.4 41.6 24 45c10.6-3.4 18-12.4 18-23.3V9.5L24 3z" fill="#f59e0b"/><path d="M24 7.2 9.8 12.2v9.5c0 8.6 5.8 15.9 14.2 18.9 8.4-3 14.2-10.3 14.2-18.9v-9.5L24 7.2z" fill="#0d1117"/><path d="M17 24.2l4.8 4.8L31.5 19" fill="none" stroke="#fbbf24" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg> 30-day first-month money-back guarantee</span>
      </div>
      <div>
        <h2>Pages</h2>
        <ul>
          <li><a href="/">Home</a></li>
          <li><a href="/how-it-works.html">How it works</a></li>
          <li><a href="/pricing.html">Pricing</a></li>
          <li><a href="/signup.html">Sign up</a></li>
          <li><a href="/contact.html">Contact</a></li>
        </ul>
      </div>
      <div>
        <h2>Local SEO by Trade</h2>
        <ul>
          <li><a href="/local-seo-for-electricians/">Electricians</a></li>
          <li><a href="/local-seo-for-plumbers/">Plumbers</a></li>
          <li><a href="/local-seo-for-security-installers/">Security Installers</a></li>
          <li><a href="/local-seo-for-roofers/">Roofers</a></li>
          <li><a href="/local-seo-for-builders/">Builders</a></li>
          <li><a href="/local-seo-for-ev-solar-installers/">EV &amp; Solar</a></li>
        </ul>
      </div>
      <div>
        <h2>Guides and tools</h2>
        <ul>
          <li><a href="/local-seo-guides/">All local SEO guides</a></li>
          <li><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews</a></li>
          <li><a href="/google-business-profile-service-areas/">GBP service areas</a></li>
          <li><a href="/nap-consistency-for-trades/">NAP consistency</a></li>
          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/google-review-request-templates/">Review request templates</a></li>
        </ul>
      </div>
      <div>
        <h2>Small print</h2>
        <ul>
          <li><a href="/privacy.html">Privacy</a></li>
          <li><a href="/terms.html">Terms</a></li>
          <li>Email: <a href="mailto:hello@mapgraft.co.uk">hello@mapgraft.co.uk</a></li>
        </ul>
      </div>
    </div>
    <p class="footer-bottom">Google and Google Business Profile are trade marks of Google LLC; MapGraft is not connected to or endorsed by Google. © 2026 MapGraft.</p>
  </div>
</footer>
<script src="/site.js" defer></script>
</body>
</html>
"""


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


def page_html(path, title, description, canonical, current, crumbs, body, graph, extra_head=""):
    home = ' aria-current="page"' if current == "home" else ""
    guides = ' aria-current="page"' if current == "guides" else ""
    contact = ' aria-current="page"' if current == "contact" else ""
    nav = NAV.format(home=home, guides=guides, contact=contact)
    ld = {"@context": "https://schema.org", "@graph": graph}
    crumb_html = " <span aria-hidden=\"true\">›</span> ".join(crumbs)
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
{extra_head}<script type="application/ld+json">
{json.dumps(ld, indent=1, ensure_ascii=False)}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    {HEADER_LOGO}
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
{nav}
  </div>
</header>
<main id="main">
{body}
</main>
{FOOTER}"""


def faq_html(heading, items):
    blocks = "\n".join(
        f'    <div class="qa"><h3>{q}</h3><p>{a}</p></div>' for q, a in items
    )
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
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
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


def write(rel, html):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html)
    print("wrote", rel, "bytes", len(html))


CTA = f"""<section class="section-alt" aria-labelledby="cta-h">
  <div class="wrap">
    <div class="final-cta">
      <h2 id="cta-h">Want this looked after for you?</h2>
      <p>MapGraft looks after Google Business Profiles for UK trades from £49 a month. Sign-up uses the existing MapGraft form. For a general enquiry, use the Jobber request form.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/signup.html">Get started in 3 steps</a>
        <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>
        <a class="btn btn-ghost" href="{JOBBER}" rel="noopener noreferrer">Open the Jobber request form</a>
      </div>
    </div>
  </div>
</section>"""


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


# --- Hub ---
hub_faqs = [
    (
        "Which MapGraft pages help with Google reviews for trades?",
        "Start with How to get Google reviews for trades, then use the review request templates tool to draft a message you can send after a job. Both pages are written for UK tradespeople and do not include invented reviews or rankings.",
    ),
    (
        "Where can I check my Google Business Profile myself?",
        "The GBP health check is a free on-page checklist. Your answers stay in the browser. It does not log into Google and it does not score your ranking.",
    ),
    (
        "How do I contact MapGraft?",
        "Use the contact page, which links to the Jobber request form, or email hello@mapgraft.co.uk. Sign-up for a plan still uses the MapGraft sign-up form.",
    ),
]
hub_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Local SEO guides</span></nav>
    <span class="kicker">Practical local SEO for UK trades</span>
    <h1>Local SEO guides and tools for UK trades</h1>
    <p>These pages sit alongside the trade landing pages. They cover jobs that come up after the basics: asking for reviews, setting service areas, keeping business details consistent, and checking a Google Business Profile without guessing.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-health-check/">Run the GBP health check</a>
      <a class="btn btn-ghost" href="/google-review-request-templates/">Draft a review request</a>
    </div>
  </div>
</section>
<section aria-labelledby="guides-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Guides</span><h2 id="guides-h">Read these when the basics are in place</h2></div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/how-to-get-google-reviews-for-trades/">How to get Google reviews for trades</a></h3><p>When to ask, what Google does not allow, and how to reply without sounding like a template mill.</p></div>
      <div class="card"><h3><a href="/google-business-profile-service-areas/">Google Business Profile service areas</a></h3><p>Service-area businesses versus shopfronts, hiding a home address, and listing towns you actually cover.</p></div>
      <div class="card"><h3><a href="/nap-consistency-for-trades/">NAP consistency for trades</a></h3><p>Keep your name, address and phone matching across Google, your website and directories.</p></div>
      <div class="card"><h3><a href="/local-seo-for-tradesmen/">Local SEO for tradesmen</a></h3><p>The broader local SEO guide, starting with relevance, distance and prominence.</p></div>
      <div class="card"><h3><a href="/google-business-profile-optimisation-uk/">Google Business Profile optimisation UK</a></h3><p>What profile optimisation involves, with a 10-point checklist.</p></div>
      <div class="card"><h3><a href="/why-is-my-business-not-showing-on-google-maps/">Not showing on Google Maps?</a></h3><p>A troubleshooting list if your business is missing from Maps.</p></div>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="tools-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Tools</span><h2 id="tools-h">Work through it on your phone</h2><p>Both tools run in the browser. Nothing is sent to MapGraft unless you later choose to sign up or send an enquiry.</p></div>
    <div class="grid grid-2 related">
      <div class="card"><h3><a href="/gbp-health-check/">Google Business Profile health check</a></h3><p>Tick what is already true on your profile. You get a plain list of gaps, not a ranking score.</p></div>
      <div class="card"><h3><a href="/google-review-request-templates/">Google review request templates</a></h3><p>Fill in your trade, town and the job. Copy an example SMS, WhatsApp or email. The wording is labelled as an example.</p></div>
    </div>
  </div>
</section>
<section aria-labelledby="trades-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">By trade</span><h2 id="trades-h">Local SEO landing pages</h2></div>
    <div class="grid grid-3 related">
      <div class="card"><h3><a href="/local-seo-for-electricians/">Electricians</a></h3><p>EICR, rewires, consumer units and EV charger searches.</p></div>
      <div class="card"><h3><a href="/local-seo-for-plumbers/">Plumbers</a></h3><p>Boiler, leak and Gas Safe searches.</p></div>
      <div class="card"><h3><a href="/local-seo-for-security-installers/">Security installers</a></h3><p>CCTV, alarms and access control.</p></div>
      <div class="card"><h3><a href="/local-seo-for-roofers/">Roofers</a></h3><p>Repairs, re-roofs and storm damage.</p></div>
      <div class="card"><h3><a href="/local-seo-for-builders/">Builders</a></h3><p>Extensions, renovations and new builds.</p></div>
      <div class="card"><h3><a href="/local-seo-for-ev-solar-installers/">EV and solar installers</a></h3><p>Charge points, solar and battery storage.</p></div>
    </div>
  </div>
</section>
{faq_html("Local SEO guides: questions", hub_faqs)}
{CTA}"""

write(
    "local-seo-guides/index.html",
    page_html(
        "local-seo-guides/",
        "Local SEO Guides and Tools for UK Trades | MapGraft",
        "Practical local SEO guides and tools for UK trades: Google reviews, service areas, NAP consistency, a GBP health check and review request templates.",
        "https://mapgraft.co.uk/local-seo-guides/",
        "guides",
        ['<a href="/">Home</a>', '<span aria-current="page">Local SEO guides</span>'],
        hub_body,
        [
            org_block(),
            {
                "@type": "CollectionPage",
                "@id": "https://mapgraft.co.uk/local-seo-guides/#webpage",
                "url": "https://mapgraft.co.uk/local-seo-guides/",
                "name": "Local SEO guides and tools for UK trades",
                "description": "Practical local SEO guides and tools for UK tradespeople.",
                "isPartOf": {"@id": "https://mapgraft.co.uk/#website"},
                "about": {"@id": "https://mapgraft.co.uk/#organization"},
                "dateModified": TODAY,
                "inLanguage": "en-GB",
            },
            {
                "@type": "WebSite",
                "@id": "https://mapgraft.co.uk/#website",
                "url": "https://mapgraft.co.uk/",
                "name": "MapGraft",
                "inLanguage": "en-GB",
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
            },
            faq_schema("https://mapgraft.co.uk/local-seo-guides/", hub_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                ]
            ),
        ],
    ),
)

# --- Reviews guide ---
rev_faqs = [
    (
        "When should a tradesperson ask for a Google review?",
        "Ask after the job is finished and the customer has confirmed they are happy, while the work is still fresh. A short message the same day or the next morning is usually easier for them than a request weeks later.",
    ),
    (
        "Can I offer a discount or gift for a Google review?",
        "No. Google's review policies do not allow incentives for reviews. Ask for an honest review, and do not ask only customers you expect to leave five stars.",
    ),
    (
        "Should I reply to every Google review?",
        "Yes, including short or critical reviews. Thank people for useful feedback, stay factual, and do not argue in public. If a review looks fake or breaks Google's rules, you can flag it in Google Business Profile.",
    ),
    (
        "Do Google reviews help local SEO for trades?",
        "Reviews are one of the signals Google uses for prominence in local results, alongside relevance and distance. They also help a customer decide whether to call. MapGraft does not promise a ranking or a number of reviews.",
    ),
]
rev_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/local-seo-guides/">Local SEO guides</a> <span aria-hidden="true">›</span> <span aria-current="page">Google reviews for trades</span></nav>
    <span class="kicker">Reviews · UK trades</span>
    <h1>How to get Google reviews for trades</h1>
    <p>Most trade customers will leave a review if you ask at the right moment and make it easy. This guide covers when to ask, what not to do, and how to reply. It does not include invented reviews or claimed results.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/google-review-request-templates/">Draft a review request</a>
      <a class="btn btn-ghost" href="#how-to-ask">Jump to how to ask</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-rev">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why reviews matter</span>
      <h2 id="why-rev">Reviews help the next customer decide</h2>
      <p>When someone searches for an electrician, plumber, roofer or builder nearby, they often compare the businesses in the Map Pack. Star rating, review count and recent comments are visible before they call. A quiet profile with no reviews looks unfinished, even if the work is good.</p>
      <p>Google also uses prominence, which includes reviews, alongside relevance and distance. Asking for honest reviews is ordinary customer care. Buying reviews, gating them, or writing them yourself is not.</p>
    </div>
    <div>
      <span class="kicker">What Google does not allow</span>
      <h2>Keep review requests clean</h2>
      <ul class="ticks">
        <li>Do not offer money, discounts or gifts for a review.</li>
        <li>Do not ask only customers you think will leave five stars.</li>
        <li>Do not write reviews for yourself, staff or family as if they were customers.</li>
        <li>Do not pressure someone to change or remove a genuine review.</li>
        <li>Do not copy the same review text onto several profiles.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="how-to-ask" aria-labelledby="ask-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">A simple routine</span><h2 id="ask-h">How to ask without making it awkward</h2></div>
    <ol class="checks">
      <li><h3>Finish the job properly</h3><p>A review request lands better after you have tidied up, explained what you did, and confirmed the customer is happy with the work.</p></li>
      <li><h3>Ask in person, then follow up in writing</h3><p>A spoken ask is enough for some customers. A short text or email with the review link is what most people actually use later that evening.</p></li>
      <li><h3>Send the direct Google review link</h3><p>In Google Business Profile, use the option to ask for reviews and copy the short link. Put that link in the message so the customer does not have to search for your business name.</p></li>
      <li><h3>Keep the message short</h3><p>Name the job, thank them, and include the link. Do not script the star rating or tell them what to write.</p></li>
      <li><h3>Ask once, then leave it</h3><p>One polite reminder after a few days is enough. Repeated chasing feels like pressure.</p></li>
      <li><h3>Reply when the review arrives</h3><p>Thank them, mention the job in general terms, and keep private details such as addresses out of the public reply.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="example-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="example-h">Example wording you can adapt</h2><p>These are example scenarios, not messages from real customers. Change the trade, town and job so they match your work. For a fill-in tool, use the <a href="/google-review-request-templates/">review request templates</a>.</p></div>
    <div class="grid grid-2">
      <div class="card">
        <h3>[Example] SMS after a boiler service</h3>
        <p>[Example] Hi Sam, thanks again for having us out to service the boiler in Wrexham. If you have a minute, an honest Google review helps other local customers find us: [your review link]. No problem if you would rather not.</p>
      </div>
      <div class="card">
        <h3>[Example] Email after a consumer unit change</h3>
        <p>[Example] Subject: Thanks for the consumer unit job<br><br>Hi Priya, thanks for choosing us for the consumer unit replacement. If you are happy to share an honest review on Google, here is the link: [your review link]. It helps other people nearby see recent work. Thanks either way.</p>
      </div>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="reply-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">After the review</span>
      <h2 id="reply-h">How to reply</h2>
      <ul class="ticks">
        <li>Reply to positive reviews with a short thank-you. Mention the type of job if it is already public.</li>
        <li>Reply to critical reviews calmly. Acknowledge the point, say what you will check, and offer to continue the conversation off Google.</li>
        <li>Do not include the customer's full address, phone number or invoice details.</li>
        <li>If a review is clearly not from a customer, flag it in Google Business Profile rather than arguing in the reply.</li>
      </ul>
    </div>
    <div class="card">
      <h3>[Example] Reply to a short 5-star review</h3>
      <p>[Example] Thanks for taking the time to leave a review. Glad the leak was sorted quickly and the kitchen was left tidy.</p>
      <h3>[Example] Reply to a critical review</h3>
      <p>[Example] Thanks for the feedback. Sorry the arrival window slipped. Please email or call so we can look at what happened and put it right.</p>
    </div>
  </div>
</section>
{faq_html("Google reviews for trades: questions", rev_faqs)}
{related([
    ("/google-review-request-templates/", "Review request templates", "Fill in trade, town and job, then copy an example message."),
    ("/gbp-health-check/", "GBP health check", "See whether reviews, replies and other profile basics are in place."),
    ("/local-seo-for-tradesmen/", "Local SEO for tradesmen", "How reviews sit alongside categories, services and service areas."),
    ("/local-seo-for-electricians/", "Local SEO for electricians", "Trade landing page with a Map Pack checklist."),
    ("/local-seo-for-plumbers/", "Local SEO for plumbers", "Trade landing page for plumbing and heating."),
    ("/contact.html", "Contact MapGraft", "Send an enquiry through the Jobber request form."),
])}
{CTA}"""

write(
    "how-to-get-google-reviews-for-trades/index.html",
    page_html(
        "how-to-get-google-reviews-for-trades/",
        "How to Get Google Reviews for Trades UK | MapGraft",
        "Practical guide for UK trades on asking for Google reviews: when to ask, what Google does not allow, example messages and how to reply. No fake reviews.",
        "https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/",
        "guides",
        [
            '<a href="/">Home</a>',
            '<a href="/local-seo-guides/">Local SEO guides</a>',
            '<span aria-current="page">Google reviews for trades</span>',
        ],
        rev_body,
        [
            org_block(),
            {
                "@type": "Article",
                "@id": "https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/#article",
                "headline": "How to get Google reviews for trades",
                "description": "Practical guide for UK trades on asking for Google reviews.",
                "dateModified": TODAY,
                "inLanguage": "en-GB",
                "author": {"@id": "https://mapgraft.co.uk/#organization"},
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
                "mainEntityOfPage": "https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/",
            },
            {
                "@type": "HowTo",
                "@id": "https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/#howto",
                "name": "How to ask for a Google review after a trade job",
                "description": "A simple routine for UK tradespeople to ask for an honest Google review.",
                "step": [
                    {"@type": "HowToStep", "position": 1, "name": "Finish the job properly", "text": "Tidy up, explain the work, and confirm the customer is happy."},
                    {"@type": "HowToStep", "position": 2, "name": "Ask in person, then follow up in writing", "text": "A short text or email with the review link is what most customers use later."},
                    {"@type": "HowToStep", "position": 3, "name": "Send the direct Google review link", "text": "Copy the review link from Google Business Profile and include it in the message."},
                    {"@type": "HowToStep", "position": 4, "name": "Keep the message short", "text": "Name the job, thank them, and include the link. Do not script the star rating."},
                    {"@type": "HowToStep", "position": 5, "name": "Ask once, then leave it", "text": "One polite reminder after a few days is enough."},
                    {"@type": "HowToStep", "position": 6, "name": "Reply when the review arrives", "text": "Thank them and keep private details out of the public reply."},
                ],
            },
            faq_schema("https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/", rev_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                    ("Google reviews for trades", "https://mapgraft.co.uk/how-to-get-google-reviews-for-trades/"),
                ]
            ),
        ],
    ),
)

# --- Service areas ---
sa_faqs = [
    (
        "What is a service-area business on Google?",
        "A service-area business travels to customers instead of serving them at a shopfront. Many UK trades hide the street address on Google Business Profile and list the towns or areas they cover.",
    ),
    (
        "Should I hide my home address on Google Business Profile?",
        "If customers do not visit your home or yard, Google lets many service-area businesses hide the street address. You still need a real address for verification. Do not invent a shopfront you do not have.",
    ),
    (
        "How many service areas can I add?",
        "Google currently allows a limited number of service areas on a profile. List the towns, boroughs or counties you genuinely cover. Adding distant cities you do not serve does not help customers and can make the profile look unreliable.",
    ),
    (
        "Do service areas replace a good primary category?",
        "No. Service areas tell Google where you work. Categories and services tell Google what you do. You need both, plus consistent business details.",
    ),
]
sa_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/local-seo-guides/">Local SEO guides</a> <span aria-hidden="true">›</span> <span aria-current="page">GBP service areas</span></nav>
    <span class="kicker">Google Business Profile · Service areas</span>
    <h1>Google Business Profile service areas for UK trades</h1>
    <p>Most trades go to the customer. Google treats that differently from a shop with a counter. This guide explains service-area businesses, hiding a home address, and listing towns you actually cover.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-health-check/">Check your profile</a>
      <a class="btn btn-ghost" href="#setup">Jump to setup steps</a>
    </div>
  </div>
</section>
<section aria-labelledby="diff-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Two profile types</span>
      <h2 id="diff-h">Shopfront or service-area business?</h2>
      <p>A shopfront profile shows a pin at a place customers can visit, such as a trade counter or showroom. A service-area profile is for businesses that travel to the job: electricians, plumbers, roofers, mobile security installers and similar trades.</p>
      <p>If customers never visit your address, showing a home pin can send people to the wrong place and publish a home address you would rather keep private. Google's guidelines allow eligible service-area businesses to hide the street address and show the areas they serve instead.</p>
    </div>
    <div>
      <span class="kicker">What not to do</span>
      <h2>Avoid fake locations</h2>
      <ul class="ticks">
        <li>Do not create extra profiles in towns where you have no staff, van or genuine coverage.</li>
        <li>Do not use a virtual office or mailbox as if it were a staffed shop.</li>
        <li>Do not list a city you only visit rarely unless you really take work there.</li>
        <li>Do not show an address customers cannot visit if you have chosen to hide it.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="setup" aria-labelledby="setup-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Setup</span><h2 id="setup-h">How to set service areas on a trade profile</h2></div>
    <ol class="checks">
      <li><h3>Decide whether customers visit you</h3><p>If they do not, you are likely a service-area business. If you have a staffed counter, keep the address visible and set hours that match when someone can walk in.</p></li>
      <li><h3>Use a real address for verification</h3><p>Google still needs a real location to verify the business, even if the street address is hidden from the public profile.</p></li>
      <li><h3>Hide the address if customers do not visit</h3><p>In the business location settings, choose not to show the address to customers when that option is available for your profile type.</p></li>
      <li><h3>List towns you actually cover</h3><p>Add the towns, boroughs or counties you travel to for work. Prefer places you can reach in a normal working day over a long wish-list.</p></li>
      <li><h3>Match the website and van</h3><p>If your website, invoices or van say you cover Wrexham, Chester and Flintshire, the Google profile should not claim a different region.</p></li>
      <li><h3>Keep categories and services accurate</h3><p>Service areas do not replace a correct primary category. A roofer covering three counties still needs roofing categories and services listed.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-sa">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-sa">Example service-area setup</h2><p>This is an example scenario, not a real MapGraft client.</p></div>
    <div class="card">
      <h3>[Example] Heating engineer covering nearby towns</h3>
      <p>[Example] A heating engineer works from home in Wrexham, does not receive customers at the house, and regularly takes jobs in Wrexham, Chester and Flintshire. The public profile hides the street address, lists those three areas, uses Heating contractor as a category, and names boiler service and repair as services. The website contact page uses the same business name and phone number.</p>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="rank-h">
  <div class="wrap">
    <span class="kicker">What this does and does not do</span>
    <h2 id="rank-h">Service areas help relevance. They do not buy a ranking.</h2>
    <p>Clear service areas help Google understand where you work and help customers see whether you cover their town. Google still weighs distance from the searcher, so a profile in one town will not automatically appear first in every listed area. MapGraft does not promise a Map Pack position.</p>
    <p>If your business is missing from Maps altogether, use the <a href="/why-is-my-business-not-showing-on-google-maps/">not showing on Google Maps</a> checklist. If the address, phone or name differs across sites, fix <a href="/nap-consistency-for-trades/">NAP consistency</a> as well.</p>
  </div>
</section>
{faq_html("Service areas: questions", sa_faqs)}
{related([
    ("/nap-consistency-for-trades/", "NAP consistency for trades", "Keep name, address and phone matching everywhere."),
    ("/gbp-health-check/", "GBP health check", "Tick whether service areas and other basics are set."),
    ("/google-business-profile-optimisation-uk/", "GBP optimisation UK", "The wider profile checklist."),
    ("/local-seo-for-roofers/", "Local SEO for roofers", "Coverage area matters when customers want someone local."),
    ("/local-seo-for-builders/", "Local SEO for builders", "Project work still depends on a clear local footprint."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for the new guides and tools."),
])}
{CTA}"""

write(
    "google-business-profile-service-areas/index.html",
    page_html(
        "google-business-profile-service-areas/",
        "Google Business Profile Service Areas for UK Trades | MapGraft",
        "How UK trades should set Google Business Profile service areas: service-area vs shopfront, hiding a home address, and listing towns you actually cover.",
        "https://mapgraft.co.uk/google-business-profile-service-areas/",
        "guides",
        [
            '<a href="/">Home</a>',
            '<a href="/local-seo-guides/">Local SEO guides</a>',
            '<span aria-current="page">GBP service areas</span>',
        ],
        sa_body,
        [
            org_block(),
            {
                "@type": "Article",
                "@id": "https://mapgraft.co.uk/google-business-profile-service-areas/#article",
                "headline": "Google Business Profile service areas for UK trades",
                "dateModified": TODAY,
                "inLanguage": "en-GB",
                "author": {"@id": "https://mapgraft.co.uk/#organization"},
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
                "mainEntityOfPage": "https://mapgraft.co.uk/google-business-profile-service-areas/",
            },
            {
                "@type": "HowTo",
                "name": "How to set Google Business Profile service areas for a UK trade",
                "step": [
                    {"@type": "HowToStep", "position": 1, "name": "Decide whether customers visit you"},
                    {"@type": "HowToStep", "position": 2, "name": "Use a real address for verification"},
                    {"@type": "HowToStep", "position": 3, "name": "Hide the address if customers do not visit"},
                    {"@type": "HowToStep", "position": 4, "name": "List towns you actually cover"},
                    {"@type": "HowToStep", "position": 5, "name": "Match the website and van"},
                    {"@type": "HowToStep", "position": 6, "name": "Keep categories and services accurate"},
                ],
            },
            faq_schema("https://mapgraft.co.uk/google-business-profile-service-areas/", sa_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                    ("GBP service areas", "https://mapgraft.co.uk/google-business-profile-service-areas/"),
                ]
            ),
        ],
    ),
)

# --- NAP ---
nap_faqs = [
    (
        "What does NAP mean for local SEO?",
        "NAP stands for name, address and phone number. For local SEO, those details should match across your Google Business Profile, website, invoices and directories so customers and search engines see one business, not several versions.",
    ),
    (
        "Does a small difference in the business name matter?",
        "Use one trading name consistently. Ltd versus Limited, extra keywords stuffed into the name, or an old name on a directory can confuse customers and make listings look like different businesses.",
    ),
    (
        "Should I use a mobile number or a landline?",
        "Use the number customers actually reach, and use that same number on Google, your website and directories. If you change numbers, update every listing rather than leaving the old one live.",
    ),
    (
        "What if I work from home and hide my address on Google?",
        "You can hide the street address on an eligible service-area profile, but the underlying address used for verification should still be real. On your website, use the same business name and phone, and do not publish a different town as if it were a shop.",
    ),
]
nap_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/local-seo-guides/">Local SEO guides</a> <span aria-hidden="true">›</span> <span aria-current="page">NAP consistency</span></nav>
    <span class="kicker">Name, address, phone</span>
    <h1>NAP consistency for UK trades</h1>
    <p>NAP means name, address and phone number. If Google, your website and the directories all show slightly different details, customers hesitate and listings look messy. This guide is a practical tidy-up, not a ranking promise.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#nap-check">Jump to the checklist</a>
      <a class="btn btn-ghost" href="/gbp-health-check/">Open the GBP health check</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-nap">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why it matters</span>
      <h2 id="why-nap">One business, one set of details</h2>
      <p>A customer who finds you on Google Maps may then check your website or a directory before calling. If the phone number is different, or the name has extra keywords on one site and not another, they may think they have the wrong firm.</p>
      <p>Search engines also compare these details. Consistent NAP will not, on its own, put you in the Map Pack. Inconsistent NAP makes every other local SEO job harder.</p>
    </div>
    <div>
      <span class="kicker">Common UK trade slips</span>
      <h2>Where details drift</h2>
      <ul class="ticks">
        <li>Trading name on the van, Ltd name on Google, and a shortened name on Checkatrade.</li>
        <li>Old mobile number still listed on a directory after you changed phones.</li>
        <li>Home address shown on one site and hidden on Google, with a different town written as if it were a shop.</li>
        <li>Website footer missing the phone number that Google shows.</li>
        <li>Two Google profiles for the same sole trader after a rebrand.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="nap-check" aria-labelledby="nap-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Checklist</span><h2 id="nap-h">NAP consistency checklist for trades</h2></div>
    <ol class="checks">
      <li><h3>Pick one public business name</h3><p>Use the name customers know. Do not add town names or services into the Google business name unless that is genuinely part of the registered or trading name.</p></li>
      <li><h3>Pick one main phone number</h3><p>Use the number that is answered during working hours. Put the same number on Google, the website, invoices and directories.</p></li>
      <li><h3>Decide how the address is shown</h3><p>If customers visit, show the address. If you are a service-area business, hide the street address on Google where allowed, and do not invent a shop address elsewhere. See <a href="/google-business-profile-service-areas/">service areas</a>.</p></li>
      <li><h3>Update the website footer and contact page</h3><p>Name, phone and service area on the website should match the Google profile. MapGraft's own contact page uses email and the Jobber request form rather than a made-up street address.</p></li>
      <li><h3>Check directories you actually use</h3><p>Look at Checkatrade, Yell, Facebook and any trade body listing. Correct old numbers and old names. You do not need to be on every directory.</p></li>
      <li><h3>Close or merge duplicate profiles</h3><p>If an old Google profile still appears, work through Google's process to claim, merge or remove it rather than leaving two versions live.</p></li>
      <li><h3>Recheck after any change</h3><p>A new phone, rebrand or move is the usual moment details drift. Update Google first, then the website, then directories.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-nap">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-nap">Example of a tidy NAP set</h2><p>This is an example scenario, not a real listing.</p></div>
    <div class="card">
      <h3>[Example] Electrical contractor</h3>
      <p>[Example] Public name: Northline Electrical. Phone: the same mobile on Google, the website and Checkatrade. Google profile: service-area business, street address hidden, covering nearby towns. Website: same name and phone, no second trading name in the footer. Directory listing: old landline removed after the number changed.</p>
    </div>
  </div>
</section>
{faq_html("NAP consistency: questions", nap_faqs)}
{related([
    ("/google-business-profile-service-areas/", "GBP service areas", "How to show coverage without a fake shopfront."),
    ("/gbp-health-check/", "GBP health check", "Includes a NAP consistency tick."),
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Maps?", "Troubleshooting if the profile is missing."),
    ("/checkatrade-alternatives/", "Checkatrade alternatives", "Directories compared with your own Google profile."),
    ("/local-seo-for-security-installers/", "Local SEO for security installers", "Trade landing page with a Map Pack checklist."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write(
    "nap-consistency-for-trades/index.html",
    page_html(
        "nap-consistency-for-trades/",
        "NAP Consistency for UK Trades — Name, Address, Phone | MapGraft",
        "NAP consistency guide for UK trades: keep your business name, address and phone matching on Google, your website and directories. Practical checklist included.",
        "https://mapgraft.co.uk/nap-consistency-for-trades/",
        "guides",
        [
            '<a href="/">Home</a>',
            '<a href="/local-seo-guides/">Local SEO guides</a>',
            '<span aria-current="page">NAP consistency</span>',
        ],
        nap_body,
        [
            org_block(),
            {
                "@type": "Article",
                "@id": "https://mapgraft.co.uk/nap-consistency-for-trades/#article",
                "headline": "NAP consistency for UK trades",
                "dateModified": TODAY,
                "inLanguage": "en-GB",
                "author": {"@id": "https://mapgraft.co.uk/#organization"},
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
                "mainEntityOfPage": "https://mapgraft.co.uk/nap-consistency-for-trades/",
            },
            faq_schema("https://mapgraft.co.uk/nap-consistency-for-trades/", nap_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                    ("NAP consistency", "https://mapgraft.co.uk/nap-consistency-for-trades/"),
                ]
            ),
        ],
    ),
)

# --- Health check tool ---
hc_faqs = [
    (
        "Does the GBP health check log into Google?",
        "No. It is a checklist on this page. You tick what is already true on your own Google Business Profile. Answers stay in the browser and are not sent to MapGraft.",
    ),
    (
        "Is the health check a ranking score?",
        "No. It counts how many checklist items you marked as done. It does not measure Map Pack position, calls or jobs, and it does not predict rankings.",
    ),
    (
        "What should I do with the gaps?",
        "Each unticked item links to a MapGraft guide where that topic is explained. You can fix the gaps yourself, or sign up if you want MapGraft to look after the profile.",
    ),
]
hc_items = [
    ("verified", "The profile is verified", "Unverified profiles do not appear properly in Maps.", "/why-is-my-business-not-showing-on-google-maps/"),
    ("category", "Primary category matches the main trade", "For example Electrician, Plumber or Roofing contractor.", "/google-business-profile-optimisation-uk/"),
    ("services", "Main services are listed in plain English", "Name the jobs you actually want more of.", "/local-seo-for-tradesmen/"),
    ("areas", "Service areas or shop address are accurate", "List towns you cover, or show a staffed address.", "/google-business-profile-service-areas/"),
    ("nap", "Name, phone and address match the website", "Use one public name and one main number.", "/nap-consistency-for-trades/"),
    ("hours", "Hours match when the phone is answered", "Wrong hours send customers to voicemail.", "/google-business-profile-optimisation-uk/"),
    ("photos", "There are recent photos of real work", "Use your own jobs, van and team, not stock photos.", "/google-business-profile-optimisation-uk/"),
    ("reviews", "You ask happy customers for honest reviews", "No incentives, no fake reviews.", "/how-to-get-google-reviews-for-trades/"),
    ("replies", "Reviews get a reply", "Thank people and keep private details out of public replies.", "/how-to-get-google-reviews-for-trades/"),
    ("posts", "The profile has a recent post", "A short update about seasonal work is enough to start.", "/google-maps-ranking-service/"),
]
hc_checks = "\n".join(
    f'''      <label class="check-row"><input type="checkbox" name="{key}" value="1"> <span><strong>{title}</strong><small>{hint} <a href="{href}">Read more</a></small></span></label>'''
    for key, title, hint, href in hc_items
)
hc_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/local-seo-guides/">Local SEO guides</a> <span aria-hidden="true">›</span> <span aria-current="page">GBP health check</span></nav>
    <span class="kicker">Free tool · stays in your browser</span>
    <h1>Google Business Profile health check for trades</h1>
    <p>Tick what is already true on your profile. You get a count of completed basics and a list of gaps. This is not a ranking score, and nothing is sent to MapGraft.</p>
  </div>
</section>
<section aria-labelledby="tool-h">
  <div class="wrap">
    <div class="tool-panel" data-health-check>
      <h2 id="tool-h">Tick the items that are already done</h2>
      <p class="note">Work through this on your phone while Google Business Profile is open. Leave an item unticked if you are not sure.</p>
      <form class="check-form" data-health-form>
{hc_checks}
        <div class="actions">
          <button class="btn btn-primary" type="submit">See the gaps</button>
          <button class="btn btn-ghost" type="reset">Clear ticks</button>
        </div>
      </form>
      <div class="tool-result" data-health-result hidden aria-live="polite"></div>
      <noscript><p>This checklist needs JavaScript to count the ticks. You can still read every item and the linked guides.</p></noscript>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="how-hc">
  <div class="wrap">
    <h2 id="how-hc">How to use the result</h2>
    <p>Start with verification, category, services, service areas and NAP. Those decide whether Google and customers can tell what you do and where you work. Reviews, replies, photos and posts come next. If you want this looked after, <a href="/signup.html">sign up</a> or <a href="/contact.html">send an enquiry</a>.</p>
  </div>
</section>
{faq_html("GBP health check: questions", hc_faqs)}
{related([
    ("/google-review-request-templates/", "Review request templates", "Draft a short message after a job."),
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask and how to reply."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Service-area setup for travelling trades."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Name, address and phone checklist."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write(
    "gbp-health-check/index.html",
    page_html(
        "gbp-health-check/",
        "Google Business Profile Health Check for UK Trades | MapGraft",
        "Free Google Business Profile health check for UK trades. Tick the basics, see the gaps, and follow the matching guides. Not a ranking score. Answers stay in your browser.",
        "https://mapgraft.co.uk/gbp-health-check/",
        "guides",
        [
            '<a href="/">Home</a>',
            '<a href="/local-seo-guides/">Local SEO guides</a>',
            '<span aria-current="page">GBP health check</span>',
        ],
        hc_body,
        [
            org_block(),
            {
                "@type": "WebApplication",
                "@id": "https://mapgraft.co.uk/gbp-health-check/#app",
                "name": "Google Business Profile health check for UK trades",
                "url": "https://mapgraft.co.uk/gbp-health-check/",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Any",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
                "description": "Browser checklist for UK trades to review Google Business Profile basics. Not a ranking score.",
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
            },
            faq_schema("https://mapgraft.co.uk/gbp-health-check/", hc_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                    ("GBP health check", "https://mapgraft.co.uk/gbp-health-check/"),
                ]
            ),
        ],
    ),
)

# --- Review templates tool ---
rt_faqs = [
    (
        "Are these review request templates real customer messages?",
        "No. They are example templates generated from the trade, town and job you type. Edit them so they sound like you before sending.",
    ),
    (
        "Can I paste the Google review link into the template?",
        "Yes. Copy the review link from Google Business Profile and replace the placeholder in the message.",
    ),
    (
        "Do the templates offer a reward for a review?",
        "No. The examples ask for an honest review and make clear the customer can decline. Google does not allow incentives for reviews.",
    ),
]
rt_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/local-seo-guides/">Local SEO guides</a> <span aria-hidden="true">›</span> <span aria-current="page">Review request templates</span></nav>
    <span class="kicker">Free tool · example wording</span>
    <h1>Google review request templates for trades</h1>
    <p>Fill in your trade, town and the job. The page drafts example SMS, WhatsApp and email wording you can copy. The messages are labelled as examples. Nothing is sent from this page.</p>
  </div>
</section>
<section aria-labelledby="tmpl-h">
  <div class="wrap">
    <div class="tool-panel" data-review-templates>
      <h2 id="tmpl-h">Build an example request</h2>
      <form class="tool-form" data-review-form>
        <div class="field"><label for="rt-trade">Trade</label><input id="rt-trade" name="trade" required maxlength="60" placeholder="electrician"></div>
        <div class="field"><label for="rt-town">Town or area</label><input id="rt-town" name="town" required maxlength="60" placeholder="Wrexham"></div>
        <div class="field"><label for="rt-job">Job</label><input id="rt-job" name="job" required maxlength="80" placeholder="consumer unit replacement"></div>
        <div class="field"><label for="rt-name">Customer first name <span class="note">(optional)</span></label><input id="rt-name" name="customer" maxlength="40" placeholder="Sam"></div>
        <div class="actions"><button class="btn btn-primary" type="submit">Create example messages</button></div>
      </form>
      <div class="tool-result" data-review-result hidden aria-live="polite"></div>
      <noscript>
        <p>[Example] Hi, thanks again for having us out for the [job] in [town]. If you have a minute, an honest Google review helps other local customers: [your review link]. No problem if you would rather not.</p>
      </noscript>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="use-h">
  <div class="wrap">
    <h2 id="use-h">How to use the drafts</h2>
    <ol class="checks">
      <li><h3>Replace the review link</h3><p>Copy the short review link from Google Business Profile and paste it over [your review link].</p></li>
      <li><h3>Edit until it sounds like you</h3><p>Change any phrase that you would not say on the phone.</p></li>
      <li><h3>Send after the job, not before</h3><p>Wait until the work is finished and the customer has confirmed they are happy.</p></li>
      <li><h3>Do not script the stars</h3><p>Ask for an honest review. Do not ask for five stars or offer a discount.</p></li>
    </ol>
    <p>For the full routine, read <a href="/how-to-get-google-reviews-for-trades/">how to get Google reviews for trades</a>.</p>
  </div>
</section>
{faq_html("Review request templates: questions", rt_faqs)}
{related([
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask, what not to do, and how to reply."),
    ("/gbp-health-check/", "GBP health check", "See whether review asking and replies are in place."),
    ("/local-seo-for-ev-solar-installers/", "Local SEO for EV and solar", "Trade landing page for renewable installers."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/signup.html", "Sign up", "MapGraft plan sign-up uses the existing lead form."),
    ("/contact.html", "Contact", "Send an enquiry through Jobber."),
])}
{CTA}"""

write(
    "google-review-request-templates/index.html",
    page_html(
        "google-review-request-templates/",
        "Google Review Request Templates for UK Trades | MapGraft",
        "Free Google review request templates for UK trades. Enter your trade, town and job to draft example SMS, WhatsApp and email wording. Labelled examples, no fake reviews.",
        "https://mapgraft.co.uk/google-review-request-templates/",
        "guides",
        [
            '<a href="/">Home</a>',
            '<a href="/local-seo-guides/">Local SEO guides</a>',
            '<span aria-current="page">Review request templates</span>',
        ],
        rt_body,
        [
            org_block(),
            {
                "@type": "WebApplication",
                "@id": "https://mapgraft.co.uk/google-review-request-templates/#app",
                "name": "Google review request templates for UK trades",
                "url": "https://mapgraft.co.uk/google-review-request-templates/",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Any",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
            },
            faq_schema("https://mapgraft.co.uk/google-review-request-templates/", rt_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                    ("Review request templates", "https://mapgraft.co.uk/google-review-request-templates/"),
                ]
            ),
        ],
    ),
)

# --- Contact ---
ct_faqs = [
    (
        "How do I send an enquiry to MapGraft?",
        "Use the Jobber request form linked from this page, or email hello@mapgraft.co.uk. The Jobber form is the same enquiry form used for Stewart's electrical work requests.",
    ),
    (
        "Is the contact form the same as MapGraft sign-up?",
        "No. Sign-up for a MapGraft plan uses the 3-step form on the sign-up page, which sends details to the MapGraft leads service. General enquiries go through the Jobber request form or email.",
    ),
    (
        "Do you publish a street address or phone number on this page?",
        "No. MapGraft is run from North Wales and uses email plus the Jobber request form for enquiries. This page does not invent a shop address or phone number.",
    ),
]
ct_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Contact</span></nav>
    <span class="kicker">Enquiries</span>
    <h1>Contact MapGraft</h1>
    <p>For a general enquiry, use the Jobber request form. For a MapGraft plan, use the sign-up form. You can also email hello@mapgraft.co.uk.</p>
  </div>
</section>
<section aria-labelledby="enq-h">
  <div class="wrap grid grid-2">
    <div class="card">
      <h2 id="enq-h">Send an enquiry</h2>
      <p>The enquiry form is hosted by Jobber. It opens in a new tab. Use it for questions about MapGraft, a profile audit, or whether the service fits your trade.</p>
      <div class="actions">
        <a class="btn btn-primary" href="{JOBBER}" rel="noopener noreferrer">Open the Jobber request form</a>
      </div>
      <p class="note" style="margin-top:1rem">If the Jobber form does not load, email <a href="mailto:hello@mapgraft.co.uk">hello@mapgraft.co.uk</a> with your trade, town and what you need.</p>
    </div>
    <div class="card">
      <h2>Sign up for a plan</h2>
      <p>Plan sign-up stays on MapGraft. The 3-step form sends your plan, business, town and email to the existing MapGraft leads service.</p>
      <div class="actions">
        <a class="btn btn-ghost" href="/signup.html">Go to sign up</a>
        <a class="btn btn-ghost" href="/pricing.html">See prices</a>
      </div>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="what-h">
  <div class="wrap">
    <h2 id="what-h">What to include</h2>
    <ul class="ticks">
      <li>Your trade and the towns you cover</li>
      <li>Whether you already have a Google Business Profile</li>
      <li>The jobs you want more of</li>
      <li>The best email address for a reply</li>
    </ul>
    <p>MapGraft does not guarantee rankings, calls or jobs. Read the <a href="/privacy.html">privacy notice</a> for how enquiry details are handled.</p>
  </div>
</section>
{faq_html("Contact: questions", ct_faqs)}
{related([
    ("/signup.html", "Sign up", "3-step MapGraft plan sign-up."),
    ("/pricing.html", "Pricing", "Standard, Pro and Multi-Van plans."),
    ("/how-it-works.html", "How it works", "Set-up, monthly routine and review handling."),
    ("/local-seo-guides/", "Local SEO guides", "Guides and tools for UK trades."),
    ("/gbp-health-check/", "GBP health check", "Check the profile basics yourself first."),
    ("/", "Home", "MapGraft overview."),
])}"""

write(
    "contact.html",
    page_html(
        "contact.html",
        "Contact MapGraft — Enquiry Form for UK Trades",
        "Contact MapGraft with a general enquiry through the Jobber request form, or email hello@mapgraft.co.uk. Plan sign-up stays on the MapGraft sign-up page.",
        "https://mapgraft.co.uk/contact.html",
        "contact",
        ['<a href="/">Home</a>', '<span aria-current="page">Contact</span>'],
        ct_body,
        [
            org_block(),
            {
                "@type": "ContactPage",
                "@id": "https://mapgraft.co.uk/contact.html#webpage",
                "url": "https://mapgraft.co.uk/contact.html",
                "name": "Contact MapGraft",
                "description": "Enquiry page linking to the Jobber request form and MapGraft email.",
                "isPartOf": {"@id": "https://mapgraft.co.uk/#website"},
                "about": {"@id": "https://mapgraft.co.uk/#organization"},
                "inLanguage": "en-GB",
            },
            {
                "@type": "WebSite",
                "@id": "https://mapgraft.co.uk/#website",
                "url": "https://mapgraft.co.uk/",
                "name": "MapGraft",
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
            },
            faq_schema("https://mapgraft.co.uk/contact.html", ct_faqs),
            crumbs_schema(
                [
                    ("Home", "https://mapgraft.co.uk/"),
                    ("Contact", "https://mapgraft.co.uk/contact.html"),
                ]
            ),
        ],
    ),
)

print("all generated")


