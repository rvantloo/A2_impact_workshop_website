#!/usr/bin/env python3
"""Builds index.html from the text files in content/. Run: python3 build.py"""
import re
from html import escape as e
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
C = ROOT / "content"


def lines(name):
    out = []
    for l in (C / name).read_text(encoding="utf-8").splitlines():
        l = l.strip()
        if l and not l.startswith("#"):
            out.append(l)
    return out


def cat_class(c):
    return re.sub(r"\W", "", c.lower())


def tag(c):
    return f'<span class="tag {cat_class(c)}">{e(c)}</span>' if c else ""


# Intro: line 1 title, line 2 subtitle, rest paragraphs
intro = (C / "intro.txt").read_text(encoding="utf-8").strip().splitlines()
title, subtitle = intro[0].strip(), intro[1].strip()
tab_title = lines("tab_title.txt")
if len(tab_title) != 1:
    raise ValueError("tab_title.txt must contain one line with the browser tab title")
event_details = lines("event.txt")
if len(event_details) != 1:
    raise ValueError("event.txt must contain one line with the event date and location")
if not (ROOT / "assets" / "workshop.ics").is_file():
    raise FileNotFoundError("assets/workshop.ics is required for the calendar download")
paras = ["\n".join(line.strip() for line in p.strip().splitlines())
         for p in "\n".join(intro[2:]).split("\n\n") if p.strip()]
intro_html = ""
for p in paras:
    parts = re.split(r"(\*\*[^*\n]+\*\*)", p)
    text = "".join(f"<strong>{e(part[2:-2])}</strong>" if i % 2 else e(part)
                   for i, part in enumerate(parts))
    intro_html += f"<p>{text}</p>"

# Workshop activities: title | description | icon filename
activities = ""
for number, line in enumerate(lines("activities.txt"), 1):
    parts = [part.strip() for part in line.split("|")]
    if len(parts) != 3 or not all(parts):
        raise ValueError(f"Invalid activity {number}: expected title | description | icon filename")
    activity_title, description, icon = parts
    if Path(icon).name != icon or not (ROOT / "assets" / icon).is_file():
        raise ValueError(f"Invalid icon for activity {number}: {icon!r} must be a file in assets/")
    activities += (f'<li class="activity-card"><div class="activity-header">'
                   f'<span class="activity-number" aria-hidden="true">{number}</span>'
                   f'<img class="activity-icon" src="assets/{e(quote(icon, safe=""))}" alt="">'
                   f'</div>'
                   f'<h3>{e(activity_title)}</h3><p>{e(description)}</p></li>\n')

# Schedule
rows = ""
for l in lines("schedule.txt"):
    p = [x.strip() for x in l.split("|")] + ["", ""]
    cls = ' class="empty"' if "to be announced" in p[1].lower() else ""
    rows += f"<tr><td>{e(p[0])}</td><td{cls}>{e(p[1])}</td><td>{e(p[2])}</td></tr>\n"

# Speakers
cards = ""
for l in lines("speakers.txt"):
    c, name, role, bio = ([x.strip() for x in l.split("|", 3)] + ["", "", "", ""])[:4]
    cards += (f'<article class="card"><div class="avatar"></div>{tag(c)}'
              f'<h3>{e(name)}</h3><p class="role">{e(role)}</p><p>{e(bio)}</p></article>\n')

# Contacts: name : email
contacts = ""
for number, line in enumerate(lines("contact.txt"), 1):
    name, separator, email = line.partition(":")
    name, email = name.strip(), email.strip()
    if (not name or not separator or email.count("@") != 1
            or any(not part for part in email.split("@")) or any(c.isspace() for c in email)):
        raise ValueError(f"Invalid contact {number}: expected name: email")
    contacts += f'<li><strong>{e(name)}</strong><a href="mailto:{e(quote(email, safe="@"))}">{e(email)}</a></li>\n'

