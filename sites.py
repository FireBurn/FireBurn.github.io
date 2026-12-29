#!/usr/bin/env python3
"""Write one single-page site per project into the directory given as argv[1]."""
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
        "A shared library loader for llvm-libc",
        "Gentoo built on llvm-libc, with neither glibc nor musl",
        "Android built from source against llvm-libc in place of bionic",
        "x86-64, AArch64 and RISC-V",
        "Sending the pieces upstream in small groups",
    ], "Work in progress, on a branch of my llvm-project fork. Not an official LLVM release.", True, True),
    "noodl": ("NooDL", "NooDL", "Friendship, chat and dating for adults, built around consent.", [
        "Consent enforced by the server",
        "Private by default, with no public face photo needed to verify",
        "No public scores",
        "Over 18s only",
    ], "An idea in early development. Not open to users. Do not enter real personal data.", True, True),
}

# subdomain: (date, what's new)
NEWS = {
    "q2rtx": ("28 December 2026", [
        "The upscalers and frame generation now come from my UniversalScalers-Vulkan library",
        "Added DLSS 4, Arm ASR, FSR 1 and SGSR 1",
        "Frame generation can be set up to 6x",
        "The files FSR 4, XeSS and DLSS need are set up the first time you start the game",
        "Moved to SDL 3",
    ]),
    "scalers": ("28 December 2026", [
        "Added DLSS 4, Arm ASR, FSR 1 and SGSR 1",
        "Added DLSS and XeSS frame generation alongside FSR",
        "A setup tool fetches the vendors' files and shares them between games",
        "Added Rust bindings, and it now builds on Windows",
        "Fixed FSR 1 sharpening, and several problems found on an RTX 5090",
    ]),
    "libc": ("28 December 2026", [
        "On Android, names are looked up through the system's own resolver",
        "The loader supports Android's linker namespaces and dlopen extensions",
        "More of the functions Android programs and vendor libraries expect",
        "More blocking calls are cancellation points, as POSIX asks",
        "Libraries opened with dlopen can use the static TLS block",
    ]),
    "overlay": ("28 December 2026", [
        "Rust 1.101.0, GE-Proton 11.20 and OpenXR 1.1.67",
        "Quake II RTX moved to SDL 3",
        "llama.cpp has fixes for Muse tool calls, and drafts that adapt their length",
    ]),
}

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
    if support:
        links.append('<a href="https://buymeacoffee.com/fireburn">Buy me a coffee</a>')
    items = "".join(f"<li>{escape(p)}</li>" for p in points)
    extra = f'<p class="muted">{escape(note)}</p>' if note else ""
    news = ""
    if sub in NEWS:
        date, changes = NEWS[sub]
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
{news}<p>{' · '.join(links)}</p>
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
