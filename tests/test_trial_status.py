"""A new coordinator can identify the next action without starting any work."""
import fcntl
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from adapters import trial_status as reader
from evals.recursive.pilot import fingerprint, save


class HandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        pin = patch.object(reader, "confirm", return_value=dict(source="frozen", baseline="start", order=[]))
        self.confirm = pin.start()
        self.addCleanup(pin.stop)

    def observe(self):
        result = reader.status(self.root, "pin")
        self.confirm.assert_called_with(self.root, "pin")
        return result["state"]

    def test_active_writer_precedes_interruption_detection(self):
        self.assertEqual(self.observe(), "ready")
        self.assertFalse(list(self.root.iterdir()))
        with (self.root / "coordinator.lock").open("wb") as active:
            fcntl.flock(active, fcntl.LOCK_EX)
            save(self.root / "call/started.json", {})
            self.assertEqual(self.observe(), "running")
        self.assertEqual(self.observe(), "unresolved")
        save(self.root / "call/answer.json", {})
        self.assertEqual(self.observe(), "resumable")
        self.confirm.side_effect = ValueError("Invalid seal")
        with self.assertRaises(ValueError):
            self.observe()

    def test_first_launch_during_observation(self):
        lock = self.root / "coordinator.lock"
        missing = Path.exists
        def launch(path):
            if path == lock and not missing(path):
                active = lock.open("wb")
                self.addCleanup(active.close)
                fcntl.flock(active, fcntl.LOCK_EX)
                save(self.root / "proposal/started.json", {})
                return False
            return missing(path)
        with patch.object(Path, "exists", launch):
            self.assertEqual(self.observe(), "running")

    def test_lost_lock_is_not_a_new_run(self):
        save(self.root / "proposal/started.json", {})
        with self.assertRaisesRegex(ValueError, "lock"):
            self.observe()

    def test_duplicate_session_identity(self):
        author = uuid4()
        summary = dict(author_ids=[str(author)], tasks=[])
        for label in (author.hex, author.urn, "{"+str(author)+"}", str(author).upper()):
            assessment = dict(reviewed=fingerprint(summary), reviewer=label, evidence="report",
                              cost_checked=True, no_new_manual_step=True)
            with self.assertRaisesRegex(ValueError, "Author"):
                reader.reviewed_result(summary, assessment)

    def test_rebuild_before_reporting_any_decision(self):
        summary = dict(proposal="proposed", author_ids=["author"], tasks=[], authors=1)
        assessment = dict(reviewed=fingerprint(summary), reviewer="other",
                          evidence="incomplete pairs", cost_checked=True, no_new_manual_step=True)
        record = dict(audit=assessment, result="defer", adopted=False)
        decision = self.root / "decision.json"
        (self.root / "coordinator.lock").touch()
        with patch.object(reader.audit, "build", return_value=summary):
            save(self.root / "comparison.json", {})
            self.assertEqual(self.observe(), "audit")
            save(self.root / "audit.json", summary)
            self.assertEqual(self.observe(), "assessment")
            save(decision, record)
            self.assertEqual(self.observe(), "decided")
            for edit in (dict(reviewer=["author"], evidence=True), dict(reviewer="Author"),
                         dict(reviewer="author "), dict(reviewer="  "), dict(evidence=True),
                         dict(evidence=" "), dict(cost_checked=1), dict(no_new_manual_step=None)):
                decision.write_text(json.dumps(dict(record, audit=dict(assessment, **edit))))
                with self.assertRaises(ValueError):
                    self.observe()
            for edit in (dict(result="recommend"), dict(adopted=True),
                         dict(audit=dict(assessment, reviewed="stale"))):
                decision.write_text(json.dumps(dict(record, **edit)))
                with self.assertRaises(ValueError):
                    self.observe()
            decision.write_text(json.dumps(record))
            for value in (True, 1.0):
                (self.root / "audit.json").write_text(json.dumps(dict(summary, authors=value)))
                with self.assertRaisesRegex(ValueError, "Evidence changed"):
                    self.observe()
            (self.root / "comparison.json").unlink()
            with self.assertRaises(ValueError):
                self.observe()
