#!/usr/bin/env python3
"""Pass 10: guide path, AI search guide, Christmas and New Year guide."""
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_pass9 as g

ROOT = Path("/workspace")
TODAY = "2026-12-29"
JOBBER = g.JOBBER

AI_URL = "https://mapgraft.co.uk/ai-search-for-local-trades/"
SEASON_URL = "https://mapgraft.co.uk/christmas-new-year-google-business-profile/"

FOOTER_GUIDES = """        <h2>Guides and tools</h2>
        <ul>
          <li><a href="/local-seo-guides/">All local SEO guides</a></li>
          <li><a href="/local-seo-guides/#start">Start here</a></li>
          <li><a href="/gbp-health-check/">GBP health check</a></li>
          <li><a href="/how-to-get-google-reviews-for-trades/">Google reviews</a></li>
          <li><a href="/google-business-profile-hours/">GBP hours</a></li>
          <li><a href="/christmas-new-year-google-business-profile/">Christmas and New Year</a></li>
          <li><a href="/ai-search-for-local-trades/">AI search for trades</a></li>
          <li><a href="/why-is-my-business-not-showing-on-google-maps/">Not showing on Maps</a></li>
        </ul>"""


def card(href, title, blurb):
    return f'      <div class="card"><h3><a href="{href}">{title}</a></h3><p>{blurb}</p></div>'


def cards(items):
    return "\n".join(card(*item) for item in items)


START = [
    ("/gbp-health-check/", "GBP health check", "Tick the profile basics and see the gaps. Not a ranking score."),
    ("/google-business-profile-verification/", "GBP verification", "Verify with the method Google offers. Do not create a second profile."),
    ("/google-business-profile-business-name/", "Business name", "Use the real trading name. Keep towns and keywords out of the name."),
    ("/google-business-profile-categories-for-trades/", "GBP categories", "Pick a primary category that matches the main trade."),
    ("/gbp-category-picker/", "Category picker", "See suggested categories for the trade and extra work you do."),
    ("/google-business-profile-hours/", "GBP hours", "Publish the hours the phone is answered."),
    ("/google-business-profile-website-and-phone/", "Website and phone", "Use the business website and a number the business controls."),
    ("/google-business-profile-service-areas/", "GBP service areas", "Service-area businesses, hidden addresses and towns you cover."),
    ("/google-business-profile-owners-and-managers/", "Owners and managers", "Invite help without sharing the Google password."),
]
BUILD = [
    ("/google-business-profile-services/", "GBP services", "List the jobs customers can ask for. Distinct from categories."),
    ("/gbp-service-list/", "Service list", "Tick jobs and copy a labelled example service list."),
    ("/google-business-profile-description/", "GBP description", "Write the From the business text within 750 characters."),
    ("/gbp-description-drafts/", "Description drafts", "Draft a labelled example and count the characters."),
    ("/google-business-profile-photos-and-posts/", "Photos and posts", "Show real work and write a short, useful update."),
    ("/gbp-post-drafts/", "Post drafts", "Draft a labelled example post from trade, town and topic."),
    ("/christmas-new-year-google-business-profile/", "Christmas and New Year", "Set holiday hours, a short closure, and a post only if the facts changed."),
]
REVIEWS = [
    ("/how-to-get-google-reviews-for-trades/", "How to get Google reviews", "When to ask, and what Google does not allow."),
    ("/google-review-link-and-qr-code/", "Review link and QR code", "Copy Google's review link or QR code. Do not offer a reward."),
    ("/google-review-request-templates/", "Review request templates", "Draft an example SMS, WhatsApp or email after a job."),
    ("/google-review-replies-for-trades/", "Review replies", "Reply without publishing private details."),
    ("/gbp-review-reply-drafts/", "Review reply drafts", "Draft a labelled example reply."),
]
WEBSITE = [
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep name, address and phone matching everywhere."),
    ("/local-citations-for-trades/", "Local citations", "Tidy directories so name and phone match."),
    ("/local-landing-pages-for-trades/", "Local landing pages", "Add a useful service or town page. Do not clone town pages."),
    ("/local-business-schema-for-trades/", "LocalBusiness schema", "Mark up the business facts already on the website."),
    ("/bing-places-for-trades/", "Bing Places", "Claim Bing Places and keep details aligned with Google."),
    ("/apple-business-connect-for-trades/", "Apple Business Connect", "Claim an Apple Maps place card when customers can visit."),
    ("/ai-search-for-local-trades/", "AI search for trades", "What Google, ChatGPT, Bing and Perplexity publish about eligibility. No mention promise."),
]
PROBLEMS = [
    ("/why-is-my-business-not-showing-on-google-maps/", "Not showing on Google Maps?", "A troubleshooting list if the business is missing from Maps."),
    ("/duplicate-google-business-listings/", "Duplicate Google listings", "Keep one profile per business."),
    ("/gbp-suspension-and-reinstatement/", "GBP suspension", "Appeal a suspended profile without creating a new one."),
    ("/multi-location-google-profiles-for-trades/", "Multi-location profiles", "When a second Google profile is allowed."),
    ("/google-business-profile-questions/", "GBP questions", "What changed after Google discontinued the Q&amp;A API."),
]
ADVANCED = [
    ("/google-business-profile-insights/", "GBP insights", "Read the performance figures Google shows."),
    ("/local-links-for-trades/", "Local links", "Look for honest local links, not bought packages."),
    ("/track-map-pack-rankings-honestly/", "Honest Map Pack checks", "Record what you saw. One search is not a fixed rank."),
    ("/map-pack-rank-log/", "Map Pack rank log", "Keep a notebook of checks you actually ran."),
    ("/local-seo-for-tradesmen/", "Local SEO for tradesmen", "The broader guide, starting with relevance, distance and prominence."),
    ("/google-business-profile-optimisation-uk/", "GBP optimisation UK", "What profile optimisation involves, with a 10-point checklist."),
]