# Sources: "# CATEGORY: x" headings, then "type | title | url | description"
src = ""
open_list = False
for raw in (C / "sources.txt").read_text(encoding="utf-8").splitlines():
    raw = raw.strip()
    if not raw:
        continue
    m = re.match(r"#\s*CATEGORY:\s*(.*)", raw)
    if m:
        if open_list:
            src += "</ul>\n"
        category = m.group(1)
        src += f'<h3 class="cat">{e(category)}</h3>\n<ul class="sources source-{e(cat_class(category))}">\n'
        open_list = True
        continue
    if raw.startswith("#"):
        continue
    t, name, url, desc = ([x.strip() for x in raw.split("|", 3)] + ["", "", "", ""])[:4]
    if not url.startswith("http") and url:
        desc = f"{desc} {url}".strip()
    content = f'<span class="type">{e(t)}</span><strong>{e(name)}</strong><span class="desc">{e(desc)}</span>'
    if url.startswith("http"):
        src += f'<li><a class="source-content" href="{e(url)}">{content}</a></li>\n'
    else:
        src += f'<li><div class="source-content">{content}</div></li>\n'
if open_list:
    src += "</ul>\n"

# Subscribe: line 1 heading, line 2 button label, rest text
sub = (C / "subscribe.txt").read_text(encoding="utf-8").strip().splitlines()
sub_head, sub_btn = sub[0].strip(), sub[1].strip()
sub_text = "".join(f"<p>{e(p.strip())}</p>" for p in "\n".join(sub[2:]).split("\n\n") if p.strip())
sub_link = (C / "subscribe_link.txt").read_text(encoding="utf-8").strip().splitlines()[0].strip()

css = (C / "style.css").read_text(encoding="utf-8")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(tab_title[0])}</title>
<link rel="icon" type="image/png" sizes="64x64" href="assets/favicon.png">
<style>{css}</style>
</head>
<body>
<!-- GENERATED by build.py from content/ - edit the text files, not this file -->
<header class="intro">
  <div class="intro-content">
    <h1>{e(title)}</h1>
    <p><strong>{e(subtitle)}</strong></p>
    <div class="header-actions">
      <a class="button calendar-button" href="assets/workshop.ics" download>Download calender invite: · {e(event_details[0])}</a>
      <a class="button" href="{e(sub_link)}" target="_blank" rel="noopener">Register now</a>
    </div>
  </div>
</header>
<nav>
  <a href="#subscribe">Subscribe</a>
  <a href="#speakers">Speakers</a>
  <a href="#schedule">Schedule</a>
  <a href="#contact">Contact</a>
  <a href="#sources">Sources</a>
</nav>
<main>
<section class="workshop-intro" aria-label="Workshop overview">
  {intro_html}
  <ol class="activities">
{activities}  </ol>
</section>
<section id="subscribe">
  <div class="subscribe">
    <h2>{e(sub_head)}</h2>
    {sub_text}
    <a class="button" href="{e(sub_link)}" target="_blank" rel="noopener">{e(sub_btn)}</a>
  </div>
</section>
<section class="pathways" aria-label="Pathways to climate impact">
  <img src="assets/climate-impact-pathways.png" alt="Illustration of pathways to climate impact through policy and regulation, innovation, and behaviour change. Save the date: 20 April.">
</section>
<section id="speakers">
  <h2>Speakers</h2>
  <div class="grid">
{cards}  </div>
</section>
<section id="schedule">
  <h2>Schedule</h2>
  <table>
    <thead><tr><th>Time</th><th>Session</th><th>Speaker</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>
</section>
<section id="contact">
  <h2>Contact</h2>
  <p>For questions about the workshop, please feel free to contact us:</p>
  <ul class="contact-list">
{contacts}  </ul>
</section>
<section id="sources">
  <h2>Sources</h2>
{src}</section>
</main>
<footer>
  <div class="footer-logos">
    <img src="assets/wur-logo.png" alt="Wageningen University &amp; Research">
    <img src="assets/wimek-logo.jpeg" alt="WIMEK Graduate School">
  </div>
  <p>{e(title)}</p>
</footer>
</body>
</html>
"""
(ROOT / "index.html").write_text(html, encoding="utf-8")
print("index.html written")
