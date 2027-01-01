"""Independent Fern language worker. No changes to the host, game kit or backend queue."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import traceback

if __name__ == "__main__":
    sys.path.insert(0, str(Path.home() / "Library/Application Support/ArcLoop/runtime"))

from orchestrator import builder, fern, host, milestones, projects, providers
from orchestrator.records import Busy, Paused, Refused, key, load, lock, now, save

ORIGINAL = ("A checked function", "Independent checking", "Calls and effects",
            "Loops and termination", "Compiler and client handoff")
PREFIX = len(ORIGINAL) - 1
HOSTING = (
    ("Proof kernel in Fern", """
Implement the proof checker's decision procedure in real Fern source. Exercise
signed 32-bit comparisons, wrapping arithmetic, ordered branches, satisfiability
and a concrete counterexample. Independently compare varied unseen obligations
against an oracle, including sign and overflow boundaries. No host-side decision,
arithmetic or result oracle may participate in the Fern implementation. This
first step may use a documented bootstrap to execute Fern and an explicit
intermediate form. Do not claim raw source replay yet."""),
    ("Standalone proof checker in Fern", """
Take untrusted .frule source and certificate bytes as separate inputs. Parse,
type-check and bind the exact source, assumptions and semantics, reconstruct
the obligations and verify the answer independently, entirely in Fern. With
the producer and Python proof modules unavailable, accept new valid programs
and reject stale, edited, malformed and swapped evidence, including a plausible
certificate for a false conclusion. No pre-parsed host trees or trusted success
flags. Report limits and fail closed when exhausted."""),
    ("Module and loop proofs in Fern", """
Extend independent Fern replay to the reviewed module, call, effect, invariant
and termination features. Bind every dependency. Check indirect writes, bad
caller obligations, false invariants, unreachable targets and wrapping. Preserve
the distinction between partial correctness, termination, runtime enforcement
and unresolved work. Recheck earlier examples without any Python checker."""),
    ("Contract compiler and prover in Fern", """
Move the remaining contract frontend, type and effect analysis, proof production,
evidence format, diagnostics and lowering into Fern. Compile, prove and independently
replay unfamiliar clients through one documented interface without the Python
implementations. The checker must catch incorrect proof output even if generation
is faulty. Preserve the contract syntax, nominal units, source locations and repair
behavior. Identify every remaining bootstrap dependency."""),
    (ORIGINAL[-1], """
Deliver the original compiler and client handoff in brief.md, previously step 5.
Connect the Fern proof tools to the reviewed direct compiler in backend/. Build
a checked game rule and an unfamiliar edit with source diagnostics. Demonstrate
actual execution and independent certificate replay. Keep direct code generation
and complete proof processing in Fern. Preserve legacy clients as controls.
Record all trust boundaries, missing target runs and reproducible instructions."""),
    ("Rebuild the entire toolchain in Fern", """
