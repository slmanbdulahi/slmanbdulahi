#!/usr/bin/env python3
"""Builds the Zubrify site. Run: python3 build.py
dist/    the website: one folder per page, same addresses as zubrify.com today
preview/ a single-page version for sharing as a link"""
import json, re, shutil, os
from html import escape as e
from pathlib import Path
ROOT = Path(__file__).parent; os.chdir(ROOT)
load = lambda n: json.loads(Path('content', n + '.json').read_text('utf8'))
SEQ, POSTS, META, LOGO = load('pages'), load('posts'), load('meta'), load('logo')
SITE = 'https://zubrify.com'
WA, KE, SO = 'https://wa.me/254794300380', '+254 794 300 380', '+252 612 457 652'

SERVICES = [('software-development', 'Software Development', 'Custom platforms, portals and business systems.'),
 ('website-development', 'Website Development', 'Fast, secure websites built to convert.'),
 ('cybersecurity-data-protection', 'Cybersecurity & Data Protection', 'Practical security, hardening and data protection.'),
 ('digital-marketing-growth', 'Digital Marketing & Growth', 'SEO, content and campaigns focused on growth.'),
 ('ai-business-automation', 'AI & Business Automation', 'AI workflows and automation that save time.'),
 ('it-consulting-managed-support', 'IT Consulting & Managed Support', 'Reliable IT strategy, cloud and managed support.'),
 ('audio-visual-media-production', 'Audio-Visual & Media Production', 'LED, sound, livestream and media production.')]
REGION = [('somalia/digital-marketing-agency', 'Digital Marketing'), ('somalia/seo-services', 'SEO Services'), ('somalia/social-media-marketing', 'Social Media Marketing'),
 ('somalia/google-ads-ppc', 'Google Ads & PPC'), ('somalia/branding-agency', 'Branding'), ('somalia/content-marketing', 'Content Marketing'),
 ('mogadishu', 'Services in Mogadishu'), ('mogadishu/digital-marketing-agency', 'Mogadishu Marketing')]
LIVE = [('solarlight-engineering-website', 'SolarLight Engineering', 'Corporate digital presence for an engineering and solar-energy business.', 'solarlight-engineering.webp', 'https://solarlightengineering.com/',
  ['Corporate website structure', 'Service and company presentation', 'Customer enquiry pathways', 'WordPress-based delivery', 'Search-friendly page structure', 'Mobile usability']),
 ('somali-aviation-services-consultancy-website', 'Somali Aviation Services & Consultancy', 'Aviation-sector website structured around services, credibility and enquiries.', 'somali-aviation-services.webp', 'https://sas-cf.com/',
  ['Corporate digital presence', 'Aviation-sector information', 'Responsive website structure', 'Content administration', 'WordPress management', 'Public-facing business content']),
 ('spnea-conferences-website', 'SPNEA Conferences', 'Conference and industry content platform supporting event communication.', 'spnea-conferences.webp', 'https://spneaconfrences.com/', [])]
EXAMPLES = [('corporate-website-digital-presence', 'Corporate Website & Digital Presence'), ('custom-business-operations-platform', 'Custom Business Operations Platform'), ('cybersecurity-it-readiness-review', 'Cybersecurity & IT Readiness Review')]

# ---------- small helpers ----------
A = lambda path, text, cls='': f'<a href="{{{{{path}}}}}" data-in{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{text}</a>'
li = lambda xs: ''.join(f'<li>{e(x)}</li>' for x in xs)
acts = lambda *a: f'<div class="acts">{"".join(a)}</div>'
PROPOSAL = A('/contact/', 'Request a proposal', 'btn')
mark = '<svg viewBox="100 104 800 791" aria-hidden="true"><rect x="100" y="105" width="800" height="790" rx="112" fill="#7132ff"/><path fill="#fff" d="' + ' '.join(LOGO['blades']) + '"/></svg>'
word = f'<svg viewBox="1036 290 1500 440" role="img" aria-label="Zubrify"><path fill="#fff" fill-rule="evenodd" d="{LOGO["word"]}"/></svg>'
logo = f'<a class="logo" href="{{{{/}}}}" data-in aria-label="Zubrify home">{mark}{word}</a>'

