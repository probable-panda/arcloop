"""Host-owned follow-ups. Never change the original brief or its five checks."""
import re
import time

from journal import start
from .records import Refused

FERN = (
    ("A scanner written in Fern",
     "Implement source scanning in Fern. Read the scanner's own source, both games and "
     "unseen snippets. Compare token kinds, positions, indentation and errors with the "
     "reference on valid and malformed input. Host glue may transport bytes only. Show "
     "a failing control, document capacity limits and preserve the reference compiler."),
    ("A parser that reads its own source",
     "Build the parser in Fern on top of the scanner. Compare syntax trees and error "
     "positions against the reference on the parser itself, both games and unseen valid "
     "and invalid files. Keep syntax decisions inside Fern. Record missing primitives."),
    ("Checking programs in Fern",
     "Port semantic checking to Fern. Compare acceptance and diagnostics on the compiler "
     "sources, clients and unseen changes across modules. Include invalid units, invalid "
     "indices and similar valid cases. Preserve the independent reference and checks."),
    ("Generating code in Fern",
     "Generate code in Fern from the checked tree. Build and run the corpus with both "
     "compilers. Compare all game traces. Keep external tools limited to documented host "
     "interfaces, assembly, compilation of generated output and linking."),
    ("A compiler that rebuilds itself",
     "Build the Fern compiler from Fern source. Remove access to the original compiler, "
     "rebuild twice in clean directories, compare generations and explain differences. "
     "Independently verify unseen accepted and rejected programs and cross-target game "
     "replays. Name every remaining host dependency and any unavailable execution target."),
)
# Each milestone must change a delivered behavior, with the old revision as a control.
FOCUS = {
    "04-sokoban": ("Recover a puzzle after interruption", "Resume a partially solved board with its exact undo history. Test an invalid save and solve all three original layouts."),
    "05-signal-garden": ("Replay a decisive return", "Let the player replay a wave and take over before a missed return. Show that unchanged inputs reproduce the original result and a changed return can save the beacon."),
    "06-tidekeepers": ("Compare storm decisions", "Let a player revisit one decision during a storm and compare outcomes. Prove an unchanged strategy reproduces all site histories and a changed one affects the result."),
    "07-echo-vault": ("Recover a damaged save", "Recover a prior valid checkpoint after interrupted saving. Check the map, inventory and return path before and after artifact pickup."),
    "08-night-shift": ("Rehearse an alternate route", "Return to a shared checkpoint and switch approaches without leaking alert or circuit state. Demonstrate both endings from that checkpoint."),
    "drafts": ("Recover unsaved comparisons", "Restore both panes and pending edits after interruption. Handle an external file change without overwriting it or losing either draft."),
    "inspection": ("Recover a partial field upload", "Resume a batch after losing connectivity between the photo and receipt. Preserve device identity and show one final record per inspection."),
    "animation": ("Reorder frames without losing timing", "Support undoable frame reordering with different hold durations. Verify adjacent onion skins, save, reopen and decode an exported animation to check order and timing."),
    "triage": ("Repair a retired filter", "Let the operator remap a retired assignee for one saved search using only the keyboard. Prove cancel, reload and an unrelated view preserve their original state."),
}
IMPROVE = ("Improve a measured limitation",
           "Find a concrete user-visible failure or costly action inside the existing "
           "brief. Reproduce and measure it on the previous revision. Improve the product "
           "and repeat the same scenario and a counterexample. Preserve all earlier behaviors. "
           "Record the old and new outcome and a reproducible comparison in HANDOFF.md.")


def followup(number):
    """Only the dedicated worker continues past the five frozen pilot steps."""
    if type(number) is not int or number <= len(FERN):
        raise Refused("Invalid Fern follow-up")
    if number == 6:
        return ("A native compiler on ARM64",
                "Run the compiler written in Fern as a native ARM64 Mac executable. "
                "After bootstrapping, compile unseen valid and invalid programs and both games "
                "without running the WebAssembly compiler. Compare with the preserved reference, "
                "verify all three output targets and measure time and memory. Keep the portable "
                "compiler and document remaining host tools. Distinguish building from execution.")
    return ("Fern improvement " + str(number - len(FERN)),
            "Use evidence from the latest compiler and its clients to choose one new, measurable "
            "limitation for agents building real software. Improve the language or its tools. "
            "Demonstrate the old failure or cost, the improved result and a negative control "
            "on an unfamiliar client. Explain the tradeoff in HANDOFF.md. Keep the native and "
            "portable compilers, repeated self-build, games and cross-target guarantees working. "
            "Prefer a different problem on each successful turn. Do not repeat an accepted change.")


