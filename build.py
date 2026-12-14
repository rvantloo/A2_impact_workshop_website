#!/usr/bin/env python3
"""Builds index.html from the text files in content/. Run: python3 build.py"""
import json
import re
from html import escape as e
from pathlib import Path
from urllib.parse import quote, urlsplit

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


def format_intro(text):
    parts = re.split(r"(\*\*[^*\n]+\*\*|\[[^\]\n]+\]\([^) \n]+\))", text)
    rendered = []
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            rendered.append(f"<strong>{e(part[2:-2])}</strong>")
        elif part.startswith("["):
            match = re.fullmatch(r"\[([^\]\n]+)\]\(([^)\s]+)\)", part)
            label, url = match.groups()
            parsed_url = urlsplit(url)
            if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
                raise ValueError(f"Invalid intro link URL: {url!r}; expected an absolute HTTP(S) URL")
            rendered.append(
                f'<a href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a>'
            )
        else:
            rendered.append(e(part))
    return "".join(rendered)


visibility = json.loads((C / "visibility.json").read_text(encoding="utf-8"))
if (not isinstance(visibility, dict)
        or set(visibility) != {"sources", "schedule", "speakers"}
        or any(not isinstance(value, bool) for value in visibility.values())):
    raise ValueError("visibility.json must contain only sources, schedule and speakers as booleans")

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
    detail_lines = p.splitlines()
    details = {}
    detail_titles = {}
    extras = []
    is_event_details = any(
        re.match(r"- \*\*(What|When|Where)\??\*\*:", line) for line in detail_lines
    )
    if is_event_details:
        for line in detail_lines:
            match = re.fullmatch(r"- \*\*(What|When|Where)\??\*\*:\s*(.*)", line)
            if match:
                detail_title, value = match.groups()
                label = detail_title.rstrip("?")
                if label in details:
                    raise ValueError(f"Duplicate {label!r} field in intro event details")
                details[label] = value
                detail_titles[label] = detail_title
            elif line.startswith("+ "):
                extras.append(line[2:])
            elif line.strip():
                raise ValueError(f"Invalid intro event detail line: {line!r}")
        if set(details) != {"What", "When", "Where"}:
            raise ValueError("Intro event details must include What, When and Where")
        extras_html = ""
        if extras:
            extras_html = (
                '<article class="event-detail"><h3>Extras</h3><ul>'
                + "".join(
                f"<li>{format_intro(extra)}</li>" for extra in extras
                )
                + "</ul></article>\n"
            )
        intro_html += (
            '<div class="event-details" aria-label="Workshop details">\n'
            f'<article class="event-detail"><h3>{e(detail_titles["What"])}</h3><p>{format_intro(details["What"])}</p></article>\n'
            f'<article class="event-detail"><h3>{e(detail_titles["When"])}</h3><p>{format_intro(details["When"])}</p></article>\n'
            f'<article class="event-detail"><h3>{e(detail_titles["Where"])}</h3><p>{format_intro(details["Where"])}</p></article>\n'
            f'{extras_html}'
            '</div>\n'
        )
    else:
        intro_html += f"<p>{format_intro(p)}</p>"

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
    cards += (f'<details class="card speaker-card"><summary>{tag(c)}'
              f'<h3>{e(name)}</h3><span class="role">{e(role)}</span></summary>'
              f'<p>{e(bio)}</p></details>\n')

# About us: general text, followed by name | introduction | email
about_us = lines("about_us.txt")
if len(about_us) != 4:
    raise ValueError("about_us.txt must contain one general introduction and three organizer entries")
about_us_intro = about_us[0]
about_us_cards = ""
for number, line in enumerate(about_us[1:], 1):
    parts = [part.strip() for part in line.split("|", 2)]
    if len(parts) != 3:
        raise ValueError(f"Invalid organizer {number}: expected name | introduction | email")
    name, introduction, email = parts
    if (not name or not introduction or email.count("@") != 1
            or any(not part for part in email.split("@")) or any(c.isspace() for c in email)):
        raise ValueError(f"Invalid organizer {number}: expected name | introduction | valid email")
    about_us_cards += (
        f'<article class="card"><h3>{e(name)}</h3><p>{e(introduction)}</p>'
        f'<p class="about-us-contact">contact: '
        f'<a href="mailto:{e(quote(email, safe="@"))}">{e(email)}</a></p></article>\n'
    )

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

speakers_html = (f'<div class="grid speaker-grid">\n{cards}'
                 '<article class="card"><h3>More to follow</h3>'
                 '<p>More speakers will be announced later.</p></article>\n'
                 '  </div>') if visibility["speakers"] else "<p>Will be announced.</p>"
schedule_html = f"""<table>
    <thead><tr><th>Time</th><th>Session</th><th>Speaker</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>""" if visibility["schedule"] else "<p>Will be announced.</p>"
sources_nav = '  <a href="#sources">Sources</a>\n' if visibility["sources"] else ""
sources_section = f'<section id="sources">\n  <h2>Sources</h2>\n{src}</section>\n' if visibility["sources"] else ""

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
  <a href="#about-workshop">About the workshop</a>
  <a href="#subscribe">Subscribe</a>
  <a href="#speakers">Speakers</a>
  <a href="#schedule">Schedule</a>
  <a href="#about-us">About us</a>
{sources_nav}</nav>
<main>
<section class="workshop-intro" id="about-workshop" aria-labelledby="about-workshop-title">
  <h2 id="about-workshop-title">About the workshop</h2>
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
  {speakers_html}
</section>
<section id="schedule">
  <h2>Schedule</h2>
  {schedule_html}
</section>
<section id="about-us">
  <h2>About us</h2>
  <p>{e(about_us_intro)}</p>
  <div class="grid about-us-grid">
{about_us_cards}  </div>
</section>
{sources_section}</main>
<footer>
  <div class="footer-logos">
    <img src="assets/wur-logo.png" alt="Wageningen University &amp; Research">
    <img src="assets/wimek-logo.jpeg" alt="WIMEK Graduate School">
  </div>
  <p>{e(title)}</p>
</footer>
<script>
  document.querySelectorAll(".speaker-card").forEach((card) => {{
    const summary = card.querySelector("summary");
    let pinned = false;
    summary.addEventListener("pointerenter", (event) => {{
      if (event.pointerType !== "touch") card.open = true;
    }});
    card.addEventListener("pointerleave", (event) => {{
      if (event.pointerType !== "touch" && !pinned) card.open = false;
    }});
    summary.addEventListener("click", (event) => {{
      event.preventDefault();
      pinned = !pinned;
      card.open = pinned;
    }});
  }});
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(html, encoding="utf-8")
print("index.html written")
