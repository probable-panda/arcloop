"""Durable single-writer coordinator for the installed Mac service."""
import os
from pathlib import Path
import random
import time
import traceback

from journal import briefs
from . import fern, fern_games, game_models, milestones, projects, proposals, providers, public, replay, status, trial
from .records import Busy, Conversations, Paused, Refused, Retry, key, load, lock, now, save
from .release import Stale, Store

REMOTE = "https://github.com/probable-panda/arcloop"
HOME = Path.home() / "Library/Application Support/ArcLoop"
PROVIDERS = ["codex", "gemini", "claude"]
PROTECTED = {".github/workflows/journal.yml", "journal/build.py", "journal/start.py", "journal/briefs.py"}


class Revoked(Exception):
    pass


def build_id():
    here = Path(__file__).resolve().parent
    files = list(here.glob("*.py")) + [here.parent / "journal" / f for f in ("build.py", "start.py", "briefs.py")]
    files += [here.parent / f for f in projects.sources()]
    return key({str(p.relative_to(here.parent)): p.read_text() for p in files})


def gate(home, running_build=None):
    if (home / "PAUSE").exists():
        raise Paused()
    policy = load(home / "grant.json", {})
    proof = load(home / "qualification.json", {})
    if (policy.get("run") is not True or policy.get("remote") != REMOTE or
            proof.get("passed") != ["recovery", "failover", "rollback"] or
            proof.get("build") != build_id() or policy.get("qualification") != key(proof)
            or (running_build is not None and running_build != proof["build"])):
        raise Paused()
    if (home / "REVOKED").exists():
        policy["adopt"] = False
    return policy


def frozen(home, baseline):
    return {"cursor": 0, "next": 0, "history": [], "pending": [], "blocked": [],
            "last": None, "anchor": baseline, "active": None}


def candidate(plan, docs, result, folder):
    """Rebuild the candidate from a reviewed exact change. Never execute it."""
    if key(docs) != plan["baseline"] or plan["rule"] != trial.RULE:
        raise Refused("Method changed")
    evidence = load(folder / "assessment.json")
    if not evidence or key(evidence) != result["digest"] or key(plan) != evidence["plan"]:
        raise Refused("Audit seal changed")
    edit = evidence["change"]
    predicted = trial.apply(docs, edit["slot"], edit["advice"])
    if edit != result["change"] or key(predicted) != edit["after"] or key(docs) != edit["before"]:
        raise Refused("Reviewed edit changed")
    scores = trial.evaluate(plan, evidence["outputs"])
    if (scores != result["rows"] or scores != evidence["rows"] or
            trial.judge(scores) != evidence["outcome"] or
            result["decision"] != evidence["outcome"] and
            (result["decision"], evidence["outcome"]) != ("hold", "adopt")):
        raise Refused("Stale score")
    return predicted


