# Making Climate Impact – Workshop Website

A simple, dependency-free one-page website for organizing a one-day workshop on making climate impact. The workshop is organized around three categories: **Society**, **Policy** and **Technology**.

The page contains (in order): title, subtitle, calendar download and registration buttons, navigation, an About the workshop section with the introduction and activity cards, subscribe call-to-action, pathway figure, speakers, schedule, About us and reading sources, followed by partner logos.

## How it works

Text and styling live in [`content/`](content/), and the poster artwork and logos live in [`assets/`](assets/). A small Python script (`build.py`, standard library only, Python 3) turns the content into a static `index.html` that references those images.

```
impact_website/
├── build.py                  # generates index.html from content/
├── open                      # starts a local web server (localhost)
├── index.html                # GENERATED – do not edit by hand
├── assets/                   # artwork, logos and calendar invite
└── content/
    ├── intro.txt             # title, subtitle, introduction text
    ├── tab_title.txt         # browser tab title
    ├── event.txt             # event date and location shown in the header
    ├── activities.txt        # workshop activity cards
    ├── subscribe.txt         # subscribe heading, button label, text
    ├── subscribe_link.txt    # URL the subscribe button points to
    ├── speakers.txt          # speakers
    ├── schedule.txt          # day schedule
    ├── about_us.txt          # general introduction, organizer bios and emails
    ├── contact.txt           # legacy file; not used by the build
    ├── sources.txt           # reading list, grouped by category
    ├── visibility.json       # show or hide speakers, schedule and sources
    └── style.css             # page styling
```

## Quick start

1. Edit one or more files in `content/`.
2. Run:
   ```bash
   python3 build.py
   ```
3. View it locally with the `open` script (see below), or host it on any static host, e.g. GitHub Pages.

> Edit the files in `content/` or replace images in `assets/`, never edit `index.html` – it is overwritten on every build. Keep `assets/` alongside `index.html` when publishing.

## View locally (`./open`)

`open` starts a local Python web server in the background and serves the site on localhost:

```bash
./open          # serves on http://localhost:8000/
./open 8080     # use a different port
```

It prints the URL, the server PID and the log file (`/tmp/enso26-http-<port>.log`). Open the printed URL in your browser. After changing content, re-run `python3 build.py` and refresh the page – no server restart needed.

Stop the server with:
```bash
kill <PID>      # the PID printed by ./open
```

If the site runs on a remote machine (e.g. via VS Code Remote/SSH), forward the port to your own computer to open `http://localhost:8000/` there.

## Publish to an existing empty Git repository

The repository must already exist (e.g. on GitHub/GitLab) and be empty. From the `impact_website/` folder:

```bash
git init                                   # skip if already a git repo
git add .
git commit -m "Initial commit: workshop website"
git branch -M main                         # name the branch 'main'
git remote add origin <repository-url>     # e.g. https://github.com/<user>/<repo>.git
git push -u origin main
```

Notes:
- Use the URL shown on the empty repo's page (HTTPS needs a username + personal access token; SSH, `git@github.com:<user>/<repo>.git`, needs an SSH key added to your account).
- If `git remote add` says `origin` already exists, use `git remote set-url origin <repository-url>` instead.
- Later updates: `git add . && git commit -m "Update content" && git push`.
- Keep `index.html` committed if you host via GitHub Pages (Settings → Pages → deploy from branch `main`, root folder), since it is the file that gets served.

## Content file formats

In text files, empty lines and lines starting with `#` are ignored (except in `sources.txt`, see below).

### `visibility.json`
Set `speakers`, `schedule` and `sources` independently to `true` or `false`. When `speakers` or `schedule` is `false`, the section displays "Will be announced." When `sources` is `false`, its section and navigation link are hidden entirely. Run `python3 build.py` after changing these settings.

### `intro.txt`
- Line 1: title
- Line 2: subtitle
- Remaining text: introduction paragraphs shown in the About the workshop section, separated by a blank line
- Wrap words in `**` to make them bold, for example `**society**`
- Use `[link text](https://example.com)` to add an external hyperlink.
- A paragraph containing `- **What?**:`, `- **When?**:` and `- **Where?**:` lines is displayed as event-detail cards. The question marks are optional. Optional lines starting with `+ ` appear in a separate Extras card.

### `event.txt`
One line with the date and location shown in the calendar download button. If these change, also update the text in `subscribe.txt` and replace `assets/workshop.ics` with an updated calendar invite. The invite is publicly downloadable.

### `tab_title.txt`
One line with the title shown in the browser tab, independent of the page heading. The tab icon is `assets/favicon.png`.

### `activities.txt`
One activity card per line:
```
title | description | icon filename
```
Cards appear in the same order as the lines in this file. The icon filename refers to an image in `assets/`, for example `presentations.svg`.

### `subscribe.txt`
- Line 1: heading (e.g. "Subscribe now for the 20th of April 2026")
- Line 2: button label
- Remaining text: paragraphs, separated by a blank line

### `subscribe_link.txt`
A single line with the URL the button links to.

### `schedule.txt`
One session per line:
```
time | session | speaker
```
The speaker is optional and can be left blank for breaks or other activities. Sessions containing "To be announced" are shown greyed out.

### `speakers.txt`
One speaker per line:
```
category | name | role, organisation | bio
```
Biographies expand on hover or when the speaker is clicked or activated by keyboard. A "More to follow" card appears after the speakers.

### `about_us.txt`
- Line 1: general text about the organizers and the workshop
- Lines 2–4: one organizer per line:
  ```
  name | introduction | email
  ```
The email is displayed below each introduction with a `contact:` label and links to the visitor's email application.

### `contact.txt`
This legacy file is no longer read by the build. Organizer names, introductions and emails are now in `about_us.txt`.

### `sources.txt`
Grouped by category headings, followed by one source per line:
```
# CATEGORY: Name of the group
type | title | url | short description
```
- `type` is a free label, e.g. `article`, `podcast`, `event`, `tool`, `startup`.
- Use `Policy`, `Technology` or `Society` as the category heading to give cards the matching theme color.
- When a URL is provided, the entire card links to it. If the URL is not a real link (e.g. `(no link yet)`), the card is not clickable.

## Customizing the look

Colors and layout are in `content/style.css`. The current category colors are defined as CSS variables at the top (`--society`, `--policy`, `--tech`).

## Requirements

- Python 3 (no external packages) to build
- Any modern browser to view