def top(title, intro='', extra=''):
    return f'<section class="top" data-x=".6"><h1>{title}</h1>{f"<p>{e(intro)}</p>" if intro else ""}{extra}</section>'
def end(h='Ready to build, secure or <i>grow?</i>', p='Tell us what you are trying to achieve. Zubrify can help you define the right digital approach and turn it into a practical implementation.'):
    return f'<section><div class="wrap end"><h2>{h}</h2><p>{p}</p>{acts(PROPOSAL, f"""<a class="btn ghost" href="{WA}">WhatsApp {KE}</a>""")}</div></section>'
def inner(path, body, frm=.12, to=.3):
    return f'<div class="inner" data-path="{path}" data-from="{frm}" data-to="{to}">{body}</div>'
def plan(price, when, name, desc, items):
    return f'<div class="plan"><h3>{e(name)}</h3><strong>{e(price)}</strong><small>{e(when)}</small><p>{e(desc)}</p><ul>{li(items)}</ul>{A("/contact/", "Request quote", "btn ghost")}</div>'
def sec(h, body, p=''):
    return f'<section><div class="wrap"><h2 class="rise">{h}</h2>{f"<p style=margin-top:20px>{e(p)}</p>" if p else ""}{body}</div></section>'
def ital(t):                                   # last word in the italic, as in the headlines
    a, _, b = t.rpartition(' '); return f'{e(a)} <i>{e(b)}</i>' if a else e(b)

PAGES = {}
def page(path, html, title=None, desc=None):
    k = path.strip('/').replace('/', '__') or 'home'; m = META.get(k, ['', ''])
    PAGES[path] = dict(html=html, title=title or m[0] or 'Zubrify', desc=desc or m[1])

# ---------- service pages, read from the text of the current site ----------
def service(slug, name, short, n):
    s = SEQ['service__' + slug]; i = next(k for k, x in enumerate(s) if x[0] == 'h1') + 1
    heads = [k for k, x in enumerate(s) if x == ['h2', 'How We Work']] + [k for k, x in enumerate(s) if x == ['h2', 'What You Get']]
    intro = [t for g, t in s[i:heads[0]] if g == 'p' and not t.startswith('Serving Somalia')]
    steps = []; j = heads[0] + 1
    while s[j][0] != 'li':
        m = re.match(r'0\d\. (.+)', s[j][1])
        if m: steps.append([m[1], s[j + 1][1]])
        j += 1
    rest = s[heads[1] + 1:]; k = next((q for q, x in enumerate(rest) if x[0] == 'h2'), len(rest))
    gets = rest[:k]; packs = rest[k:]
    b = top(ital(name), short, acts(PROPOSAL))
    b += f'<section><div class="wrap two"><h2 class="rise">What we <i>do</i></h2><div>{"".join(f"<p>{e(t)}</p>" for t in intro)}</div></div></section>'
    b += sec('How we <i>work</i>', '<ol class="steps">' + ''.join(f'<li class="rise"><h3>{e(a)}</h3><p>{e(t)}</p></li>' for a, t in steps) + '</ol>')
    b += sec('What you <i>get</i>', f'<ul class="list">{li(t for g, t in gets if g == "li")}</ul>', next(t for g, t in gets if g == 'p'))
    if packs:
        plans = []; q = 2 if len(packs) > 1 else len(packs)
        for g, t in packs[q:]:
            m = g == 'div' and re.match(r'((?:From )?\$[\d,]+) (.+)', t)
            if m: plans.append([m[1], m[2], '', '', []])
            elif plans and g == 'h3': plans[-1][2] = t
            elif plans and g == 'p' and not plans[-1][3]: plans[-1][3] = t
            elif plans and g == 'li': plans[-1][4].append(t)
        PLANS[slug] = plans
        b += sec(ital(packs[0][1]), '<div class="plans">' + ''.join(plan(*p) for p in plans) + '</div>', packs[1][1])
    if slug == 'digital-marketing-growth':
        b += sec('In <i>Somalia</i>', '<div class="serv">' + ''.join(A(f'/{p}/', f'<b>{e(t)}</b>') for p, t in REGION) + '</div>')
    nxt = SERVICES[(n + 1) % len(SERVICES)]
    b += f'<section><div class="wrap serv">{A(f"/service/{nxt[0]}/", f"<span>Next service</span><b>{e(nxt[1])}</b>")}</div></section>' + end()
    page(f'/service/{slug}/', inner('/service/', b, .1 + n * .09, .24 + n * .09))
