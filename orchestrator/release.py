"""Release transport for a dedicated, single-owner bare repository."""

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Optional

from journal import briefs
from . import media

_GITHUB = "https://github.com/probable-panda/arcloop"
_MAIN = "refs/heads/main"
_TRACKING = "refs/remotes/arcloop/main"
_DOCS = {f"docs/{name}.md" for name in (
    "WORKFLOW", "REVIEW", "RUN", "BRIEF", "STACK_DECISION", "LOOPS", "RUBRIC"
)}
_POST = re.compile(r"journal/posts/loop-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
_CONFIG = {
    "sha1": b"[core]\n\trepositoryformatversion = 0\n\tbare = true\n",
    "sha256": (b"[core]\n\trepositoryformatversion = 1\n\tbare = true\n"
               b"[extensions]\n\tobjectformat = sha256\n"),
}


class Stale(RuntimeError):
    """The remote main has changed since the release was prepared."""


class _GitError(RuntimeError):
    def __init__(self, command: str, result: subprocess.CompletedProcess):
        self.status = result.returncode
        error = result.stderr.decode("utf-8", "replace").strip()
        super().__init__(f"git {command} failed: {error}")


def _path(name: str) -> bytes:
    for part in name.split("/"):
        if (not re.fullmatch(r"[A-Za-z0-9_.-]+", part)
                or part.endswith(".") or part.lower() == ".git"):
            raise RuntimeError("Unsafe repository path")
    return name.encode("ascii")


def _regular(meta: Optional[bytes]) -> bytes:
    if not meta or not meta.startswith((b"100644 blob ", b"100755 blob ")):
        raise RuntimeError("Expected a regular file")
    return meta.split()[0]


def _parents(path: bytes):
    while path:
        path = path.rpartition(b"/")[0]
        yield path


def _text(data: bytes) -> str:
    if b"\0" in data:
        raise RuntimeError("Binary file")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise RuntimeError("Expected UTF-8 text") from exc


class Store:
    def __init__(self, path: Path, remote: str, *, object_format: Optional[str] = None):
        self.path = Path(path).absolute()
        self.remote = remote
        self._github = remote in (_GITHUB, _GITHUB + ".git")
        if not self._github:
            if (not os.path.isabs(remote) or not remote.isprintable()
                    or "::" in remote or remote.startswith("//")):
                raise RuntimeError("Unsupported release remote")
        if object_format is None:
            object_format = "sha256" if self._github else "sha1"
        if object_format not in _CONFIG:
            raise RuntimeError("Unsupported Git object format")
        self._oid_length = 64 if object_format == "sha256" else 40
        self.path.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self.path.is_symlink() or self.path.stat().st_uid != os.getuid():
            raise RuntimeError("Expected a private store directory")
        marker = self.path / "arcloop-release"
        config = self.path / "config"
        if not any(self.path.iterdir()):
            self.path.chmod(0o700)
            self._git("init", "--quiet", "--bare", "--template=", "--initial-branch=main",
                      "--object-format=" + object_format)
            config.write_bytes(_CONFIG[object_format])
            marker.write_text(remote, encoding="utf-8")
        if (not marker.is_file() or marker.is_symlink()
                or marker.read_text(encoding="utf-8") != remote
                or self.path.stat().st_mode & 0o077
                or not config.is_file() or config.is_symlink()
                or config.read_bytes() != _CONFIG[object_format]):
            raise RuntimeError("Expected the dedicated private ArcLoop release store")

    def _git(self, command: str, *args: str, data: bytes = b"",
             timestamp: str = "") -> bytes:
        # Never inherit ambient Git options, replacements, credentials or hooks.
        env = {
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
            "HOME": str(Path.home()),
            "LC_ALL": "C",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_ALLOW_PROTOCOL": "https" if self._github else "file",
            "GIT_TERMINAL_PROMPT": "0",
            "GH_PROMPT_DISABLED": "1",
        }
        if timestamp:
            for role in ("AUTHOR", "COMMITTER"):
                env[f"GIT_{role}_NAME"] = "ArcLoop Coordinator"
                env[f"GIT_{role}_EMAIL"] = "arcloop@users.noreply.github.com"
                env[f"GIT_{role}_DATE"] = timestamp
        cmd = ["git", "--git-dir=.", "-c", "core.hooksPath=/dev/null",
               "-c", "fetch.fsckObjects=true", "-c", "gc.auto=0"]
        if self._github:
            cmd += ["-c", "http.followRedirects=false",
                    "-c", "credential.helper=!/opt/homebrew/bin/gh auth git-credential"]
        # Local test transports start a second Git process that drops -c.
        # Keep these command strings constant and independent of the remote.
        cmd.append(command)
        if not self._github and command == "push":
            cmd.append("--receive-pack=git -c core.hooksPath=/dev/null receive-pack")
        elif not self._github and command == "fetch":
            cmd.append("--upload-pack=git -c core.hooksPath=/dev/null upload-pack")
        try:
            result = subprocess.run(cmd + list(args), cwd=self.path, env=env,
                                    input=data, capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f"Cannot complete git {command}") from exc
        if result.returncode:
            raise _GitError(command, result)
        return result.stdout

    def _commit(self, sha: str) -> str:
        if (len(sha) != self._oid_length or not re.fullmatch("[0-9a-f]+", sha)
                or self._git("cat-file", "-t", sha) != b"commit\n"):
            raise RuntimeError("Expected a full commit ID")
        return sha

    def head(self) -> str:
        self._git("fetch", "--quiet", "--no-tags", "--no-recurse-submodules",
                  "--", self.remote, f"+{_MAIN}:{_TRACKING}")
        return self._commit(self._git("rev-parse", _TRACKING).decode().strip())

    def contains(self, commit: str, head: str) -> bool:
        commit, head = self._commit(commit), self._commit(head)
        try:
            self._git("merge-base", "--is-ancestor", commit, head)
            return True
        except _GitError as exc:
            if exc.status == 1:
                return False
            raise

    def changed(self, base: str, tip: str) -> list[str]:
        paths = self._git("diff-tree", "--no-commit-id", "--name-only", "-r", "-z",
                          "--no-renames", self._commit(base), self._commit(tip), "--")
        return [path.decode("utf-8", "surrogateescape") for path in paths.split(b"\0") if path]

    def _entries(self, sha: str) -> dict[bytes, bytes]:
        # Keep raw names and modes of unrelated files, trees and gitlinks intact.
        rows = self._git("ls-tree", "-rtz", self._commit(sha))
        entries = {}
        for row in rows.split(b"\0"):
            if row:
                meta, path = row.split(b"\t", 1)
                entries[path] = meta
        return entries

    @staticmethod
    def _directory(entries: dict, path: bytes):
        if path in entries and not entries[path].startswith(b"040000 tree "):
            raise RuntimeError("Expected a directory")

    def _blob(self, meta: bytes) -> str:
        _regular(meta)
        return _text(self._git("cat-file", "blob", meta.split()[2].decode()))

    def read(self, sha: str, name: str) -> Optional[str]:
        path = _path(name)
        entries = self._entries(sha)
        for directory in _parents(path):
            self._directory(entries, directory)
        return self._blob(entries[path]) if path in entries else None

    def capture(self, sha, name):
        if not media.COVER.fullmatch(name):
            raise RuntimeError("Unexpected capture name")
        meta = self._entries(sha).get(_path(name))
        _regular(meta)
        oid = meta.split()[2].decode()
        if int(self._git("cat-file", "-s", oid)) > media.LIMIT:
            raise RuntimeError("Oversized capture")
        return self._git("cat-file", "blob", oid)

    def files(self, sha: str, prefix: str = "docs", *, names=None) -> dict[str, str]:
        root = _path(prefix)
        entries = self._entries(sha)
        for directory in (root, *_parents(root)):
            self._directory(entries, directory)
        result = {}
        selected = {_path(n) for n in names} if names is not None else None
        for path, meta in entries.items():
            if selected is not None and path not in selected:
                continue
            if path.startswith(root + b"/"):
                name = _text(path)
                _path(name)
                if not meta.startswith(b"040000 tree "):
                    result[name] = self._blob(meta)
        return result

    def _tree(self, base: str, changes: dict) -> str:
        entries = self._entries(base)
        proposed = [p for p in changes if p.startswith(briefs.DIRECTORY + "/")]
        if proposed:
            if (len(changes) != 2 or len(proposed) != 1
                    or not any(_POST.fullmatch(p) for p in changes)):
                raise RuntimeError("A new brief must accompany only its own dispatch")
            try:
                briefs.decode(proposed[0], changes[proposed[0]])
            except (ValueError, RecursionError) as error:
                raise RuntimeError("Invalid candidate brief") from error
        directories = set()
        updates = {}
        for name, value in changes.items():
            path = _path(name)
            cover = media.COVER.fullmatch(name)
            if cover:
                post = "journal/posts/" + cover[1] + ".md"
                if (path in entries or set(changes) != {post, name}
                        or not isinstance(changes[post], str) or not isinstance(value, bytes)
                        or media.clean(value) != value):
                    raise RuntimeError("Expected one fresh product screenshot and its report")
                try:
                    meta, _ = json.JSONDecoder().raw_decode(changes[post])
                except (ValueError, RecursionError) as error:
                    raise RuntimeError("Missing product report") from error
                if not isinstance(meta, dict) or meta.get("cover") != Path(name).name:
                    raise RuntimeError("Unreferenced product screenshot")
                mode = b"100644"
            elif name in _DOCS:
                mode = _regular(entries.get(path))
                self._blob(entries[path])  # Rollback must be able to read the original.
            elif (_POST.fullmatch(name) or name in proposed) and path not in entries:
                mode = b"100644"
            else:
                raise RuntimeError(f"Release cannot write {name}")
            if not cover and (not isinstance(value, str) or "\0" in value):
                raise RuntimeError("Expected text")
            for directory in _parents(path):
                self._directory(entries, directory)
                directories.add(directory)
            updates[path] = mode, value if cover else value.encode()

        # ls-tree -t includes directories, so check every affected component.
        # Unrelated paths need not be valid UTF-8 or unique under case folding.
        targets = {path.decode("ascii").casefold(): path for path in directories | updates.keys()}
        for existing in entries:
            target = targets.get(existing.decode("utf-8", "surrogateescape").casefold())
            if target is not None and target != existing:
                raise RuntimeError("Case-insensitive path collision")

        for path, (mode, value) in updates.items():
            oid = self._git("hash-object", "-w", "--stdin", data=value).strip()
            entries[path] = mode + b" blob " + oid

        # Build only the affected directories, from leaves to root. No checkout,
        # filters, staging area, or implicit deletion of unrepresented files.
        for directory in sorted(directories, key=len, reverse=True):
            rows = []
            for path, meta in entries.items():
                parent, _, name = path.rpartition(b"/")
                if parent == directory:
                    rows.append(meta + b"\t" + name + b"\0")
            oid = self._git("mktree", "-z", data=b"".join(rows)).strip()
            entries[directory] = b"040000 tree " + oid
        if not directories:
            raise RuntimeError("Empty release")
        return entries[b""].split()[2].decode()

    def prepare(self, base: str, changes: dict, title: str) -> str:
        if not title.strip() or not title.isprintable():
            raise RuntimeError("Expected a one-line release title")
        tree = self._tree(base, changes)
        if tree == self._git("rev-parse", base + "^{tree}").decode().strip():
            raise RuntimeError("Empty release")
        # A stable parent-relative date makes retries produce the same commit.
        seconds = int(self._git("show", "-s", "--format=%ct", base))
        commit = self._git("commit-tree", tree, "-p", base, data=(title + "\n").encode(),
                           timestamp=f"@{seconds + 1} +0000").decode().strip()
        self._git("update-ref", "refs/arcloop/prepared/" + commit, commit)
        return commit

    def _verify(self, commit: str, expected: Optional[str] = None) -> tuple[str, dict]:
        # Validate the actual parent and tree even if the caller recovered the
        # candidate from disk. Reconstructing the tree catches hidden mode or
        # empty-directory changes that a list of paths alone would miss.
        fields = self._git("show", "-s", "--format=%T %P", self._commit(commit)).split()
        if len(fields) != 2:
            raise RuntimeError("Expected exactly one parent")
        tree, base = (field.decode("ascii") for field in fields)
        if expected is not None and base != expected:
            raise RuntimeError("Expected a direct child of the release base")
        entries = self._entries(commit)
        changes = {}
        for name in self.changed(base, commit):
            path = _path(name)
            if path not in entries:
                raise RuntimeError("Release cannot remove files")
            changes[name] = self.capture(commit, name) if media.COVER.fullmatch(name) else self._blob(entries[path])
        if tree != self._tree(base, changes):
            raise RuntimeError("Release tree includes unauthorized changes")
        return base, changes

    def push(self, base: str, commit: str, before_send=None) -> None:
        self._verify(commit, base)
        current = self.head()
        if current != base:
            if self.contains(commit, current):
                return
            raise Stale("Remote main has moved")
        if before_send:
            before_send()
        try:
            # A verified single-parent child is necessarily a fast-forward
            # from base. The explicit lease also guards concurrent rewinds.
            self._git("push", "--quiet", "--no-follow-tags", "--no-recurse-submodules",
                      f"--force-with-lease={_MAIN}:{base}", "--", self.remote,
                      f"{commit}:{_MAIN}")
        except RuntimeError:
            # The server may have applied the update before the connection died.
            current = self.head()
            if self.contains(commit, current):
                return
            if current != base:
                raise Stale("Remote main moved during release")
            raise

    def rollback(self, bad: str, notice: dict[str, str], title: str) -> str:
        if len(notice) > 1 or any(not _POST.fullmatch(name) for name in notice):
            raise RuntimeError("Expected at most one new journal notice")
        parent, changed = self._verify(bad)
        originals = self._entries(parent)
        changes = {name: self._blob(originals[_path(name)]) for name in changed
                   if name in _DOCS}
        changes.update(notice)
        return self.prepare(bad, changes, title)
