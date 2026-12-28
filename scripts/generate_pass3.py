#!/usr/bin/env python3
"""Generate pass-3 MapGraft guides and tools."""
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


def page_html(title, description, canonical, crumbs, body, graph):
    ld = {"@context": "https://schema.org", "@graph": graph}
    crumb_html = ' <span aria-hidden="true">›</span> '.join(crumbs)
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


def crumbs(*parts):
    items = ['<a href="/">Home</a>', '<a href="/local-seo-guides/">Local SEO guides</a>']
    items.append(f'<span aria-current="page">{parts[-1]}</span>')
    return items


# ----- Categories guide -----
cat_faqs = [
    ("What is a primary category on Google Business Profile?",
     "The primary category is the main label Google uses to understand what the business does. For most trades it should be the core trade, such as Electrician, Plumber or Roofing contractor."),
    ("How many categories should a trade use?",
     "Use one accurate primary category and a small number of secondary categories for work you actually do. Extra categories for jobs you do not offer make the profile less clear."),
    ("Should I put the town name in the business category?",
     "No. Categories describe the type of business. Towns belong in service areas, the website and the profile description, not in a made-up category."),
    ("Do categories guarantee a Map Pack ranking?",
     "No. Categories help relevance. Google still weighs distance and prominence, and MapGraft does not promise a ranking."),
]
cat_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('GBP categories'))}</nav>
    <span class="kicker">Google Business Profile · Categories</span>
    <h1>Google Business Profile categories for UK trades</h1>
    <p>Categories tell Google what kind of business you are. A clear primary category, plus a few honest secondary ones, helps the profile match the searches you want. This guide does not promise a ranking.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-category-picker/">Open the category picker</a>
      <a class="btn btn-ghost" href="#how-to-choose">Jump to how to choose</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-cat">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why categories matter</span>
      <h2 id="why-cat">Primary category first</h2>
      <p>When someone searches for a plumber or electrician nearby, Google looks at whether the profile is relevant. The primary category is the strongest category signal on the profile. If it is vague, such as a generic contractor label when you are a heating engineer, the profile is harder to match to the right searches.</p>
      <p>Secondary categories can cover related work you genuinely offer, such as a plumber who also installs boilers. They should not be used to chase every possible search.</p>
    </div>
    <div>
      <span class="kicker">Common mistakes</span>
      <h2>What to avoid</h2>
      <ul class="ticks">
        <li>Choosing a category for work you do not do.</li>
        <li>Using a shop or supplier category when you are an installer who visits customers.</li>
        <li>Adding many loosely related categories and hoping one of them ranks.</li>
        <li>Changing the primary category every few weeks without a real change in the business.</li>
        <li>Putting keywords or town names into the business name to make up for a weak category.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="how-to-choose" aria-labelledby="choose-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">How to choose</span><h2 id="choose-h">A simple category routine</h2></div>
    <ol class="checks">
      <li><h3>Write down the jobs you want more of</h3><p>Start with the work that pays the bills, not every job you have ever done.</p></li>
      <li><h3>Pick the closest primary category</h3><p>Use the Google category that matches the main trade. Electrician, Plumber, Roofing contractor, General contractor and similar labels are typical starting points.</p></li>
      <li><h3>Add only genuine secondary categories</h3><p>Add a secondary category if you regularly do that work and can show it in services and photos.</p></li>
      <li><h3>Match services to the categories</h3><p>If the category says roofing, the services list should name repairs, re-roofs or the materials you actually work with.</p></li>
      <li><h3>Check the live category names in Google</h3><p>Google's category list changes. Search the category field in Google Business Profile and pick the current official name rather than typing a homemade label.</p></li>
      <li><h3>Leave it unless the business changes</h3><p>Review categories when you add or drop a major service, not as a weekly ranking tactic.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-cat">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-cat">Example category sets</h2><p>These are example scenarios, not real MapGraft clients. Always confirm the current category names in Google Business Profile.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Domestic electrician</h3><p>[Example] Primary: Electrician. Secondary, if the work is genuine: EV charging station contractor. Services list EICR, consumer units and charger installs. No plumbing categories.</p></div>
      <div class="card"><h3>[Example] Heating engineer</h3><p>[Example] Primary: Heating contractor or Plumber, depending on the main work. Secondary only for boiler installation or repair if that is a regular job. Gas Safe mentioned in the description only if the registration is held.</p></div>
    </div>
  </div>