def path_section(section_id, kicker, heading, intro, items, alt=False):
    cls = ' class="section-alt"' if alt else ""
    return f"""<section{cls} id="{section_id}" aria-labelledby="{section_id}-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">{kicker}</span><h2 id="{section_id}-h">{heading}</h2><p>{intro}</p></div>
    <div class="grid grid-3 related">
{cards(items)}
    </div>
  </div>
</section>"""


def rebuild_hub():
    path = ROOT / "local-seo-guides/index.html"
    text = path.read_text()
    desc = "A beginner-to-advanced path for UK trades: set up the Google profile, reviews, website listings, AI search, holiday hours, and the browser tools."
    text = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', text, count=1)
    text = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', text, count=1)
    text = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{desc}">', text, count=1)
    old_faq = '''     "name": "Where should I start with categories, photos or Bing Places?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Use GBP categories for trades, then photos and posts. For listings outside Google, read local citations and Bing Places. The category picker and post draft tools stay in the browser and label every suggestion as a starting point or example."
     }'''
    new_faq = '''     "name": "Where should a UK trade start with these guides?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Start with the health check, verification, business name, categories, hours, website and phone, and service areas. Then add services, the description, photos and posts. Reviews, website listings and AI search come after those basics. None of these pages promise a ranking."
     }'''
    if old_faq not in text:
        raise SystemExit("hub FAQ schema not found")
    text = text.replace(old_faq, new_faq, 1)
    start = text.index('<section class="page-head">')
    end = text.index('<section class="section-alt" aria-labelledby="faq-h">')
    middle = f'''<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Local SEO guides</span></nav>
    <span class="kicker">Practical local SEO for UK trades</span>
    <h1>Local SEO guides and tools for UK trades</h1>
    <p>Follow the path in order if the profile is new. Jump to a later step if the basics are already done. None of these pages promise a ranking, a review or an AI mention.</p>
    <nav class="path-nav" aria-label="Guide path">
      <a href="#start">1. Start here</a>
      <a href="#build">2. Build the profile</a>
      <a href="#reviews">3. Reviews</a>
      <a href="#website">4. Website and listings</a>
      <a href="#problems">5. If something is wrong</a>
      <a href="#advanced">6. Later checks</a>
      <a href="#tools">Tools</a>
    </nav>
    <div class="actions" style="margin-top:1.2rem">
      <a class="btn btn-primary" href="/gbp-health-check/">Run the GBP health check</a>
      <a class="btn btn-ghost" href="#start">Follow the path</a>
    </div>
  </div>
</section>
{path_section("start", "Step 1", "Start here", "Get one accurate profile in place before adding extras.", START)}
{path_section("build", "Step 2", "Build the profile", "Add the jobs, description, photos and any real holiday change.", BUILD, True)}
{path_section("reviews", "Step 3", "Reviews", "Ask for honest reviews, then reply without private details or rewards.", REVIEWS)}
{path_section("website", "Step 4", "Website, listings and AI search", "Keep the same facts on the website and other listings. AI tools are not obliged to mention the business.", WEBSITE, True)}
{path_section("problems", "Step 5", "If something is wrong", "Use these when the profile is missing, duplicated, suspended, or split across locations.", PROBLEMS)}
{path_section("advanced", "Step 6", "Later checks", "Read Google's figures, look for honest links, and record a Map Pack check you actually ran.", ADVANCED, True)}
<section id="tools" aria-labelledby="tools-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Tools</span><h2 id="tools-h">Work through it on your phone</h2><p>These tools run in the browser. Nothing is sent to MapGraft unless you later choose to sign up or send an enquiry. Each tool is also linked from the step above.</p></div>
    <div class="grid grid-2 related">
{cards([
    ("/gbp-health-check/", "Google Business Profile health check", "Tick what is already true on your profile. You get a plain list of gaps, not a ranking score."),
    ("/google-review-request-templates/", "Google review request templates", "Fill in your trade, town and the job. Copy an example SMS, WhatsApp or email."),
    ("/gbp-category-picker/", "Category picker", "Choose a trade and extra work you genuinely do."),
    ("/gbp-post-drafts/", "Post drafts", "Draft a labelled example Google Business Profile post."),
    ("/gbp-service-list/", "Service list", "Tick the jobs you do and copy a labelled example service list."),
    ("/gbp-review-reply-drafts/", "Review reply drafts", "Draft a labelled example reply to a positive, short or critical review."),
    ("/gbp-description-drafts/", "Description drafts", "Draft a labelled example profile description and count the characters."),
    ("/map-pack-rank-log/", "Map Pack rank log", "Record a Map Pack check you actually ran. Not a ranking score."),
])}
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="trades-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">By trade</span><h2 id="trades-h">Local SEO landing pages</h2></div>
    <div class="grid grid-3 related">
{cards([
    ("/local-seo-for-electricians/", "Electricians", "EICR, rewires, consumer units and EV charger searches."),
    ("/local-seo-for-plumbers/", "Plumbers", "Boiler, leak and Gas Safe searches."),
    ("/local-seo-for-security-installers/", "Security installers", "CCTV, alarms and access control."),
    ("/local-seo-for-roofers/", "Roofers", "Repairs, re-roofs and storm damage."),
    ("/local-seo-for-builders/", "Builders", "Extensions, renovations and new builds."),
    ("/local-seo-for-ev-solar-installers/", "EV and solar installers", "Charge points, solar and battery storage."),
])}
    </div>
  </div>
</section>
'''
    text = text[:start] + middle + text[end:]
    text = text.replace(
        '<div class="qa"><h3>Where should I start with categories, photos or Bing Places?</h3><p>Use GBP categories for trades, then photos and posts. For listings outside Google, read local citations and Bing Places. The category picker and post draft tools stay in the browser and label every suggestion as a starting point or example.</p></div>',
        '<div class="qa"><h3>Where should a UK trade start with these guides?</h3><p>Start with the health check, verification, business name, categories, hours, website and phone, and service areas. Then add services, the description, photos and posts. Reviews, website listings and AI search come after those basics. None of these pages promise a ranking.</p></div>',
        1,
    )
    path.write_text(text)
    print("updated hub")


