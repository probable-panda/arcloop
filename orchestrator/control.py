"""Control the local user service. Run from a full, reviewed checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile

from . import host
from .records import key, load, now, save

LABEL = "io.github.probable-panda.arcloop"
DOMAIN = f"gui/{os.getuid()}"
PLIST = Path.home() / "Library/LaunchAgents" / (LABEL + ".plist")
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


def qualify():
    """Run required drills using a real local Git server directory and the shipping host."""
    version = host.build_id()
    cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p",
           "test_orchestrator.py", "-v"]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, check=False)
    text = out.stderr.decode()
    print(text, file=sys.stderr)
    names = ["recovery", "failover", "rollback"]
    if (out.returncode or version != host.build_id() or
            not all(any(line.startswith("test_" + n + " (") and line.endswith("... ok")
                        for line in text.splitlines()) for n in names)):
        raise RuntimeError("Qualification failed")
    return dict(when=now(), build=version, passed=names, evidence=hashlib.sha256(out.stderr).hexdigest())


def stage(home):
    """Install only this reviewed runtime. Never import Python from a fetched commit."""
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        root = Path(tmp)
        for name in ("orchestrator", "journal"):
            dest = root / name
            dest.mkdir()
            sources = (ROOT / name).glob("*.py") if name == "orchestrator" else [
                ROOT / name / "build.py", ROOT / name / "start.py"]
            for f in sources:
                shutil.copyfile(f, dest / f.name)
        (root / "journal/assets").mkdir()
        shutil.copyfile(ROOT / "journal/assets/loop.svg", root / "journal/assets/loop.svg")
        (root / "entry.py").write_text(ENTRY)
        os.rename(root, home / "runtime")


def bootstrap():
    if load(HOME / "grant.json", {}).get("run") is not True:
        raise RuntimeError("No active grant")
    if plistlib.loads(PLIST.read_bytes()) != definition(HOME):
        raise RuntimeError("Unexpected service definition")
    subprocess.run(["launchctl", "bootstrap", DOMAIN, str(PLIST)], check=True)


def install(approve):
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
    save(HOME / "grant.json", dict(when=now(), remote=host.REMOTE, anchor=anchor,
         run=True, adopt=True, qualification=key(proof),
         scope="One independently improved field note and the associated public journal. "
               "No provider billing changes, new access, judge or supervisor changes."))
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    with PLIST.open("xb") as f:
        plistlib.dump(definition(HOME), f)
    subprocess.run(["plutil", "-lint", str(PLIST)], check=True)
    (HOME / "PAUSE").unlink()
    bootstrap()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["qualify", "install", "status", "pause", "resume",
                                           "revoke", "unload", "bootstrap"])
    parser.add_argument("--standing-delegation", action="store_true")
    args = parser.parse_args()
    if args.action == "install":
        install(args.standing_delegation)
    elif args.action == "qualify":
        print(json.dumps(qualify(), indent=2))
    elif args.action == "bootstrap":
        bootstrap()
    elif args.action == "status":
        state = load(HOME / "state.json", {})
        active = state.get("active") or {}
        policy = load(HOME / "grant.json", {})
        beat = load(HOME / "heartbeat.json", {})
        print(json.dumps(dict(installed=PLIST.exists(), paused=(HOME / "PAUSE").exists(),
                  last_check=beat.get("result"),
                  adoption=policy.get("adopt", False), cycle=active.get("id"), phase=active.get("stage"),
                  completed=state.get("cursor", 0), next_utc_epoch=state.get("next"),
                  heartbeat=beat, last_dispatch=state.get("last")), indent=2))
    elif args.action == "pause":
        (HOME / "PAUSE").touch(mode=0o600)
    elif args.action == "unload":
        (HOME / "PAUSE").touch(mode=0o600)
        subprocess.run(["launchctl", "bootout", DOMAIN + "/" + LABEL], check=True)
        if plistlib.loads(PLIST.read_bytes()) == definition(HOME):
            PLIST.rename(HOME / "unloaded.plist")
    elif args.action == "revoke":
        save(HOME / "grant.json", dict(load(HOME / "grant.json"), adopt=False))
    elif args.action == "resume":
        (HOME / "PAUSE").unlink(missing_ok=True)
        host.gate(HOME)
        subprocess.run(["launchctl", "kickstart", DOMAIN + "/" + LABEL], check=True)


if __name__ == "__main__":
    main()