</section>
{faq_html("GBP categories: questions", cat_faqs)}
{related([
    ("/gbp-category-picker/", "Category picker", "Choose a trade and see suggested categories."),
    ("/google-business-profile-photos-and-posts/", "Photos and posts", "Show the work those categories describe."),
    ("/gbp-health-check/", "GBP health check", "Tick whether the primary category is already right."),
    ("/local-seo-for-electricians/", "Local SEO for electricians", "Trade landing page with category notes."),
    ("/local-seo-for-plumbers/", "Local SEO for plumbers", "Trade landing page for plumbing and heating."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write("google-business-profile-categories-for-trades/index.html", page_html(
    "Google Business Profile Categories for UK Trades | MapGraft",
    "How UK trades should choose Google Business Profile categories: primary category, honest secondary categories, and mistakes to avoid. Includes a category picker.",
    "https://mapgraft.co.uk/google-business-profile-categories-for-trades/",
    crumbs("GBP categories"),
    cat_body,
    [
        org_block(),
        {"@type": "Article", "@id": "https://mapgraft.co.uk/google-business-profile-categories-for-trades/#article",
         "headline": "Google Business Profile categories for UK trades", "dateModified": TODAY, "inLanguage": "en-GB",
         "author": {"@id": "https://mapgraft.co.uk/#organization"}, "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
         "mainEntityOfPage": "https://mapgraft.co.uk/google-business-profile-categories-for-trades/"},
        {"@type": "HowTo", "name": "How to choose Google Business Profile categories for a UK trade",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Write down the jobs you want more of"},
             {"@type": "HowToStep", "position": 2, "name": "Pick the closest primary category"},
             {"@type": "HowToStep", "position": 3, "name": "Add only genuine secondary categories"},
             {"@type": "HowToStep", "position": 4, "name": "Match services to the categories"},
             {"@type": "HowToStep", "position": 5, "name": "Check the live category names in Google"},
             {"@type": "HowToStep", "position": 6, "name": "Leave it unless the business changes"},
         ]},
        faq_schema("https://mapgraft.co.uk/google-business-profile-categories-for-trades/", cat_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("GBP categories", "https://mapgraft.co.uk/google-business-profile-categories-for-trades/"),
        ]),
    ],
))

# ----- Photos and posts -----
pp_faqs = [
    ("What photos should a trade put on Google Business Profile?",
     "Use real photos of finished work, the van, tools in use and the team if they agree. Avoid stock photos, blurry shots and images that show a customer's house number or private details."),
    ("How often should a trade post on Google Business Profile?",
     "A short, useful post when there is something genuine to say is enough: seasonal work, a type of job you want more of, or a change in hours. Empty or repeated posts do not help customers."),
    ("Can I use customer photos without permission?",
     "Ask first, and do not publish photos that identify a customer's home or belongings without their OK. MapGraft does not invent job photos or reviews."),
    ("Do posts guarantee more calls?",
     "No. Posts help customers see that the profile is active and what work you do. MapGraft does not promise calls, jobs or rankings."),
]
pp_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('Photos and posts'))}</nav>
    <span class="kicker">Google Business Profile · Photos and posts</span>
    <h1>Google Business Profile photos and posts for trades</h1>
    <p>Photos show the standard of the work. Posts tell nearby customers what you are doing now. Both should be real, current and easy to understand on a phone.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-post-drafts/">Draft an example post</a>
      <a class="btn btn-ghost" href="#photo-list">Jump to the photo list</a>
    </div>
  </div>