def rebuild_home():
    path = ROOT / "index.html"
    text = path.read_text()
    start = text.index('<section class="section-alt" id="guides-tools"')
    end = text.index('<section class="section-alt" id="roadmap"')
    block = f'''<section class="section-alt" id="guides-tools" aria-labelledby="guides-tools-h">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">Guides and tools</span>
      <h2 id="guides-tools-h">Follow the path, or jump to the job in front of you</h2>
      <p>Start with the profile basics, then reviews, the website, and later checks. The full order is on the guides hub. The tools run in your browser and do not invent rankings or reviews.</p>
    </div>
    <nav class="path-nav" aria-label="Guide path">
      <a href="/local-seo-guides/#start">1. Start here</a>
      <a href="/local-seo-guides/#build">2. Build the profile</a>
      <a href="/local-seo-guides/#reviews">3. Reviews</a>
      <a href="/local-seo-guides/#website">4. Website and listings</a>
      <a href="/local-seo-guides/#problems">5. If something is wrong</a>
      <a href="/local-seo-guides/#advanced">6. Later checks</a>
    </nav>
    <div class="grid grid-3 related" style="margin-top:1.2rem">
{cards(START + BUILD + REVIEWS + WEBSITE + PROBLEMS + ADVANCED + [("/local-seo-guides/", "All local SEO guides", "The beginner-to-advanced path, tools and trade pages.")])}
    </div>
    <div class="actions">
      <a class="btn btn-ghost" href="/local-seo-guides/">Open the guide path</a>
      <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>
    </div>
  </div>
</section>
'''
    path.write_text(text[:start] + block + text[end:])
    print("updated homepage")


def shorten_footers():
    pattern = re.compile(r"<h2>Guides and tools</h2>\s*<ul>.*?</ul>", re.S)
    count = 0
    for page in list(ROOT.glob("*.html")) + list(ROOT.glob("*/index.html")):
        text = page.read_text()
        new, n = pattern.subn(FOOTER_GUIDES, text, count=1)
        if n:
            page.write_text(new)
            count += 1
    print("shortened footers", count)


def patch_bing():
    path = ROOT / "bing-places-for-trades/index.html"
    text = path.read_text()
    title = "Bing Places for UK Trades | MapGraft"
    desc = "How UK trades can claim Bing Places and keep the listing matching Google. Bing and Copilot notes point to the AI search guide. No ranking promise."
    text = text.replace("Bing Places and AI Search Readiness for UK Trades | MapGraft", title)
    text = text.replace(
        "How UK trades can claim Bing Places, keep details matching Google, and make trade websites easier for Bing and AI search to read. No ranking or AI-mention promises.",
        desc,
    )
    text = text.replace("<span class=\"kicker\">Bing · AI search</span>", "<span class=\"kicker\">Bing Places</span>")
    text = text.replace(
        "<h1>Bing Places and AI-search readiness for UK trades</h1>",
        "<h1>Bing Places for UK trades</h1>",
    )
    text = text.replace(
        "Google is still the main local search for most trades. Bing Places and AI search tools also read business details and website pages. This guide covers claiming Bing Places and making the website easy for Bing and AI crawlers to understand. It does not promise rankings or AI mentions.",
        "Google is still the main local search for most trades. Bing Places is Microsoft's business listing. This guide covers claiming it and keeping the details matching Google. For ChatGPT, Google AI features, Copilot and Perplexity, use the AI search guide. This page does not promise rankings.",
    )
    old_ai = '''<section aria-labelledby="ai-h">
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
</section>'''
    new_ai = '''<section aria-labelledby="ai-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">After the listing</span><h2 id="ai-h">Bing, Copilot and other AI answers</h2></div>
    <p>Microsoft's Bing Webmaster Guidelines say Bing search, Copilot and grounding results use the same crawl and index. Allowing Bingbot, and keeping the Bing listing accurate, helps those systems read the business. It does not guarantee a ranking or a citation.</p>
    <p>The steps for ChatGPT, Google AI features and Perplexity are on the <a href="/ai-search-for-local-trades/">AI search guide</a>. An llms.txt file does not force those tools to recommend a business. Google says Search does not use llms.txt.</p>
  </div>
</section>'''
    if old_ai not in text:
        raise SystemExit("bing AI section not found")
    text = text.replace(old_ai, new_ai, 1)
    text = text.replace(
        "Use clear page titles, one H1, plain answers to common questions, consistent business details, and crawlable pages. MapGraft publishes an llms.txt summary for AI crawlers. None of this guarantees a mention in ChatGPT, Perplexity or Bing.",
        "Keep the Bing listing accurate, allow Bingbot, and read the AI search guide for ChatGPT, Google AI features and Perplexity. None of this guarantees a mention.",
    )
    text = text.replace(
        '<div class="qa"><h3>How can a trade business help AI search tools understand it?</h3><p>Use clear page titles, one H1, plain answers to common questions, consistent business details, and crawlable pages. MapGraft publishes an llms.txt summary for AI crawlers. None of this guarantees a mention in ChatGPT, Perplexity or Bing.</p></div>',
        '<div class="qa"><h3>How can a trade business help AI search tools understand it?</h3><p>Keep the Bing listing accurate, allow Bingbot, and read the AI search guide for ChatGPT, Google AI features and Perplexity. None of this guarantees a mention.</p></div>',
    )
    text = text.replace(
        '<div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>',
        '<div class="card"><h3><a href="/ai-search-for-local-trades/">AI search for trades</a></h3><p>What official pages say about ChatGPT, Google AI features and Perplexity.</p></div>\n      <div class="card"><h3><a href="/local-business-schema-for-trades/">LocalBusiness schema</a></h3><p>Mark up the business facts already on the website.</p></div>',
        1,
    )
    path.write_text(text)
    print("updated bing page")


