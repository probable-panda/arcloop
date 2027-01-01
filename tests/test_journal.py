import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from journal import build, start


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
        if tag == 'video':
            if (attrs.get('preload') != 'none' or 'autoplay' in attrs or
                    'controls' not in attrs or not attrs.get('poster') or not attrs.get('aria-label')):
                raise AssertionError('Clips need user controls, deferred playback, a poster and a description')
        for key in ('src', 'href', 'poster'):
            if key in attrs:
                self.links.append(attrs[key])


class JournalTests(unittest.TestCase):
    def test_comparison_table(self):
        html = build.body(dict(blocks=['| Language | Time |\n| --- | --- |\n| <A> | 2 & 3 |']))
        self.assertIn('<th scope="row">&lt;A&gt;</th><td>2 &amp; 3</td>', html)
        self.assertIn('<th scope="col">Language</th>', html)
        for broken in ('| A | B |', '| A | B |\n| --- | --- |\n| 1 |',
                       '| A | B |\n| - | - |\n| 1 | 2 |'):
            with self.assertRaises(ValueError):
                build.body(dict(blocks=[broken]))

    def test_model_roles_share_the_filter(self):
        for project, role in [("Agent proposals", "Brief &amp; review"), ("Product builds", "Builder")]:
            tags = dict(project=["ArcLoop", project, "Demo"], model=["Claude Opus 5.6"])
            links = build.tag_links(dict(tags=tags), "./")
            self.assertIn(f'aria-label="{role} · Claude Opus 5.6. Filter by model"', links)
            self.assertIn(f'>{role} · Claude Opus 5.6</a>', links)
            self.assertIn("?model=Claude+Opus+5.6", links)

    def test_proposals_link_to_a_later_build_only(self):
        proposal = dict(tags={"project": ["ArcLoop", "Agent proposals", "Demo"]},
                        cover="loop.svg", date=2, slug="demo", assets={"loop.svg"})
        report = dict(tags={"project": ["ArcLoop", "Product builds", "Demo", "Agent proposals"]},
                      date=3, slug="demo-build", cover="first.png", alt="A captured result")
        other = dict(report, tags={"project": ["ArcLoop", "Product builds", "Demo 2", "Agent proposals"]})
        build.link_build_covers([proposal, other, dict(report, date=1)])
        self.assertEqual(proposal["cover"], "loop.svg")
        build.link_build_covers([dict(report, date=4, cover="later.png"), proposal, report])
        self.assertEqual(proposal["illustrated_by"], "demo-build")
        self.assertEqual(proposal["cover"], "first.png")

    @unittest.skipUnless(shutil.which('node'), 'Node is required for the journal reader')
    def test_status_reader(self):
        subprocess.run(['node', str(Path(__file__).with_name('journal_status.cjs')),
                        str(build.ROOT / 'journal.js')], check=True)

    def test_live_home_and_publication_times(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'site'
            build.build(out)
            index = (out / 'index.html').read_text()
            self.assertIn('id="live"', index)
            self.assertIn('Waiting for repairs', index)
            self.assertIn('src="./journal.js"', index)
            for path in (build.ROOT / 'posts').glob('*.md'):
                post = build.read_post(path)
                page = (out / post["slug"] / 'index.html').read_text()
                self.assertIn('src="../journal.js"', page)
                self.assertNotIn('id="live"', page)
                for html in (index, page):
                    self.assertIn(build.stamp(post), html)
                self.assertRegex(build.stamp(post), r'\d{2}:\d{2} UTC</time>')

    def test_replay_disclosure(self):
        result = build.body(dict(blocks=["First", "## Replay the scores", "`a < b`"]))
        self.assertEqual(result, "<p>First</p>\n<details><summary>Replay the scores</summary>\n"
                         "<p><code>a &lt; b</code></p>\n</details>")

    @unittest.skipUnless(shutil.which('node'), 'Node is required for the prompt controls')
    def test_start_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'site'
            build.build(out)
            subprocess.run(['node', str(Path(__file__).with_name('start_controls.cjs')),
                            str(out / 'start'), build.SITE + 'start/',
                            *start.SOFTWARE, *start.GAMES, *start.briefs.catalog(start.ROOT)], check=True)

    def test_two_link_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "out"
            build.build(destination)
            entry = destination / "start"
            pages = (entry/"workflow.txt").read_text()
            self.assertEqual({f.name for f in (start.ROOT/"docs").glob("*.md")}, set(start.PAGES))
            for name in start.PAGES:
                self.assertEqual(pages.count(start.source("docs/" + name)), 1)
            suite = start.ROOT/"evals/suite"
            self.assertEqual({p.stem for p in (suite/"games").glob("*.md")}, set(start.GAMES))
            self.assertEqual({p.stem for p in (suite/"software").glob("*.md") if p.stem != "README"},
                             set(start.SOFTWARE))
            briefs = entry/"briefs"
            extra = start.briefs.catalog(start.ROOT)
            self.assertEqual({p.name for p in briefs.iterdir()},
                             {k+".txt" for k in (*start.GAMES, *start.SOFTWARE, *extra)})
            for key, item in extra.items():
                packet = (briefs/(key+".txt")).read_text()
                self.assertEqual(packet, start.brief(key))
                self.assertIn(item["scenario"], packet)
                self.assertNotIn(item["hypothesis"], packet)
            for key in start.SOFTWARE:
                self.assertEqual((briefs/(key+".txt")).read_bytes(), (suite/"software"/(key+".md")).read_bytes())
            for key in start.GAMES:
                extra = {"01-pong": "pong/CONTRACT.md", "02-breakout": "breakout/CONTRACT.md"}
                delivery = suite.parent / extra.get(key, "suite/GAME_DELIVERY.md")
                expected = (suite/"games"/(key+".md")).read_bytes() + b"\n" + delivery.read_bytes()
                self.assertEqual((briefs/(key+".txt")).read_bytes(), expected)
            for key in ("../inventory/check.py", "README", "PILOT_001", "SELF_001"):
                with self.assertRaises(ValueError):
                    start.brief(key)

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

    def test_comparison_project_histories(self):
        source = next((build.ROOT / 'posts').glob('*.md'))
        metadata, offset = json.JSONDecoder().raw_decode(source.read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.md'
            for projects in (['A', 'B'], [], [''], [False], None):
                metadata['project'] = projects
                path.write_text(json.dumps(metadata) + source.read_text(encoding='utf-8')[offset:],
                                encoding='utf-8')
                if projects == ['A', 'B']:
                    self.assertEqual(build.read_post(path)['tags']['project'], projects)
                else:
                    with self.assertRaises(ValueError):
                        build.read_post(path)
