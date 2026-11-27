"""Сборка wiki.nationrise.space для GitHub Pages (28.11.2026).

Вики переехала на сайт: nationrise.space/wiki. Здесь по-прежнему правят текст (docs/*.md), а Pages теперь отдаёт:
  • /<страница>/ — переадресация на ту же страницу нового сайта (старые ссылки не ломаются);
  • /md/<страница>.md — сам markdown: сайт берёт его при открытии страницы, поэтому правка видна сразу,
    без пересборки сайта (GitHub Pages отдаёт файлы с Access-Control-Allow-Origin: *);
  • /assets/… — картинки из docs/assets.

  python tools/pages.py https://nationrise.space [--no-md]
"""
import html
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
docs, out = root / "docs", root / "site"
target = (sys.argv[1] if len(sys.argv) > 1 else "https://nationrise.space").rstrip("/")
with_md = "--no-md" not in sys.argv

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Вики NationRise переехала</title><link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#131117;color:#aaa3b5;font:16px/1.5 system-ui,sans-serif}}a{{color:#e0a93c}}</style>
<script>location.replace({js} + location.hash)</script></head>
<body><p>Вики переехала на сайт: <a href="{url}">{label}</a></p></body></html>
"""


def page(url):
    return PAGE.format(url=html.escape(url), js=repr(url), label=html.escape(url.replace("https://", "").replace("http://", "")))


if out.exists(): shutil.rmtree(out)
out.mkdir()
slugs = sorted(p.stem for p in docs.glob("*.md") if p.stem not in ("SUMMARY",))
for s in slugs:
    url = f"{target}/wiki" if s == "index" else f"{target}/wiki/{s}"
    if s != "index":
        (out / s).mkdir()
        (out / s / "index.html").write_text(page(url), encoding="utf-8")
    if with_md:
        (out / "md").mkdir(exist_ok=True)
        shutil.copyfile(docs / f"{s}.md", out / "md" / f"{s}.md")
(out / "index.html").write_text(page(f"{target}/wiki"), encoding="utf-8")
(out / "404.html").write_text(page(f"{target}/wiki"), encoding="utf-8")
if (docs / "assets").is_dir(): shutil.copytree(docs / "assets", out / "assets")
if (docs / "CNAME").exists(): shutil.copyfile(docs / "CNAME", out / "CNAME")
(out / ".nojekyll").write_text("", encoding="utf-8")
print(f"страниц: {len(slugs)}, цель: {target}/wiki, markdown: {'да' if with_md else 'нет'}")
