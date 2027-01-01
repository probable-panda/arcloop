"""Control the local user service. Run from a full, reviewed checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4

from . import fern, fern_games, host, projects
from journal import briefs
from .records import key, load, lock, now, save

BRIEF_SCOPE = ("One new data-only experimental brief and its dispatch after two fresh reviews. "
               "Existing tasks and evaluation rules stay pinned.")
LABEL = "io.github.probable-panda.arcloop"
DOMAIN = f"gui/{os.getuid()}"
PLIST = Path.home() / "Library/LaunchAgents" / (LABEL + ".plist")
FERN_LABEL = LABEL + ".fern"
FERN_PLIST = PLIST.with_name(FERN_LABEL + ".plist")
ROOT = Path(__file__).resolve().parents[1]
HOME = host.HOME
ENTRY = """import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from orchestrator.host import run
run()
"""


def definition(home):
    return {"Label": LABEL, "RunAtLoad": True, "StartInterval": 300,
            "ProcessType": "Background", "WorkingDirectory": str(home),
            "ProgramArguments": ["/usr/bin/python3", "-I", "-B", str(home / "runtime/entry.py")],
            "EnvironmentVariables": {
                "PATH": str(Path.home() / ".local/bin") + ":/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin",
                "HOME": str(Path.home()), "GH_PROMPT_DISABLED": "1"},
            "StandardErrorPath": str(home / "service.err"), "Umask": 0o077}


def fern_definition(home):
    job = definition(home)
    job.update(Label=FERN_LABEL, StartInterval=60, StandardErrorPath=str(home / "fern/service.err"))
    job["ProgramArguments"][-1] = str(home / "runtime/fern_entry.py")
    return job


def start_fern():
    if host.gate(HOME).get("fern") is not True:
        return
    definition = fern_definition(HOME)
    if not FERN_PLIST.exists():
        # A crash before the link leaves no partial LaunchAgent at its final path.
        with tempfile.NamedTemporaryFile(dir=FERN_PLIST.parent) as f:
            plistlib.dump(definition, f)
            f.flush()
            os.fsync(f.fileno())
            if plistlib.loads(Path(f.name).read_bytes()) != definition:
                raise RuntimeError("Incomplete Fern service definition")
            os.link(f.name, FERN_PLIST)
    if FERN_PLIST.is_symlink() or plistlib.loads(FERN_PLIST.read_bytes()) != definition:
        raise RuntimeError("Unexpected Fern service definition")
    target = DOMAIN + "/" + FERN_LABEL
    if subprocess.run(["launchctl", "print", target], capture_output=True).returncode:
        subprocess.run(["launchctl", "bootstrap", DOMAIN, str(FERN_PLIST)], check=True)
    else:
        subprocess.run(["launchctl", "kickstart", target], check=True)


def stop_service(plist, expected, destination):
    """An interrupted registration may leave just a plist or neither resource."""
    target = DOMAIN + "/" + expected["Label"]
    current = subprocess.run(["launchctl", "print", target], capture_output=True)
    if current.returncode not in (0, 113):
        current.check_returncode()
    if not plist.exists() and current.returncode == 113:
        return
    if plist.is_symlink() or not plist.exists() or plistlib.loads(plist.read_bytes()) != expected:
        raise RuntimeError("Unexpected service definition")
    if not current.returncode:
        subprocess.run(["launchctl", "bootout", target], check=True)
    plist.rename(destination)


def unload():
    (HOME / "PAUSE").touch(mode=0o600)
    try:
        if load(HOME / "grant.json", {}).get("fern"):
            stop_service(FERN_PLIST, fern_definition(HOME), HOME / "fern/unloaded.plist")
    finally:
        stop_service(PLIST, definition(HOME), HOME / "unloaded.plist")


def qualify():
    """Run required drills using a real local Git server directory and the shipping host."""
    version = host.build_id()
    cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v", "-p"]
    outputs = [subprocess.run(cmd + [name], cwd=ROOT, capture_output=True, check=False)
               for name in ("test_orchestrator.py", "test_continuous.py", "test_live_status.py",
                            "test_proposals.py", "test_journal_media.py", "test_game_models.py", "test_milestones.py",
                            "test_fern_worker.py")]
    text = "".join(out.stderr.decode() for out in outputs)
    print(text, file=sys.stderr)
    names = ["recovery", "failover", "rollback"]
    if (any(out.returncode for out in outputs) or version != host.build_id() or
            "test_immediate_handoff_and_legacy_delay (" not in text or "test_isolated_feed (" not in text or
            "test_milestone_recovery (" not in text or
            "test_parallel_recovery (" not in text or "test_game_feedback_recovery (" not in text or
            "test_admission_to_build (" not in text or
            "test_game_rotation_and_failover (" not in text or
            "test_publish_recover_and_verify_again (" not in text or
            not all(any(line.startswith("test_" + n + " (") and line.endswith("... ok")
                        for line in text.splitlines()) for n in names)):
        raise RuntimeError("Qualification failed")
    return dict(when=now(), build=version, passed=names, evidence=hashlib.sha256(text.encode()).hexdigest())


def stage(home):
    """Install only this reviewed runtime. Never import Python from a fetched commit."""
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        root = Path(tmp)
        for name in ("orchestrator", "journal"):
            dest = root / name
            dest.mkdir()
            sources = (ROOT / name).glob("*.py") if name == "orchestrator" else [
                ROOT / name / "build.py", ROOT / name / "start.py", ROOT / name / "briefs.py"]
            for f in sources:
                shutil.copyfile(f, dest / f.name)
        (root / "journal/assets").mkdir()
        shutil.copyfile(ROOT / "journal/assets/loop.svg", root / "journal/assets/loop.svg")
        for filename in projects.sources():
            target = root / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            # The starter's file modes participate in the pinned manifest.
            shutil.copy(ROOT / filename, target)
        (root / "entry.py").write_text(ENTRY)
        (root / "fern_entry.py").write_text(ENTRY.replace("orchestrator.host", "orchestrator.fern"))
        os.rename(root, home / "runtime")


def bootstrap():
    if load(HOME / "grant.json", {}).get("run") is not True:
        raise RuntimeError("No active grant")
    if plistlib.loads(PLIST.read_bytes()) != definition(HOME):
        raise RuntimeError("Unexpected service definition")
    subprocess.run(["launchctl", "bootstrap", DOMAIN, str(PLIST)], check=True)
    start_fern()


def sync_catalog(state, anchor, store):
    """Register only entries from a reviewed checkout matching this exact release."""
    items = briefs.catalog(ROOT)
    if any(items.get(name) != item for name, item in state.get("catalog", {}).items()):
        raise RuntimeError("An admitted brief was removed or changed")
    for item in items.values():
        if store.read(anchor, briefs.path(item)) != briefs.encode(item):
            raise RuntimeError("Unpinned proposal")
    state.update(catalog=items, submit_briefs=True)


def install(approve, products=False, live=False, submissions=False):
    if not approve:
        raise RuntimeError("Explicit standing delegation is required")
    if HOME.exists() or HOME.is_symlink() or PLIST.exists() or PLIST.is_symlink():
        raise RuntimeError("Refusing to overwrite an existing install")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    if git("status", "--porcelain") or git("branch", "--show-current") != "main":
        raise RuntimeError("Install only from a clean main checkout")
    anchor = git("rev-parse", "HEAD")
    proof = qualify()
    if git("status", "--porcelain") or git("rev-parse", "HEAD") != anchor:
        raise RuntimeError("Checkout changed during qualification")
    HOME.mkdir(mode=0o700, parents=True)
    (HOME / "PAUSE").touch(mode=0o600)
    save(HOME / "qualification.json", proof)
    stage(HOME)
    store = host.Store(HOME / "mirror", host.REMOTE)
    if store.head() != anchor:
        raise RuntimeError("Installation checkout differs from main")
    if submissions:
        state = host.frozen(HOME, anchor)
        sync_catalog(state, anchor, store)
        save(HOME / "state.json", state)
    save(HOME / "grant.json", dict(when=now(), remote=host.REMOTE, anchor=anchor,
         run=True, adopt=True, products=products, live=live, qualification=key(proof),
         briefs=submissions, brief_scope=BRIEF_SCOPE if submissions else None,
         scope="One independently improved field note and the associated public journal. "
               "No provider billing changes, new access, judge or supervisor changes."))
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    with PLIST.open("xb") as f:
        plistlib.dump(definition(HOME), f)
    subprocess.run(["plutil", "-lint", str(PLIST)], check=True)
    (HOME / "PAUSE").unlink()
    bootstrap()


def migrate(state, anchor, resume=None, store=None):
    active = state.get("active")
    # A protected renderer update can arrive during a build. The old worker
    # checkpoints the sealed result when it loses its lease on main. Permit
    # that exact handoff only, with its existing independent review intact.
    # A reviewed host release supersedes an unfinished method trial. Keep its exact
    # checkpoint. tick() records it as stale before any model call or publication.
    stale = False
    if (active and not resume and store and active.get("kind") is None
            and active.get("stage") == "trial" and active.get("runtime") == state["anchor"]
            and not ({"result", "commit"} & active.keys()) and active["base"] != anchor
            and re.fullmatch(r"[0-9]{8}t[0-9]{6}z-" + str(state["cursor"]+1), active["id"])):
        folder = HOME / "cycles" / active["id"]
        plan = load(folder / "plan.json")
        stale = bool(plan and key(plan) == active["plan"] and plan.get("base") == active["base"]
                     and not (folder / "decision.json").exists()
                     and store.contains(state["anchor"], active["base"])
                     and store.contains(active["base"], anchor))
    if state.get("parked") or (active and not stale and not (
            resume and active.get("id") == resume and active.get("kind") == "project"
            and active.get("stage") == "prepare" and active.get("result")
            and active.get("release_base") == anchor and not active.get("commit"))):
        raise RuntimeError("An unfinished experiment owns this installation")
    updated = dict(state, anchor=anchor, next=0)
    if resume:
        if not re.fullmatch(r"[0-9]{8}t[0-9]{6}z-p[0-9]+", resume):
            raise ValueError("Invalid handoff")
        root = HOME / "projects" / resume
        plan = load(root / "project.json")
        if (not plan or plan["id"] != resume or plan["name"] not in projects.order(state)
                or plan["serial"] != state.get("product_count", 0) + 1
                or plan["previous"] != state.get("products", {}).get(plan["name"], {}).get("last_review")
                or (root / "decision.json").exists()):
            raise ValueError("Unrecognized handoff")
        item = state.get("catalog", {}).get(plan["name"])
        if item != plan.get("experiment"):
            raise ValueError("Unrecognized experimental product")
        expected = projects.start.experimental(item) if item else projects.start.brief(plan["name"])
        inputs = root / "inputs"
        pages = {"docs/" + p for p in projects.start.PAGES}
        starter = inputs / "starter"
        if (not store or not store.contains(plan["base"], anchor)
                or {p: (inputs / p).read_text(encoding="utf8") for p in pages}
                != store.files(plan["base"], names=pages)
                or (inputs / "brief.md").read_text(encoding="utf8") != expected
                or starter.exists() != (plan["name"] == "triage")
                or starter.exists() and projects.manifest(starter) != projects.manifest(ROOT / projects.STARTER)):
            raise ValueError("Handoff does not match the pinned workflow or catalog brief")
    if "legacy_plans" not in state:
        updated["legacy_plans"] = projects.archive_plans(HOME, state)
    if resume:
        job = dict(plan, kind="project", stage="project", plan=key(plan))
        job.update(result=projects.reconcile(root, job, updated["legacy_plans"]), stage="prepare", release_base=anchor)
        if active and active != job:
            raise ValueError("Handoff differs from sealed checkpoint")
        updated["active"] = job
    return updated


def upgrade(enable_products, resume, live=None, submissions=None, dedicate=False, games=False):
    """Replace only an idle runtime. Retain the grant, prior receipts, evidence and mirror."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    anchor = git("rev-parse", "HEAD")
    if git("status", "--porcelain") or git("branch", "--show-current") != "main":
        raise RuntimeError("Use a reviewed clean main checkout")
    if plistlib.loads(PLIST.read_bytes()) != definition(HOME):
        raise RuntimeError("Unexpected service definition")
    proof = qualify()
    with tempfile.TemporaryDirectory(dir=HOME) as tmp:
        stage(Path(tmp))
        runtime = Path(tmp) / "runtime"
        staged_id = subprocess.check_output([sys.executable, "-I", "-B", "-c",
            "import sys;sys.path.insert(0,sys.argv[1]);from orchestrator.host import build_id;print(build_id())",
            str(runtime)], text=True).strip()
        if (staged_id != proof["build"] or git("status", "--porcelain")
                or git("rev-parse", "HEAD") != anchor):
            raise RuntimeError("Checkout changed during qualification")
        (HOME / "fern").mkdir(mode=0o700, exist_ok=True)
        with lock(HOME), lock(HOME / "fern"):
            policy = load(HOME / "grant.json")
            old = load(HOME / "qualification.json")
            state = load(HOME / "state.json", host.frozen(HOME, policy["anchor"]))
            if ((HOME / "PAUSE").exists() or policy.get("run") is not True
                    or policy.get("remote") != host.REMOTE or policy["qualification"] != key(old)
                    or state["anchor"] != policy["anchor"]):
                raise RuntimeError("Inactive or inconsistent installation")
            store = host.Store(HOME / "mirror", host.REMOTE)
            if store.head() != anchor or not store.contains(policy["anchor"], anchor):
                raise RuntimeError("Reviewed checkout must extend the installed release")
            updated = migrate(state, anchor, resume, store)
            policy.update(anchor=anchor, qualification=key(proof),
                          products=enable_products or policy.get("products") is True)
            if live is not None:
                policy["live"] = live
            if submissions is not None:
                policy["briefs"] = submissions
                policy["brief_scope"] = BRIEF_SCOPE if submissions else None
            if policy.get("briefs"):
                sync_catalog(updated, anchor, store)
            if dedicate or policy.get("fern"):
                if not policy.get("products") or (FERN_PLIST.is_symlink() or
                        FERN_PLIST.exists() and plistlib.loads(FERN_PLIST.read_bytes()) != fern_definition(HOME)):
                    raise RuntimeError("Expected product access and the reviewed Fern service")
                if not policy.get("fern"):
                    fern.enable(HOME, updated, resume)
                    policy["fern"] = True
                else:
                    fern.read(HOME, updated)
                fern.pin_backend(HOME, updated)
                updated["fern"]["base"] = anchor
            if games:
                if not policy.get("fern"):
                    raise RuntimeError("Fern games need the dedicated compiler worker")
                fern_games.compiler(HOME, updated)
                updated["fern"]["games"] = True
            if (HOME / "REVOKED").exists() or load(HOME / "grant.json").get("adopt") is not True:
                policy["adopt"] = False
            if resume and not policy["products"]:
                raise RuntimeError("Product work requires an explicit grant")
            backup = HOME / "versions" / uuid4().hex
            backup.mkdir(parents=True)
            files = ("grant.json", "qualification.json", "state.json")
            for f in files:
                if (HOME / f).exists():
                    shutil.copyfile(HOME / f, backup / f)
            os.rename(HOME / "runtime", backup / "runtime")
            try:
                os.rename(runtime, HOME / "runtime")
                save(HOME / "state.json", updated)
                save(HOME / "qualification.json", proof)
                save(HOME / "grant.json", policy)
                host.gate(HOME)
            except BaseException:
                if (HOME / "runtime").exists():
                    os.rename(HOME / "runtime", runtime)
                os.rename(backup / "runtime", HOME / "runtime")
                for f in files:
                    if (backup / f).exists():
                        save(HOME / f, load(backup / f))
                    elif (HOME / f).exists():
                        os.rename(HOME / f, backup / ("failed-" + f))
                raise
    subprocess.run(["launchctl", "kickstart", DOMAIN + "/" + LABEL], check=True)
    start_fern()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["qualify", "install", "upgrade", "status", "pause", "resume",
                                           "revoke", "unload", "bootstrap"])
    parser.add_argument("--standing-delegation", action="store_true")
    parser.add_argument("--products", action="store_true")
    parser.add_argument("--fern-games", action="store_true", help="Run separate Fern editions in the main queue")
    parser.add_argument("--fern", action="store_true", help="Dedicate a worker to the completed Fern pilot on upgrade")
    parser.add_argument("--resume-project")
    parser.add_argument("--live-status", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--briefs", action=argparse.BooleanOptionalAction, default=None)
    args = parser.parse_args()
    if args.action == "install":
        install(args.standing_delegation, args.products, args.live_status is True, args.briefs is True)
    elif args.action == "upgrade":
        upgrade(args.products, args.resume_project, args.live_status, args.briefs, args.fern, args.fern_games)
    elif args.action == "qualify":
        print(json.dumps(qualify(), indent=2))
    elif args.action == "bootstrap":
        bootstrap()
    elif args.action == "status":
        state = load(HOME / "state.json", {})
        active = state.get("active") or {}
        policy = load(HOME / "grant.json", {})
        beat = load(HOME / "heartbeat.json", {})
        ledger = state.get("products", {})
        phase = {}
        if active.get("kind") == "project":
            phase = load(HOME / "projects" / active["id"] / "phase.json", {})
        print(json.dumps(dict(installed=PLIST.exists(), paused=(HOME / "PAUSE").exists(),
                  fern=host.status.fern_status(HOME, state) if policy.get("fern") else None,
                  last_check=beat.get("result"),
                  adoption=policy.get("adopt", False) and not (HOME / "REVOKED").exists(),
                  cycle=active.get("id"), phase=active.get("stage"),
                  completed=state.get("cursor", 0), next_utc_epoch=state.get("next"),
                  projects_enabled=policy.get("products", False), project=active.get("name"),
                  live_status=policy.get("live", False),
                  last_snapshot=load(HOME / "public-status/sent.json", {}).get("checked"),
                  role=phase.get("role") if active.get("stage") == "project" else None,
                  project_runs=state.get("product_count", 0),
                  projects={n:e["decision"] for n,e in ledger.items()},
                  brief_submissions=policy.get("briefs", False), last_brief=state.get("last_brief"),
                  experimental={n: item["title"] for n,item in state.get("catalog", {}).items()},
                  unsubmitted=[n for n in projects.order(state) if not ledger.get(n, {}).get("submitted")],
                  parked=(state.get("parked") or {}).get("name"),
                  heartbeat=beat, last_dispatch=state.get("last_dispatch",state.get("last"))), indent=2))
    elif args.action == "pause":
        (HOME / "PAUSE").touch(mode=0o600)
    elif args.action == "unload":
        unload()
    elif args.action == "revoke":
        # Independent of a runtime swap and its backup. The marker wins even if
        # an in-flight upgrade restores a previously authorized grant file.
        save(HOME / "REVOKED", {"when": now()})
    elif args.action == "resume":
        (HOME / "PAUSE").unlink(missing_ok=True)
        host.gate(HOME)
        subprocess.run(["launchctl", "kickstart", DOMAIN + "/" + LABEL], check=True)
        start_fern()


if __name__ == "__main__":
    main()
