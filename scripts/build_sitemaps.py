#!/usr/bin/env python3
"""Build the split sitemaps from the pages on disk.

  sitemap-pages.xml  every page except blog articles (home, hubs, services,
                     service areas, about, contact, FAQ, blog index, legal)
  sitemap-posts.xml  every published blog article under blog/<slug>/
  sitemap.xml        a sitemap index pointing at the two files above

lastmod is the date the page's file last changed in git, so it moves only
when the content does. Files not yet committed use today's date.
Run after any change to the site; rebuild_blog.py calls it automatically.
"""
import datetime, glob, io, os, subprocess
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://plumbersboyntonbeach.com/'
TODAY = datetime.date.today().isoformat()


def git_date(path):
    rel = os.path.relpath(path, ROOT)
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', rel], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        return TODAY
    out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
    return out or TODAY


def url_for(path):
    rel = os.path.relpath(os.path.dirname(path), ROOT)
    return SITE if rel == '.' else SITE + rel.replace(os.sep, '/') + '/'


def collect():
    pages, posts = [], []
    for f in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(('scripts/', 'queue/', '.git/', 'node_modules/')):
            continue
        parts = rel.split('/')
        entry = (url_for(f), git_date(f))
        if len(parts) == 3 and parts[0] == 'blog':
            posts.append(entry)
        else:
            pages.append(entry)
    # pages: home, then hubs and trust pages, then services, then service areas
    def page_key(e):
        path = e[0][len(SITE):]
        depth = path.count('/')
        group = 0 if path == '' else 1 if depth == 1 else 2 if path.startswith('services/') else 3
        return (group, path)
    pages.sort(key=page_key)
    posts.sort(key=lambda e: (e[1], e[0]), reverse=True)   # newest first
    return pages, posts


def urlset(entries):
    rows = ''.join(f'  <url><loc>{escape(u)}</loc><lastmod>{d}</lastmod></url>\n' for u, d in entries)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + '</urlset>\n')


def write(name, text):
    io.open(os.path.join(ROOT, name), 'w', encoding='utf-8', newline='\n').write(text)


def main():
    pages, posts = collect()
    write('sitemap-pages.xml', urlset(pages))
    write('sitemap-posts.xml', urlset(posts))
    newest = lambda es: max((d for _, d in es), default=TODAY)
    index = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             f'  <sitemap><loc>{SITE}sitemap-pages.xml</loc><lastmod>{newest(pages)}</lastmod></sitemap>\n'
             f'  <sitemap><loc>{SITE}sitemap-posts.xml</loc><lastmod>{newest(posts)}</lastmod></sitemap>\n'
             '</sitemapindex>\n')
    write('sitemap.xml', index)
    print(f'sitemaps built: {len(pages)} pages, {len(posts)} posts')
    return pages, posts


if __name__ == '__main__':
    main()