</section>
<section id="photo-list" aria-labelledby="photo-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Photos</span>
      <h2 id="photo-h">What to photograph</h2>
      <ul class="ticks">
        <li>Finished jobs that match the services you want more of.</li>
        <li>Before and after shots where the change is obvious and the customer has agreed.</li>
        <li>The van, signwriting and tidy work area.</li>
        <li>Close-ups of neat work: a consumer unit, lead flashing, a boiler flue, a camera install.</li>
        <li>A clear logo or profile photo that matches the van and website.</li>
      </ul>
    </div>
    <div>
      <span class="kicker">Photo rules</span>
      <h2>Keep photos honest</h2>
      <ul class="ticks">
        <li>Use your own work, not stock images of other firms' jobs.</li>
        <li>Do not add fake review screenshots or invented awards.</li>
        <li>Avoid house numbers, faces of customers, and paperwork with personal details.</li>
        <li>Replace photos that are years out of date if the work or van has changed.</li>
        <li>Use well-lit, in-focus shots. A phone photo is fine if it is clear.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="post-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Posts</span><h2 id="post-h">What a useful trade post looks like</h2></div>
    <ol class="checks">
      <li><h3>Name the job or season</h3><p>Say what the post is about: boiler servicing, storm repairs, EV chargers, alarm upgrades.</p></li>
      <li><h3>Say where you work</h3><p>Mention the towns or area you cover, matching the service areas on the profile.</p></li>
      <li><h3>Give one next step</h3><p>Ask people to call, message or use the profile contact options. Do not invent a phone number on this website.</p></li>
      <li><h3>Keep it short</h3><p>A few plain sentences are easier to read on a phone than a long advert.</p></li>
      <li><h3>Add a real photo when you have one</h3><p>A photo of recent work makes the post more useful than text alone.</p></li>
      <li><h3>Do not stuff keywords</h3><p>Write as you would speak to a customer. Repeating "best electrician near me" looks spammy.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-post">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled examples</span><h2 id="ex-post">Example posts</h2><p>These are example scenarios, not posts from real clients. Use the <a href="/gbp-post-drafts/">post draft tool</a> to fill in your own trade and town.</p></div>
    <div class="grid grid-2">
      <div class="card"><h3>[Example] Roofer, autumn</h3><p>[Example] Storm season is starting. We are booking roof repairs and slipped-tile jobs around Wrexham and nearby. If water is coming in, send a photo of the damage and we will tell you the next step.</p></div>
      <div class="card"><h3>[Example] Electrician, spring</h3><p>[Example] Planning an EV charger or extra outdoor sockets this spring? We cover Chester and nearby for domestic electrical work. Message through this profile with the job and your town.</p></div>
    </div>
  </div>
