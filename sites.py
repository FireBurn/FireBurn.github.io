#!/usr/bin/env python3
"""Write one single-page site per project into the directory given as argv[1]."""
import datetime
import json
import pathlib
import sys
from html import escape

import fbnav

GH = "https://github.com/FireBurn/"
NOTICE = ("All trade marks belong to their owners. This project is not affiliated with or "
          "endorsed by the owners of any product it names.")

# subdomain: (name, repo, lead, points, note, source link, support link)
SITES = {
    "lochssh": ("LochSSH", "LochSSH", "An SSH client for Android.", [
        "Saved hosts and identities, with password or key authentication",
        "Multiple terminal sessions and a customisable terminal keyboard",
        "Port forwarding, jump hosts and SFTP file transfers",
        "tmux and Screen sessions that reconnect after a dropped connection",
    ], "In active development and not yet ready for general use.", True, True),
    "gettaeit": ("Get Tae It", "GetTaeIt", "An offline-first Android planner for people with ADHD.", [
        "Direct, warm and lightly Scottish",
        "Built to protect personal time from work overwhelm",
        "Phone, Wear OS and Android Auto",
    ], "In development.", True, True),
    "raiform": ("RaiForm", "RaiForm", "Client and workout tracking for personal trainers.", [
        "Works offline and syncs when a connection is available",
        "Rest timer, personal bests and progress charts",
        "Weekly planner with conflict detection",
        "JSON backup and restore",
    ], "", True, True),
    "gillie": ("Gillie", None, "A local gateway between your editor and the LLM providers you use.", [
        "Speaks the OpenAI API",
        "Fails over when a provider rate limits you",
        "Caches repeated requests",
        "Shows what it all costs",
    ], "Source not yet published.", False, True),
    "kdbtool": ("KdbTool", "KdbTool", "A native Java tool for CMS key databases.", [
        "Reads and writes .kdb databases, stash files and certificates",
        "Supports format versions 4 and 6",
        "Runs on Java 8 or later with no dependencies",
    ], "", True, True),
    "overlay": ("FireBurn overlay", "Overlay", "My Gentoo ebuild overlay: fixes, experimental features and patches.", [
        "Add it with: eselect repository add fireburn git https://github.com/FireBurn/Overlay.git",
        "Report bugs on the GitHub issue tracker",
    ], "Expect experimental packages.", True, True),
    "openrgp": ("OpenRGP", "OpenRGP", "An open reimplementation of AMD's Radeon GPU Profiler.", [
        "Reads captures from the Mesa radv Vulkan driver",
        "RDNA2, RDNA3 and RDNA4",
        "Decodes thread traces into waves with per-instruction timing",
    ], "", True, True),
    "scalers": ("UniversalScalers-Vulkan", "UniversalScalers-Vulkan", "Super resolution and frame generation on native Vulkan.", [
        "A portable framework for Linux graphics work",
        "Integrated with my Quake II RTX fork",
    ], "", True, True),
    "npu": ("ggml-xdna1", "ggml-xdna1", "A GGML backend for the first-generation AMD Ryzen AI NPU.", [
        "Talks directly to the upstream Linux amdxdna driver, without XRT",
        "Developed on Ryzen 7040 and 8040 class hardware",
        "Results are measured, with the command to reproduce them",
    ], "", True, True),
    "q2rtx": ("Quake II RTX", "Q2RTX", "My fork of NVIDIA's discontinued path-traced Quake II.", [
        "Based on Q2VKPT and Q2PRO",
        "Licensed under GPL v2",
    ], "You need your own copy of the Quake II game data.", True, True),
    "openarmada": ("OpenArmada", None, "A clean-room engine for people who own Star Trek: Armada and Armada II.", [
        "Linux preview with campaign, skirmish, saves and LAN play",
        "Widescreen and high resolution rendering",
        "Contains no original game assets or code",
    ], "You must own the original games. Source not yet published.", False, False),
    "libc": ("llvm-libc for Gentoo and Android", "llvm-project/tree/libc-shared-lib-support",
             "Running real Linux and Android userlands on LLVM's own C library.", [
        "A shared library build of llvm-libc, with its own loader",
        "Gentoo running on it in place of glibc",
        "Android running on it in place of bionic",
        "Sending the pieces upstream in small groups, with 29 libc changes merged so far",
    ], "Work in progress, on a branch of my llvm-project fork. Not an official LLVM release.", True, True),
    "noodl": ("NooDL", "NooDL", "Friendship, chat and dating for adults, built around consent.", [
        "Consent enforced by the server",
        "Private by default, with no public face photo needed to verify",
        "No public scores",
        "Over 18s only",
    ], "An idea in early development. Not open to users. Do not enter real personal data.", True, True),
}