Deliver a standalone self-hosting distribution from Fern sources, including
the driver, compiler frontend, prover, independent checker, evidence handling,
direct backends, linker and runtime support. Starting with the reviewed direct
seed, build generation one. Remove the seed, old outputs and external language
tools. In fresh directories use generation one to build two, then two to build
three. Compare generations two and three byte for byte under identical inputs
and investigate differences. Test every generation with unfamiliar positive
and negative contracts, tampered proofs and changed compiler sources. Show
independent replay still works with the proof producer removed. Rebuild,
prove and check a changed client for ARM64 macOS, x86-64 Linux and browser
WebAssembly from each supported development host offline. Inspect actual
formats, test execution separately and label unrun hardware. Record the
dependency inventory, deterministic build recipe and integration packet.
No Python, C, Clang, LLVM, host interpreter, external assembler, linker, solver
or generator may be required in the self-hosted build, prove or replay path.
Only documented system interfaces, initial program launch, platform signing
and target execution environments may remain external. A self-rebuild does
not prove the machine code correct or the checker sound."""),
)
TITLES = ORIGINAL[:PREFIX] + tuple(title for title, _ in HOSTING)
DIRECTION = """
The owner approved the new syntax. Preserve significant indentation, rule, given,
owe, do, the ordered | ... => arms, typed literals and probe. Extend this style.
This instruction replaces the old schedule from step 5 onward. The entire
toolchain must become self-hosting. The proof checker is the first priority.
Implement the assigned change in substantive .fern source under contracts/.
Historical controls and external test oracles must be separate from the new path.
Before the final bootstrap, a disclosed seed may compile or interpret Fern.
No C or Clang in the direct path. Host glue may carry bytes but must never
interpret contracts, make proof decisions or certify program behavior.
Report tested behavior, proof scope and trusted dependencies separately.
"""
AUDIT = """
Inspect the changed Fern source and exercise it on unseen inputs in clean copies.
Check every dependency down to process launches. Exclude external implementations
of the assigned feature, try a false claim and a subsequent valid repair, and
demonstrate that modifying the Fern implementation changes the result. A wrapper
around the old tool, a stub, cached output or an untested claim cannot pass.
For the final milestone reproduce the two seed-free rebuilds and verify the
entire toolchain independently. Report precise commands and remaining assumptions.
"""


def assignment(stage, review=False):
    text = f"\nMilestone {stage + 1}. {TITLES[stage]}.\n"
    if stage >= PREFIX:
        text += DIRECTION + "\n".join(f"{i}. {title}" for i, (title, _) in
                                       enumerate(HOSTING, PREFIX + 1))
        text += "\nCurrent delivery only.\n" + HOSTING[stage - PREFIX][1]
        if review:
            text += AUDIT
    return text


def direction_key():
    return key([assignment(i, review) for i in range(PREFIX, len(TITLES)) for review in (False, True)])


BUILD = """You are the dedicated Fern contracts, proofs and syntax implementer. Read
docs/WORKFLOW.md and brief.md. Implement the assigned milestone in the product/ copy
of Fern now. Use product/ for all deliverables including a current worked syntax
sample in product/contracts/EXAMPLE.md and repeatable commands. Use scratch/ for
temporary work. Do not edit inputs. A separate team is building direct code generation.
Preserve their interface and existing programs. Keep proof and compiler work integrated.
A private prototype may use the existing compiler to run a checked program. Avoid C
or Clang dependencies for any new proof logic. State what is trusted. A proof of the
source alone is not a proof of the executable. Only the assigned milestone is due now.
"""


def check(condition, reason):
    if not condition:
        raise Refused(reason)


def guard():
    grant = host.gate(host.HOME)
    if (grant.get("products") is not True or grant.get("fern") is not True
            or (host.HOME / "REVOKED").exists()):
        raise Paused()


def seed(root, repo):
    """Once, pin the last reviewed compiler that passed its milestone, plus the workflow."""
    guard()
    state = load(host.HOME / "state.json")
    rows = fern.read(host.HOME, state)["history"]
    for index in range(len(rows), 0, -1):
        entry = fern.checked(host.HOME, rows[index - 1], index)
        if not entry["pending_step"] and entry["result"]["quality"] == "PASS":
            break
    else:
        raise Refused("No reviewed Fern source")
    source = host.HOME / "projects" / entry["id"]
    built = projects.client_receipt(source / "build.json")
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    digest = key(projects.copy_tree(source / built["snapshot"], root / "seed"))
    check(digest == built["digest"] == entry["result"]["digest"], "Changed seed")
    inputs = root / "inputs"
    (inputs / "docs").mkdir(parents=True)
    for page in host.public.start.PAGES:
        shutil.copyfile(repo / "docs" / page, inputs / "docs" / page)
    shutil.copyfile(repo / "evals/language/CONTRACTS.md", inputs / "brief.md")
    save(root / "plan.json", dict(when=now(), source=entry["id"], seed=digest,
                                  inputs=key(projects.manifest(inputs)), titles=TITLES,
                                  direction=direction_key()))


def extend_plan(root):
    """Run under the companion lock. Preserve earlier assignments and their receipts."""
    plan = load(root / "plan.json")
    check(plan["titles"] == list(ORIGINAL) and "direction" not in plan
          and key(projects.manifest(root / "inputs")) == plan["inputs"],
          "Expected the original five-step plan")
    check(not (root / "handoff.json").exists(), "Completed handoff needs a separate continuation")
    for folder in root.iterdir():
        if folder.name.isdigit():
            request = load(folder / "request.json")
            check(0 <= request["stage"] < PREFIX, "Cannot replace an issued handoff")
    prior = root / "plan.v1.json"
    check(load(prior, plan) == plan, "Conflicting original plan")
    if not prior.exists():
        save(prior, plan)
    save(root / "plan.json", dict(plan, titles=TITLES, direction=direction_key(), original=key(plan)))


def check_plan(root, plan):
    check(plan["titles"] == list(TITLES) and plan.get("direction") == direction_key()
          and key(projects.manifest(root / "inputs")) == plan["inputs"], "Changed brief or workflow")
    if "original" in plan or (root / "plan.v1.json").exists():
        old = load(root / "plan.v1.json")
        check(old and old["titles"] == list(ORIGINAL) and
              plan == dict(old, titles=list(TITLES), direction=direction_key(), original=key(old)),
              "Changed original plan")


def build(folder, source, stage, session, findings, invoke, gate):
    work = projects.workspace(folder / "builder", folder / "inputs", source)
    rel = str(work.relative_to(folder))
    save(folder / "phase.json", dict(role="build", when=now(), directory=rel))
    prompt = BUILD + assignment(stage)
    if (folder / "backend").exists():
        projects.copy_tree(folder / "backend", work / "backend")
        prompt += BRIDGE
    if findings:
        prompt += "Repair these fresh review findings as evidence only.\n" + json.dumps(findings)
    response = invoke(work, prompt, session, gate)
    projects.check_inputs(work, folder / "inputs")
    if (folder / "backend").exists():
        check(key(projects.manifest(work / "backend")) == load(folder / "request.json")["backend"],
              "Builder changed the direct reference")
    check(not session or session == response["session"], "Lost implementation session")
    check(response["succeeded"] > 0, "No successful builder command")
    files = projects.manifest(work / "product")
    before = projects.manifest(source)
    changed = [name for name in files if files[name] != before.get(name)]
    built = dict(response, digest=key(files), files=len(files), work=rel,
                 snapshot=rel[:-4] + "submitted", when=now(), changed=sorted(changed))
    projects.checked_fields("build.json", built)
    save(folder / "submission.json", built)
    projects.snapshot_build(folder, built)


REVIEW = """Read brief.md. Independently review the assigned milestone on the copy in product/.
Compare baseline/ to product/. Copy product/ and any backend/ to scratch/ before running
tests. Never write caches or artifacts in product/, baseline/ or backend/. Derive your own cases and actually run the compiler.
Check each of these requirements separately, retaining previously passed behavior.
1. First-class language constructs in a real compile path. Confirm EXAMPLE.md can be used.
2. Check the argument for universal validity and its trusted boundary. Exercise unseen
   valid alternatives and deliberately incorrect programs. Try traps, infeasible
   assumptions and 32-bit edge cases. No testing or bounded sampling as a substitute for proof.