</section>
{faq_html("Photos and posts: questions", pp_faqs)}
{related([
    ("/gbp-post-drafts/", "Post draft tool", "Draft a labelled example post from trade, town and topic."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Match photos and posts to the work you claim."),
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "Ask for honest reviews after the job."),
    ("/gbp-health-check/", "GBP health check", "Tick whether photos and a recent post are in place."),
    ("/local-seo-for-roofers/", "Local SEO for roofers", "Seasonal roofing searches and profile basics."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write("google-business-profile-photos-and-posts/index.html", page_html(
    "Google Business Profile Photos and Posts for UK Trades | MapGraft",
    "Practical guide for UK trades on Google Business Profile photos and posts: what to photograph, how to write a useful post, and labelled examples. No fake job photos.",
    "https://mapgraft.co.uk/google-business-profile-photos-and-posts/",
    crumbs("Photos and posts"),
    pp_body,
    [
        org_block(),
        {"@type": "Article", "headline": "Google Business Profile photos and posts for trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
         "mainEntityOfPage": "https://mapgraft.co.uk/google-business-profile-photos-and-posts/"},
        faq_schema("https://mapgraft.co.uk/google-business-profile-photos-and-posts/", pp_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Photos and posts", "https://mapgraft.co.uk/google-business-profile-photos-and-posts/"),
        ]),
    ],
))

# ----- Citations -----
cit_faqs = [
    ("What is a local citation for a trade business?",
     "A citation is a mention of the business name, address or phone number on another website, such as a directory, trade body listing or Bing Places. The details should match the Google profile and website."),
    ("Do I need to be on every UK directory?",
     "No. Keep the listings you already use accurate. A few correct listings are more useful than dozens of stale ones with old phone numbers."),
    ("How is this different from NAP consistency?",
     "NAP consistency is about matching name, address and phone. Citations are the places those details appear. Fix the details first, then tidy the listings."),
    ("Can citations guarantee rankings?",
     "No. Accurate citations help customers and search engines see one consistent business. MapGraft does not promise rankings from directory work."),
]
cit_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('Local citations'))}</nav>
    <span class="kicker">Directories · Citations</span>
    <h1>Local citations and directory consistency for UK trades</h1>
    <p>Citations are the other places your business details appear: directories, trade bodies, Bing Places and similar listings. This guide is about tidying those listings, not buying a pile of new ones.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#cite-check">Jump to the tidy-up list</a>
      <a class="btn btn-ghost" href="/nap-consistency-for-trades/">Read the NAP guide</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-cit">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why tidy listings</span>
      <h2 id="why-cit">Customers check more than Google</h2>
      <p>A customer may find you on Google Maps, then look at Checkatrade, a trade-body register, Facebook or Bing. If the phone number or trading name is different, they may think they have the wrong firm.</p>
      <p>Start with <a href="/nap-consistency-for-trades/">NAP consistency</a>: one public name, one main phone, and an honest address or service area. Then update the listings that already exist.</p>
    </div>
    <div>
      <span class="kicker">Where trades usually appear</span>
      <h2>Listings worth checking</h2>
      <ul class="ticks">
        <li>Google Business Profile</li>
        <li>Your own website footer and contact page</li>
        <li>Bing Places, if you have claimed a listing</li>
        <li>Directories you already pay for or rely on, such as Checkatrade</li>
        <li>Trade-body registers, if you are a member</li>
        <li>Facebook or other social pages that show a phone number</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="cite-check" aria-labelledby="cite-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Tidy-up list</span><h2 id="cite-h">How to clean up trade citations</h2></div>
    <ol class="checks">
      <li><h3>Write the correct details once</h3><p>Public name, main phone, website, and either a visitable address or the towns you cover.</p></li>
      <li><h3>Search the old name and old phone</h3><p>Look for leftover listings from a rebrand or number change.</p></li>
      <li><h3>Update the listings you control</h3><p>Correct Google, the website, Bing Places and any directory login you still have.</p></li>
      <li><h3>Close or correct duplicates</h3><p>Two live listings for the same sole trader confuse customers. Follow each site's process to merge or remove the old one.</p></li>
      <li><h3>Do not invent a shop address</h3><p>If you work from home and hide the street address on Google, do not publish a fake shop address on a directory. See <a href="/google-business-profile-service-areas/">service areas</a>.</p></li>
      <li><h3>Skip bulk citation packages</h3><p>Paying for dozens of low-quality listings often creates more mismatches. Accuracy beats volume.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-cit">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-cit">Example tidy-up</h2><p>This is an example scenario, not a real listing audit.</p></div>
    <div class="card">
      <h3>[Example] Plumbing firm after a phone change</h3>
      <p>[Example] The Google profile and website show the new mobile. Checkatrade and an old Yell listing still show the previous landline. The owner updates Checkatrade, corrects or removes the Yell listing, and checks Bing Places. No new directories are added.</p>
    </div>
  </div>
</section>
{faq_html("Local citations: questions", cit_faqs)}
{related([
    ("/nap-consistency-for-trades/", "NAP consistency", "Match name, address and phone first."),
    ("/bing-places-for-trades/", "Bing Places for trades", "Claim and align a Bing listing."),
    ("/checkatrade-alternatives/", "Checkatrade alternatives", "Directories compared with your own Google profile."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Avoid fake shop addresses."),
    ("/gbp-health-check/", "GBP health check", "Includes a NAP tick."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write("local-citations-for-trades/index.html", page_html(
    "Local Citations and Directory Consistency for UK Trades | MapGraft",
    "How UK trades should tidy local citations and directory listings: match Google, the website, Bing Places and directories without inventing addresses or buying bulk listings.",
    "https://mapgraft.co.uk/local-citations-for-trades/",
    crumbs("Local citations"),
    cit_body,
    [
        org_block(),
        {"@type": "Article", "headline": "Local citations and directory consistency for UK trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
         "mainEntityOfPage": "https://mapgraft.co.uk/local-citations-for-trades/"},
        faq_schema("https://mapgraft.co.uk/local-citations-for-trades/", cit_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Local citations", "https://mapgraft.co.uk/local-citations-for-trades/"),
        ]),
    ],
))

# ----- Bing Places -----
bing_faqs = [
    ("What is Bing Places for a UK trade?",
     "Bing Places is Microsoft's business listing, similar in purpose to a Google Business Profile. It can appear in Bing search and Bing Maps. Claiming it lets you control the name, phone, website and categories shown there."),
    ("Does Bing Places replace Google Business Profile?",
     "No. Most UK trade searches still start on Google. Bing Places is worth keeping accurate because some customers, Windows devices and AI search tools use Bing's index."),
    ("How can a trade business help AI search tools understand it?",
     "Use clear page titles, one H1, plain answers to common questions, consistent business details, and crawlable pages. MapGraft publishes an llms.txt summary for AI crawlers. None of this guarantees a mention in ChatGPT, Perplexity or Bing."),
    ("Should I copy Google reviews onto Bing?",
     "No. Do not invent or copy reviews. Keep each platform's genuine reviews on that platform, and keep the business details matching."),
]
bing_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('Bing Places'))}</nav>
    <span class="kicker">Bing · AI search</span>
    <h1>Bing Places and AI-search readiness for UK trades</h1>
    <p>Google is still the main local search for most trades. Bing Places and AI search tools also read business details and website pages. This guide covers claiming Bing Places and making the website easy for Bing and AI crawlers to understand. It does not promise rankings or AI mentions.</p>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="#bing-setup">Jump to Bing Places setup</a>
      <a class="btn btn-ghost" href="/llms.txt">Read the MapGraft llms.txt summary</a>
    </div>
  </div>
</section>
<section aria-labelledby="why-bing">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Why bother</span>
      <h2 id="why-bing">Bing is another place customers can find you</h2>
      <p>Some people search on Bing, use Bing Maps, or ask an AI tool that draws on Bing's index. If the Bing listing is missing, unclaimed or out of date, those customers see weaker or wrong details.</p>
      <p>The same basics still apply: a clear trade, a real phone number, a website, and towns you actually cover. See <a href="/local-citations-for-trades/">local citations</a> and <a href="/nap-consistency-for-trades/">NAP consistency</a>.</p>
    </div>
    <div>
      <span class="kicker">What this is not</span>
      <h2>No ranking or AI promises</h2>
      <ul class="ticks">
        <li>Claiming Bing Places does not guarantee a Maps or search position.</li>
        <li>An llms.txt file does not force ChatGPT or Perplexity to recommend a business.</li>
        <li>Do not invent reviews, awards or statistics for AI tools to repeat.</li>
        <li>Do not create extra Bing listings for towns where you have no genuine presence.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" id="bing-setup" aria-labelledby="setup-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Bing Places</span><h2 id="setup-h">How to set up Bing Places for a trade</h2></div>
    <ol class="checks">
      <li><h3>Search for the business on Bing Maps</h3><p>See whether a listing already exists before creating another one.</p></li>
      <li><h3>Claim or create the listing</h3><p>Use Bing Places for Business and follow Microsoft's verification steps.</p></li>
      <li><h3>Match the Google details</h3><p>Use the same public name, main phone, website and service area or address rules.</p></li>
      <li><h3>Choose an accurate category</h3><p>Pick the Bing category that matches the main trade. See <a href="/google-business-profile-categories-for-trades/">GBP categories</a> for the same idea on Google.</p></li>
      <li><h3>Add real photos and hours</h3><p>Use the same honest photos and the hours when the phone is answered.</p></li>
      <li><h3>Recheck after any change</h3><p>A new phone, rebrand or website should be updated on Bing as well as Google.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ai-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">AI search</span><h2 id="ai-h">Make trade pages easy to quote accurately</h2></div>
    <ul class="ticks">
      <li>Give each page a unique title, meta description and one H1.</li>
      <li>Answer common questions in plain English, and mark them up with FAQ schema where the questions are on the page.</li>
      <li>Keep business facts consistent: trade, area served, prices if you publish them, and how to enquire.</li>
      <li>Allow reputable crawlers in robots.txt, including Bingbot and AI search bots you are willing to be read by.</li>
      <li>Publish a short llms.txt summary so AI tools can find the main pages without guessing.</li>
      <li>Label examples as examples so a tool is less likely to treat them as real reviews or results.</li>
    </ul>
    <p>MapGraft's own contact path is the <a href="/contact.html">contact page</a>, which links to the Jobber request form. Plan sign-up stays on the MapGraft sign-up page.</p>
  </div>
</section>
<section class="section-alt" aria-labelledby="ex-bing">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-bing">Example Bing listing tidy-up</h2><p>This is an example scenario, not a real Bing audit.</p></div>
    <div class="card">
      <h3>[Example] Security installer</h3>
      <p>[Example] Bing Maps shows an old trading name and a disconnected number. The owner claims the listing, matches the current name and phone from Google, adds the website, and uses a security installer category. No second listing is created for a nearby city.</p>
    </div>
  </div>
</section>
{faq_html("Bing Places and AI search: questions", bing_faqs)}
{related([
    ("/local-citations-for-trades/", "Local citations", "Tidy directories and other listings."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep name, address and phone matching."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Choose an accurate primary category."),
    ("/local-seo-for-security-installers/", "Local SEO for security installers", "Trade landing page."),
    ("/contact.html", "Contact", "Jobber request form and email."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
])}
{CTA}"""

write("bing-places-for-trades/index.html", page_html(
    "Bing Places and AI Search Readiness for UK Trades | MapGraft",
    "How UK trades can claim Bing Places, keep details matching Google, and make trade websites easier for Bing and AI search to read. No ranking or AI-mention promises.",
    "https://mapgraft.co.uk/bing-places-for-trades/",
    crumbs("Bing Places"),
    bing_body,
    [
        org_block(),
        {"@type": "Article", "headline": "Bing Places and AI-search readiness for UK trades", "dateModified": TODAY,
         "inLanguage": "en-GB", "author": {"@id": "https://mapgraft.co.uk/#organization"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
         "mainEntityOfPage": "https://mapgraft.co.uk/bing-places-for-trades/"},
        {"@type": "HowTo", "name": "How to set up Bing Places for a UK trade",
         "step": [
             {"@type": "HowToStep", "position": 1, "name": "Search for the business on Bing Maps"},
             {"@type": "HowToStep", "position": 2, "name": "Claim or create the listing"},
             {"@type": "HowToStep", "position": 3, "name": "Match the Google details"},
             {"@type": "HowToStep", "position": 4, "name": "Choose an accurate category"},
             {"@type": "HowToStep", "position": 5, "name": "Add real photos and hours"},
             {"@type": "HowToStep", "position": 6, "name": "Recheck after any change"},
         ]},
        faq_schema("https://mapgraft.co.uk/bing-places-for-trades/", bing_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Bing Places", "https://mapgraft.co.uk/bing-places-for-trades/"),
        ]),
    ],
))

# ----- Category picker tool -----
pick_faqs = [
    ("Does the category picker log in to Google?",
     "No. It suggests a starting primary category and possible secondary categories from the trade you choose. Confirm the current official names in Google Business Profile."),
    ("Are the suggested categories guaranteed to exist?",
     "Google's category list changes. Treat the suggestions as a starting point and pick the closest live category in the profile."),
    ("Can I use every suggested secondary category?",
     "Only add a secondary category for work you actually do and can show in services and photos."),
]
pick_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('Category picker'))}</nav>
    <span class="kicker">Practical tool · Categories</span>
    <h1>Google Business Profile category picker for trades</h1>
    <p>Choose a trade and, if you want, extra work you genuinely do. The tool suggests a starting primary category and possible secondary categories. Confirm the live names in Google Business Profile. Nothing is sent to a server.</p>
  </div>
</section>
<section aria-labelledby="pick-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="pick-h">Suggest categories</h2>
    <form class="tool-form" data-category-picker>
      <label for="pick-trade">Main trade</label>
      <select id="pick-trade" name="trade" required>
        <option value="">Choose a trade</option>
        <option value="electrician">Electrician</option>
        <option value="plumber">Plumber</option>
        <option value="heating">Heating engineer</option>
        <option value="roofer">Roofer</option>
        <option value="builder">Builder</option>
        <option value="security">Security installer</option>
        <option value="ev">EV charger installer</option>
        <option value="solar">Solar installer</option>
      </select>
      <fieldset>
        <legend>Extra work you genuinely do (optional)</legend>
        <label class="check-row"><input type="checkbox" name="extra" value="ev"> EV charger installs</label>
        <label class="check-row"><input type="checkbox" name="extra" value="solar"> Solar or battery work</label>
        <label class="check-row"><input type="checkbox" name="extra" value="alarms"> Alarms or CCTV</label>
        <label class="check-row"><input type="checkbox" name="extra" value="boilers"> Boiler installs or repairs</label>
        <label class="check-row"><input type="checkbox" name="extra" value="bathrooms"> Bathroom fitting</label>
        <label class="check-row"><input type="checkbox" name="extra" value="extensions"> Extensions or renovations</label>
      </fieldset>
      <div class="actions">
        <button class="btn btn-primary" type="submit">Suggest categories</button>
        <button class="btn btn-ghost" type="reset">Reset</button>
      </div>
    </form>
    <div class="tool-result" data-category-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <p class="form-note">These are suggestions, not official Google category IDs. Read <a href="/google-business-profile-categories-for-trades/">GBP categories for trades</a> before changing a live profile.</p>
  </div>
</section>
{faq_html("Category picker: questions", pick_faqs)}
{related([
    ("/google-business-profile-categories-for-trades/", "GBP categories guide", "How to choose primary and secondary categories."),
    ("/gbp-health-check/", "GBP health check", "Tick whether the primary category is already right."),
    ("/gbp-post-drafts/", "Post draft tool", "Draft a post that matches the work you claim."),
    ("/local-seo-for-ev-solar-installers/", "Local SEO for EV and solar", "Trade landing page for charger and solar work."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write("gbp-category-picker/index.html", page_html(
    "Google Business Profile Category Picker for UK Trades | MapGraft",
    "Free category picker for UK trades: choose a trade and extra work, then see suggested Google Business Profile primary and secondary categories. Confirm live names in Google.",
    "https://mapgraft.co.uk/gbp-category-picker/",
    crumbs("Category picker"),
    pick_body,
    [
        org_block(),
        {"@type": "WebApplication", "name": "Google Business Profile category picker for trades",
         "url": "https://mapgraft.co.uk/gbp-category-picker/", "applicationCategory": "BusinessApplication",
         "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}},
        faq_schema("https://mapgraft.co.uk/gbp-category-picker/", pick_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Category picker", "https://mapgraft.co.uk/gbp-category-picker/"),
        ]),
    ],
))

# ----- Post drafts tool -----
post_faqs = [
    ("Are the generated posts real job updates?",
     "No. They are labelled example drafts. Replace the wording with a real job, town and next step before you publish anything."),
    ("Does the tool post to Google?",
     "No. It only drafts text in the browser. You copy it and publish it yourself if it is accurate."),
    ("Can I include a phone number?",
     "Only use a number you actually answer. This tool does not invent a phone number."),
]
post_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{' <span aria-hidden="true">›</span> '.join(crumbs('Post drafts'))}</nav>
    <span class="kicker">Practical tool · Posts</span>
    <h1>Google Business Profile post drafts for trades</h1>
    <p>Fill in the trade, town and topic. The tool drafts a short example post you can edit. Every draft is labelled as an example until you replace it with real details. Nothing is posted to Google from this page.</p>
  </div>
</section>
<section aria-labelledby="draft-h">
  <div class="wrap" style="max-width:860px">
    <h2 id="draft-h">Draft an example post</h2>
    <form class="tool-form" data-post-drafts>
      <label for="post-trade">Trade</label>
      <input id="post-trade" name="trade" type="text" maxlength="40" autocomplete="organization-title" placeholder="electrician" required>
      <label for="post-town">Town or area</label>
      <input id="post-town" name="town" type="text" maxlength="60" autocomplete="address-level2" placeholder="Chester" required>
      <label for="post-topic">Topic</label>
      <select id="post-topic" name="topic" required>
        <option value="">Choose a topic</option>
        <option value="seasonal">Seasonal work</option>
        <option value="job">A type of job you want more of</option>
        <option value="hours">Hours or booking update</option>
        <option value="area">Area you cover</option>
      </select>
      <label for="post-job">Job or detail (optional)</label>
      <input id="post-job" name="job" type="text" maxlength="80" placeholder="EV charger installs">
      <div class="actions">
        <button class="btn btn-primary" type="submit">Draft example post</button>
        <button class="btn btn-ghost" type="reset">Reset</button>
      </div>
    </form>
    <div class="tool-result" data-post-result hidden tabindex="-1" role="status" aria-live="polite"></div>
    <p class="form-note">Drafts are examples. Do not publish invented jobs, reviews or offers. See <a href="/google-business-profile-photos-and-posts/">photos and posts</a>.</p>
  </div>
</section>
{faq_html("Post drafts: questions", post_faqs)}
{related([
    ("/google-business-profile-photos-and-posts/", "Photos and posts guide", "What to photograph and how to write a useful post."),
    ("/google-review-request-templates/", "Review request templates", "Ask for honest reviews after the job."),
    ("/gbp-category-picker/", "Category picker", "Match the post to the work you claim."),
    ("/local-seo-for-builders/", "Local SEO for builders", "Trade landing page for builders."),
    ("/local-seo-guides/", "All local SEO guides", "Hub for guides and tools."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{CTA}"""

write("gbp-post-drafts/index.html", page_html(
    "Google Business Profile Post Drafts for UK Trades | MapGraft",
    "Draft labelled example Google Business Profile posts for UK trades from trade, town and topic. Copy and edit before publishing. Nothing is posted to Google from this page.",
    "https://mapgraft.co.uk/gbp-post-drafts/",
    crumbs("Post drafts"),
    post_body,
    [
        org_block(),
        {"@type": "WebApplication", "name": "Google Business Profile post drafts for trades",
         "url": "https://mapgraft.co.uk/gbp-post-drafts/", "applicationCategory": "BusinessApplication",
         "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
         "publisher": {"@id": "https://mapgraft.co.uk/#organization"}},
        faq_schema("https://mapgraft.co.uk/gbp-post-drafts/", post_faqs),
        crumbs_schema([
            ("Home", "https://mapgraft.co.uk/"),
            ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
            ("Post drafts", "https://mapgraft.co.uk/gbp-post-drafts/"),
        ]),
    ],
))

print("tools done")


