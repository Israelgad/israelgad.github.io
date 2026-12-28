"""Generate the academic website from site-data.json."""
import html
import json
import shutil
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
shutil.copytree(ROOT / 'static', DIST, dirs_exist_ok=True)
data = json.loads((ROOT / 'site-data.json').read_text(encoding='utf-8'))
origin = data['site_url'].rstrip('/')
esc = html.escape
arrow = '<span aria-hidden="true">↗</span>'
ordered = sorted(data['papers'], key=lambda p: (p['type'] != 'publication', -int(p['year'] or 0)))
featured = next(p for p in ordered if p['id'] == 'fiscal-reform')


def external(url, label, css='text-link', extra=''):
    return f'<a class="{css}" href="{esc(url, quote=True)}" target="_blank" rel="noopener noreferrer" {extra}>{esc(label)} {arrow}</a>'


def paper_tags(paper):
    tags = ''.join(f'<li>{esc(tag)}</li>' for tag in paper.get('tags', []))
    return f'<ul class="paper-tags" aria-label="Paper topics">{tags}</ul>' if tags else ''


def paper_html(p):
    language = p.get('language', 'en')
    label = '<span class="language-note">In German</span>' if language == 'de' else ''
    link = external(p['url'], p['linkLabel'], extra=f'aria-label="{esc(p["linkLabel"] + ": " + p["title"], quote=True)}"') if p['url'] else ''
    return f'''<article class="paper" id="paper-{p['id']}">
      <div class="paper-year">{esc(p['year']) if p['year'] else '—'}</div>
      <div class="paper-body"><h3 lang="{language}">{esc(p['title'])}</h3>
        <p class="paper-authors">{esc(p['coauthors'])}</p><p class="paper-venue">{esc(p['venue'])}</p>
        {paper_tags(p)}
        <div class="paper-links">{link}{label}</div>
        <details class="abstract"><summary>Read abstract <span aria-hidden="true">+</span></summary><p lang="{language}">{esc(p['abstract'])}</p></details>
      </div>
    </article>'''


def shell(active, content, title, description):
    navigation = []
    for key, path, label in [('home', '/', 'Home'), ('about', 'about.html', 'About'), ('research', 'research.html', 'Research'), ('teaching', 'teaching.html', 'Teaching & activities')]:
        current = ' aria-current="page"' if key == active else ''
        navigation.append(f'<a href="{path}"{current}>{label}<span aria-hidden="true">↗</span></a>')
    navigation.append(external(data['cv'], 'Curriculum vitae', 'cv-link', 'aria-label="Curriculum vitae (PDF)"'))
    profiles = ''.join(external(p['url'], p['label']) for p in data['profiles'])
    filename = {'home': '', 'about': 'about.html', 'research': 'research.html', 'teaching': 'teaching.html'}[active]
    verification = data.get('google_site_verification', '')
    verification_meta = f'<meta name="google-site-verification" content="{esc(verification, quote=True)}">' if verification else ''
    profile_schema = ''
    if active == 'home':
        profile = {
            '@context': 'https://schema.org',
            '@type': 'ProfilePage',
            'url': origin + '/',
            'mainEntity': {
                '@type': 'Person', '@id': origin + '/#person',
                'name': data['name'], 'url': origin + '/',
                'image': origin + '/assets/original-0.jpg',
                'description': data['bio'],
                'affiliation': {'@type': 'Organization', 'name': data['affiliation']},
                'sameAs': [p['url'] for p in data['profiles']],
            },
        }
        profile_json = json.dumps(profile, ensure_ascii=False).replace('<', '\\u003c')
        profile_schema = f'<script type="application/ld+json">{profile_json}</script>'
    return f'''<!doctype html>
<html lang="en"><head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title><meta name="description" content="{esc(description, quote=True)}">
  <meta name="theme-color" content="#082b3e">
  <meta name="robots" content="index, follow, max-image-preview:large">
{verification_meta}
{profile_schema}
  <meta property="og:type" content="website"><meta property="og:title" content="{esc(title, quote=True)}">
  <meta property="og:description" content="{esc(description, quote=True)}"><meta property="og:url" content="{origin}/{filename}">
  <meta property="og:image" content="{origin}/assets/original-0.jpg">
  <link rel="canonical" href="{origin}/{filename}"><link rel="icon" href="assets/favicon.svg?v=valencia-20261207" type="image/svg+xml">
  <link rel="stylesheet" href="styles.css?v=research-topics"><script src="script.js?v=site-header" defer></script>
</head><body data-page="{active}">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header"><div class="header-inner">
    <a class="identity" href="/" aria-label="Israel García Domínguez, home">{esc(data['name'])}<span class="identity-dot" aria-hidden="true">.</span></a>
    <button class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="site-navigation" hidden><span>Menu</span><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18"/></svg></button>
    <nav class="site-nav" id="site-navigation" aria-label="Main navigation">{''.join(navigation)}</nav>
  </div></header>
  <div class="page-wrap"><main id="main" class="content" tabindex="-1">{content}</main>
  <footer class="site-footer"><div><span>© {date.today().year} {esc(data['name'])}</span><a href="mailto:{esc(data['email'])}">Email {arrow}</a></div><div class="profile-links">{profiles}</div></footer></div>
</body></html>'''


