import json
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from journal import build


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.tags, self.controls = [], [], []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'article':
            self.tags.append(json.loads(attrs['data-post']))
        if tag == 'select':
            self.controls.append(attrs['name'])
        for key in ('src', 'href'):
            if key in attrs:
                self.links.append(attrs[key])


class JournalTests(unittest.TestCase):
    def test_public_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).resolve() / 'site'
            build.build(out)
            posts = sorted((build.read_post(p) for p in (build.ROOT/'posts').glob('*.md')),
                           key=lambda p: (p['date'], p['slug']), reverse=True)
            home = Page(out/'index.html')
            self.assertEqual(home.controls, list(build.FIELDS))
            self.assertEqual(home.tags, [post['tags'] for post in posts])
            self.assertTrue(any('Pong' in post['game'] for post in home.tags))
            feed = ET.parse(out/'feed.xml')
            self.assertEqual([i.text for i in feed.findall('channel/item/link')],
                             [build.SITE + post['slug'] + '/' for post in posts])
            for page in out.rglob('*.html'):
                for link in Page(page).links:
                    url = urlsplit(link)
                    if url.scheme:
                        self.assertEqual(url.scheme, 'https')
                        continue
                    target = (page.parent / url.path).resolve()
                    self.assertTrue(target == out or out in target.parents)
                    self.assertTrue(target.is_file() or (target/'index.html').is_file(), link)
            self.assertFalse(list(out.rglob('*.md')))
            self.assertFalse(list(out.rglob('*.py')))
            self.assertFalse((out/'runs').exists())
            with self.assertRaises(FileExistsError):
                build.build(out)

    def test_only_named_assets(self):
        for name in ('../build.py', 'missing.png', '../assets/loop.svg', '/runs/trace.png'):
            with self.assertRaises(ValueError):
                build.asset(name)