def patch_hours():
    path = ROOT / "google-business-profile-hours/index.html"
    text = path.read_text()
    text = text.replace(
        "Google says that if the business is closed for 7 or more days in a row, or for an unknown period, it should be marked temporarily closed.",
        "Google's special hours help says a closure of 7 or more days, or an unknown period, should be marked temporarily closed. Google's closed-business help says to use temporarily closed if the business is closed for more than 7 days.",
    )
    text = text.replace(
        "<li>A closure of 7 or more days, or an unknown period, should be marked temporarily closed.</li>",
        "<li>Google's special hours help says a closure of 7 or more days, or an unknown period, should be marked temporarily closed. The closed-business help says more than 7 days.</li>",
    )
    text = text.replace(
        "<li><h3>Mark a longer closure as temporarily closed</h3><p>Use this for 7 or more days, or when the reopening date is unknown. Set the regular hours again when you reopen.</p></li>",
        "<li><h3>Mark a longer closure as temporarily closed</h3><p>Google's special hours help says to do this for 7 or more days, or when the reopening date is unknown. The closed-business help says more than 7 days. Set the regular hours again when you reopen. The <a href=\"/christmas-new-year-google-business-profile/\">Christmas and New Year guide</a> covers a holiday shutdown.</p></li>",
    )
    text = text.replace(
        '<div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>A post can mention a real holiday change after the hours are set.</p></div>',
        '<div class="card"><h3><a href="/christmas-new-year-google-business-profile/">Christmas and New Year</a></h3><p>Holiday hours, a short closure, and when a post is useful.</p></div>\n      <div class="card"><h3><a href="/google-business-profile-photos-and-posts/">Photos and posts</a></h3><p>A post can mention a real holiday change after the hours are set.</p></div>',
        1,
    )
    text = text.replace(
        '<li><a href="https://support.google.com/business/answer/6303076?hl=en" rel="noopener noreferrer">Google Business Profile Help: how to set special hours</a></li>',
        '<li><a href="https://support.google.com/business/answer/6303076?hl=en" rel="noopener noreferrer">Google Business Profile Help: how to set special hours</a></li>\n      <li><a href="https://support.google.com/business/answer/15300196?hl=en" rel="noopener noreferrer">Google Business Profile Help: mark your business as closed</a></li>',
        1,
    )
    path.write_text(text)
    print("updated hours page")


def patch_photos():
    path = ROOT / "google-business-profile-photos-and-posts/index.html"
    text = path.read_text()
    needle = '<div class="card"><h3><a href="/gbp-post-drafts/">Post draft tool</a></h3><p>Draft a labelled example post from trade, town and topic.</p></div>'
    insert = needle + '\n      <div class="card"><h3><a href="/christmas-new-year-google-business-profile/">Christmas and New Year</a></h3><p>Set holiday hours before posting about a real change.</p></div>'
    if needle not in text:
        raise SystemExit("photos related card missing")
    path.write_text(text.replace(needle, insert, 1))
    print("updated photos page")


def patch_404():
    path = ROOT / "404.html"
    text = path.read_text()
    text = text.replace(
        'That page doesn\'t exist. Try the <a href="/">MapGraft home page</a>, <a href="/local-seo-guides/">local SEO guides</a>, <a href="/gbp-health-check/">GBP health check</a>, <a href="/bing-places-for-trades/">Bing Places</a>, <a href="/gbp-suspension-and-reinstatement/">GBP suspension</a>, <a href="/google-business-profile-verification/">GBP verification</a>, <a href="/google-review-replies-for-trades/">review replies</a>, <a href="/google-business-profile-insights/">GBP insights</a>, <a href="/track-map-pack-rankings-honestly/">honest Map Pack checks</a>, <a href="/google-business-profile-website-and-phone/">website and phone</a>, <a href="/google-business-profile-owners-and-managers/">owners and managers</a>, <a href="/google-review-link-and-qr-code/">review link and QR code</a>, <a href="/pricing.html">pricing</a>, <a href="/contact.html">contact</a> or <a href="/signup.html">sign up</a>.',
        'That page doesn\'t exist. Try the <a href="/">MapGraft home page</a>, the <a href="/local-seo-guides/">guide path</a>, the <a href="/gbp-health-check/">GBP health check</a>, <a href="/christmas-new-year-google-business-profile/">Christmas and New Year</a>, <a href="/ai-search-for-local-trades/">AI search for trades</a>, <a href="/pricing.html">pricing</a>, <a href="/contact.html">contact</a> or <a href="/signup.html">sign up</a>.',
    )
    path.write_text(text)
    print("updated 404")