PLANS = {}
for n, (a, b_, c) in enumerate(SERVICES): service(a, b_, c, n)

# ---------- Somalia and Mogadishu pages ----------
SKIP = ('Explore →', 'Request a Proposal', 'Discuss Your Project', 'View Our Work')
def region(path):
    s = SEQ[path.replace('/', '__')]; i = next(k for k, x in enumerate(s) if x[0] == 'h1')
    h1, intro, groups = s[i][1], next(t for g, t in s[i:] if g == 'p'), []
    for g, t in s[i + 2:]:
        if t.startswith(SKIP): continue
        if g == 'h2': groups.append([t, []])
        elif groups: groups[-1][1].append([g, t])
    b = top(ital(h1), intro, acts(PROPOSAL, A('/portfolio/', 'View our work', 'btn ghost')))
    for h, xs in groups:
        if h.startswith(('Practical guides', 'Related Zubrify', 'Latest Somalia', 'Selected digital')) or not xs: continue
        lead = []
        while xs and xs[0][0] == 'p': lead.append(xs.pop(0)[1])
        items = []
        for g, t in xs:
            if g == 'h3': items.append([t, []])
            elif g == 'p' and items: items[-1][1].append(t)
        out = ''
        if 'requently' in h: out = ''.join(f'<details><summary>{e(a)}</summary><p>{e(" ".join(t))}</p></details>' for a, t in items); out = f'<div style="margin-top:30px">{out}</div>'
        elif items: out = '<div class="grid">' + ''.join(f'<div class="rise"><h3>{e(a)}</h3>' + ''.join(f'<p>{e(re.sub(r"^(From )?([$][0-9,]+)(?=[A-Z])", r"\1\2 ", x))}</p>' for x in t) + '</div>' for a, t in items) + '</div>'
        ticks = [t for g, t in xs if g == 'li']
        if ticks: out += f'<ul class="list">{li(ticks)}</ul>'
        b += sec(ital(h.rstrip('.')), out, ' '.join(lead))
    if path == 'somalia': b += sec('Services in <i>Somalia</i>', '<div class="serv">' + ''.join(A(f'/{p}/', f'<b>{e(t)}</b>') for p, t in REGION) + '</div>')
    page(f'/{path}/', inner('/somalia/', b + end(), .34, .5))
for p in ['somalia'] + [r[0] for r in REGION]: region(p)

# ---------- hand-composed pages ----------
servlist = '<div class="serv">' + ''.join(A(f'/service/{s}/', f'<b>{e(n)}</b><span>{e(d)}</span>') for s, n, d in SERVICES) + '</div>'
worklist = '<div class="work">' + ''.join(A(f'/project/{s}/', f'<img src="{{{{asset}}}}img/{img}" width="1280" height="800" loading="lazy" alt="{e(n)} website home page"><h3>{e(n)}</h3><p>{e(d)}</p>') for s, n, d, img, u, f in LIVE) + '</div>'
def posts(ps): return '<ul class="posts">' + ''.join('<li>' + A(f'/{p["slug"]}/', f'<h3>{e(p["title"])}</h3><p>{e(p["desc"])}</p>') + '</li>' for p in ps) + '</ul>'
by = {p['slug']: p for p in POSTS}

