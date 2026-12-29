"""Exercise the archive, review, Git and deployed consumer as one path."""
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

from orchestrator import builder, media, projects, providers, public, records
import test_continuous


def png(color=2, extra=b"", data=None):
    head = struct.pack(">IIBBBBB", 240, 160, 8, color, 0, 0, 0)
    if data is None:
        pixel = b"\x23\x57\x42" + (b"\xff" if color == 6 else b"")
        data = zlib.compress((b"\x00" + pixel * 240) * 160)
    return (media.SIGNATURE + media._chunk(b"IHDR", head) + extra
            + media._chunk(b"IDAT", data) + media._chunk(b"IEND", b""))


class CaptureTests(unittest.TestCase):
    def test_repack(self):
        for color in (2, 6):
            clean = png(color)
            original = png(color, media._chunk(b"tEXt", b"comment\0private note"))
            self.assertEqual(media.clean(original), clean)
            self.assertEqual(media.clean(clean), clean)
        invalid = [b"not a PNG", png() + b"trailer", b"x" * (media.LIMIT + 1),
                   png()[:-1], png()[:-1] + b"X", png(extra=media._chunk(b"acTL", b"")),
                   png(extra=media._chunk(b"tRNS", b"x")), png(3),
                   png(6, data=zlib.compress(bytes(961 * 160))),
                   png(data=zlib.compress(bytes(721 * 161))),
                   png(data=zlib.compress(bytes(721 * 160))+b"another payload"),
                   png(data=zlib.compress(b"\x05" + bytes(721 * 160-1)))]
        for value in invalid:
            self.assertIsNone(media.clean(value))

    def test_no_links_or_alternative_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            p = work / "private.png"
            p.write_bytes(png())
            self.assertIsNone(media.candidate(work))
            (work / "journal.png").symlink_to(p)
            self.assertIsNone(media.candidate(work))

    def test_only_review_gets_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            work.mkdir()
            def check(args, **kwargs):
                target = Path(args[args.index("--image")+1])
                self.assertEqual(target.read_bytes(), png())
                self.assertNotIn(work, target.parents)
                self.assertNotIn("resume", args)
                raise OSError()
            with patch.object(builder.subprocess, "Popen", side_effect=check):
                with self.assertRaises(providers.Unavailable):
                    builder.invoke(work, projects.REVIEW, None, lambda: True, screenshot=png())
            self.assertNotIn("--image", builder.command(None))


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.pipe = test_continuous.Pipeline("test_immediate_handoff_and_legacy_delay")
        self.pipe.setUp()
        self.addCleanup(self.pipe.doCleanups)
        self.agent = self.pipe.agent
        self.approval = True
        self.input = png(extra=media._chunk(b"tEXt", b"note\x00Private observations"))
        self.preview = media.digest(png())
        self.agent.build = self.invoke

    def invoke(self, work, prompt, session, guard, *, screenshot=None, model=None):
        response = self.pipe.invoke(work, prompt, session, guard, model=model)
        if prompt.startswith(projects.BUILD):
            (work/"product/journal.png").write_bytes(self.input)
        if prompt == projects.REVIEW:
            if screenshot:
                self.assertEqual(screenshot, png())
                response["preview"] = self.preview
            answer = json.loads(response["text"])
            answer["publish_screenshot"] = self.approval
            response["text"] = json.dumps(answer)
        return response

    def test_publish_recover_and_verify_again(self):
        seen = {}
        def observe(commit, pages):
            seen.update(pages)
            return "pending"
        self.agent.check = observe
        self.assertEqual(self.agent.tick(), "waiting-pages")
        c = self.agent.active
        name = "assets/loop-" + c["id"] + ".png"
        self.assertEqual(seen[name], png())
        self.assertIn(name.encode(), seen["loop-" + c["id"] + "/"])
        self.assertEqual(self.agent.repo.capture(c["commit"], "journal/" + name), png())
        self.assertEqual(len(self.agent.repo.changed(c["base"], c["commit"])), 2)
        reboot = self.pipe.fixture.coordinator()
        reboot.check = lambda sha, pages: "pass" if seen == pages else "failed"
        self.assertEqual(reboot.tick(), "verified")
        self.assertEqual(len(self.pipe.calls), 3)
        self.assertIn("screenshot", reboot.state["products"][c["name"]]["result"])

    def test_approval_cannot_name_files_or_override_the_digest(self):
        for number, (approval, preview, original) in enumerate([
                (False, self.preview, self.input), ("true", self.preview, self.input),
                (True, "0"*64, self.input), (True, self.preview, b"not a PNG")], 1):
            self.approval, self.preview, self.input = approval, preview, original
            fixture = self.pipe.fixture
            c = projects.create(self.pipe.home, projects.ORDER[0], fixture.docs, fixture.base, number)
            result = projects.submit(self.pipe.home, c, self.agent.guard, self.invoke)
            self.assertNotIn("screenshot", result)
            self.assertEqual(result["decision"], "verified")
            post = next(iter(public.project_article(c, result).values()))
            self.assertIn('"cover": "loop.svg"', post)

    def test_unavailable_vision_client(self):
        def retry(*args, **kwargs):
            marker = args[0] / "scratch/review_partial"
            if kwargs.get("screenshot"):
                marker.write_text("previous verdict")
                raise providers.Unavailable("No vision")
            if args[1] == projects.REVIEW:
                self.assertFalse(marker.exists())
            return self.invoke(*args, **kwargs)
        self.agent.build = retry
        self.assertEqual(self.agent.tick(), "verified")
        self.assertEqual(len(self.agent.repo.changed(self.pipe.fixture.base, self.agent.repo.head())), 1)

    def test_cannot_flip_rejection_after_review_checkpoint(self):
        self.approval = False
        c = self.pipe.create()
        def crash(path, data):
            records.save(path, data)
            if path.name == "review.json":
                raise InterruptedError()
        with patch.object(projects, "save", crash), self.assertRaises(InterruptedError):
            projects.submit(self.pipe.home, c, self.agent.guard, self.invoke)
        folder = self.pipe.home / "projects" / c["id"]
        response, = folder.glob("reviewer/*/response.json")
        raw = records.load(response)
        raw["text"] = json.dumps(dict(json.loads(raw["text"]), publish_screenshot=True))
        records.save(response, raw)
        with self.assertRaises(records.Refused):
            projects.submit(self.pipe.home, c, self.agent.guard, self.invoke)
        # Old summaries do not bind an image decision. They stay text only.
        summary = records.load(folder / "review.json")
        del summary["response_key"]
        records.save(folder / "review.json", summary)
        self.assertNotIn("screenshot", projects.reconcile(folder, c))

    def test_repair_cannot_inherit_a_cover(self):
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        old = self.agent.state["products"][projects.ORDER[0]]
        self.assertIn("screenshot", old["result"])
        root = self.pipe.home / "projects" / old["id"]
        saved = root / records.load(root / "build.json")["snapshot"] / "journal.png"
        self.pipe.quality = "PASS"
        fixture = self.pipe.fixture
        revision = projects.create(self.pipe.home, projects.ORDER[0], fixture.docs, fixture.base, 2, old)
        def repair(work, prompt, session, guard, **kwargs):
            self.assertFalse((work / "product/journal.png").exists())
            return self.pipe.invoke(work, prompt, session, guard, **kwargs)
        result = projects.submit(self.pipe.home, revision, self.agent.guard, repair)
        self.assertNotIn("screenshot", result)
        self.assertEqual(saved.read_bytes(), self.input)

    def test_only_append_one_clean_screenshot_for_its_own_report(self):
        repo = self.agent.repo
        post = "journal/posts/loop-20261231t110000z-p1.md"
        name = "journal/assets/loop-20261231t110000z-p1.png"
        text = json.dumps(dict(cover=Path(name).name))
        base = self.pipe.fixture.base
        for pair in ({name: png()}, {name: png(), post: "{}"}, {name: self.input, post: text},
                     {name: b"", post: text}, {name: png(), post: text, "docs/RUN.md": "changed"},
                     {name.replace("p1","p2"): png(), post: text}, {name+".txt": png(), post: text}):
            with self.assertRaises(RuntimeError):
                repo.prepare(base, pair, "Reject")
        saved = repo.prepare(base, {name: png(), post: text}, "Capture")
        with self.assertRaises(RuntimeError):
            repo.prepare(saved, {name: png(), post: text}, "Overwrite")