def write_guides():
    ai_faqs = [
        ("Can a UK trade make ChatGPT recommend the business?", "No. OpenAI says ChatGPT ranks search results using multiple factors and placement is not guaranteed. Allowing OAI-SearchBot makes a website eligible for inclusion. It does not guarantee a mention."),
        ("Does a trade need an llms.txt file to appear in Google AI Overviews?", "No. Google says Search, including its generative AI features, does not use llms.txt. A page must be indexed and eligible to be shown in Google Search with a snippet. Meeting those requirements does not guarantee that Google will show the page."),
        ("Should a trade block GPTBot if they want to appear in ChatGPT search?", "OpenAI says OAI-SearchBot and GPTBot are independent. OAI-SearchBot is used to surface websites in ChatGPT search. GPTBot is used for training generative AI models. Blocking GPTBot does not, by itself, opt a site out of ChatGPT search."),
        ("Does MapGraft promise an AI mention?", "No. Accurate business facts and crawlable pages help these tools read the business. MapGraft does not promise a mention, a ranking or a call."),
    ]
    season_faqs = [
        ("How should a trade set Christmas hours on Google?", "Google says to use special hours for holidays. Confirm the hours even if they match the usual week. Special hours show only if main hours are set to Open with main hours."),
        ("When should a holiday shutdown be marked temporarily closed?", "Google's special hours help says special hours can cover a closure of up to 6 days in a row, and a closure of 7 or more days should be marked temporarily closed. Google's closed-business help says a closure of 7 days or less can use special hours, and more than 7 days should be temporarily closed. Follow the option Google shows for the length of the shutdown."),
        ("Should a trade mark the profile permanently closed for Christmas?", "No. Permanently closed is for a business that has closed. A holiday shutdown is a temporary change. Use special hours or temporarily closed, then set the regular hours again when the business reopens."),
        ("Does a holiday post guarantee more calls?", "No. A post can tell customers about a real change in hours or cover. MapGraft does not promise calls or rankings."),
    ]

    ai_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{g.crumb_nav("AI search")}</nav>
    <span class="kicker">AI search · Local trades</span>
    <h1>AI search for local UK trades</h1>
    <p>Customers sometimes ask ChatGPT, Google, Bing Copilot or Perplexity for a local trade. This guide follows those companies' published pages. It does not promise that any tool will mention the business.</p>
  </div>
</section>
<section aria-labelledby="why-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">What the official pages say</span>
      <h2 id="why-h">Eligibility is not a mention</h2>
      <p>Google says its generative AI features, such as AI Overviews and AI Mode, use the Search index. A page must be indexed and eligible to show in Google Search with a snippet. Google also says a site must be included in Search generative AI features in Search Console. Meeting those rules does not guarantee that Google will crawl, index or serve the page.</p>
      <p>OpenAI says that to make a website eligible for ChatGPT search, the site should allow OAI-SearchBot and allow traffic from OpenAI's published searchbot IP addresses. OpenAI says placement is not guaranteed.</p>
    </div>
    <div>
      <span class="kicker">What this is not</span>
      <h2>No AI ranking product</h2>
      <ul class="ticks">
        <li>Google says optimising for generative AI search is still SEO. It tells site owners to be careful with third-party AEO or GEO advice.</li>
        <li>Microsoft says SEO does not guarantee rankings, and GEO does not guarantee grounding or citations.</li>
        <li>Do not invent reviews, awards or statistics for a tool to repeat.</li>
        <li>Do not add hidden text meant to steer an AI answer. Microsoft lists prompt injection and AI manipulation as practices to avoid.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="steps-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Practical steps</span><h2 id="steps-h">Make the business facts easy to read</h2></div>
    <ol class="checks">
      <li><h3>Keep one accurate Google Business Profile</h3><p>Google says Business Profiles can help products and services be visible in AI responses and other Search results. Start with the <a href="/google-business-profile-verification/">verification</a>, <a href="/google-business-profile-business-name/">business name</a> and <a href="/nap-consistency-for-trades/">NAP</a> guides.</p></li>
      <li><h3>Publish the same facts on the website</h3><p>State the trade, the towns covered, the phone number and how to enquire in plain text. Microsoft says facts should be explicit on the page, and the business name and places should be consistent.</p></li>
      <li><h3>Let the search crawlers in</h3><p>Google says content should be crawlable. Microsoft says not to block Bingbot. OpenAI says sites opted out of OAI-SearchBot will not be shown in ChatGPT search answers, though they can still appear as navigational links. Perplexity recommends allowing PerplexityBot so a site can appear in its search results.</p></li>
      <li><h3>Keep training crawlers separate if you want to</h3><p>OpenAI says OAI-SearchBot and GPTBot are independent. GPTBot is for training. Perplexity says PerplexityBot is not used to crawl content for AI foundation models. A trade can allow search crawlers and still decide separately about training crawlers.</p></li>
      <li><h3>Write pages for customers</h3><p>Google says to create helpful, reliable, people-first content, and not to make separate pages for every query variation. Microsoft says a URL is easier to use when it covers one topic and puts the key facts near the top.</p></li>
      <li><h3>Do not rely on llms.txt for Google</h3><p>Google says Search does not use llms.txt, and the file neither helps nor harms Google Search visibility. Other systems may use such a file. It does not force ChatGPT or Perplexity to recommend a business.</p></li>
      <li><h3>Check what the tools actually said</h3><p>OpenAI says ChatGPT search results and citations can be incomplete, outdated or incorrect. Open the cited page. Google says Search Console can show how pages appear in AI Overviews and AI Mode. Do not treat one answer as a fixed ranking.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="local-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Local questions</span><h2 id="local-h">Location can change the answer</h2></div>
    <p>OpenAI says ChatGPT can use location for local results, and that it may estimate a general area from the IP address. Device location sharing is optional. OpenAI's examples on that help page are restaurants, healthcare, news and weather. That page does not say ChatGPT keeps a trade directory or a Map Pack.</p>
    <p>If a customer asks for a trade in a named town, the useful public facts are still the ones on the profile and the website: the real name, the towns covered, and a phone number the business answers. See <a href="/google-business-profile-service-areas/">service areas</a> and <a href="/bing-places-for-trades/">Bing Places</a>.</p>
  </div>