# Longer sections for the sites that need them: (heading, introduction, points)
DETAILS = {
    "libc": [
        ("The shared library",
         "LLVM's libc is normally linked into each program as a static library. My branch also builds it as shared libraries, so a whole system can use one copy.", [
            "Builds libc.so and libm.so for Linux, and names them as Android expects there",
            "Adds several hundred functions that real programs needed, covering threads, locales, wide characters, name lookup and more",
            "Keeps working when programs are built with link time optimisation",
            "The binary interface isn't stable yet, so programs may need rebuilding after an update",
        ]),
        ("The loader",
         "The loader starts a program, finds the shared libraries it needs and connects them together. llvm-libc didn't have one, so I wrote one that shares its code with dlopen.", [
            "Handles dlopen, thread-local storage, symbol versions, lazy binding and LD_PRELOAD",
            "Tells debuggers which libraries are loaded",
            "Runs on x86-64 and AArch64, with a RISC-V version too",
            "I've opened a draft upstream to ask how LLVM would like to take this forward",
        ]),
        ("Replacing glibc",
         "On my Gentoo machine, llvm-libc is the system's C library. It runs a full Plasma desktop, with Firefox and Chromium built against it.", [
            "Types and constants match glibc's where programs rely on them, which cuts down on patching",
            "The Gentoo profile and the patches some packages need are in my overlay",
            "Software only supplied for glibc, such as Steam, still uses its own separate copy of glibc",
        ]),
        ("Replacing bionic",
         "Bionic is Android's C library. On a OnePlus 11, I've replaced it with llvm-libc across the whole of LineageOS 24 (Android 17).", [
            "Provides the extra functions, headers and data layouts that Android code expects from bionic",
            "Supports Android's linker namespaces, which control the libraries each app can see",
            "Looks names up through Android's own network service",
            "Runs precompiled apps and the phone's vendor software without rebuilding them",
            "64-bit only for now",
        ]),
    ],
}
LINKS = {
    "libc": [
        ("Loader draft on GitHub", "https://github.com/llvm/llvm-project/pull/236698"),
        ("Introduction on the LLVM forum", "https://discourse.llvm.org/t/shared-llvm-libc-with-a-dynamic-loader-running-a-self-hosting-gentoo-system/91817"),
        ("Gentoo overlay", "https://overlay.fireburn.co.uk"),
    ],
}

HERE = pathlib.Path(__file__).resolve().parent
NEWS = json.loads((HERE / "news.json").read_text())


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


STYLE = """:root { color-scheme: light dark; --bg: #faf8f5; --text: #1d1b19; --muted: #5f5a54; --accent: #b4430f; }
@media (prefers-color-scheme: dark) { :root { --bg: #141312; --text: #eeeae4; --muted: #aaa39a; --accent: #ff8a4c; } }
body { margin: 0 auto; max-width: 42rem; padding: 3rem 1.25rem; background: var(--bg); color: var(--text); font: 16px/1.6 system-ui, sans-serif; overflow-wrap: anywhere; }
a { color: var(--accent); }
h1 { margin: .5rem 0; font-size: 2.2rem; }
.muted, footer { color: var(--muted); }
footer { margin-top: 3rem; font-size: .85rem; }
""" + fbnav.CSS


def page(sub, name, repo, lead, points, note, source, support):
    links = []
    if source:
        links.append(f'<a href="{GH}{repo}">Source on GitHub</a>')
    links += [f'<a href="{url}">{escape(text)}</a>' for text, url in LINKS.get(sub, [])]
    if support:
        links.append('<a href="https://buymeacoffee.com/fireburn">Buy me a coffee</a>')
    items = "".join(f"<li>{escape(p)}</li>" for p in points)
    extra = f'<p class="muted">{escape(note)}</p>' if note else ""
    details = "".join(
        f"<h2>{escape(title)}</h2>\n<p>{escape(intro.removesuffix('.'))}</p>\n"
        f"<ul>{''.join(f'<li>{escape(d)}</li>' for d in more)}</ul>\n"
        for title, intro, more in DETAILS.get(sub, []))
    news = ""
    if NEWS.get(sub, {}).get("points"):
        date, changes = day(NEWS[sub]["date"]), NEWS[sub]["points"]
        news = (f'<h2>What\'s new</h2>\n<p class="muted">{date}</p>\n'
                f"<ul>{''.join(f'<li>{escape(c)}</li>' for c in changes)}</ul>\n")
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)}</title>
<meta name="description" content="{escape(lead)}">
<link rel="canonical" href="https://{sub}.fireburn.co.uk/">
<style>
{STYLE}
</style>
</head>
<body>
{fbnav.html(sub)}
<h1>{escape(name)}</h1>
<p>{escape(lead)}</p>
<ul>{items}</ul>
{extra}
{details}{news}<p>{' · '.join(links)}</p>
<footer>{escape(NOTICE)}</footer>
</body>
</html>
"""


out = pathlib.Path(sys.argv[1])
for sub, site in SITES.items():
    d = out / sub
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(sub, *site))
    (d / "CNAME").write_text(f"{sub}.fireburn.co.uk\n")
    (d / ".nojekyll").write_text("")