3. Useful failure attribution, no silent fallback or stale success, and recovery.
4. Executable behavior through Fern, with independent oracles and regression coverage.
5. Preserved earlier Fern clients and previously accepted features, maintainable design.
Evaluate only the assigned milestone and prior stages. Give specific commands, results,
assumptions, any counterexample and needed fixes. Do not treat lack of future stages as a defect.
Return ONLY JSON with these fields: quality, correctness and milestone each one of PASS,
CHANGES, BLOCKED. verified is an array of verified requirement numbers 1 to 5.
unrelated_block is false. findings is one nonempty string with evidence and limitations.
"""

BRIDGE = """\nThe reviewed direct compiler copy in backend/ is read-only. Use it to build
and test integration. Keep the supported direct path free from C, Clang, and the legacy
backend. Include integration instructions, exact source dependencies and a repeatable test.
"""


def direct(minimum):
    """Only use snapshots that passed their assigned direct milestone."""
    main = load(host.HOME / "state.json")
    history = fern.read(host.HOME, main)["history"]
    for n in range(len(history), 0, -1):
        item = fern.checked(host.HOME, history[n-1], n)
        if item["completed_steps"] < main["fern"]["direct_start"] + minimum - 1:
            break
        if not item["pending_step"] and item["result"]["quality"] == "PASS":
            source = host.HOME / "projects" / item["id"]
            built = projects.client_receipt(source / "build.json")
            return source / built["snapshot"], item["result"]["digest"]
    return None


def verified(folder, built, baseline, stage, invoke, gate, seen):
    """Retain the raw response. Re-open the reviewer's exact copy before advancing."""
    inputs = folder / "inputs"
    replies = list((folder / "reviewer").glob("*/response.json"))
    check(len(replies) <= 1, "Conflicting reviews")
    if not replies:
        work = projects.workspace(folder / "reviewer", inputs, folder / built["snapshot"])
        projects.copy_tree(baseline["path"], work / "baseline")
        prompt = REVIEW + assignment(stage, review=True)
        if (folder / "backend").exists():
            projects.copy_tree(folder / "backend", work / "backend")
            prompt += BRIDGE
        save(folder / "phase.json", dict(role="review", when=now()))
        response = invoke(work, prompt, None, gate)
        path = work.parent / "response.json"
        try:
            projects.check_inputs(work, inputs)
            check(key(projects.manifest(work / "product")) == built["digest"], "Review copy changed")
            check(key(projects.manifest(work / "baseline")) == baseline["digest"], "Baseline changed")
            if (folder / "backend").exists():
                check(key(projects.manifest(work / "backend")) == load(folder / "request.json")["backend"],
                      "Reference copy changed")
        except (Refused, OSError) as exc:
            save(work.parent / "discarded.json", response)
            raise providers.Unavailable("Retry in a clean review workspace") from exc
        save(path, response)
    else:
        path = replies[0]
    response, verdict = projects.assess_reply(path, built, inputs, True, baseline,
                                              dedicated=not (folder / "decision.json").exists())
    if response["session"] in seen or response["succeeded"] <= 0:
        if not (folder / "decision.json").exists():
            path.rename(path.with_name("unexecuted.json"))
            raise providers.Unavailable("Independent execution required")
        raise Refused("Missing fresh review with execution")
    seen.add(response["session"])
    if (folder / "backend").exists():
        expected = load(folder / "request.json")["backend"]
        for work in (folder / built["work"], path.parent / "work"):
            check(key(projects.manifest(work / "backend")) == expected, "Direct reference changed")
    return response, verdict


