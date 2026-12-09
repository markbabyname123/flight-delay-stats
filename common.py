"""Shared helpers: page template, CSS, sitemap. Copied into each project."""
import os, re, shutil
from html import escape
from pathlib import Path

SITE_NAME = os.getenv("SITE_NAME", "My Data Site")
SITE_URL = os.getenv("SITE_URL", "https://example.com").rstrip("/")
ADSENSE = os.getenv("ADSENSE_CLIENT", "")
OUT = Path("dist")
CSS = """:root{--bg:#f6f8fa;--ink:#14213d;--mute:#5b6678;--line:#dde3ea;--ac:#0b7285;--card:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#10151f;--ink:#e8edf5;--mute:#98a3b5;--line:#263041;--ac:#3bc9db;--card:#171e2b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:var(--ac)}main,header .in,footer .in{max-width:900px;margin:0 auto;padding:0 18px}
header{border-bottom:1px solid var(--line);background:var(--card)}header .in{padding-top:14px;padding-bottom:14px}
header a{font:700 1.25rem Georgia,serif;color:var(--ink);text-decoration:none}
h1{font:700 2.1rem/1.15 Georgia,serif;margin:28px 0 8px}h2{font:700 1.35rem Georgia,serif;margin:32px 0 10px}
.lede{color:var(--mute)}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:4px 16px;padding:0;list-style:none}
.stats{display:flex;gap:28px;flex-wrap:wrap;margin:14px 0}.stats b{display:block;font:700 1.7rem Georgia,serif}.stats span{color:var(--mute);font-size:.9rem}
table{border-collapse:collapse;width:100%}td,th{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}
input{font:inherit;padding:8px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink)}
footer{margin-top:50px;border-top:1px solid var(--line);color:var(--mute);font-size:.88rem;padding:18px 0}
@media(max-width:640px){h1{font-size:1.7rem}}"""

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")

def table(head, rows):
    return ("<table><tr>" + "".join(f"<th>{escape(h)}</th>" for h in head) + "</tr>" +
            "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>")

class Site:
    def __init__(self, footer, nav=""):
        self.footer, self.nav, self.urls = footer, nav, []
        if OUT.exists(): shutil.rmtree(OUT)
        OUT.mkdir()

    def page(self, path, title, desc, body, extra_head=""):
        ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={escape(ADSENSE)}" crossorigin="anonymous"></script>' if ADSENSE else "")
        html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{SITE_URL}{path}">'
                f'<link rel="stylesheet" href="/style.css">{ads}{extra_head}</head><body><header><div class="in"><a href="/">{escape(SITE_NAME)}</a>{self.nav}</div></header>'
                f'<main>{body}</main><footer><div class="in">{self.footer}</div></footer></body></html>')
        d = OUT / path.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html, encoding="utf-8")
        self.urls.append(path)

    def finish(self):
        (OUT / "style.css").write_text(CSS)
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
        for i in range(0, len(self.urls), 45000):
            name = "sitemap.xml" if i == 0 else f"sitemap{i//45000+1}.xml"
            (OUT / name).write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in self.urls[i:i+45000]) + "</urlset>")
        print(f"Built {len(self.urls):,} pages")