home_projects = ''.join(f'<li><span>{esc(project["topic"])}</span><h3>{esc(project["title"])}</h3></li>' for project in data['projects'])
home = f'''
<section class="home-intro" aria-labelledby="name">
  <div class="intro-copy">
    <p class="eyebrow">Postdoctoral researcher <span aria-hidden="true">/</span> Thünen Institute</p>
    <h1 id="name">Israel García<br>Domínguez<span class="title-dot" aria-hidden="true">.</span></h1>
    <p class="home-lead">{esc(data['intro'])}</p>
    <div class="introduction"><p>{esc(data['bio'])}</p><p>{esc(data['methods'])}</p></div>
    <div class="home-actions"><a class="button" href="research.html">Explore my research <span aria-hidden="true">↗</span></a>{external(data['cv'], 'View CV')}</div>
    <p class="current-note"><span>October 2026</span> Visiting researcher at Universitat de Valencia. <a href="about.html">More about me <span aria-hidden="true">↗</span></a></p>
  </div>
  <div class="intro-visual">
    <img class="municipal-map" src="assets/spain-municipalities.webp" alt="" width="1100" height="860">
    <div class="intro-portrait"><img src="assets/original-0.jpg" alt="Portrait of Israel García Domínguez" width="551" height="720" fetchpriority="high"></div>
    <p class="map-credit">Map adapted from <a href="https://www.geoboundaries.org/api/current/gbOpen/ESP/ADM3/">IGN / geoBoundaries</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
  </div>
  <ul class="research-topics" aria-label="Research interests">{''.join(f'<li>{esc(interest)}</li>' for interest in data['research_interests'])}</ul>
</section>
<section class="featured-section" aria-labelledby="featured-title">
  <div class="section-heading"><p class="eyebrow">Research in focus</p><a class="text-link" href="research.html">All research <span aria-hidden="true">↗</span></a></div>
  <div class="featured-grid"><div class="featured-copy"><p class="publication-label">Latest publication · {esc(featured['year'])}</p><h2 id="featured-title">{esc(featured['title'])}</h2><p class="featured-venue">{esc(featured['venue'])}</p>{paper_tags(featured)}<p class="featured-summary">After Spain’s municipal reform, municipalities with a higher share of female politicians made smaller cuts to social services spending.</p><div class="featured-links">{external(featured['url'], 'Read the article')}<a class="text-link" href="research.html#paper-{featured['id']}">Abstract <span aria-hidden="true">↗</span></a></div></div>
  <figure class="research-figure"><a href="assets/fiscal-reform-figure1.png" target="_blank" rel="noopener" aria-label="Open the full-size figure"><img src="assets/fiscal-reform-figure1.png" alt="Estimated effect of the reform on social services spending becomes less negative as the share of female politicians rises. The shaded band shows a 95% confidence interval." width="1405" height="1009" loading="lazy"></a><figcaption>Figure 1 · García &amp; Hayo (2026). <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>.</figcaption></figure></div>
</section>
<section class="home-projects" aria-labelledby="home-projects-title">
  <div class="group-heading"><h2 id="home-projects-title">Current projects</h2><a class="text-link" href="research.html#projects">Project summaries <span aria-hidden="true">↗</span></a></div>
  <ul>{home_projects}</ul>
</section>
<section class="home-contact" id="contact" aria-labelledby="contact-title"><div><p class="eyebrow">Contact</p><h2 id="contact-title">Let’s talk research<span class="title-dot" aria-hidden="true">.</span></h2></div><a class="contact-email" href="mailto:{esc(data['email'])}">{esc(data['email'])} <span aria-hidden="true">↗</span></a></section>
'''

