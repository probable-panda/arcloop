"""One writer, atomic local checkpoints and resumable text-only conversations."""

import contextlib
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import uuid

from . import providers


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def key(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def load(path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf8"))


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
        json.dump(obj, f, sort_keys=True, indent=2, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class Busy(Exception):
    pass


class Paused(Exception):
    pass


class Retry(Exception):
    """No provider currently available. Leave the cursor untouched."""


class Refused(Exception):
    """The experiment cannot provide evidence for adoption."""


@contextlib.contextmanager
def lock(home):
    with (home / "lock").open("a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Busy()
        yield


def parse(text):
    if not isinstance(text, str) or len(text) > 32768:
        raise ValueError("Unexpected response size")
    fence = "```"
    if text.strip().startswith(fence):
        lines = text.strip().splitlines()
        if len(lines) < 3 or lines[0] not in (fence, fence + "json") or lines[-1] != fence:
            raise Refused("Ambiguous response fence")
        text = "\n".join(lines[1:-1])
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise Refused("Conflicting or duplicate response fields")
        return obj
    answer = json.loads(text, object_pairs_hook=unique)
    key(answer)  # Reject non-finite values, including nested exponent overflow.
    if not isinstance(answer, dict):
        raise ValueError("Expected JSON object")
    return answer


class Conversations:
    """A lost text turn is quarantined. Nothing it said can have been integrated."""

    def __init__(self, home, folder, order, guard, invoke, replay=False):
        self.home, self.folder, self.order = home, folder, order
        self.guard, self.invoke = guard, invoke
        self.cooldowns = home / "cooldowns.json"
        self.replay = replay

    def available(self):
        until = load(self.cooldowns, {})
        return [p for p in self.order if until.get(p, 0) <= time.time()]

    def one(self, role, packet, provider, previous=None):
        self.guard()
        folder = self.folder / "calls" / role / provider
        signature = key([packet, provider, previous and previous["session"]])
        receipt = folder / "answer.json"
        if receipt.exists():
            result = load(receipt)
            if (result["input"] != signature or result["provider"] != provider or
                    key(result["answer"]) != key(parse(result["text"])) or
                    previous and result["session"] != previous["session"]):
                raise Refused("Receipt mismatch")
            return result
        if self.replay:
            raise Refused("Incomplete review receipts")
        if role in ("technical", "audit") and any(folder.glob("*/reply.json")):
            raise Refused("Interrupted review before validation")
        if provider not in self.available():
            raise Retry()
        attempt = folder / uuid.uuid4().hex
        attempt.mkdir(parents=True, mode=0o700)
        cwd = Path(previous["cwd"]) if previous else attempt / "work"
        if not previous:
            cwd.mkdir(mode=0o700)
        session = previous and previous["session"]
        save(attempt / "request.json", dict(packet=packet, when=now(), resume=session))
        try:
            out = self.invoke(provider, json.dumps(packet, ensure_ascii=False), cwd, session)
            if (out["provider"] != provider or not out["session"] or
                    (session and session != out["session"])):
                raise providers.Unavailable("Session mismatch")
            result = dict(out, input=signature, cwd=str(cwd), when=now())
            save(attempt / "reply.json", result)
            result["answer"] = parse(out["text"])
        except (providers.Unavailable, ValueError, RecursionError) as error:
            save(attempt / "failed.json", dict(when=now(), reason=type(error).__name__))
            if role in ("technical", "audit") and not isinstance(error, providers.Unavailable):
                raise Refused("Unreadable review") from error
            until = load(self.cooldowns, {})
            until[provider] = time.time() + (3600 if isinstance(error, providers.Unavailable) else 600)
            save(self.cooldowns, until)
            raise Retry() from error
        save(receipt, result)
        return result

    def ask(self, role, packet, prefer=()):
        # A recovered run must first find a completed answer even if the
        # provider has since become unavailable or preferences changed.
        root = self.folder / "calls" / role
        if role in ("technical", "audit"):
            responses = list(root.glob("*/*/reply.json"))
            answers = list(root.glob("*/answer.json"))
            if len(responses) != len(answers) or len(answers) > 1:
                raise Refused("Interrupted or duplicate independent review")
            if answers:
                reply, receipt = load(responses[0]), load(answers[0])
                if (responses[0].parent.parent != answers[0].parent or
                        any(receipt.get(k) != v for k, v in reply.items())):
                    raise Refused("Review receipt changed")
        choices = list(dict.fromkeys([*prefer, *self.order]))
        choices.sort(key=lambda p: not (self.folder / "calls" / role / p / "answer.json").exists())
        for name in choices:
            try:
                return self.one(role, packet, name)
            except Retry:
                continue
        raise Retry()

    def reflect(self, role, author):
        prompt = {"task": "Reflect on this implementation in this same session. No tools or edits. "
                  "What worked, what caused friction, which evidence supports it and what one change "
                  "would you test next? Return only a JSON object with a reflection string."}
        response = self.one(role + "-retro", prompt, author["provider"], author)
        reflection = response["answer"].get("reflection")
        if not isinstance(reflection, str) or not reflection.strip():
            raise Refused("Missing retrospective")
        return response

    def session_ids(self):
        return [load(p)["session"] for p in self.folder.glob("calls/*/*/answer.json")
                if not p.parents[1].name.endswith("-retro")]
