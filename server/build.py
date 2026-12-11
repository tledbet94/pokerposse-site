#!/usr/bin/env python3
"""Copies the website to <out> as the droplet serves it: the same files, with the invite page's card
title made a Caddy template, so that a link's posse name is in the page itself (Apple's card builder
runs no script). The pages in this repo stay plain HTML, so GitHub Pages can still serve them.

    server/build.py <out dir>
"""
import pathlib, shutil, sys

SITE = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1])
if out.exists():
    sys.exit(f"{out} is already there")
shutil.copytree(SITE, out, ignore=shutil.ignore_patterns(".git", "server", ".DS_Store", "CNAME", ".nojekyll"))

PLAIN = "You're invited to Poker Posse"
# c = the posse's code, n = its name, r = a game's room (the game's scripts/invite_links.gd). A name
# that is too long (InviteLinks.NAME_MAX) or has odd characters is left out; it shows in capitals, as
# the game draws it. `html` keeps anything typed into a link from being read as part of the page.
VARS = r"""{{- $q := .Req.URL.Query -}}
{{- $code := regexMatch `^[A-HJ-NP-Z2-9]{6}$` ($q.Get "c" | trim | upper) -}}
{{- $room := regexMatch `^[A-HJ-NP-Z2-9]{4}$` ($q.Get "r" | trim | upper) -}}
{{- $name := $q.Get "n" | trim | upper -}}
{{- if not (and $code (regexMatch `^[\p{L}\p{N}\p{P}\p{S} ]{1,17}$` $name)) }}{{ $name = "" }}{{ end -}}
{{- $title := "You're invited to Poker Posse" -}}
{{- if and $name $room }}{{ $title = printf "You are challenged to a game in %s Posse!" $name -}}
{{- else if $room }}{{ $title = "You are challenged!" -}}
{{- else if $name }}{{ $title = printf "You are invited to join %s Posse!" $name }}{{ end -}}
"""

page = out / "i" / "index.html"
html = page.read_text()
def swap(old, new):
    global html
    if html.count(old) != 1:
        sys.exit(f"i/index.html: expected one {old!r}, found {html.count(old)}")
    html = html.replace(old, new)

swap(f"<title>{PLAIN}</title>", "<title>{{ html $title }}</title>")
swap(f'<meta property="og:title" content="{PLAIN}">', '<meta property="og:title" content="{{ html $title }}">')
# Its address without the link's posse would name the page as one and the same for every invite.
swap('<meta property="og:url" content="https://pokerposse.app/i/">\n', "")
page.write_text(VARS + html)