class Coordinator:
    def __init__(self, home, store, invoke, check, guard, build=None):
        self.home, self.repo, self.invoke, self.check, self.guard = home, store, invoke, check, guard
        self.state_file = home / "state.json"
        self.build = build
        self.reporter = None

    def checkpoint(self):
        self.state["updated"] = now()
        save(self.state_file, self.state)

    def method(self, commit):
        names = {"docs/" + name for name in public.start.PAGES}
        docs = self.repo.files(commit, names=names)
        if set(docs) != names:
            raise Paused()
        return docs

    @property
    def active(self):
        return self.state["active"]

    @property
    def folder(self):
        lane = {"project": "projects", "brief": "submissions"}.get(self.active.get("kind"), "cycles")
        return self.home / lane / self.active["id"]

    def confirm_coverage(self):
        if not proposals.due(self.state):
            raise Refused("Existing work takes precedence")
        # Reopen the sealed histories on recovery as well as on the first attempt.
        for name in projects.order(self.state):
            entry = self.state["products"][name]
            history = {}
            projects.prior_submission(self.home / "projects" / "coverage",
                                      dict(name=name, previous=entry["last_review"]), track=history)
            if history["completed"] != entry["completed_steps"]:
                raise Refused("Unconfirmed milestone history")

    def begin(self, tip, policy):
        self.state["submit_briefs"] = all(policy.get(k) is True for k in ("briefs", "adopt", "products"))
        lane = self.state.get("fern")
        if lane and policy.get("products") is True and policy.get("fern") is True:
            lane["base"] = tip
            if not lane.pop("yield_main", False):
                try:
                    report = fern.next_report(self.home, self.state, tip)
                except (Refused, OSError, ValueError, KeyError, TypeError):
                    # A disputed receipt cannot publish or halt unrelated work.
                    save(self.home / "fern" / "import-error.json", dict(time=now(), trace=traceback.format_exc()))
                    report = None
                if report:
                    self.state["active"] = report
                    self.checkpoint()
                    return
        if proposals.due(self.state):
            self.confirm_coverage()
            plan = proposals.freeze(self.state)
            serial = self.state.get("brief_count", 0) + 1
            ident = now().lower().translate(str.maketrans("", "", ":-")) + "-b" + str(serial)
            self.state["active"] = dict(kind="brief", id=ident, base=tip, serial=serial, plan=key(plan),
                                        order=PROVIDERS[:], started=now(), stage="trial")
            save(self.folder / "plan.json", plan)
            self.checkpoint()
            return
        name = projects.choose(self.state) if policy.get("products") is True else None
        if name is None:
            self.start(tip)
            return
        old = self.state.get("products", {}).get(name)
        prior = old and old.get("last_review")
        item = self.state.get("catalog", {}).get(name)
        if item and self.repo.read(tip, briefs.path(item)) != briefs.encode(item):
            raise Paused()
        client = name in projects.start.FERN_GAMES
        try:
            self.state["active"] = projects.create(
                self.home, name, self.method(tip), tip, self.state.get("product_count", 0) + 1,
                {"id": prior} if prior else None, item, game_turn=self.state.get("game_turn", 0),
                milestone=milestones.upcoming(name, old or {}),
                compiler=fern_games.compiler(self.home, self.state) if client else None)
        except (Refused, OSError, ValueError, KeyError, TypeError):
            if not client:
                raise
            # Persist the consumed handoff even on export failure. The next tick can
            # import a replacement compiler or do unrelated work immediately.
            lane["kit_retry"] = time.time() + 3600
            save(self.home / "fern" / "kit-error.json", dict(time=now(), trace=traceback.format_exc()))
        self.checkpoint()

    def product(self, tip):
        c = self.active
        if self.guard().get("products") is not True:
            raise Paused()
        if c.get("dedicated"):
            if self.guard().get("fern") is not True or c["stage"] not in ("prepare", "push", "verify"):
                raise Paused()
            try:
                pinned = fern.next_report(self.home, self.state, c["release_base"])
                if not pinned or any(c.get(k) != v for k, v in pinned.items() if k != "stage"):
                    raise Refused("Changed compiler report on recovery")
            except (Refused, OSError, ValueError, KeyError, TypeError):
                if c["stage"] != "prepare" or c.get("commit"):
                    raise  # A push might have succeeded. Never discard its checkpoint.
                save(self.home / "fern" / "import-error.json", dict(time=now(), trace=traceback.format_exc()))
                self.state["active"] = None
                self.state["fern"]["yield_main"] = True
                self.checkpoint()
                return "withheld"
            if (c["stage"] == "prepare" and self.state["products"][fern.NAME].get("pending_step")
                    and not milestones.accepted(c["result"])):
                return self.finish_product(c["result"]["decision"])
            return self.release()
        if c["stage"] == "project":
            try:
                result = projects.submit(self.home, c, self.guard, self.build or projects.builder.invoke)
            except providers.Unavailable:
                # Keep the exact session and all receipts while another provider works.
                until = time.time() + 3600
                save(self.folder / "provider-delay.json", {"when": now(), "until": until})
                self.state["project_retry"] = until
                self.state["parked"] = c
                self.state["active"] = None
                self.checkpoint()
                return "provider-delay"
            except Refused as error:
                save(self.folder / "withheld.json", {"reason": str(error), "when": now()})
                return self.finish_product("incomplete")
            previous = self.state.get("products", {}).get(c["name"])
            c["result"] = result
            if (previous and previous.get("published") and result["decision"] != "verified"
                    and (not c.get("milestone") or (previous.get("pending_step") and not milestones.accepted(result)))):
                return self.finish_product(result["decision"])
            c.update(stage="prepare", release_base=tip)
            self.checkpoint()
        if (c["name"] in projects.start.FERN_GAMES and c["stage"] == "prepare"
                and not c.get("commit")):
            try:
                projects.reconcile(self.folder, c)
            except (Refused, OSError, ValueError, KeyError, TypeError):
                # Preserve disputed evidence. Nothing has gone to Git, and a damaged
                # review must never advance the game or enter the compiler inbox.
                save(self.folder / "withheld.json", dict(time=now(), trace=traceback.format_exc(),
                                                         checkpoint=c))
                c.pop("result", None)
                return self.finish_product("incomplete")
        return self.release()

    def finish_product(self, decision, published=False):
        c, state = self.active, self.state
        if c.get("dedicated"):
            fern.acknowledge(state, c, published)
            self.checkpoint()
            return decision
        ledger = state.setdefault("products", {})
        previous = ledger.get(c["name"], {})
        entry = dict(id=c["id"], name=c["name"], decision=decision, serial=c["serial"], plan=c["plan"],
                     finished=now(), base=c["base"], last_review=previous.get("last_review"),
                     submitted=previous.get("submitted", False) or (self.folder / "build.json").exists(),
                     published=published or previous.get("published", False))
        milestones.record(state, c, previous, entry)
        if published:
            entry["commit"] = c["commit"]
            state["last_dispatch"] = entry["finished"]
        if (decision == "incomplete" and projects.is_game(c["name"], c.get("experiment"))
                and (projects.submission_present(self.folder) or c.get("compiler"))):
            # Keep disputed evidence visible for inspection. Other briefs can still run.
            entry.update(conflict=True, submitted=True)
        if c.get("result"):
            entry["result"] = c["result"]
            entry["last_review"] = c["id"]
        if c.get("builders") and c.get("result"):
            # Advance once per original game, from the builder that actually returned a submission.
            selected = c["result"]["model"]
            state["game_turn"] = game_models.advance(state.get("game_turn", 0), selected)
        save(self.folder / "decision.json", entry)
        fern_games.enqueue(state, c)
        ledger[c["name"]] = entry
        state.update(active=None, last_kind="project", product_count=c["serial"], next=0)
        self.checkpoint()
        return decision

    def start(self, base):
        state = self.state
        i = state["cursor"]
        topics = trial.choose(i, state["history"])
        docs = self.method(base)
        seed = random.SystemRandom().randrange(1 << 32)
        identifier = now().lower().translate(str.maketrans("", "", ":-")) + "-" + str(i+1)
        plan = trial.freeze(base, docs, topics, seed, state["history"])
        if state.get("submit_briefs"):
            plan["delivery"] = proposals.freeze(state)["products"]
        order = PROVIDERS[:]
        if i % 2:
            order[:2] = reversed(order[:2])
        state["active"] = dict(id=identifier, base=base, plan=key(plan), stage="trial",
                               topics=topics, order=order, started=now(), runtime=state["anchor"])
        save(self.folder / "plan.json", plan)
        self.checkpoint()

    def finish(self, decision, published=False):
        current = self.active
        if current.get("kind") == "brief":
            entry = dict(id=current["id"], decision=decision, finished=now(), published=published)
            if published and decision == "admit":
                item = current["result"]["item"]
                name = briefs.identifier(item)
                self.state.setdefault("catalog", {})[name] = item
                entry.update(name=name, commit=current["commit"])
                self.state["last_dispatch"] = entry["finished"]
            save(self.folder / "decision.json", entry)
            self.state.update(active=None, brief_at=self.state["cursor"], brief_count=current["serial"],
                              last_brief=entry, next=0)
            self.checkpoint()
            return decision
        if current.get("kind") == "project":
            return self.finish_product(decision, published)
        result = current.get("result", {})
        entry = dict(id=current["id"], decision=decision, finished=now(),
                     base=current["base"], topics=current["topics"], published=published)
        if result:
            entry.update(digest=result["digest"], rows=result["rows"], advice=result["change"]["advice"])
            if decision in ("rollback", "reject", "adopt"):
                self.state["blocked"].append(key(entry["advice"]))
        if published:
            entry["commit"] = current["commit"]
            self.state["last"] = entry["finished"]
            self.state["last_dispatch"] = entry["finished"]
            self.state["pending"] = []
        elif decision in ("defer", "reject", "veto"):
            note = dict(id=current["id"], decision=decision)
            if decision != "veto":
                plan = load(self.folder / "plan.json")
                evidence = load(self.folder / "assessment.json")
                if key(evidence) != result["digest"] or key(plan) != current["plan"]:
                    raise Refused("Summary evidence changed")
                note.update(blocks=replay.blocks(plan, evidence["outputs"]),
                            base=current["base"][:10], advice=result["change"]["advice"],
                            delta=[b["caught"] - a["caught"] for a, b in
                                   zip(result["rows"][::2], result["rows"][1::2])])
            self.state["pending"].append(note)
        save(self.folder / "decision.json", entry)
        self.state["history"] = (self.state["history"] + [entry])[-12:]
        self.state.update(next=0, last_kind="method")
        self.state["cursor"] += 1
        self.state["active"] = None
        self.checkpoint()
        return decision

    def proposal(self):
        c = self.active
        plan = load(self.folder / "plan.json")
        if key(plan) != c["plan"] or plan["base"] != c["base"]:
            raise Refused("Invalid plan")
        docs = self.method(c["base"])
        ctx = Conversations(self.home, self.folder, c["order"], self.guard, self.invoke)
        outcome = trial.experiment(ctx, plan, docs, self.state["blocked"])
        if outcome["decision"] == "adopt" and self.guard().get("adopt") is not True:
            outcome["decision"] = "hold"
        # Aggregate ordinary results into at most one dispatch per UTC day.
        # A changed method or restoration always gets an immediate public record.
        if (outcome["decision"] in ("defer", "reject") and self.state["last"]
                and self.state["last"][:10] == now()[:10]):
            c["result"] = outcome
            return self.finish(outcome["decision"])
        outcome["when"] = now()
        c.update(result=outcome, stage="prepare")
        self.checkpoint()

    def submission(self, replay=False):
        self.confirm_coverage()
        c = self.active
        plan = load(self.folder / "plan.json")
        if not plan or key(plan) != c["plan"] or plan != proposals.freeze(self.state):
            raise Refused("Proposal observations changed")
        ctx = Conversations(self.home, self.folder, c["order"], self.guard, self.invoke, replay=replay)
        outcome = proposals.evaluate(ctx, plan)
        if replay:
            if dict(outcome, when=c["result"]["when"]) != c["result"]:
                raise Refused("Changed proposal or independent verdict")
            return
        c.update(result=dict(outcome, when=now()), stage="prepare")
        self.checkpoint()

    def assemble(self):
        c = self.active
        if c.get("kind") == "brief":
            self.submission(replay=True)
            changes = proposals.changes(c)
            commit = self.repo.prepare(c["base"], changes, "Admit reviewed trial brief " + c["id"])
            if (commit != c.get("commit", commit) or self.repo.changed(c["base"], commit) != sorted(changes)
                    or any(self.repo.read(commit, p) != v for p, v in changes.items())):
                raise Refused("Unexpected brief release")
            return commit, proposals.pages(c, self.method(commit))
        if c.get("kind") == "project":
            captures = {}
            verified = projects.reconcile(self.folder, c, captures=captures)
            post = public.project_article(c, verified)
            base = c["release_base"]
            changes = {**post, **captures}
            commit = self.repo.prepare(base, changes, "Record product review for " + c["name"])
            docs = self.method(base)
            path, text = next(iter(post.items()))
            if (c.get("commit", commit) != commit or self.method(commit) != docs or
                    self.repo.changed(base, commit) != sorted(changes) or self.repo.read(commit, path) != text
                    or any(self.repo.capture(commit, k) != data for k, data in captures.items())):
                raise Refused("Unexpected product report")
            return commit, public.render(docs, post, captures)
        docs = self.method(c["base"])
        plan = load(self.folder / "plan.json")
        result = c["result"]
        if key(plan) != c["plan"] or plan["base"] != c["base"]:
            raise Refused("Changed plan on resume")
        proposed = candidate(plan, docs, result, self.folder)
        reverting = "bad" in c
        actual = dict(result, decision="rollback", when=c["rollback_at"]) if reverting else result
        post = public.article(c, actual, self.state["pending"], plan,
                              load(self.folder / "assessment.json")["outputs"])
        if reverting:
            commit = self.repo.rollback(c["bad"], post, "Restore the verified ArcLoop method")
        else:
            # Re-read independent session receipts before publishing or recovering a push.
            ctx = Conversations(self.home, self.folder, c["order"], self.guard, self.invoke, replay=True)
            check = trial.experiment(ctx, plan, docs, self.state["blocked"])
            if check["digest"] != result["digest"] or check["receipts"] != result["receipts"]:
                raise Refused("Review no longer binds this proposal")
            changes = post.copy()
            if result["decision"] == "adopt":
                changes.update({k: v for k, v in proposed.items() if v != docs[k]})
                docs = proposed
            commit = self.repo.prepare(c["base"], changes, "Record ArcLoop trial " + c["id"])
        if c.get("commit", commit) != commit:
            raise Refused("Prepared tree changed")
        if self.method(commit) != docs or self.repo.read(commit, next(iter(post))) != next(iter(post.values())):
            raise Refused("Unexpected contents of prepared release")
        pages = public.render(docs, post)
        return commit, pages

    def release(self):
        c = self.active
        commit, pages = self.assemble()
        parent = c.get("bad", c.get("release_base", c["base"]))
        if c["stage"] == "prepare":
            c.update(stage="push", commit=commit)
            self.checkpoint()
        tip = self.repo.head()
        if c["stage"] == "push":
            if not self.repo.contains(commit, tip):
                if tip != parent:
                    raise Stale("Main advanced")
                def before_send():
                    policy = self.guard()
                    if c.get("kind") == "brief" and not all(
                            policy.get(k) is True for k in ("briefs", "adopt", "products")):
                        raise Revoked()
                    if c.get("kind") == "project" and policy.get("products") is not True:
                        raise Paused()
                    if c.get("dedicated") and policy.get("fern") is not True:
                        raise Paused()
                    if ("bad" not in c and c["result"]["decision"] == "adopt"
                            and policy.get("adopt") is not True):
                        raise Revoked()
                try:
                    self.repo.push(parent, commit, before_send)
                except Revoked:
                    return self.finish("hold")
            c.update(stage="verify", published_at=now())
            self.checkpoint()
            tip = self.repo.head()
        if tip != commit:
            if not self.repo.contains(commit, tip):
                raise Paused()
            if self.method(tip) != self.method(commit):
                if c.get("kind") not in ("brief", "project"):
                    return self.finish("superseded", True)
        # Verify a fresh read of the remote and the actual deployed consumer.
        post_path = next(p for p in self.repo.changed(parent, commit) if p.startswith("journal/posts/"))
        captures = {"journal/" + k: self.repo.capture(tip, "journal/" + k)
                    for k in pages if k.startswith("assets/")}
        remote_pages = public.render(self.method(tip), {post_path: self.repo.read(tip, post_path)}, captures)
        if c.get("kind") == "brief":
            item = c["result"]["item"]
            if self.repo.read(tip, briefs.path(item)) != briefs.encode(item):
                raise Paused()
            remote_pages.update({"start/briefs/" + briefs.identifier(item) + ".txt":
                                 public.start.experimental(item).encode()})
        if tip != commit and c.get("kind") in ("brief", "project"):
            # Keep the article and product pinned. Only the shared workflow can advance.
            pages["start/workflow.txt"] = remote_pages["start/workflow.txt"]
        status = self.check(tip, pages) if pages == remote_pages else "failed"
        if status == "pass":
            return self.finish("rollback" if "bad" in c else c["result"]["decision"], True)
        if status == "pending":
            return "waiting-pages"
        c["mismatches"] = c.get("mismatches", 0) + 1
        self.checkpoint()
        if status == "different" and c["mismatches"] < 3:
            return "waiting-cache"
        if "bad" in c or c["result"]["decision"] != "adopt" or tip != commit:
            # The next tick verifies again. Never revert somebody else's work.
            return "publication-needs-attention"
        c.update(bad=commit, stage="prepare", rollback_at=now(), mismatches=0)
        del c["commit"]
        self.checkpoint()
        return self.release()

    def tick(self):
        with lock(self.home):
            policy = self.guard()
            self.state = load(self.state_file, frozen(self.home, policy["anchor"]))
            # Ignore delays persisted by releases that used a fixed trial cadence.
            self.state["next"] = 0
            tip = self.repo.head()
            anchor = self.state["anchor"]
            if anchor != policy["anchor"] or not self.repo.contains(anchor, tip):
                raise Paused()
            if PROTECTED.intersection(self.repo.changed(anchor, tip)):
                raise Paused()
            if not self.active:
                if self.state.get("parked") and time.time() >= self.state.get("project_retry", 0):
                    self.state["active"] = self.state.pop("parked")
                    self.checkpoint()
                else:
                    self.begin(tip, policy)
                    if not self.active:
                        return "kit-deferred"
            if self.reporter is not None and self.reporter.thread.ident is None:
                self.reporter.thread.start()
            if self.active["stage"] == "trial" and tip != self.active["base"]:
                return self.finish("stale")
            try:
                if self.active.get("kind") == "project":
                    return self.product(tip)
                if self.active.get("kind") == "brief":
                    if self.active["stage"] == "trial":
                        if not all(policy.get(k) is True for k in ("briefs", "adopt", "products")):
                            return self.finish("hold")
                        try:
                            self.submission()
                        except Retry:
                            return self.finish("unavailable")
                    return self.release()
                if self.active["stage"] == "trial":
                    decision = self.proposal()
                    if decision:
                        return decision
                return self.release()
            except Stale:
                if self.active.get("kind") == "project":
                    self.active.update(stage="prepare", release_base=self.repo.head())
                    self.active.pop("commit", None)
                    self.checkpoint()
                    return "retry-report"
                if "bad" in self.active:
                    raise Paused()
                return self.finish("stale")
            except Refused as error:
                if self.active["stage"] != "trial":
                    raise
                save(self.folder / "withheld.json", {"reason": str(error), "when": now()})
                return self.finish("veto")


def continuous(runner, home):
    while True:
        result = runner.tick()
        save(home / "heartbeat.json", {"time": now(), "result": result})
        if result in ("waiting-pages", "waiting-cache", "publication-needs-attention"):
            return result


def run(home=HOME):
    os.umask(0o077)
    runner = None
    try:
        running_build = build_id()
        policy = gate(home, running_build)
        runner = Coordinator(home, Store(home / "mirror", REMOTE), providers.invoke,
                             public.live, lambda: gate(home, running_build))
        if policy.get("live") is True:
            runner.reporter = status.Reporter(home, REMOTE, runner.guard)
        result = continuous(runner, home)
    except Busy:
        return
    except Paused:
        result = "paused"
    except Retry:
        result = "waiting-provider"
    except Exception:
        save(home / "failure.json", {"time": now(), "trace": traceback.format_exc()})
        result = "error"
    save(home / "heartbeat.json", {"time": now(), "result": result})
    if runner and runner.reporter and runner.reporter.thread.ident is not None:
        runner.reporter.finish(result)