page('/', f'''<div class="home" data-path="/" data-from="0" data-to="1" data-land="1">
<section class="hero" data-x=".6"><div class="foot"><div><h1>Software, Cybersecurity, AI &amp; <i>Digital Solutions for Growing Businesses</i></h1><p>Zubrify helps organizations in Kenya and Somalia build secure digital products, strengthen their online presence, automate operations and modernize IT.</p>{acts(PROPOSAL)}</div><span class="cue">Scroll to go under</span></div></section>
<section data-x="-.5" data-scatter=".25"><div class="half right rise"><h2>Digital solutions built around <i>your business</i></h2><p>We combine technology, digital strategy and practical implementation so your investment solves a real business problem. Our work is designed around your users, operations, security requirements and growth goals.</p><ul class="ticks">{li(['Business-first strategy', 'Security built into delivery', 'Solutions designed for local context', 'Support beyond launch'])}</ul></div></section>
<section data-x=".5" data-scatter="0"><div class="half rise"><h2>Seven services, <i>one team</i></h2>{servlist}</div></section>
<section data-x="0" data-scatter=".85"><div class="pillar"><article class="rise"><h2>Build <i>better digital products</i></h2><p>Websites, software and customer experiences designed to make your business easier to understand, use and scale.</p></article><article class="rise"><h2>Protect <i>systems and data</i></h2><p>Practical cybersecurity and IT controls that reduce exposure, strengthen resilience and support reliable operations.</p></article><article class="rise"><h2>Grow <i>and automate operations</i></h2><p>SEO, digital marketing, AI and workflow automation that help teams reach customers and reduce repetitive work.</p></article></div></section>
<section class="glass" data-x="0"><div class="wrap"><h2 class="rise">Digital work built for <i>real organizations</i></h2>{worklist}{acts(A('/portfolio/', 'View all work', 'btn ghost'))}</div></section>
<section data-x="-.5" data-scatter=".2"><div class="half right rise"><h2>Digital growth for businesses in <i>Somalia</i></h2><p>Digital marketing, SEO, social media, paid campaigns, content and technology services built around measurable business goals.</p><div class="serv">{A('/somalia/digital-marketing-agency/', '<b>Digital Marketing Agency</b><span>SEO, campaigns, content, social media and digital strategy connected into one growth plan.</span>')}{A('/somalia/seo-services/', '<b>SEO Services</b><span>Technical SEO, content structure, local relevance and search visibility for Somali businesses.</span>')}{A('/somalia/social-media-marketing/', '<b>Social Media Marketing</b><span>Content planning, campaign support and practical social media management.</span>')}{A('/mogadishu/digital-marketing-agency/', '<b>Marketing in Mogadishu</b><span>Shaped around businesses serving customers and organizations in Mogadishu.</span>')}</div></div></section>
<section data-x=".5" data-scatter=".5"><div class="half rise"><h2>Events that <i>need to perform</i></h2><p>Zubrify supports conferences, launches, brand activations and corporate events with digital promotion, event technology, live content and production coordination.</p><ul class="ticks">{li(['Event marketing and audience growth', 'Live coverage: reels, interviews, highlights', 'LED, sound, streaming and registration', 'Brand activations and sponsor visibility'])}</ul>{acts(A('/events/', 'Explore events', 'btn ghost'))}</div></section>
<section class="glass" data-x="0"><div class="wrap"><h2 class="rise">Clear prices to <i>start from</i></h2><div class="grid four">{''.join(f'<div class="rise"><h3>{n}</h3><p style="font-size:clamp(40px,4.6vw,64px);font-weight:200;line-height:1.1;color:var(--ink);letter-spacing:-.03em">{p}</p><p>{d}</p></div>' for n, p, d in [('Brand starter', '$220', '5-7 working days'), ('Business website', '$350', '2 weeks, WordPress'), ('Growth SEO', '$300', 'Per month'), ('SEO + AI Search', '$450', 'Per month')])}</div>{acts(A('/pricing/', 'See all prices', 'btn ghost'))}<h2 class="rise" style="margin-top:17vh">Tools we <i>work with</i></h2><ul class="tools">{li(['Azure', 'AWS', 'Google Cloud', 'Kubernetes', 'Docker', 'VMware', 'Terraform', 'Ansible', 'Jenkins', 'Kafka'])}</ul></div></section>
<section class="glass" data-x="0"><div class="wrap"><h2 class="rise" style="margin-bottom:40px">Practical guides for <i>digital growth</i></h2>{posts([by[s] for s in ('digital-marketing-somalia-guide', 'cybersecurity-checklist-kenyan-smes', 'ai-business-automation-kenya-somalia', 'website-development-kenya-business-guide')])}{acts(A('/blog/', f'All {len(POSTS)} guides', 'btn ghost'))}</div></section>
<section id="land" data-x="0"><h2>Ready to transform <i>your business?</i></h2><p>Tell us what you are trying to achieve.</p>{acts(PROPOSAL, f'<a class="btn ghost" href="{WA}">WhatsApp {KE}</a>')}</section>
</div>''')

