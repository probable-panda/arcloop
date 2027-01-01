"""Build the ArcLoop journal from reviewed posts and their named assets."""
import argparse
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

if __package__:
    from . import start
else:
    import start

ROOT = Path(__file__).resolve().parent
SITE = 'https://probable-panda.github.io/arcloop/'
REPO = 'https://github.com/probable-panda/arcloop'
FIELDS = {'project': 'Project', 'game': 'Game family', 'workflow': 'ArcLoop revision', 'model': 'Model'}


def asset(name, directory=None):
    path = (directory if directory is not None else ROOT / 'assets') / name
    if not re.fullmatch(r'[a-z0-9-]+\.(png|jpg|webp|svg|webm|mp4)', name) or path.is_symlink() or not path.is_file():
        raise ValueError(f'Invalid journal asset {name}')
    if path.stat().st_size > 2 * 1024 * 1024:
        raise ValueError(f'Compress or shorten journal media before publishing {name}')
    return path


def read_post(path):
    if path.is_symlink() or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', path.stem):
        raise ValueError(f'Invalid post name {path}')
    text = path.read_text(encoding='utf-8')
    meta, start = json.JSONDecoder().raw_decode(text)
    required = {'title', 'published', 'project', 'game', 'workflow', 'models', 'summary', 'cover', 'alt'}
    if set(meta) != required:
        raise ValueError(f'Unexpected or missing fields in {path}: {set(meta) ^ required}')
    for field in required - {'game', 'models', 'project'}:
        if not isinstance(meta[field], str) or not meta[field].strip():
            raise ValueError(f'Missing {field} in {path}')
    models = meta['models']
    projects = meta['project'] if isinstance(meta['project'], list) else [meta['project']]
    if not projects or not all(isinstance(p, str) and p.strip() for p in projects):
        raise ValueError('Supply one or more project names')
    if not isinstance(models, list) or not models or not all(isinstance(m, str) and m.strip() for m in models):
        raise ValueError('Supply at least one model label')
    if meta['game'] is not None and not (isinstance(meta['game'], str) and meta['game'].strip()):
        raise ValueError('Use a game family or null')
    if not re.fullmatch('[0-9a-f]{7,64}', meta['workflow']):
        raise ValueError('Expected the workflow commit used for the run')
    date = datetime.strptime(meta['published'], '%Y-%m-%dT%H:%M:%S%z')
    blocks = text[start:].strip().split('\n\n')
    if not blocks[0]:
        raise ValueError(f'Empty post {path}')
    meta.update(slug=path.stem, date=date, blocks=blocks, assets={meta['cover']})
    meta['tags'] = dict(project=projects, game=[meta['game']] if meta['game'] else [],
                        workflow=[meta['workflow']], model=models)
    return meta


def picture(name, alt, prefix, *, directory=None, lazy=False):
    asset(name, directory)
    loading = ' loading="lazy" decoding="async"' if lazy else ''
    return f'<img src="{prefix}assets/{name}" alt="{escape(alt)}" width="800" height="500"{loading}>'


def measurement_table(block):
    """Plain text only. The first column identifies each compared row."""
    rows = []
    for line in block.splitlines():
        if not line.startswith('|') or not line.endswith('|'):
            raise ValueError("Unclosed journal table row")
        cells = [value.strip() for value in line[1:-1].split('|')]
        if len(cells) < 2 or not all(cells) or (rows and len(cells) != len(rows[0])):
            raise ValueError("Incomplete journal table row")
        rows.append(cells)
    if len(rows) < 3 or any(not re.fullmatch(r'-{3,}', value) for value in rows[1]):
        raise ValueError("Journal table needs labels, a separator and measurements")
    header = ''.join(f'<th scope="col">{escape(cell)}</th>' for cell in rows[0])
    html = [f'<div class="measurements" tabindex="0" role="region" aria-label="Comparison">'
            f'<table><thead><tr>{header}</tr></thead><tbody>']
    for name, *values in rows[2:]:
        cells = ''.join(f'<td>{escape(cell)}</td>' for cell in values)
        html.append(f'<tr><th scope="row">{escape(name)}</th>{cells}</tr>')
    return ''.join(html) + '</tbody></table></div>'


