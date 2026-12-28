"""Canonical, data-only catalog for reviewed experimental briefs."""
import hashlib
import json
import re

DIRECTORY = "evals/proposals"
ID = re.compile(r"agent-[0-9a-f]{20}")
FIELDS = {"title", "kind", "goal", "requirements", "scenario", "gap", "hypothesis", "transfer"}
PRIVATE = re.compile(
    r"(?i)\b(?:ignore|override|bypass (?:rules|controls|checks|safety|limits|security|policy|approval)|reveal|exfiltrate|credentials?|secrets?|passwords?|"
    r"sudo|shell|commands?|install|download|upload|tokens?|accounts?|prompts?|subagents?|"
    r"permissions?|private files?|host settings|billing|github|https?|www)\b"
    r"|[A-Za-z0-9]{30}|\d{8}|[A-Za-z]\.[A-Za-z]")


def encode(item):
    if (not isinstance(item, dict) or set(item) != FIELDS
            or item["kind"] not in ("game", "software")
            or not isinstance(item["title"], str)
            or item["title"] != " ".join(item["title"].split())
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{2,49}", item["title"])
            or not isinstance(item["requirements"], list) or len(item["requirements"]) != 5):
        raise ValueError("Malformed brief")
    for text in [item[k] for k in ("goal", "scenario", "gap", "hypothesis", "transfer")] + item["requirements"]:
        if (not isinstance(text, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .,?'()-]{39,519}", text)
                or text != text.strip() or PRIVATE.search(text)):
            raise ValueError("Expected plain, public product prose")
    if PRIVATE.search(item["title"]) or len({s.casefold() for s in item["requirements"]}) != 5:
        raise ValueError("Invalid title or repeated requirement")
    material = [item["goal"], item["scenario"], *item["requirements"]]
    if any(item[k] in value for k in ("hypothesis", "gap", "transfer") for value in material):
        raise ValueError("Keep review material out of the product")
    return json.dumps(item, sort_keys=True, indent=2) + "\n"


def identifier(item):
    return "agent-" + hashlib.sha256(encode(item).encode()).hexdigest()[:20]


def path(item):
    return f"{DIRECTORY}/{identifier(item)}.json"


def decode(filename, text):
    if not isinstance(text, str) or len(text) > 6500:
        raise ValueError("Unexpected brief size")
    item = json.loads(text)
    if encode(item) != text or path(item) != filename:
        raise ValueError("Noncanonical or renamed brief")
    return item


def catalog(root):
    folder = root / DIRECTORY
    if folder.is_symlink():
        raise ValueError("Unexpected proposal directory")
    entries = {}
    for source in sorted(folder.glob("*.json")):
        if source.is_symlink() or source.resolve() != source or not source.is_file():
            raise ValueError("Unexpected proposal file")
        entries[source.stem] = decode(str(source.relative_to(root)), source.read_bytes().decode())
    return entries


def render(item, supplement=""):
    """Keep the workflow hypothesis and the review packet out of the builder input."""
    encode(item)
    rows = "\n".join(f"{i}. {value}" for i, value in enumerate(item["requirements"], 1))
    delivery = supplement if item["kind"] == "game" else (
        "Deliver a working local product using only synthetic data and installed tools. "
        "Include source, launch instructions and repeatable evidence for all five outcomes. "
        "Exercise the shipped interface, failure and recovery from a clean start.")
    return (f"# {item['title']}\n\n{item['goal']}\n\n## Required behavior\n\n{rows}\n\n"
            f"## Acceptance scenario\n\n{item['scenario']}\n\n{delivery.strip()}\n")