publications = ''.join(paper_html(p) for p in ordered if p['type'] == 'publication')
working = ''.join(paper_html(p) for p in ordered if p['type'] == 'working')
projects = ''.join(f'''<article class="project"><p class="eyebrow">{esc(p['topic'])}</p><h3>{esc(p['title'])}</h3><p>{esc(p['description'])}</p>{external(p['url'], 'About the project') if p['url'] else ''}</article>''' for p in data['projects'])
research = f'''
<header class="page-heading"><p class="eyebrow">Research</p><h1>Policy, politics<br>&amp; institutions<span class="title-dot" aria-hidden="true">.</span></h1><p>Publications, working papers, and the questions I’m exploring.</p><nav class="section-nav" aria-label="Research sections"><a href="#publications">Publications</a><a href="#working-papers">Working papers</a><a href="#projects">Current projects</a></nav></header>
<section class="research-group" id="publications" aria-labelledby="publications-title"><div class="group-heading"><h2 id="publications-title">Publications</h2><span>{sum(p['type'] == 'publication' for p in ordered):02d}</span></div>{publications}</section>
<section class="research-group" id="working-papers" aria-labelledby="working-title"><div class="group-heading"><h2 id="working-title">Working papers</h2><span>{sum(p['type'] == 'working' for p in ordered):02d}</span></div>{working}</section>
<section class="projects-section" id="projects" aria-labelledby="projects-title"><div class="group-heading"><h2 id="projects-title">Current projects</h2></div><div class="project-grid">{projects}</div></section>
'''

courses = ''.join(f'<tr><th scope="row">{esc(t["course"])}</th><td>{esc(t["level"])}</td><td>{esc(t["years"])}</td></tr>' for t in data['teaching'])
refereeing = ''.join(f'<li>{esc(journal)}</li>' for journal in data['refereeing'])
conference_rows = [f'<li><div><h3>{esc(event["event"])}</h3><p>{esc(event["place"])}</p></div><time>{esc(event["date"])}</time></li>' for event in data['conferences']]
teaching = f'''
<header class="page-heading"><p class="eyebrow">Academic activities</p><h1>Teaching<br>&amp; service<span class="title-dot" aria-hidden="true">.</span></h1><p>From introductory empirical research to doctoral econometrics.</p></header>
<section class="courses-section" aria-labelledby="courses-title"><div class="group-heading"><h2 id="courses-title">Teaching</h2></div><table class="courses"><caption class="sr-only">Courses taught, degree level, and years</caption><thead><tr><th scope="col">Course</th><th scope="col">Level</th><th scope="col">Years</th></tr></thead><tbody>{courses}</tbody></table></section>
<section class="service-grid" aria-label="Academic service and research training"><article><p class="eyebrow">Academic service</p><h2>Journal refereeing</h2><ul class="journal-list">{refereeing}</ul></article><article><p class="eyebrow">Research training · {esc(data['training']['dates'])}</p><h2>{esc(data['training']['title'])}</h2><p>EMF programme at Philipps-Universität Marburg: training in developing funding applications and managing research projects.</p>{external('https://www.uni-marburg.de/en/mara/program/programs-certificates/designing-and-managing-research-projects', 'About the programme')}</article></section>
<section class="conference-section" aria-labelledby="conferences-title"><div class="group-heading"><h2 id="conferences-title">Conferences &amp; workshops</h2></div><ul class="conference-list">{''.join(conference_rows[:3])}</ul><details class="earlier-activities"><summary>Earlier conferences &amp; workshops <span aria-hidden="true">+</span></summary><ul class="conference-list">{''.join(conference_rows[3:])}</ul></details></section>
'''