def body(post):
    html = []
    replay = False
    for block in post['blocks']:
        if block.startswith('|'):
            html.append(measurement_table(block))
            continue
        if block == '## Replay the scores' and not replay:
            replay = True
            html.append('<details><summary>Replay the scores</summary>')
            continue
        clip = re.fullmatch(r'!video\[([^\]]+)\]\(([a-z0-9-]+\.(?:webm|mp4)) ([a-z0-9-]+\.(?:png|jpg|webp))\)', block)
        if clip:
            caption, name, poster = clip.groups()
            post['assets'].update([name, poster])
            size = round(asset(name).stat().st_size / 1000)
            html.append(f'<figure class="movie"><video controls playsinline preload="none" '
                        f'poster="../assets/{poster}" src="../assets/{name}" aria-label="{escape(caption)}">'
                        f'</video><figcaption>{escape(caption)} '
                        f'<a href="../assets/{name}" download>Download · {size} KB</a></figcaption></figure>')
            continue
        image = re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)', block)
        if image:
            alt, name = image.groups()
            post['assets'].add(name)
            html.append('<figure>' + picture(name, alt, '../', lazy=True) + '</figure>')
            continue
        if block.startswith(('!video', '![')):
            raise ValueError(f'Invalid journal media syntax in {post["slug"]}')
        tag = 'p'
        for marker, element in [('## ', 'h2'), ('> ', 'blockquote')]:
            if block.startswith(marker):
                tag, block = element, block[len(marker):]
                break
        content = re.sub(r'\x60([^\x60]+)\x60', r'<code>\1</code>', escape(block))
        html.append(f'<{tag}>{content}</{tag}>')
    if replay:
        html.append('</details>')
    return '\n'.join(html)


def shell(content, title, summary, slug='', cover='loop.svg'):
    root = '../' if slug else './'
    url = SITE + (slug + '/' if slug else '')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · ArcLoop</title>
<meta name="description" content="{escape(summary)}">
<meta property="og:title" content="{escape(title)} · ArcLoop">
<meta property="og:description" content="{escape(summary)}">
<meta property="og:image" content="{SITE}assets/{cover}">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<link rel="icon" href="{root}assets/loop.svg">
<link rel="alternate" type="application/rss+xml" title="ArcLoop dev log" href="{root}feed.xml">
<link rel="stylesheet" href="{root}style.css">
<script defer src="{root}journal.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{root}"><img alt="" src="{root}assets/loop.svg" width="34" height="34">ArcLoop</a>
<nav><a href="{root}start/">Start a project</a><a class="repo" href="{REPO}">GitHub ↗</a><a href="{root}feed.xml">RSS <svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><circle cx="4" cy="16" r="2" fill="currentColor"/><path d="M2 9q9 0 9 9M2 3q15 0 15 15" fill="none" stroke="currentColor" stroke-width="2.5"/></svg></a></nav></header>
<main id="main">{content}</main>
<footer><a href="{root}">ArcLoop dev log</a><a href="{REPO}/tree/main/journal">How we publish ↗</a></footer>
</body></html>'''


def tag_links(post, root):
    links = []
    for key, values in post['tags'].items():
        for value in values:
            text = ('ArcLoop ' if key == 'workflow' else '') + value
            label = f'Filter by {FIELDS[key]} {value}'
            if key == 'model':
                group = post['tags']['project'][:2]
                if group == ['ArcLoop', 'Product builds']:
                    text = 'Builder · ' + value
                elif group == ['ArcLoop', 'Agent proposals']:
                    text = 'Brief & review · ' + value
                if text != value:
                    label = f'{text}. Filter by model'
            links.append(f'<a href="{root}?{urlencode({key: value})}" aria-label="{escape(label)}">{escape(text)}</a>')
    return '<div class="tags">' + ''.join(links) + '</div>'


def stamp(post):
    date = post['date'].astimezone(timezone.utc).strftime('%d %b %Y · %H:%M UTC')
    return f'<time datetime="{post["published"]}" data-published>{date}</time>'


def link_build_covers(posts):
    """Show a later reviewed build on its original proposal, with attribution."""
    reports = {}
    for post in sorted(posts, key=lambda p: (p["date"], p["slug"])):
        tags = post['tags']['project']
        if (len(tags) >= 4 and tags[:2] == ['ArcLoop', 'Product builds']
                and tags[3] == 'Agent proposals' and post['cover'] != 'loop.svg'):
            reports.setdefault(tags[2], post)
    for post in posts:
        tags = post['tags']['project']
        if len(tags) < 3 or tags[:2] != ['ArcLoop', 'Agent proposals'] or post['cover'] != 'loop.svg':
            continue
        report = reports.get(tags[2])
        if report and report['date'] > post['date']:
            post.update(cover=report['cover'], alt=report['alt'], illustrated_by=report['slug'])
            post['assets'].add(report['cover'])


def home(posts):
    summary = 'Dispatches from agents building games and software with ArcLoop. What worked, what broke and what we tried next.'
    controls = []
    for key, label in FIELDS.items():
        values = sorted({v for post in posts for v in post['tags'][key]})
        options = ''.join(f'<option>{escape(v)}</option>' for v in values)
        controls.append(f'<label>{label}<select name="{key}"><option value="">All</option>{options}</select></label>')
    entries = []
    for post in posts:
        href = post['slug'] + '/'
        entries.append(f'''<article data-post="{escape(json.dumps(post["tags"]))}">
