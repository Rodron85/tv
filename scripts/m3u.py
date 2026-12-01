#!/usr/bin/env python3
"""Writes public/forreta.m3u: the Forreta TV channels as a normal M3U list for other players (Apple TV, VLC…).
Runs the app itself in a headless browser so the list is exactly what the app shows."""
import json, sys
from playwright.sync_api import sync_playwright

APP = sys.argv[1] if len(sys.argv) > 1 else "https://wild-field-f05c.ronnieandrodrigues.workers.dev/"
EPG = "https://raw.githubusercontent.com/LITUATUI/M3UPT/main/EPG/epg-m3upt.xml.gz"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto(APP, wait_until="domcontentloaded")
    pg.wait_for_function("typeof window.ftvExport === 'function'", timeout=60000)
    items = pg.evaluate("window.ftvExport()")
    b.close()

def clean(s): return (s or "").replace('"', "'").replace("\n", " ").strip()
out = ['#EXTM3U url-tvg="%s" x-tvg-url="%s"' % (EPG, EPG)]
for it in items:
    out.append('#EXTINF:-1 tvg-id="%s" tvg-logo="%s" group-title="%s"%s,%s' % (clean(it["tid"]), clean(it["logo"]), clean(it["group"]), ' radio="true"' if it.get("radio") else "", clean(it["name"])))
    if it.get("ref"): out.append("#EXTVLCOPT:http-referrer=" + it["ref"])
    out.append(it["url"])
if len(items) < 50: sys.exit("too few channels (%d), keeping the old list" % len(items))
open("public/forreta.m3u", "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(items), "canais")