def series(name):
    if name == start.LANGUAGE_ID:
        return FERN
    return (FOCUS[name], IMPROVE) if name in FOCUS else (IMPROVE,)


def upcoming(name, entry):
    """A separately verifiable improvement may proceed through a platform-only block."""
    if not entry.get("last_review") or entry.get("conflict"):
        return None
    result = entry.get("result", {})
    if not (entry.get("pending_step") or entry["decision"] == "verified" or
            (entry["decision"] == "blocked" and result.get("quality") == "PASS"
             and result.get("checks") and result.get("verified"))):
        return None
    index = entry.get("completed_steps", 0)
    steps = series(name)
    if index == len(steps):
        return None
    if type(index) is not int or not 0 <= index < len(steps):
        raise Refused("Invalid milestone history")
    title, goal = steps[index]
    return dict(number=index + 1, title=title, goal=goal)


def instruction(step, review=False):
    task = "\nSeparate product milestone. " + step["title"] + ". " + step["goal"]
    if "direct_start" in step:
        from . import backends
        task += backends.instruction(review)
    if review:
        return task + """
Compare against the pre-milestone submission in baseline/. Treat it as untrusted and keep it unchanged.
Keep the five original checks separate. Also return a top-level JSON field "milestone"
with PASS, CHANGES or BLOCKED. Test the milestone independently, including a negative
control. Describe the evidence in findings. No credit for reports, cosmetics or extra
tests alone. Verify the actual implementation and preservation of earlier milestones.
Use correctness PASS only when all five checks are verified. Report any original
regression under correctness. An unrelated missing platform may
leave original correctness BLOCKED even when the milestone itself passes. Include
a boolean "unrelated_block" true ONLY if any remaining block is unrelated to this
milestone and explain that judgment in findings. Keep every previously verified check."""
    return task + """
Make this the main implementation goal in the supplied product. Preserve the five
original requirements and all prior milestones. Keep an executable comparison against
the previous behavior. Do not spend this turn repeating unavailable hardware checks.
Keep their status honest and exercise available regression checks. Do not replace
the original brief. Capture the new behavior for the journal."""


def accepted(result):
    return result.get("advanced") is True


# Source languages of the products on this host, including the new compiler.
# Adding a new source format requires a reviewed update to the coordinator.
SOURCE = frozenset("""
    c h cpp cxx cc hpp m mm inc swift s asm zig rs odin go cs java kt dart
    js jsx ts tsx cjs mjs html py rb lua sh bash zsh sql glsl metal wgsl fern
""".split())


def source_delta(before, after):
    # Independent review still determines whether the implementation is substantive.
    for path, (digest, _) in after.items():
        parts = path.lower().split("/")
        if (parts[-1].rpartition(".")[2] not in SOURCE or "." not in parts[-1]
                or set(parts[:-1]) & {"tests", "test", "__tests__", "spec", "specs", "evidence",
                                       "fixtures", "fixture", "generated", "recordings", "reports",
                                       "out", "dist", "build", "target", "docs"}
                or re.search(r"(^|[._-])(tests?|specs?|fixtures?|generated)([._-]|$)", parts[-1])
                or re.search(r"(Tests?|Specs?)\.", path.split("/")[-1])):
            continue
        if digest != before.get(path, [None])[0]:
            return True
    return False


def earns(review, verified, before, after):
    return (review["milestone"] == "PASS" and review["quality"] == "PASS"
            and ((review["correctness"] == "PASS" and len(set(review["verified"])) == 5) or
                 (review["correctness"] == "BLOCKED" and review["unrelated_block"] is True))
            and review["succeeded"] > 0 and bool(review["verified"])
            and set(verified).issubset(review["verified"]) and source_delta(before, after))


def record(state, job, previous, entry):
    """Keep independent progress separate from the original product's status."""
    count = previous.get("completed_steps", 0)
    step = job.get("milestone")
    if step:
        if step != upcoming(job["name"], previous):
            raise Refused("Milestone does not follow the recorded work")
        if accepted(job.get("result", {})):
            count += 1
        else:
            entry["pending_step"] = True
        if job["name"] == start.LANGUAGE_ID:
            state["fern_at"] = job["serial"]
    if count:
        entry["completed_steps"] = count
    if entry["decision"] in ("blocked", "incomplete"):
        entry["retry"] = time.time() + 3600
    state["step_streak"] = state.get("step_streak", 0) + 1 if step else 0
    state["product_streak"] = 1 + (state.get("product_streak", 0) if state.get("last_kind") == "project" else 0)