page('/services/', inner('/services/', top('Services built around <i>your business</i>', 'We help organizations plan, build, secure and grow their digital operations. Choose a focused engagement or combine services into one coordinated technology roadmap.', acts(PROPOSAL)) +
 f'<section><div class="wrap">{servlist}</div></section>' + sec('Delivery without <i>unnecessary complexity</i>', f'<ul class="list">{li(["Business-first strategy", "Security by design", "Regional understanding", "Clear delivery process", "Scalable solutions", "Ongoing support"])}</ul>') + end(), .14, .3))

page('/about/', inner('/about/', top('Technology built around <i>real business needs</i>', 'Zubrify is a technology and digital solutions company serving businesses and organizations across Kenya and Somalia.') +
 '''<section><div class="wrap two"><h2 class="rise">One <i>delivery team</i></h2><div><p>We bring together software development, website development, cybersecurity, digital marketing, AI automation, IT consulting and media technology under one delivery team.</p><p>Our approach is practical: understand the business problem first, choose the right technology second, and build a solution that your team can actually operate and grow with.</p><p>Zubrify was built to help growing organizations access practical, modern technology without unnecessary complexity.</p></div></div></section>
<section><div class="wrap two"><h2 class="rise">Our <i>mission</i></h2><div><p>To help organizations use technology to operate more efficiently, reach customers more effectively and build stronger, more secure digital foundations.</p></div><h2 class="rise">Our <i>vision</i></h2><div><p>To become a trusted African technology partner for organizations building the next generation of digital businesses, services and institutions.</p></div></div></section>''' +
 sec('Why organizations <i>work with us</i>', f'<ul class="list">{li(["Business-first thinking", "Clear scope and communication", "Secure by design", "Regional market understanding", "Scalable technology", "Ongoing support"])}</ul>') + end(), .02, .16))

BRAND = [['$220', '5-7 working days', 'Complete Brand Starter', 'A complete starter identity with the core assets a business needs to launch or refresh professionally.', ['Primary and secondary logo system', 'Brand colour and typography direction', 'Business stationery templates', 'Social profile and cover artwork', 'Marketing template direction', 'Final print and digital files']]]
grp = lambda h, ps, p='': sec(h, '<div class="plans">' + ''.join(plan(*x) for x in ps) + '</div>', p)
page('/pricing/', inner('/pricing/', top('Clear scope. <i>Practical delivery.</i>', 'A clear starting point for common services. Final scope, integrations, content requirements and support needs are confirmed before work begins.') +
 grp('Brand and <i>websites</i>', BRAND + PLANS['website-development']) + grp('Search <i>visibility</i>', PLANS['digital-marketing-growth'] + PLANS['ai-business-automation'], 'AI visibility can be improved; placement cannot be guaranteed.') +
 '<section><div class="wrap two"><h2>Quoted <i>separately</i></h2><div><p>Domain, hosting, premium third-party tools, large product or data entry, photography, video and ongoing maintenance are quoted separately unless stated in the project proposal.</p></div></div></section>' + end(), .5, .64))

page('/portfolio/', inner('/portfolio/', top('Real digital work, <i>clearly presented</i>', 'Publicly accessible websites associated with Zubrify, alongside solution examples that show how we approach software and cybersecurity engagements.') +
 f'<section><div class="wrap"><h2>Live <i>websites</i></h2>{worklist}</div></section>' + sec('Solution <i>examples</i>', '<div class="serv">' + ''.join(A(f'/project/{s}/', f'<b>{e(n)}</b><span>Representative example of how we work, not a client project</span>') for s, n in EXAMPLES) + '</div>') + end(), .42, .56))