</section>
<section class="section-alt" aria-labelledby="ex-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-h">Example check</h2><p>This is an example, not a real AI result.</p></div>
    <div class="card"><h3>[Example] Plumber in a named town</h3><p>[Example] The owner asks an AI tool for a plumber in the town, opens any cited page, and checks whether the name, phone and towns match the Google profile. A missing mention is recorded as a missing mention. It is not treated as a ranking score.</p></div>
  </div>
</section>
{g.sources([
    ("https://developers.google.com/search/docs/appearance/ai-features", "Google Search Central: generative AI features on Google Search"),
    ("https://help.openai.com/en/articles/9237897-searching-the-web-with-chatgpt", "OpenAI Help: searching the web with ChatGPT"),
    ("https://help.openai.com/en/articles/20001763-chatgpt-search-recommendation-ranking-and-personalization", "OpenAI Help: ChatGPT search recommendation, ranking and personalization"),
    ("https://developers.openai.com/api/docs/bots", "OpenAI: overview of OpenAI crawlers"),
    ("https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a", "Microsoft Bing: webmaster guidelines"),
    ("https://docs.perplexity.ai/docs/resources/perplexity-crawlers", "Perplexity: crawlers"),
])}
{g.faq_html("AI search: questions", ai_faqs)}
{g.related([
    ("/bing-places-for-trades/", "Bing Places", "Claim the Bing listing and keep it matching Google."),
    ("/local-business-schema-for-trades/", "LocalBusiness schema", "Google says structured data is not required for generative AI search."),
    ("/nap-consistency-for-trades/", "NAP consistency", "Keep the public name, address and phone matching."),
    ("/google-business-profile-website-and-phone/", "Website and phone", "Use the business website and a number the business controls."),
    ("/local-seo-guides/", "All local SEO guides", "Follow the beginner-to-advanced path."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{g.CTA}"""

    season_body = f"""<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">{g.crumb_nav("Christmas and New Year")}</nav>
    <span class="kicker">Google Business Profile · Holidays</span>
    <h1>Christmas and New Year updates for a trade Google profile</h1>
    <p>Customers need to know whether the phone will be answered over Christmas, Boxing Day and New Year. This guide follows Google's hours, closure and post help. It does not promise calls or rankings. The click-by-click hours steps stay on the <a href="/google-business-profile-hours/">hours guide</a>.</p>
  </div>
</section>
<section aria-labelledby="why-h">
  <div class="wrap grid grid-2">
    <div>
      <span class="kicker">Holiday hours</span>
      <h2 id="why-h">Confirm the days, even if nothing changes</h2>
      <p>Google says special hours are for holidays, special events or other exceptional circumstances, so the regular hours do not change. Google also says it is a good idea to confirm hours for official holidays even if they match the usual hours.</p>
      <p>Special hours show only if the business hours are set to Open with main hours. Publish the hours a customer can actually get through. If nobody answers on Christmas Day, do not leave the usual weekday hours showing.</p>
    </div>
    <div>
      <span class="kicker">Short closure or longer shutdown</span>
      <h2>Use the closure Google describes</h2>
      <ul class="ticks">
        <li>Google's special hours help says special hours can cover a temporary change, or a closure of up to 6 days in a row.</li>
        <li>The same page says a closure of 7 or more days, or an unknown period, should be marked temporarily closed.</li>
        <li>Google's closed-business help says a closure of 7 days or less can use special hours, and more than 7 days should be temporarily closed.</li>
        <li>Do not mark the profile permanently closed for a holiday. Permanently closed is for a business that has closed.</li>
      </ul>
    </div>
  </div>
</section>
<section class="section-alt" aria-labelledby="steps-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Holiday checklist</span><h2 id="steps-h">Update the profile before the shutdown</h2></div>
    <ol class="checks">
      <li><h3>Decide the real hours for each holiday date</h3><p>Include Christmas Eve, Christmas Day, Boxing Day, New Year's Eve and New Year's Day if those days differ from the usual week. Use the hours the phone is answered.</p></li>
      <li><h3>Set special hours for a short change</h3><p>Google's steps are on the profile: Edit business information, then Hours, then Special hours. Mark a day closed, or enter the shorter hours. The <a href="/google-business-profile-hours/">hours guide</a> follows those steps.</p></li>
      <li><h3>Mark a longer shutdown temporarily closed</h3><p>Use this when the shutdown matches Google's longer-closure rule, or when the reopening date is unknown. Google says that for broad queries, temporarily closed businesses can rank after open businesses. That depends on category, query and how many matching businesses are closed.</p></li>
      <li><h3>Post only if there is a real update</h3><p>Google says posts can share announcements and updates. A short update can say when the phone will be answered again. Google says posts that include a phone number might be rejected if the number cannot be verified as connected to the business. Posts older than 6 months are archived unless a date range is set.</p></li>
      <li><h3>Leave the business name and description alone</h3><p>Do not add Christmas or a town to the business name. Google says the description should not focus on promotions, prices or sales. A seasonal business can say it is open only for a season. A Christmas shutdown is not that.</p></li>
      <li><h3>Match the website and other listings</h3><p>If the website, Bing Places or Apple Maps shows hours, use the same holiday hours. See <a href="/nap-consistency-for-trades/">NAP consistency</a> and <a href="/bing-places-for-trades/">Bing Places</a>.</p></li>
      <li><h3>Set the regular hours again when you reopen</h3><p>Google's seasonal-hours guidelines say to set the regular hours when the business reopens. Remove a temporarily closed status when the phone is answered again.</p></li>
    </ol>
  </div>
</section>
<section aria-labelledby="ex-h">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Labelled example</span><h2 id="ex-h">Example holiday hours</h2><p>This is an example, not a real firm's hours.</p></div>
    <div class="card"><h3>[Example] Heating engineer</h3><p>[Example] The phone is answered Monday to Friday, 8:00 to 17:00. Christmas Day, Boxing Day and New Year's Day are set as special hours and marked closed. The shutdown is shorter than a week, so the profile is not marked temporarily closed. A short post says the office reopens on the next working day. The business name is unchanged.</p></div>
  </div>
</section>
{g.sources([
    ("https://support.google.com/business/answer/6303076?hl=en", "Google Business Profile Help: how to set special hours"),
    ("https://support.google.com/business/answer/15300403?hl=en", "Google Business Profile Help: edit your business hours"),
    ("https://support.google.com/business/answer/15300196?hl=en", "Google Business Profile Help: mark your business as closed"),
    ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: guidelines for representing your business"),
    ("https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: create and manage posts"),
])}
{g.faq_html("Christmas and New Year: questions", season_faqs)}
{g.related([
    ("/google-business-profile-hours/", "GBP hours", "Set main hours, special hours and a longer closure."),
    ("/google-business-profile-photos-and-posts/", "Photos and posts", "Write a short update when there is something genuine to say."),
    ("/gbp-post-drafts/", "Post drafts", "Draft a labelled example post. Nothing is posted to Google from the tool."),
    ("/google-business-profile-description/", "GBP description", "Keep the description about the business, not a holiday sale."),
    ("/local-seo-guides/", "All local SEO guides", "Follow the beginner-to-advanced path."),
    ("/contact.html", "Contact", "Jobber request form and email."),
])}
{g.CTA}"""

    def graph(url, headline, desc, faqs, crumb, howto_name, steps):
        return [
            g.org_block(),
            g.website_block(),
            {
                "@type": "Article",
                "@id": url + "#article",
                "headline": headline,
                "description": desc,
                "dateModified": TODAY,
                "inLanguage": "en-GB",
                "author": {"@id": "https://mapgraft.co.uk/#organization"},
                "publisher": {"@id": "https://mapgraft.co.uk/#organization"},
                "mainEntityOfPage": {"@id": url + "#webpage"},
            },
            g.webpage_block(url, headline),
            {
                "@type": "HowTo",
                "@id": url + "#howto",
                "name": howto_name,
                "step": [{"@type": "HowToStep", "name": name, "text": text} for name, text in steps],
            },
            g.faq_schema(url, faqs),
            g.crumbs_schema([
                ("Home", "https://mapgraft.co.uk/"),
                ("Local SEO guides", "https://mapgraft.co.uk/local-seo-guides/"),
                (crumb, url),
            ]),
        ]

    ai_desc = "How a UK trade can make business facts readable for ChatGPT, Google AI features, Bing Copilot and Perplexity. Official sources only. No mention promise."
    season_desc = "How UK trades should update a Google Business Profile for Christmas and New Year: special hours, a longer closure, and a post only when the facts changed."
    ai_html = g.page_html(
        "AI Search for Local UK Trades | MapGraft",
        ai_desc,
        AI_URL,
        "AI search",
        ai_body,
        graph(
            AI_URL,
            "AI search for local UK trades",
            ai_desc,
            ai_faqs,
            "AI search",
            "How to make a trade business readable in AI search",
            [
                ("Keep one accurate Google Business Profile", "Google says Business Profiles can help local business information appear in AI responses and other Search results."),
                ("Publish the same facts on the website", "State the trade, towns, phone number and how to enquire in plain text."),
                ("Allow the search crawlers", "Allow Googlebot, Bingbot, OAI-SearchBot and PerplexityBot if the business wants those search features to read the site."),
                ("Check the cited page", "Open the source an AI answer cites and compare it with the profile."),
            ],
        ),
    )
    season_html = g.page_html(
        "Christmas and New Year GBP Updates | MapGraft",
        season_desc,
        SEASON_URL,
        "Christmas and New Year",
        season_body,
        graph(
            SEASON_URL,
            "Christmas and New Year updates for a trade Google profile",
            season_desc,
            season_faqs,
            "Christmas and New Year",
            "How to update a trade Google Business Profile for Christmas and New Year",
            [
                ("Decide the real holiday hours", "Use the hours the phone is answered on each holiday date."),
                ("Set special hours for a short change", "Google says special hours are for holidays and short closures."),
                ("Mark a longer shutdown temporarily closed", "Follow Google's closed-business help for a longer shutdown."),
                ("Set the regular hours again when you reopen", "Google says to set regular hours when the business reopens."),
            ],
        ),
    )
    g.write("ai-search-for-local-trades/index.html", ai_html)
    g.write("christmas-new-year-google-business-profile/index.html", season_html)


def update_sitemap_llms_checks():
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text()
    extra = """  <url>
    <loc>https://mapgraft.co.uk/ai-search-for-local-trades/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
  <url>
    <loc>https://mapgraft.co.uk/christmas-new-year-google-business-profile/</loc>
    <lastmod>2026-12-29</lastmod>
  </url>
"""
    if "ai-search-for-local-trades" not in text:
        text = text.replace("</urlset>", extra + "</urlset>")
        sitemap.write_text(text)
    llms = ROOT / "llms.txt"
    ltxt = llms.read_text()
    line_ai = "- [AI search for trades](https://mapgraft.co.uk/ai-search-for-local-trades/): what Google, OpenAI, Microsoft and Perplexity publish about eligibility. No mention promise.\n"
    line_season = "- [Christmas and New Year](https://mapgraft.co.uk/christmas-new-year-google-business-profile/): holiday hours, a longer closure, and a post only when the facts changed. No ranking promise.\n"
    if "ai-search-for-local-trades" not in ltxt:
        ltxt = ltxt.replace(
            "- [Map Pack rank log]",
            line_ai + line_season + "- [Map Pack rank log]",
        )
        ltxt = ltxt.replace(
            "- [Bing Places for trades](https://mapgraft.co.uk/bing-places-for-trades/): claim Bing Places, keep details matching Google, and make trade pages easier for Bing and AI search to read. No ranking or AI-mention promises.",
            "- [Bing Places for trades](https://mapgraft.co.uk/bing-places-for-trades/): claim Bing Places and keep details matching Google. No ranking promise.",
        )
        llms.write_text(ltxt)
    check = ROOT / "scripts/check_site.py"
    c = check.read_text()
    for needle, addition in [
        ('        "/google-review-link-and-qr-code/",\n    ]:\n        if href not in hub:',
         '        "/google-review-link-and-qr-code/",\n        "/ai-search-for-local-trades/",\n        "/christmas-new-year-google-business-profile/",\n    ]:\n        if href not in hub:'),
        ('    if "/google-business-profile-owners-and-managers/" not in home or "/google-review-link-and-qr-code/" not in home:\n        errors.append("index.html missing owners or review-link guide links")',
         '    if "/google-business-profile-owners-and-managers/" not in home or "/google-review-link-and-qr-code/" not in home:\n        errors.append("index.html missing owners or review-link guide links")\n    if "/ai-search-for-local-trades/" not in home or "/christmas-new-year-google-business-profile/" not in home:\n        errors.append("index.html missing AI search or holiday guide links")\n    if \'id="start"\' not in hub or \'id="advanced"\' not in hub:\n        errors.append("local-seo-guides missing beginner-to-advanced path sections")'),
        ('        "/google-review-link-and-qr-code/",\n        "/contact.html",',
         '        "/google-review-link-and-qr-code/",\n        "/ai-search-for-local-trades/",\n        "/christmas-new-year-google-business-profile/",\n        "/contact.html",'),
        ('        "google-review-link-and-qr-code",\n    ]:',
         '        "google-review-link-and-qr-code",\n        "ai-search-for-local-trades",\n        "christmas-new-year-google-business-profile",\n    ]:'),
        ('        "google-review-link-and-qr-code/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],\n    }',
         '        "google-review-link-and-qr-code/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],\n        "ai-search-for-local-trades/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],\n        "christmas-new-year-google-business-profile/index.html": ["FAQPage", "BreadcrumbList", "Article", "HowTo"],\n    }'),
    ]:
        if needle not in c:
            raise SystemExit(f"check_site needle missing: {needle[:80]}")
        c = c.replace(needle, addition, 1)
    check.write_text(c)
    print("updated sitemap, llms, checks")


def add_css():
    css = ROOT / "flagship.css"
    text = css.read_text()
    if ".path-nav" not in text:
        text += """
.path-nav{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1.1rem}
.path-nav a{display:inline-flex;align-items:center;min-height:42px;padding:.4rem .75rem;border:1px solid var(--line-strong);border-radius:8px;color:var(--text);text-decoration:none;font-weight:700;font-size:.95rem;background:var(--card)}
.path-nav a:hover,.path-nav a:focus{border-color:var(--amber);color:var(--gold)}
"""
        css.write_text(text)
    print("updated css")


def main():
    write_guides()
    rebuild_hub()
    rebuild_home()
    patch_bing()
    patch_hours()
    patch_photos()
    patch_404()
    shorten_footers()
    update_sitemap_llms_checks()
    add_css()


if __name__ == "__main__":
    main()