def replay(root, invoke=builder.invoke, gate=guard, backend=direct):
    """Resume work in order. A completed milestone needs a sealed, independently tested build."""
    gate()
    plan = load(root / "plan.json")
    check_plan(root, plan)
    stage, serial = 0, 0
    previous = session = findings = None
    reviewers = set()
    source, digest = root / "seed", plan["seed"]
    baseline = dict(path=source, digest=digest)
    while stage < len(TITLES):
        gate()
        serial += 1
        folder = root / f"{serial:04d}"
        check(key(projects.manifest(source)) == digest, "Changed starting files")
        request = dict(stage=stage, source=digest, previous=previous)
        if stage >= PREFIX:
            request["direction"] = plan["direction"]
        # Direct step 5 supports full programs. Step 6 can rebuild the compiler.
        minimum = {len(TITLES)-2: 5, len(TITLES)-1: 6}.get(stage)
        if not folder.exists():
            check(not any(p.name.isdigit() and int(p.name) > serial for p in root.iterdir()),
                  "Missing assignment history")
            check(not (root / "handoff.json").exists(), "Incomplete history")
            if shutil.disk_usage(root).free < fern.RESERVE:
                return "space"
            ref = backend(minimum) if minimum else None
            if minimum and not ref:
                save(root / "current.json", dict(attempt=serial, title=TITLES[stage],
                                                  waiting_for_direct=minimum, when=now()))
                return "awaiting-direct"
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                pending = Path(tmp) / "pending"
                pending.mkdir()
                projects.copy_tree(root / "inputs", pending / "inputs")
                if ref:
                    path, expected = ref
                    check(key(projects.copy_tree(path, pending / "backend")) == expected,
                          "Direct build receipt mismatch")
                    request["backend"] = expected
                save(pending / "request.json", request)
                pending.rename(folder)
        if minimum:
            request["backend"] = key(projects.manifest(folder / "backend"))
        check(load(folder / "request.json") == request and
              key(projects.manifest(folder / "inputs")) == plan["inputs"] and
              (folder / "backend").exists() == bool(minimum), "Assignment changed")
        decision = load(folder / "decision.json")
        if decision is None:
            check(not (root / f"{serial+1:04d}").exists() and not (root / "handoff.json").exists(),
                  "Missing earlier decision")
            save(root / "current.json", dict(attempt=serial, title=TITLES[stage], when=now()))
        built = load(folder / "submission.json")
        if built is None:
            check(not decision and not projects.submission_present(folder), "Lost builder evidence")
            build(folder, source, stage, session, findings, invoke, gate)
            built = load(folder / "submission.json")
        projects.checked_fields("build.json", built)
        check(not session or built["session"] == session, "Changed builder session")
        session = built["session"]
        check(session not in reviewers and built["succeeded"] > 0, "Invalid implementation")
        if decision is None:
            projects.snapshot_build(folder, built)
        snapshot = folder / built["snapshot"]
        files = projects.manifest(snapshot)
        check(key(files) == built["digest"] and built == load(folder / "build.json"),
              "Damaged submission")
        if not (folder / "retro.json").exists():
            check(not decision and not (folder / "reviewer").exists(), "Missing retrospective")
            save(folder / "phase.json", dict(role="retrospective", when=now()))
            projects.reflect(folder, fern.NAME, built, invoke, gate)
        retro = projects.client_receipt(folder / "retro.json")
        projects.continuity(retro, built)
        projects.check_inputs(folder / built["work"], folder / "inputs")
        check(projects.manifest(folder / built["work"] / "product") == files, "Changed builder files")
        if decision is not None:
            check(any((folder / "reviewer").glob("*/response.json")), "Missing sealed review")
        response, verdict = verified(folder, built, baseline, stage, invoke, gate, reviewers)
        gate()
        passed = (all(verdict[k] == "PASS" for k in ("quality", "correctness", "milestone"))
                  and sorted(verdict["verified"]) == list(range(1, 6)) and not verdict["unrelated_block"])
        findings = verdict["findings"]
        sample = "contracts/EXAMPLE.md"
        original = projects.manifest(baseline["path"])
        check(key(original) == baseline["digest"], "Changed accepted baseline")
        if stage >= PREFIX:
            implementation = {p: data for p, data in files.items()
                              if p.startswith("contracts/") and p.endswith(".fern")}
        else:
            implementation = files
        if (sample not in files or not (snapshot / sample).read_bytes().strip()
                or not milestones.source_delta(original, implementation)):
            passed = False
            findings += "\nInclude the current contracts/EXAMPLE.md and a substantive implementation change."
        receipt = dict(request=key(request), submission=key(built), retro=key(retro),
                       review=key(response), accepted=passed, stage=stage, digest=built["digest"])
        if decision is None:
            save(folder / "decision.json", receipt)
        else:
            check(decision == receipt, "Decision no longer matches evidence")
        previous = key(receipt)
        source, digest = snapshot, built["digest"]
        if passed:
            baseline = dict(path=source, digest=digest)
            stage += 1
            findings = None
    handoff = dict(chain=previous, stages=len(TITLES), snapshot=str(source.relative_to(root)),
                   digest=digest, direct=request["backend"], seed=plan["source"], direction=plan["direction"])
    check(load(root / "handoff.json", handoff) == handoff, "Changed handoff")
    if not (root / "handoff.json").exists():
        gate()
        save(root / "handoff.json", handoff)
    return "reviewed"


