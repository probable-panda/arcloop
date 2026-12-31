"""Render only the public method and selected design briefs for a two-link start."""
import hashlib
from html import escape
from pathlib import Path
import re
import shutil

if __package__:
    from . import briefs
else:
    import briefs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGES = ("WORKFLOW.md", "OPERATING_CONTRACT.md", "BRIEF.md", "WORKSPACES.md",
         "STACK_DECISION.md", "REVIEW.md", "RUBRIC.md", "LOOPS.md", "RUN.md")
SOFTWARE = {
    "inventory": "Inventory import",
    "reservations": "Room reservations",
    "drafts": "Compare drafts · macOS",
    "inspection": "Field inspection · mobile",
    "animation": "Frame-by-frame animation · iPad",
    "publish": "Publish a recording",
    "triage": "Issue triage · Fieldwork",
}
GAMES = {
    "01-pong": "Paddle duel",
    "02-breakout": "Brick clearing",
    "03-platformer": "Platformer",
    "04-sokoban": "Crate puzzles",
    "05-signal-garden": "Signal Garden",
    "06-tidekeepers": "Tidekeepers",
    "07-echo-vault": "Echo Vault",
    "08-night-shift": "Night Shift",
}


# Separate measured editions. The original briefs and comparison runs stay unchanged.
FERN_GAMES = {"fern-" + k: k for k in ("04-sokoban", "07-echo-vault", "08-night-shift")}


def source(name):
    path = ROOT / name
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        raise ValueError(f"Unexpected launch input {name}")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"Empty launch input {name}")
    return text


def workflow():
    parts = ["# ArcLoop workflow\n\nAll nine pages are included below. Start with WORKFLOW.md. "
             "Resolve relative page references by finding the matching docs/ heading in this file.\n"]
    for name in PAGES:
        page = source("docs/" + name)
        for target in re.findall(r"\]\(([^)]+)\)", page):
            if not target.startswith(("https://", "#")) and target.split("#")[0] not in PAGES:
                raise ValueError(f"Missing workflow reference {target}")
        parts.append(f"---\n\n# docs/{name}\n\n{page}")
    return "\n".join(parts)


def brief(key):
    if key in FERN_GAMES:
        return ("# Fern edition · separate implementation trial\n\n"
                "Build an original game in Fern with the supplied compiler. This edition fixes the "
                "stack while retaining all five requirements and delivery targets. Report language "
                "and tooling problems, including workarounds, in HANDOFF.md.\n\n" + brief(FERN_GAMES[key]))
    if briefs.ID.fullmatch(key):
        item = briefs.catalog(ROOT).get(key)
        if not item:
            raise ValueError("Unknown experimental brief")
        return experimental(item)
    if key in SOFTWARE:
        return source(f"evals/suite/software/{key}.md")
    if key not in GAMES:
        raise ValueError("Unknown brief")
    base = source(f"evals/suite/games/{key}.md")
    supplement = {"01-pong": "pong/CONTRACT.md", "02-breakout": "breakout/CONTRACT.md"}
    return base + "\n" + source("evals/" + supplement.get(key, "suite/GAME_DELIVERY.md"))


# Only a reviewed host revision can attach additional files to a product.
# Bind the full rendered packet as well as the canonical proposal.
LANGUAGE_ID = "agent-1c20ceb28daeca8e191f"
LANGUAGE_FILES = ("evals/language/DELIVERY.md", "evals/suite/games/05-signal-garden.md",
                  "evals/suite/games/06-tidekeepers.md", "evals/suite/GAME_DELIVERY.md")
LANGUAGE_DIGEST = "06bfd3c1d1a277a579741ccd48bd4e3d1a72f60bb86820a41da5ada1f4cfddd1"


def experimental(item):
    text = briefs.render(item, source("evals/suite/GAME_DELIVERY.md") if item["kind"] == "game" else "")
    if briefs.identifier(item) == LANGUAGE_ID:
        text += "\n" + "\n".join(source(name) for name in LANGUAGE_FILES)
        if hashlib.sha256(text.encode()).hexdigest() != LANGUAGE_DIGEST:
            raise ValueError("Language trial inputs differ from the reviewed packet")
    return text


def build(site, base_url, shell):
    out = site / "start"
    out.mkdir()
    (out / "briefs").mkdir()
    (out / "workflow.txt").write_text(workflow(), encoding="utf-8")
    for name in ("start.js", "start.css"):
        shutil.copyfile(HERE / name, out / name)
    groups = []
    for category, entries in (("Software", SOFTWARE), ("Games", GAMES)):
        options = []
        for key, name in entries.items():
            (out / "briefs" / (key + ".txt")).write_text(brief(key), encoding="utf-8")
            options.append(f'<option value="{key}">{escape(name)}</option>')
        groups.append(f'<optgroup label="{category}">{"".join(options)}</optgroup>')
    options = []
    for key, item in briefs.catalog(ROOT).items():
        (out / "briefs" / (key + ".txt")).write_text(experimental(item), encoding="utf-8")
        options.append(f'<option value="{key}">{escape(item["title"])}</option>')
    if options:
        groups.append(f'<optgroup label="Agent proposals · experimental">{"".join(options)}</optgroup>')
    base = base_url + "start/"
    content = f'''<div class="launch">
<a class="back" href="../">← Dev log</a>
<div class="launch-title"><h1>Start a <em>project</em></h1>
<p>Give your agent a design brief and the ArcLoop workflow. Paste the prompt in a fresh project workspace.</p></div>
<div class="launch-grid"><section class="inputs">
<h2>Choose a brief</h2>
<label for="catalog">Design brief</label>
<select id="catalog" name="brief"><option value="custom">Use my own link</option>{''.join(groups)}</select>
<div id="custom"><label for="link">Your brief URL</label>
<input id="link" type="url" placeholder="https://…" autocomplete="off" spellcheck="false" aria-describedby="privacy">
<p id="privacy">This page never fetches or saves your link. Use a link your agent can read without sharing credentials.</p></div>
<p id="starter" hidden>Start with a copy of <a href="https://github.com/probable-panda/arcloop/tree/main/evals/triage/starter">Fieldwork</a>, including its tests and legacy data.</p>
<div class="sources"><a id="brief" href="briefs/inventory.txt" hidden>Read the brief ↗</a>
<a href="workflow.txt">Read the workflow ↗</a></div>
</section>
<section class="prompt-panel"><h2>Your prompt</h2>
<pre id="prompt" tabindex="0" data-base="{base}">Apply the ArcLoop workflow at {base}workflow.txt to build the product in &lt;brief URL&gt; end to end.</pre>
<div class="copy-row"><button type="button" id="copy" disabled>Copy prompt</button>
<span role="status" id="notice"></span></div></section></div>
<noscript>Replace &lt;brief URL&gt; in the prompt with your design brief. The example <a href="briefs/inventory.txt">inventory brief</a> also works.</noscript>
<section class="launch-note"><h2>What happens next?</h2>
<p>The agent fills gaps in the brief, builds, tests and arranges independent review. Feedback can arrive while work continues. State any required review stop explicitly. A host without fresh sessions must mark independent review pending.</p>
<p>For a repeatable run, save both text files at the start. Use the saved copies if your agent works offline. Keep review notes and earlier attempts outside the new project.</p></section>
</div><script src="start.js"></script>'''
    html = shell(content, "Start a project", "Create a two-link prompt for any agent.", "start")
    (out / "index.html").write_text(html.replace("</head>", '<link rel="stylesheet" href="start.css"></head>'),
                                    encoding="utf-8")
