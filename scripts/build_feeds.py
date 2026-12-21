#!/usr/bin/env python3
"""Atom feeds of The Mycelium Diaries (diaries/feed.xml and es/diaries/feed.xml), written by scripts/sync_pages.py.
An entry is a folder diaries/YYYY-MM-DD/ whose page is public (no noindex). Title, summary and picture are read from the entry's own head,
so the feed cannot drift from the pages. Times are MST (UTC-7), the date being the entry's folder name."""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://luzian.net'
META = {
    'en': dict(path='diaries/feed.xml', home='/diaries/', title='The Mycelium Diaries', sub='A lab told by the whole organism, as interactive stories. Woven thread by thread.', lang='en'),
    'es': dict(path='es/diaries/feed.xml', home='/es/diaries/', title='Los diarios del micelio', sub='Un laboratorio contado por todo el organismo, en historias interactivas. Tejidos hifa a hifa.', lang='es'),
}
SLUG = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def entries():
    """Public entry slugs, newest first."""
    found = []
    for p in (ROOT / 'diaries').iterdir():
        page = p / 'index.html'
        if SLUG.match(p.name) and page.exists() and 'name="robots" content="noindex"' not in page.read_text(encoding='utf-8')[:6000]:
            found.append(p.name)
    return sorted(found, reverse=True)


def read(slug, lang):
    path = ROOT / ('es/diaries' if lang == 'es' else 'diaries') / slug / 'index.html'
    head = path.read_text(encoding='utf-8')[:8000]
    get = lambda pat: html.unescape(re.search(pat, head).group(1))
    return dict(slug=slug, title=get(r'<meta property="og:title" content="[^"]*· ([^"]*)"'), summary=get(r'<meta property="og:description" content="([^"]*)"'),
                image=get(r'<meta property="og:image" content="([^"]*)"'), url=get(r'<meta property="og:url" content="([^"]*)"'))


def feed(lang):
    m = META[lang]; slugs = entries(); esc = lambda s: html.escape(s, quote=True)
    when = lambda slug: f'{slug}T00:00:00-07:00'
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<!-- Written by scripts/sync_pages.py (scripts/build_feeds.py): public diary entries, newest first -->',
           f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{m["lang"]}">', f'  <id>{SITE}{m["home"]}</id>', f'  <title>{esc(m["title"])}</title>', f'  <subtitle>{esc(m["sub"])}</subtitle>',
           f'  <link rel="alternate" type="text/html" href="{SITE}{m["home"]}"/>', f'  <link rel="self" type="application/atom+xml" href="{SITE}/{m["path"]}"/>',
           f'  <updated>{when(slugs[0]) if slugs else "2026-12-19T00:00:00-07:00"}</updated>', '  <author><name>Luzian</name><uri>https://luzian.net/</uri></author>',
           '  <rights>All rights reserved.</rights>' if lang == 'en' else '  <rights>Todos los derechos reservados.</rights>']
    for slug in slugs:
        e = read(slug, lang)
        out += ['  <entry>', f'    <id>{esc(e["url"])}</id>', f'    <title>{esc(e["title"])}</title>', f'    <link rel="alternate" type="text/html" href="{esc(e["url"])}"/>',
                f'    <link rel="enclosure" type="image/jpeg" href="{esc(e["image"])}"/>', f'    <published>{when(slug)}</published>', f'    <updated>{when(slug)}</updated>',
                f'    <summary>{esc(e["summary"])}</summary>', '  </entry>']
    out.append('</feed>')
    return '\n'.join(out) + '\n'


def feeds():
    """{relative path: expected text} for both languages."""
    return {META[l]['path']: feed(l) for l in META}


if __name__ == '__main__':
    for path, text in feeds().items():
        (ROOT / path).write_text(text, encoding='utf-8'); print('wrote', path)