for s, n, d, img, u, f in LIVE:
    x = SEQ['project__' + s]; ps = [t for g, t in x if g == 'p' and len(t) > 90][:2]
    f = f or [t for g, t in x if g == 'li' and 'external' not in t][:7]
    page(f'/project/{s}/', inner('/portfolio/', top(ital(n), d, acts(f'<a class="btn" href="{u}">Visit live website</a>')) +
     f'<section><div class="wrap"><img class="shot" src="{{{{asset}}}}img/{img}" width="1280" height="800" alt="{e(n)} website home page"></div></section><section><div class="wrap two"><h2>About this <i>website</i></h2><div>{"".join(f"<p>{e(p)}</p>" for p in ps)}</div></div></section>' + (sec('What it <i>covers</i>', f'<ul class="list">{li(f)}</ul>') if f else '') + end(), .42, .52))
for s, n in EXAMPLES:
    x = SEQ['project__' + s]; ps = [t for g, t in x if g == 'p' and len(t) > 90]
    page(f'/project/{s}/', inner('/portfolio/', top(ital(n), 'A representative solution example: how we would approach this kind of engagement.') + f'<section><div class="wrap two"><h2>The <i>approach</i></h2><div>{"".join(f"<p>{e(p)}</p>" for p in ps[:3])}</div></div></section>' +
     sec('What it <i>includes</i>', f'<ul class="list">{li([t for g, t in x if g == "li"][:8])}</ul>', ' '.join(ps[3:4])) + end(), .42, .52))