education_rows = ''.join(f'<article class="timeline-entry"><p class="timeline-date">{esc(entry["dates"])}</p><div><h3>{esc(entry["qualification"])}</h3><p class="timeline-institution">{esc(entry["institution"])}</p><p class="timeline-detail">{esc(entry["detail"])}</p></div></article>' for entry in data['education'])
experience_rows = ''.join(f'<article class="timeline-entry"><p class="timeline-date">{esc(entry["dates"])}</p><div><h3>{esc(entry["role"])}</h3><p class="timeline-institution">{esc(entry["institution"])}</p></div></article>' for entry in data['experience'])
skills_rows = ''.join(f'<div><dt>{esc(entry["name"])}</dt><dd>{esc(entry["detail"])}</dd></div>' for entry in data['skills'])
language_rows = ''.join(f'<div><dt>{esc(entry["name"])}</dt><dd>{esc(entry["detail"])}</dd></div>' for entry in data['languages'])
about = f'''
<header class="page-heading"><p class="eyebrow">About</p><h1>Background<br>&amp; experience<span class="title-dot" aria-hidden="true">.</span></h1><p>An academic career in economics, with experience in research, teaching, and the financial sector.</p><nav class="section-nav" aria-label="About sections"><a href="#experience">Experience</a><a href="#education">Education</a><a href="#skills">Skills &amp; languages</a></nav></header>
<section class="timeline-section" id="experience" aria-labelledby="experience-title"><div class="group-heading"><h2 id="experience-title">Experience</h2></div>{experience_rows}</section>
<section class="timeline-section" id="education" aria-labelledby="education-title"><div class="group-heading"><h2 id="education-title">Education</h2></div>{education_rows}</section>
<section class="skills-section" id="skills" aria-label="Skills and languages"><div><p class="eyebrow">Tools &amp; methods</p><h2>Skills</h2><dl class="skills-list">{skills_rows}</dl></div><div><p class="eyebrow">Communication</p><h2>Languages</h2><dl class="skills-list">{language_rows}</dl></div></section>
<section class="cv-download" aria-labelledby="cv-title"><div><p class="eyebrow">Curriculum vitae</p><h2 id="cv-title">The full picture<span class="title-dot" aria-hidden="true">.</span></h2><p>Updated {esc(data['cv_updated'])} · PDF</p></div>{external(data['cv'], 'View full CV', 'button')}</section>
'''

pages = {
    'index.html': shell('home', home, data['name'] + ' — Economist', 'Israel García Domínguez, economist and postdoctoral researcher at the Thünen Institute. Research in public economics, political economy, and environmental policy.'),
    'about.html': shell('about', about, 'About — ' + data['name'], 'Education, research experience, skills, and languages of economist Israel García Domínguez.'),
    'research.html': shell('research', research, 'Research — ' + data['name'], 'Publications, working papers, and current research projects by Israel García Domínguez.'),
    'teaching.html': shell('teaching', teaching, 'Teaching & Activities — ' + data['name'], 'Teaching in econometrics, macroeconomics and microeconomics, academic service, and research training.'),
}
for filename, page in pages.items():
    (DIST / filename).write_text(page, encoding='utf-8')
ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
sitemap = ET.Element('{http://www.sitemaps.org/schemas/sitemap/0.9}urlset')
for filename in pages:
    entry = ET.SubElement(sitemap, '{http://www.sitemaps.org/schemas/sitemap/0.9}url')
    ET.SubElement(entry, '{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text = origin + '/' + ('' if filename == 'index.html' else filename)
ET.indent(sitemap)
ET.ElementTree(sitemap).write(DIST / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
(DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {origin}/sitemap.xml\n', encoding='utf-8')
(DIST / '.nojekyll').touch()
(DIST / '404.html').write_text('''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found — Israel García Domínguez</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="/styles.css"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"></head>
<body><main class="content"><p class="eyebrow">404</p><h1>Page not found.</h1><p>The address may have changed.</p><a class="button" href="/">Return to the homepage</a></main></body></html>''', encoding='utf-8')
print('Built Home, About, Research, and Teaching & Activities. Personal email used; no phone numbers displayed.')
