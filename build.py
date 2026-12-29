#!/usr/bin/env python3
import datetime
import json
import pathlib
import re
from html import escape

HERE = pathlib.Path(__file__).resolve().parent
NEWS = json.loads((HERE / "news.json").read_text())


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


SECTIONS = [
    ("Apps", [
        ("PwdHash", "A different password for every site from one master password. Web, browser extensions and Android.", "https://pwdhash.fireburn.co.uk", "Open"),
        ("LochSSH", "An SSH client for Android. In development.", "https://lochssh.fireburn.co.uk", "Open"),
        ("Get Tae It", "An offline-first Android planner for people with ADHD.", "https://gettaeit.fireburn.co.uk", "Open"),
        ("RaiForm", "Offline-first client and workout tracking for personal trainers.", "https://raiform.fireburn.co.uk", "Open"),
    ]),
    ("Developer tools", [
        ("Gillie", "A local gateway between your editor and LLM providers.", "https://gillie.fireburn.co.uk", "Open"),
        ("KdbTool", "A native Java tool for CMS key databases, stash files and certificates.", "https://kdbtool.fireburn.co.uk", "Open"),
        ("llvm-libc", "A shared library loader and the work to run Gentoo and Android on LLVM's C library.", "https://libc.fireburn.co.uk", "Open"),
        ("Overlay", "My Gentoo ebuild overlay.", "https://overlay.fireburn.co.uk", "Open"),
    ]),
    ("Graphics and hardware", [
        ("OpenRGP", "An open reimplementation of AMD's Radeon GPU Profiler for Mesa captures.", "https://openrgp.fireburn.co.uk", "Open"),
        ("Scalers", "Super resolution and frame generation on native Vulkan.", "https://scalers.fireburn.co.uk", "Open"),
        ("ggml-xdna1", "A GGML backend for the first-generation AMD Ryzen AI NPU on Linux.", "https://npu.fireburn.co.uk", "Open"),
    ]),
    ("Games", [
        ("Quake II RTX", "My fork of NVIDIA's discontinued ray-traced Quake II.", "https://q2rtx.fireburn.co.uk", "Open"),
        ("OpenArmada", "A clean-room engine for owners of Star Trek: Armada I and II. Linux preview, source not yet published.", "https://openarmada.fireburn.co.uk", "Open"),
    ]),
    ("Ideas", [
        ("NooDL", "Friendship and dating for adults, built around consent and privacy. Early development, not open to users.", "https://noodl.fireburn.co.uk", "Open"),
    ]),
]


def voice(html):
    """I leave the last full stop off a paragraph."""
    return re.sub(r'\.(?=(?:\s|</a>)*(?:</p>|</li>))', "", html)


def card(name, text, url, label):
    link = f'<a href="{url}">{label}<span class="sr"> for {escape(name)}</span></a>' if url else ""
    return f"<li><h3>{escape(name)}</h3><p>{escape(text)}</p>{link}</li>"


LATEST = sorted(NEWS.items(), key=lambda n: n[1]["date"], reverse=True)[:6]


def news(name, date, text, url):
    return (f'<li><h3>{escape(name)}</h3><p><small>{date}</small><br>{escape(text)}</p>'
            f'<a href="{url}">See more<span class="sr"> about {escape(name)}</span></a></li>')


body = f"<section><h2>What's new</h2><ul>{''.join(news(n['name'], day(n['date']), n['summary'], f'https://{sub}.fireburn.co.uk') for sub, n in LATEST)}</ul></section>" + "".join(
    f"<section><h2>{escape(title)}</h2><ul>{''.join(card(*c) for c in cards)}</ul></section>"
    for title, cards in SECTIONS
)

page = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<script>if (location.protocol === "http:" && location.hostname.endsWith("fireburn.co.uk")) location.replace("https://www.fireburn.co.uk" + location.pathname);</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="https://www.fireburn.co.uk/">
<title>FireBurn: open source projects by Mike Lothian</title>
<meta name="description" content="Open source apps, tools, graphics work and games by Mike Lothian.">
<style>
:root {{ color-scheme: light dark; --bg: #faf8f5; --card: #fff; --text: #1d1b19; --muted: #5f5a54; --line: #e4ded6; --accent: #b4430f; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg: #141312; --card: #1d1b1a; --text: #eeeae4; --muted: #aaa39a; --line: #33302d; --accent: #ff8a4c; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font: 16px/1.55 system-ui, sans-serif; }}
main, header, footer {{ max-width: 62rem; margin: 0 auto; padding: 0 1.25rem; }}
header {{ padding-top: 3.5rem; }}
h1 {{ margin: 0; font-size: 2.4rem; }}
h1 span {{ color: var(--accent); }}
h2 {{ margin: 2.5rem 0 1rem; font-size: 1.25rem; }}
h3 {{ margin: 0; font-size: 1.05rem; }}
a {{ color: var(--accent); }}
ul {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(17rem, 1fr)); gap: 1rem; margin: 0; padding: 0; list-style: none; }}
li {{ display: flex; flex-direction: column; background: var(--card); border: 1px solid var(--line); border-radius: .6rem; padding: 1.1rem; }}
li p {{ flex: 1; margin: .4rem 0 .8rem; color: var(--muted); }}
.feature {{ margin-top: 2rem; background: var(--card); border: 2px solid var(--accent); border-radius: .6rem; padding: 1.1rem; }}
.feature h2 {{ margin: 0; }}
footer {{ margin-top: 3rem; padding-bottom: 3rem; color: var(--muted); font-size: .85rem; }}
.button {{ display: inline-block; padding: .6rem 1.1rem; border: 1px solid var(--accent); border-radius: .5rem; text-decoration: none; font-weight: 600; }}
.sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }}
</style>
</head>
<body>
<header>
<h1>Fire<span>Burn</span></h1>
<p>I'm Mike Lothian. I build open source apps, developer tools, Linux graphics work and game engines in my own time. This is where they live.</p>
<p><a href="https://github.com/FireBurn">GitHub</a> · <a href="https://buymeacoffee.com/fireburn">Buy me a coffee</a></p>
</header>
<main>
<section class="feature"><h2>Vino</h2>
<p>My hobby Linux driver for DisplayLink docks. Synaptics say it infringes two of their UK patents. I don't agree, and I'm disputing it.</p>
<p><a href="https://vino.fireburn.co.uk">Read what happened and how to help</a></p></section>
{body}
<section id="support">
<h2>Support</h2>
<p>These projects are free to use. Support would go towards the hardware, services and time needed to build and test them.</p>
<p><a class="button" href="https://buymeacoffee.com/fireburn">Buy me a coffee</a></p>
</section>
</main>
<footer>
<p>All trade marks belong to their owners. None of these projects is affiliated with or endorsed by AMD, NVIDIA, Paramount, CBS, Activision or GOG.</p>
</footer>
</body>
</html>
"""

with open("index.html", "w") as f:
    f.write(voice(page))

open("robots.txt", "w").write("User-agent: *\nAllow: /\n\nSitemap: https://www.fireburn.co.uk/sitemap.xml\n")
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>https://www.fireburn.co.uk/</loc></url>\n</urlset>\n')