page('/events/', inner('/events/', top('Events, experiences and <i>digital engagement</i>', 'Zubrify supports conferences, brand activations, public experiences and live productions with digital marketing, event technology, media coverage, audience engagement and on-ground coordination.', acts(A('/contact/', 'Plan an event', 'btn'))) +
 sec('What we <i>handle</i>', '<div class="grid">' + ''.join(f'<div class="rise"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in [('Event strategy & promotion', 'Campaign planning, audience targeting, content calendars, launch communications, countdowns and conversion-focused event marketing.'), ('Brand activations', 'Experience concepts, sponsor visibility, branded touchpoints, audience engagement and campaign integration.'), ('Digital & social coverage', 'Live posting, interviews, short-form content, highlights, speaker clips and post-event storytelling.'), ('AV & production coordination', 'LED screens, sound, lighting, technical crews, staging coordination and production support through trusted delivery teams.'), ('Registration & digital tools', 'Landing pages, online registration, QR workflows, attendee databases, lead capture and event communication systems.'), ('Sponsorship & partnership support', 'Partner packages, sponsor activation planning, visibility deliverables and digital reporting support.')]) + '</div>') +
 sec('Built for different <i>formats</i>', f'<ul class="list">{li(["Conferences, summits and institutional events", "Brand launches and commercial activations", "Food, lifestyle and community experiences", "Sports, fan and entertainment events", "Corporate and private experiences"])}</ul>') +
 sec('Upcoming <i>events</i>', '', 'No public event is currently announced. When the next one is confirmed, its date, venue and registration details will appear here.') + end('Planning an <i>event?</i>', 'Tell us the audience, location, date and what you want the event to achieve. We can help shape the digital, production and promotional scope.'), .62, .76))

opts = ''.join(f'<option>{e(n)}</option>' for _, n, _ in SERVICES) + '<option>Event support</option><option>Something else</option>'
page('/contact/', inner('/contact/', top('Tell us what <i>you need</i>', 'Share your goals, challenge or project requirements. Our team will review your request and guide you to the most relevant next step.') + f'''<section><div class="wrap two"><div><form id="enquiry"><label>Your name<input id="f-name" name="name" required autocomplete="name"></label><label>Company or organization<input id="f-company" name="company" autocomplete="organization"></label><label class="full">What do you need?<select id="f-service" name="service">{opts}</select></label><label class="full">Tell us about the project<textarea id="f-message" name="message" required></textarea></label><button class="btn full">Prepare my message</button></form><div id="ready" tabindex="-1" hidden><h3>Your message is ready. Choose how to send it:</h3><p id="text"></p>{acts('<a class="btn" id="wa" href="#">Send on WhatsApp</a>', '<a class="btn ghost" id="em" href="#">Send by email</a>')}</div></div>
<dl><div><dt>Kenya, phone and WhatsApp</dt><dd><a href="tel:+254794300380">{KE}</a></dd></div><div><dt>Somalia</dt><dd><a href="tel:+252612457652">{SO}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:info@zubrify.com">info@zubrify.com</a><br><a href="mailto:support@zubrify.com">support@zubrify.com</a></dd></div><div><dt>Offices</dt><dd>Nairobi, Kenya<br>Mogadishu, Somalia</dd></div><div><dt>Hours</dt><dd>Monday to Saturday, 8:00 AM to 5:00 PM<br>Closed on Sunday</dd></div></dl></div></section>''', .86, .94))

page('/blog/', inner('/blog/', top('Practical guides for <i>digital growth</i>', 'Digital marketing, website development, cybersecurity, AI automation, software and business technology.') +
 f'<section><div class="wrap"><div class="find"><label>Search the guides<input id="find" type="search" placeholder="Try: SEO, WhatsApp, NGO"></label><span id="count" role="status">{len(POSTS)} guides</span></div>{posts(POSTS)}<p id="none" hidden>No guide matches that search. Try a shorter word.</p></div></section>' + end(), .7, .82))

MONTHS = 'January February March April May June July August September October November December'.split()
def links(h): return re.sub(r'<a href="https://zubrify\.com(/[^"#]*)[^"]*"[^>]*>', lambda m: f'<a href="{{{{{m[1]}}}}}" data-in>', h)
for p in POSTS:
    y, m, d = p['date'].split('-')
    page(f'/{p["slug"]}/', inner('/blog/', top(e(p['title']), p['desc']) + f'<section><article class="wrap"><div class="prose" style="margin-inline:auto"><p>Zubrify Team, {int(d)} {MONTHS[int(m) - 1]} {y}</p>{links(p["html"])}</div></article></section>' + end(), .7, .8), f'{p["title"]} | Zubrify')
for k, t in (('privacy-policy', 'Privacy <i>policy</i>'), ('store-terms', 'Store <i>terms</i>')):
    s = SEQ[k]; i = next(q for q, x in enumerate(s) if x[0] == 'p')
    page(f'/{k}/', inner(f'/{k}/', top(t) + '<section><div class="wrap"><div class="prose">' + ''.join(f'<{"p" if g == "div" else g}>{e(x)}</{"p" if g == "div" else g}>' for g, x in s[i:]) + '</div></div></section>', .3, .36))
page('/404/', inner('/404/', top('This page went <i>under</i>', 'The address may have changed.', acts(A('/', 'Go to the home page', 'btn')))), 'Page not found | Zubrify', 'Page not found')

# ---------- shell ----------
NAV = [('/services/', 'Services'), ('/portfolio/', 'Work'), ('/pricing/', 'Pricing'), ('/somalia/', 'Somalia'), ('/events/', 'Events'), ('/blog/', 'Guides'), ('/about/', 'About')]
nav = lambda extra='': '<nav aria-label="Main">' + ''.join(f'<a href="{{{{{p}}}}}" data-in data-path="{p}">{t}</a>' for p, t in NAV) + extra + '</nav>'
SHOP = f'<a href="{SITE}/store/">Shop</a>'
org = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Zubrify', 'url': SITE + '/', 'email': 'info@zubrify.com', 'telephone': '+254794300380', 'areaServed': ['Kenya', 'Somalia'], 'image': SITE + '/img/share.png'})
def shell(p, main, path, preview=False):
    url = SITE + path; robots = '<meta name="robots" content="noindex">' if path == '/404/' or preview else ''
    head = f'<meta name="claude:search" content="Full website preview for Zubrify, a technology company in Kenya and Somalia. A 3D logo falls through a dark basalt canyon to water as you scroll. Includes services, work, pricing, guides and contact pages.">' if preview else f'<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:title" content="{e(p["title"])}"><meta property="og:description" content="{e(p["desc"])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/share.png"><meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">{org}</script>'
    return f'''<!DOCTYPE html>
<html lang="en"{' data-preview' if preview else ''}><head><meta charset="utf-8"><title>{e(p["title"])}</title>
{head}
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(p["desc"])}"><meta name="theme-color" content="#06040c">{robots}
<link rel="icon" href="{{{{asset}}}}img/icon.svg" type="image/svg+xml"><link rel="preload" href="{{{{asset}}}}fonts/outfit.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{{{{asset}}}}style.css"><noscript><style>.rise{{opacity:1;transform:none}}</style></noscript></head><body>
<a class="skip" href="#main">Skip to content</a><canvas id="scene" aria-hidden="true"></canvas><div id="veil"></div>
<header>{logo}{nav()}{A('/contact/', 'Request a proposal', 'btn cta')}<button class="btn ghost" id="open" aria-haspopup="dialog">Menu</button></header>
<dialog id="menu" aria-label="Menu" data-lenis-prevent><button class="btn ghost" id="close">Close</button>{nav(SHOP + A('/contact/', 'Contact'))}{PROPOSAL}</dialog>
<main id="main" tabindex="-1">{main}</main>
<footer><div class="cols"><div>{logo}<p>Technology for growth across Kenya and Somalia.</p><a href="{WA}">{KE}</a><a href="mailto:info@zubrify.com">info@zubrify.com</a></div>
<div><h3>Services</h3>{''.join(A(f'/service/{s}/', e(n)) for s, n, _ in SERVICES)}</div>
<div><h3>Company</h3>{A('/about/', 'About')}{A('/portfolio/', 'Portfolio')}{A('/pricing/', 'Pricing')}{A('/events/', 'Events')}{A('/blog/', 'Guides')}{SHOP}{A('/contact/', 'Contact')}</div>
<div><h3>Somalia</h3>{''.join(A(f'/{p_}/', e(t)) for p_, t in REGION)}</div></div>
<div class="base"><span>Copyright © 2026 Zubrify. All rights reserved.</span><span>{A('/privacy-policy/', 'Privacy policy')} &nbsp; {A('/store-terms/', 'Store terms')}</span></div></footer>
<script type="application/json" id="blades">{json.dumps(LOGO['blades'])}</script><script type="module" src="{{{{asset}}}}main.js"></script></body></html>'''

missing = set()
def resolve(html, path, preview):
    up = '' if preview else ('/' if path == '/404/' else '../' * path.strip('/').count('/') + ('../' if path != '/' else ''))
    def sub(m):
        t = m[1]
        if t == 'asset': return up
        if t not in PAGES: missing.add((path, t)); return SITE + t
        if preview: return '#' + (t.strip('/').replace('/', '-') or 'home')
        return (up + t.lstrip('/')) or './'
    return re.sub(r'\{\{([^{}]+)\}\}', sub, html)

icon = mark.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ')
for d in ('dist', 'preview'):
    shutil.rmtree(d, ignore_errors=True); shutil.copytree('src', d); Path(d, 'img/icon.svg').write_text(icon)
for path, p in PAGES.items():
    f = Path('dist', '404.html') if path == '/404/' else Path('dist', path.strip('/'), 'index.html')
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(resolve(shell(p, p['html'], path), path, False), 'utf8')
Path('dist/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p in PAGES if p != '/404/') + '</urlset>')
Path('dist/robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
Path('preview/index.html').write_text(resolve(shell({**PAGES['/'], 'title': 'Zubrify 3D website'}, PAGES['/']['html'], '/', True), '/', True), 'utf8')
rows = [dict(k=p.strip('/').replace('/', '-'), t=v['title'], h=resolve(v['html'], p, True)) for p, v in PAGES.items() if p != '/']
Path('preview/pages.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]', 'utf8')
print(len(PAGES), 'pages;', 'links kept on the live site:', sorted({t for _, t in missing}))