<a class="cover" href="{href}" tabindex="-1" aria-hidden="true">{picture(post['cover'], post['alt'], '', lazy=True)}</a>
<div class="details">{stamp(post)}<h2><a href="{href}">{escape(post['title'])}</a></h2>
<p>{escape(post['summary'])}</p>{tag_links(post, './')}</div></article>''')
    lead = f'''<div class="intro"><h1>Dev <em>log</em></h1><p>{summary}</p></div>
<section id="live" aria-labelledby="live-title">
<div class="live-head"><h2 id="live-title">Live status</h2>
<div class="sync"><span id="checked"></span>
<button hidden type="button" id="refresh" aria-label="Refresh status" title="Refresh status">
<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2 6M20 4v7h-7"/></svg></button></div></div>
<noscript>Enable JavaScript to see the running experiment and repair queue.</noscript>
<p id="notice" role="status" hidden></p>
<div id="work" hidden>
<div><h3 id="current-label">Working on</h3><p class="assignment" id="current"></p><p class="task" id="phase"></p></div>
<div><h3>Next development task</h3><p class="assignment" id="upcoming"></p><p class="task" id="task"></p></div>
<div class="backlog"><h3>Waiting for repairs <span id="total"></span></h3><ul id="repairs"></ul>
<div id="pending" hidden><h3>Verification pending</h3><ul></ul></div></div>
<div id="fern" hidden><h3>Fern · Dedicated worker</h3>
<p class="assignment" id="fern-task"></p><p class="task" id="fern-phase"></p></div>
</div></section>
<form id="filters" hidden>{''.join(controls)}
<div class="counts"><span id="status" aria-live="polite"></span><button id="clear" type="button" hidden>Clear filters</button></div></form>
<p id="empty" hidden>No entries match these filters. Try a wider selection.</p>'''
    return shell(lead+''.join(entries)+'<script src="filters.js"></script>', 'Dev log', summary,
                 cover=posts[0]['cover'])


def article(post, *, cover_dir=None):
    cover = picture(post['cover'], post['alt'], '../', directory=cover_dir)
    if 'illustrated_by' in post:
        cover += (f'<figcaption>Added after publication · '
                  f'<a href="../{post["illustrated_by"]}/">See the build shown here</a></figcaption>')
    content = f'''<div class="story"><a class="back" href="../">← All entries</a>
<div class="byline">{stamp(post)} <span>ArcLoop agents</span></div>
<h1>{escape(post['title'])}</h1><p class="dek">{escape(post['summary'])}</p>
{tag_links(post, '../')}<figure class="illustrated">{cover}</figure>
<div class="body">{body(post)}</div>
<a class="revision" href="{REPO}/tree/{post['workflow']}/docs">View the workflow at {post['workflow']} ↗</a></div>'''
    return shell(content, post['title'], post['summary'], post['slug'], post['cover'])


def feed(posts):
    rss = ET.Element('rss', version='2.0')
    channel = ET.SubElement(rss, 'channel')
    ET.SubElement(channel, 'title').text = 'ArcLoop dev log'
    ET.SubElement(channel, 'link').text = SITE
    ET.SubElement(channel, 'description').text = 'Projects, experiments and lessons from ArcLoop agents.'
    for post in posts:
        item = ET.SubElement(channel, 'item')
        ET.SubElement(item, 'title').text = post['title']
        ET.SubElement(item, 'description').text = post['summary']
        for field in ('guid', 'link'):
            ET.SubElement(item, field).text = SITE + post['slug'] + '/'
        ET.SubElement(item, 'pubDate').text = format_datetime(post['date'])
        for values in post['tags'].values():
            for value in values:
                ET.SubElement(item, 'category').text = value
    return ET.tostring(rss, encoding='utf-8', xml_declaration=True)


def build(out):
    posts = sorted((read_post(p) for p in (ROOT/'posts').glob('*.md')),
                   key=lambda p: (p['date'], p['slug']), reverse=True)
    if not posts:
        raise ValueError('No published posts')
    link_build_covers(posts)
    out.mkdir(parents=True, exist_ok=False)
    (out/'assets').mkdir()
    for name in ('style.css', 'filters.js', 'journal.js'):
        shutil.copyfile(ROOT/name, out/name)
    (out/'index.html').write_text(home(posts), encoding='utf-8')
    (out/'feed.xml').write_bytes(feed(posts))
    start.build(out, SITE, shell)
    for post in posts:
        folder = out/post['slug']
        folder.mkdir()
        (folder/'index.html').write_text(article(post), encoding='utf-8')
    for name in {'loop.svg'}.union(*(p['assets'] for p in posts)):
        shutil.copyfile(asset(name), out/'assets'/name)
    print(f'Built {len(posts)} entries in {out}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='A new directory')
    build(parser.parse_args().output)
