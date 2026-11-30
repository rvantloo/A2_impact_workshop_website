# Making Climate Impact – Workshop Website

A simple, dependency-free one-page website for organizing a one-day workshop on making climate impact. The workshop is organized around three categories: **People**, **Politics** and **Technology**.

The page contains (in order): intro, subscribe call-to-action, speakers, schedule and reading sources.

## How it works

All content lives in plain text files in [`content/`](content/). A small Python script (`build.py`, standard library only, Python 3) turns them into a single static `index.html`.

```
impact_website/
├── build.py                  # generates index.html from content/
├── open                      # starts a local web server (localhost)
├── index.html                # GENERATED – do not edit by hand
└── content/
    ├── intro.txt             # title, subtitle, introduction text
    ├── subscribe.txt         # subscribe heading, button label, text
    ├── subscribe_link.txt    # URL the subscribe button points to
    ├── speakers.txt          # speakers
    ├── schedule.txt          # day schedule
    ├── sources.txt           # reading list, grouped by category
    └── style.css             # page styling
```

## Quick start

1. Edit one or more files in `content/`.
2. Run:
   ```bash
   python3 build.py
   ```
3. View it locally with the `open` script (see below), or host it on any static host, e.g. GitHub Pages.

> Always edit the files in `content/`, never `index.html` – it is overwritten on every build.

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

In all files, empty lines and lines starting with `#` are ignored (except in `sources.txt`, see below).

### `intro.txt`
- Line 1: title
- Line 2: subtitle
- Remaining text: paragraphs, separated by a blank line

### `subscribe.txt`
- Line 1: heading (e.g. "Subscribe now for the 20th of April 2026")
- Line 2: button label
- Remaining text: paragraphs, separated by a blank line

### `subscribe_link.txt`
A single line with the URL the button links to. Currently the general Google Forms site; replace it with the link to your own form.

### `schedule.txt`
One session per line:
```
time | session | category
```
The category (`People`, `Politics` or `Technology`) is optional and shows as a colored tag. Sessions containing "To be announced" are shown greyed out.

### `speakers.txt`
One speaker per line:
```
category | name | role, organisation | bio
```

### `sources.txt`
Grouped by category headings, followed by one source per line:
```
# CATEGORY: Name of the group
type | title | url | short description
```
- `type` is a free label, e.g. `article`, `podcast`, `event`, `tool`, `startup`.
- If the URL is not a real link (e.g. `(no link yet)`), the title is shown as plain text.

## Customizing the look

Colors and layout are in `content/style.css`. The category colors are defined as CSS variables at the top (`--people`, `--politics`, `--tech`).

## Requirements

- Python 3 (no external packages) to build
- Any modern browser to view