def run(root):
    last = 0

    def tick():
        nonlocal last
        guard()
        if (root / "PAUSE").exists():
            raise Paused()
        if time.monotonic() - last > 30:
            save(root / "heartbeat.json", dict(result="working", time=now()))
            last = time.monotonic()

    try:
        with lock(root):
            try:
                if (root / "handoff.json").exists():
                    # After successful validation the periodic wake only checks the final
                    # artifact. A lost terminal heartbeat requires a full offline replay.
                    check_plan(root, load(root / "plan.json"))
                    handoff = load(root / "handoff.json")
                    check(handoff.get("direction") == direction_key(), "Stale toolchain handoff")
                    last_beat = load(root / "heartbeat.json", {})
                    if last_beat.get("result") == "reviewed" and last_beat.get("seal") == key(handoff):
                        guard()
                        check(key(projects.manifest(root / handoff["snapshot"])) == handoff["digest"],
                              "Reviewed product changed")
                        return

                    def offline(*args, **kwargs):
                        raise Refused("Missing sealed role")
                    result = replay(root, invoke=offline, gate=tick, backend=offline)
                else:
                    result = replay(root, gate=tick)
            except Paused:
                result = "paused"
            except providers.Unavailable:
                result = "provider"
            except Exception:
                save(root / "failure.json", dict(time=now(), trace=traceback.format_exc()))
                result = "error"
            beat = dict(result=result, time=now())
            if result == "reviewed":
                beat["seal"] = key(load(root / "handoff.json"))
            save(root / "heartbeat.json", beat)
    except Busy:
        return


