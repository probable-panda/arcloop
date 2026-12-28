import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from orchestrator.release import Stale, Store


def git(repo, *args, data=b""):
    env = {
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_AUTHOR_NAME": "Owner", "GIT_COMMITTER_NAME": "Owner",
        "GIT_AUTHOR_EMAIL": "owner@example.org", "GIT_COMMITTER_EMAIL": "owner@example.org",
    }
    return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args],
                          env=env, cwd=repo, input=data, capture_output=True,
                          check=True).stdout.decode().strip()


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.init_repositories()

    def init_repositories(self, object_format="sha1"):
        self.owner = self.root / (object_format + " owner")
        self.remote = self.root / (object_format + " remote repo.git")
        self.private = self.root / (object_format + " private")
        flags = ["--template=", "-b", "main", "--object-format=" + object_format]
        git(self.root, "init", "--bare", *flags, str(self.remote))
        git(self.root, "init", *flags, str(self.owner))
        self.base = self.publish({"docs/RUN.md": "original\n", "docs/LOOPS.md": "loops",
                                  "docs/nested/foo.md": "café", "other.md": "unchanged"})
        self.store = Store(self.private, str(self.remote), object_format=object_format)

    def publish(self, files):
        for name, contents in files.items():
            path = self.owner / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
        git(self.owner, "add", "-A")
        git(self.owner, "commit", "-m", "Owner work")
        git(self.owner, "push", str(self.remote), "main")
        return git(self.owner, "rev-parse", "main")

    def test_fetch_read(self):
        self.assertEqual(self.store.head(), self.base)
        self.assertEqual(self.store.files(self.base), {
            "docs/RUN.md": "original\n", "docs/LOOPS.md": "loops",
            "docs/nested/foo.md": "café",
        })
        self.assertEqual(self.store.read(self.base, "other.md"), "unchanged")
        self.assertIsNone(self.store.read(self.base, "absent"))
        self.assertEqual(git(self.private, "rev-parse", "--is-bare-repository"), "true")
        self.assertEqual(self.private.stat().st_mode & 0o077, 0)

    def test_recover_publish_replay_and_rollback(self):
        base = self.store.head()
        post = "journal/posts/loop-first.md"
        changes = {"docs/RUN.md": "new\n", "docs/LOOPS.md": "edited", post: "release"}
        commit = self.store.prepare(base, changes, "Release")
        self.assertEqual(self.store.head(), base)
        restarted = Store(self.private, str(self.remote))
        self.assertEqual(restarted.prepare(base, dict(reversed(changes.items())),
                                          "Release"), commit)
        self.assertTrue(restarted.contains(base, commit))
        self.assertFalse(restarted.contains(commit, base))
        restarted.push(base, commit)
        restarted.push(base, commit)
        self.assertEqual(restarted.head(), commit)
        self.assertEqual(restarted.read(commit, post), "release")
        self.assertEqual(restarted.read(commit, "docs/RUN.md"), "new\n")
        self.assertEqual(restarted.read(commit, "other.md"), "unchanged")
        notice = "journal/posts/loop-first-reverted.md"
        correction = restarted.rollback(commit, {notice: "reverted"}, "Restore docs")
        self.assertEqual(restarted.head(), commit)
        restarted.push(commit, correction)
        restarted.push(base, commit)
        self.assertEqual(restarted.head(), correction)
        self.assertEqual(restarted.files(correction), restarted.files(base))
        self.assertEqual(restarted.files(correction, "journal"), {
            post: "release", notice: "reverted",
        })
        self.assertEqual(git(self.owner, "rev-parse", "HEAD"), base)
        self.assertEqual(git(self.owner, "status", "--porcelain"), "")

    def test_concurrent_work_and_changed_paths(self):
        base = self.store.head()
        candidate = self.store.prepare(base, {"docs/RUN.md": "new"}, "Release")
        (self.owner / "docs/LOOPS.md").rename(self.owner / "docs/renamed.md")
        (self.owner / "other.md").unlink()
        newer = self.publish({"another.md": "concurrent"})
        # Simulate a competing writer between checking and updating the ref.
        with patch.object(self.store, "head", side_effect=[base, self.store.head()]):
            with self.assertRaises(Stale):
                self.store.push(base, candidate)
        self.assertEqual(self.store.head(), newer)
        self.assertEqual(set(self.store.changed(base, newer)), {
            "docs/LOOPS.md", "docs/renamed.md", "other.md", "another.md",
        })
        with self.assertRaises(Stale):
            self.store.push(base, candidate)
        corrected = self.store.prepare(newer, {"docs/RUN.md": "new"}, "Release")
        self.store.push(newer, corrected)
        self.assertEqual(self.store.read(corrected, "another.md"), "concurrent")
        self.assertEqual(self.store.changed(newer, corrected), ["docs/RUN.md"])

    def test_transport_error_before_or_after_remote_accepts(self):
        base = self.store.head()
        candidate = self.store.prepare(base, {"docs/RUN.md": "new"}, "Release")
        invoke = self.store._git

        def disconnected(*args, **kwargs):
            if args[0] == "push":
                if applied:
                    invoke(*args, **kwargs)
                raise RuntimeError("lost connection")
            return invoke(*args, **kwargs)

        with patch.object(self.store, "_git", side_effect=disconnected):
            applied = False
            with self.assertRaisesRegex(RuntimeError, "lost connection"):
                self.store.push(base, candidate)
            self.assertEqual(self.store.head(), base)
            applied = True
            self.store.push(base, candidate)
            self.assertEqual(self.store.head(), candidate)

    def test_refuses_invalid_releases_and_rollback_notices(self):
        base = self.store.head()
        post = "journal/posts/loop-release-1.md"
        for name in ("docs/BRIEF.md", "docs/nested/foo.md", "other.md",
                     "journal/posts/loop-A.md", "journal/posts/loop-.md",
                     "docs/../other.md", "docs/.GIT/config", "journal/posts/loop-a/b.md"):
            with self.subTest(name=name), self.assertRaises(RuntimeError):
                self.store.prepare(base, {name: "text"}, "Release")
        for bad_changes in ({}, {"docs/RUN.md": "original\n"}, {"docs/RUN.md": "\0"}):
            with self.assertRaises(RuntimeError):
                self.store.prepare(base, bad_changes, "Release")
        commit = self.store.prepare(base, {post: "first", "docs/RUN.md": "new"}, "Release")
        with self.assertRaises(RuntimeError):
            self.store.prepare(commit, {post: "overwrite"}, "Edit journal")
        for bad in ({post: "overwrite"}, {"docs/LOOPS.md": "extra"},
                    {post: "x", "journal/posts/loop-another.md": "y"}):
            with self.assertRaises(RuntimeError):
                self.store.rollback(commit, bad, "Rollback")
        rolled = self.store.rollback(commit, {}, "Rollback")
        self.assertEqual(self.store.changed(base, rolled), [post])
        with self.assertRaises(RuntimeError):
            self.store.push(base, rolled)
        self.assertEqual(self.store.head(), base)

    def test_rejects_forged_commits_even_with_valid_parent(self):
        base = self.store.head()
        for kind in ("unrelated", "delete", "mode", "symlink", "merge"):
            with self.subTest(kind=kind):
                path = self.owner / "docs/RUN.md"
                if kind == "unrelated":
                    (self.owner / "other.md").write_text("different")
                elif kind == "delete":
                    path.unlink()
                elif kind == "mode":
                    path.chmod(0o755)
                elif kind == "symlink":
                    path.unlink()
                    path.symlink_to("../other.md")
                else:
                    path.write_text("allowed content")
                git(self.owner, "add", "-A")
                tree = git(self.owner, "write-tree")
                parents = ["-p", base]
                if kind == "merge":
                    parents.extend(["-p", git(self.owner, "commit-tree", tree, "-m", "other")])
                forged = git(self.owner, "commit-tree", tree, *parents, "-m", "forged")
                git(self.private, "fetch", str(self.owner), forged)
                with self.assertRaises(RuntimeError):
                    self.store.push(base, forged)
                self.assertEqual(self.store.head(), base)
                git(self.owner, "restore", "--source=HEAD", "--staged", "--worktree", ".")

    def test_symlinks_odd_paths_and_options(self):
        (self.owner / "journal").symlink_to("docs")
        (self.owner / "docs/link").symlink_to("../other.md")
        linked = self.publish({})
        self.assertEqual(self.store.head(), linked)
        with self.assertRaises(RuntimeError):
            self.store.files(linked)
        with self.assertRaises(RuntimeError):
            self.store.prepare(linked, {"journal/posts/loop-test.md": "text"}, "Release")
        for name in ("docs/link", "journal/RUN.md", "docs/../other.md", "docs//RUN.md",
                     ".git/HEAD", "/docs", ":(glob)docs/*", "docs/.Git/HEAD", "docs\n"):
            with self.subTest(name=name), self.assertRaises(RuntimeError):
                self.store.read(linked, name)
        for bad in ("HEAD", "--help", linked + "^", linked[:8], "0" * 40):
            with self.assertRaises(RuntimeError):
                self.store.files(bad)
        (self.owner / "docs/link").unlink()
        self.publish({"docs/odd\tname.md": "invalid"})
        with self.assertRaises(RuntimeError):
            self.store.files(self.store.head())

    def test_only_dedicated_store_and_approved_remote(self):
        for bad in ("--upload-pack=bad", "relative", "file:///example",
                    "https://github.com/probable-panda/arcloop.evil",
                    "https://user@github.com/probable-panda/arcloop",
                    "ext::bad", "/tmp/x\n", "//host/remote"):
            with self.subTest(remote=bad), self.assertRaises(RuntimeError):
                Store(self.root / "blocked", bad)
        with self.assertRaises(RuntimeError):
            Store(self.owner, str(self.remote))
        with self.assertRaises(RuntimeError):
            Store(self.private, str(self.owner))
        link = self.root / "link"
        link.symlink_to(self.private)
        with self.assertRaises(RuntimeError):
            Store(link, str(self.remote))
        self.assertEqual(git(self.owner, "status", "--porcelain"), "")

    def test_no_hooks_and_no_ambient_git_config(self):
        signal = self.root / "triggered"
        for repo, hook in ((self.private, "pre-push"), (self.private, "reference-transaction"),
                           (self.remote, "pre-receive")):
            script = repo / "hooks" / hook
            script.parent.mkdir(exist_ok=True)
            script.write_text(f"#!/bin/sh\ntouch '{signal}'\nexit 1\n")
            script.chmod(0o755)
        with patch.dict(os.environ, {
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow",
            "GIT_CONFIG_VALUE_0": "never", "GIT_DIR": str(self.owner / ".git"),
            "GIT_INDEX_FILE": str(signal),
        }):
            base = self.store.head()
            commit = self.store.prepare(base, {"docs/RUN.md": "new"}, "--help")
            self.store.push(base, commit)
            self.assertEqual(self.store.head(), commit)
        self.assertFalse(signal.exists())

    def test_all_document_targets_preserve_modes_and_unrelated_files(self):
        targets = {f"docs/{name}.md": "old" for name in (
            "WORKFLOW", "REVIEW", "RUN", "BRIEF", "STACK_DECISION", "LOOPS", "RUBRIC"
        )}
        (self.owner / "docs/RUN.md").chmod(0o755)
        (self.owner / "elsewhere").symlink_to("other.md")
        self.publish(targets)
        base = self.store.head()
        commit = self.store.prepare(base, dict.fromkeys(targets, "new"), "Full release")
        self.store.push(base, commit)
        self.assertEqual(set(self.store.changed(base, commit)), set(targets))
        self.assertTrue(git(self.private, "ls-tree", commit, "docs/RUN.md").startswith("100755"))
        self.assertEqual(git(self.private, "ls-tree", base, "elsewhere"),
                         git(self.private, "ls-tree", commit, "elsewhere"))

    def test_github_helper_is_scoped_and_noninteractive(self):
        remote = "https://github.com/probable-panda/arcloop"
        github = Store(self.root / "isolated", remote)
        self.assertEqual(git(github.path, "rev-parse", "--show-object-format"), "sha256")
        with patch("subprocess.run", side_effect=OSError("offline")) as invoke:
            with self.assertRaises(RuntimeError):
                github.head()
        args, kwargs = invoke.call_args
        self.assertIn(remote, args[0])
        self.assertIn("credential.helper=!/opt/homebrew/bin/gh auth git-credential", args[0])
        self.assertIn("http.followRedirects=false", args[0])
        self.assertEqual(kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(kwargs["env"]["GIT_ALLOW_PROTOCOL"], "https")

    def _commit_blob(self, base, name, contents):
        # Build trees directly so even a case-insensitive host can represent
        # both spellings of one filename in a forged commit.
        git(self.private, "read-tree", base)
        blob = git(self.private, "hash-object", "-w", "--stdin", data=contents)
        git(self.private, "-c", "core.ignoreCase=false", "update-index",
            "--add", "--cacheinfo", f"100644,{blob},{name}")
        tree = git(self.private, "write-tree")
        return git(self.private, "commit-tree", tree, "-p", base, "-m", "Fixture")

    def _reject_replacement(self, original, contents, target):
        base = self._commit_blob(self.store.head(), original, contents)
        git(self.private, "push", str(self.remote), f"{base}:refs/heads/main")
        self.assertEqual(self.store.head(), base)
        with self.subTest(stage="prepare"), self.assertRaises(RuntimeError):
            self.store.prepare(base, {target: "replacement"}, "Release")
        forged = self._commit_blob(base, target, b"replacement")
        self.assertEqual(self.store.changed(base, forged), [target])
        with self.subTest(stage="push"), self.assertRaises(RuntimeError):
            self.store.push(base, forged)
        self.assertEqual(self.store.head(), base)

    def test_rejects_binary_original(self):
        self._reject_replacement("docs/RUN.md", b"old\0file", "docs/RUN.md")

    def test_rejects_invalid_utf8_original(self):
        self._reject_replacement("docs/RUN.md", b"old\xfffile", "docs/RUN.md")

    def test_opaque_owner_filename(self):
        base = self.store.head()
        name = "other-\udcff.txt"
        tip = self._commit_blob(base, name, b"keep")
        self.assertEqual(self.store.changed(base, tip), [name])
        child = self.store.prepare(tip, {"docs/RUN.md": "update"}, "Trial")
        self.assertEqual(self.store.changed(tip, child), ["docs/RUN.md"])

    def test_rejects_post_case_collision(self):
        self._reject_replacement("journal/posts/Loop-CAS.md", b"old",
                                 "journal/posts/loop-cas.md")

    def test_rejects_document_case_collision(self):
        self._reject_replacement("docs/run.md", b"other", "docs/RUN.md")

    def test_rejects_directory_case_collision(self):
        self._reject_replacement("journal/Posts/other.md", b"old",
                                 "journal/posts/loop-cas.md")

    def test_rejects_top_level_case_collision(self):
        self._reject_replacement("Journal/other.md", b"old", "journal/posts/loop-cas.md")

    def test_sha256_store_fetch_recover_and_rollback(self):
        self.init_repositories("sha256")
        base = self.store.head()
        self.assertEqual(len(base), 64)
        self.assertEqual(self.store.read(base, "docs/RUN.md"), "original\n")
        with self.assertRaises(RuntimeError):
            self.store.files(base[:40])
        with self.assertRaises(RuntimeError):
            Store(self.private, str(self.remote), object_format="sha1")
        commit = self.store.prepare(base, {"docs/RUN.md": "new"}, "Release")
        self.assertEqual(len(commit), 64)
        restarted = Store(self.private, str(self.remote), object_format="sha256")
        restarted.push(base, commit)
        self.assertEqual(restarted.head(), commit)
        self.assertTrue(restarted.contains(base, commit))
        restored = restarted.rollback(commit, {}, "Restore")
        restarted.push(commit, restored)
        self.assertEqual(restarted.files(restarted.head()), restarted.files(base))