def register(root):
    """Install a private copy. Never run the changing checkout at login."""
    import plistlib
    import subprocess
    from orchestrator import control

    guard()
    root = root.resolve(strict=True)
    check((root / "plan.json").is_file(), "Seed this worker before registration")
    directory = host.HOME / "fern-proofs"
    directory.mkdir(mode=0o700, exist_ok=True)
    runner = directory / "runner.py"
    spec = control.fern_definition(host.HOME)
    label = control.LABEL + ".fern-proofs"
    spec.update(Label=label, StandardErrorPath=str(directory / "service.err"))
    spec["ProgramArguments"][-1:] = [str(runner), str(root)]
    plist = control.PLIST.with_name(label + ".plist")
    for path, payload in ((runner, Path(__file__).read_bytes()), (plist, plistlib.dumps(spec))):
        if not path.exists():
            with tempfile.NamedTemporaryFile(dir=path.parent) as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
                os.link(handle.name, path)
        check(not path.is_symlink() and path.read_bytes() == payload, "Conflicting worker installation")
    target = control.DOMAIN + "/" + label
    if subprocess.run(["launchctl", "print", target], capture_output=True).returncode:
        subprocess.run(["launchctl", "bootstrap", control.DOMAIN, str(plist)], check=True)
    else:
        subprocess.run(["launchctl", "kickstart", target], check=True)


if __name__ == "__main__":
    os.umask(0o077)
    run(Path(sys.argv[1]).resolve(strict=True))
