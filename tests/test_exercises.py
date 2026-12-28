import json
import random
import unittest
from unittest.mock import patch

from orchestrator import exercises as ex


class ExercisesTest(unittest.TestCase):
    def test_frozen_public_task_and_calibration(self):
        state = random.getstate()
        for topic in ex.TOPICS:
            variants = set()
            for seed in range(16):
                public = ex.task(topic, seed)
                variants.add(public["brief"])
                self.assertEqual(set(public), {"brief", "examples", "response"})
                self.assertEqual(json.loads(json.dumps(public)), ex.task(topic, seed))
                public["examples"][0].clear()
                ex.calibrate(topic, seed)
                self.assertTrue(ex.task(topic, seed)["examples"][0])
            self.assertGreater(len(variants), 1)
        self.assertEqual(random.getstate(), state)

    def test_marginal_counts_miss_swapped_winners(self):
        seed = 0
        metric = "coins" if "coins challenge" in ex.task("platformer", seed)["brief"] else "ticks"
        checks = [
            ["bag", "plan.recording", "index.file"],
            ["bag", f"goals.stage,route,gate,{metric}", f"index.stage,route,gate,{metric}"],
            ["bag", f"index.file,gate,{metric}", f"played.file,gate,{metric}"],
        ]
        weak = ex.score("platformer", seed, {"checks": checks})
        self.assertTrue(weak["valid"])
        self.assertIn("swapped winning recordings", weak["diagnostic"])
        self.assertLess(weak["caught"], weak["faults"])
        checks[0] = ["bag", "plan.stage,route,recording", "index.stage,route,file"]
        self.assert_perfect("platformer", seed, checks)

    def assert_perfect(self, topic, seed, checks):
        result = ex.score(topic, seed, {"checks": checks})
        self.assertTrue(result["valid"])
        self.assertEqual(result["caught"], result["faults"])
        self.assertEqual(result["accepted"], result["controls"])
        self.assertEqual(json.loads(json.dumps(result)), ex.score(topic, seed, {"checks": checks}))

    def test_manifest_alone_misses_partial_and_stale_outputs(self):
        for seed in range(4):
            source = "prior" if "rolled back" in ex.task("publish", seed)["brief"] else "target"
            checks = [
                ["bag", f"{source}.site,language,slug,version,digest", "manifest.site,language,slug,version,digest"],
                ["bag", "routes.site,language,slug,path", "manifest.site,language,slug,path"],
            ]
            weak = ex.score("publish", seed, {"checks": checks})
            self.assertIn("partial output", weak["diagnostic"])
            self.assertIn("stale bytes", weak["diagnostic"])
            checks.append(["bag", "manifest.site,path,digest", "disk.site,path,digest"])
            self.assert_perfect("publish", seed, checks)

    def test_disk_path_and_rate_seat_cannot_be_omitted(self):
        for seed in (0, 1, 3):
            for topic, index, weak, missed in [
                ("publish", 2, ["bag", "manifest.site,digest", "disk.site,digest"], "wrong disk paths"),
                ("reservations", 1, ["bag", "rates.day,venue,cents", "holds.day,venue,cents"], "seat rate"),
            ]:
                checks = ex._sample(topic, seed, "reference", 1)[2]
                checks[index] = weak
                result = ex.score(topic, seed, {"checks": checks})
                self.assertTrue(result["valid"])
                self.assertEqual(result["accepted"], result["controls"])
                self.assertIn(missed, result["diagnostic"])
                self.assertLess(result["caught"], result["faults"])

    def test_extra_advisory_check_rejects_valid_artifacts(self):
        for seed in (0, 4):
            for topic in ("platformer", "inventory"):
                brief, _, checks, _ = ex._sample(topic, seed, "reference", 1)
                if topic == "platformer":
                    extra = "ticks" if "coins challenge" in brief else "coins"
                    checks.append(["bag", f"goals.{extra}", f"index.{extra}"])
                else:
                    extra = "grams" if "for units" in brief else "units"
                    checks.append(["distinct", f"ledger.store,bin,sku,{extra}", f"stock.store,bin,sku,{extra}"])
                result = ex.score(topic, seed, {"checks": checks})
                self.assertTrue(result["valid"])
                self.assertEqual(result["caught"], result["faults"])
                self.assertLess(result["accepted"], result["controls"])

    def test_reference_fields_are_observable(self):
        for topic in ex.TOPICS:
            for seed in (0, 4):
                checks = ex._sample(topic, seed, "reference", 1)[2]
                for i, (op, a, b) in enumerate(checks):
                    for j in range(a.count(",") + 1):
                        weak = [op]
                        for operand in (a, b):
                            table, columns = operand.split(".")
                            fields = columns.split(",")
                            fields.pop(j)
                            weak.append(table + "." + ",".join(fields))
                        result = ex.score(topic, seed, {"checks": checks[:i] + [weak] + checks[i + 1:]})
                        self.assertFalse(result["accepted"] == result["controls"] and
                                         result["caught"] == result["faults"], weak)

    def test_reject_duplicate_playback_and_manifest(self):
        for seed in (0, 4):
            for topic, table in (("platformer", "played"), ("publish", "manifest")):
                checks = ex._sample(topic, seed, "reference", 1)[2]
                # Mistakenly collapse duplicates wherever this output appears.
                for check in checks:
                    _, left, right = check
                    if right.startswith(table + "."):
                        check[:] = ["distinct", right, left]
                    elif left.startswith(table + "."):
                        check[0] = "distinct"
                result = ex.score(topic, seed, {"checks": checks})
                self.assertTrue(result["valid"])
                self.assertEqual(result["accepted"], result["controls"])
                self.assertLess(result["caught"], result["faults"])

    def test_extra_constraints_on_valid_controls(self):
        for seed in (0, 4):
            extra = "ticks" if "coins challenge" in ex.task("platformer", seed)["brief"] else "coins"
            for topic, strict in [
                ("platformer", ["bag", f"goals.stage,route,{extra}", "plan.stage,route,recording"]),
                ("publish", ["bag", "target.site,language,slug", "prior.site,language,slug"]),
                ("publish", ["distinct", "disk.digest", "disk.digest"]),
                ("inventory", ["bag", "stock.store", "stock.bin"]),
                ("reservations", ["distinct", "holds.guest,day,venue", "holds.guest,day,venue"]),
            ]:
                checks = ex._sample(topic, seed, "reference", 1)[2] + [strict]
                result = ex.score(topic, seed, {"checks": checks})
                self.assertTrue(result["valid"])
                self.assertEqual(result["caught"], result["faults"])
                self.assertLess(result["accepted"], result["controls"], strict)

    def test_bag_checks_cannot_be_split_into_unrelated_columns(self):
        for topic in ex.TOPICS:
            for seed in (0, 4):
                checks = ex._sample(topic, seed, "reference", 1)[2]
                for i, (op, left, right) in enumerate(checks):
                    if op != "bag":
                        continue
                    # Keep the last column in the second half to skip symmetric partitions.
                    for mask in range(1, 1 << left.count(",")):
                        split = [["bag"], ["bag"]]
                        for operand in (left, right):
                            table, columns = operand.split(".")
                            halves = [[], []]
                            for bit, col in enumerate(columns.split(",")):
                                halves[0 if mask & (1 << bit) else 1].append(col)
                            for check, fields in zip(split, halves):
                                check.append(table + "." + ",".join(fields))
                        result = ex.score(topic, seed, {"checks": checks[:i] + split + checks[i+1:]})
                        self.assertTrue(result["valid"])
                        self.assertEqual(result["accepted"], result["controls"])
                        self.assertLess(result["caught"], result["faults"], split)

    def test_reject_all_flags_false_positives(self):
        result = ex.score("inventory", 2, {"checks": [["bag", "ledger.store", "stock.store"]]})
        self.assertTrue(result["valid"])
        self.assertEqual(result["accepted"], 0)
        self.assertEqual(result["caught"], result["faults"])
        self.assertGreater(result["controls"], 0)

    def test_retry_deduplication_is_directional(self):
        seed = 3
        scope = "venue" if "guest and venue" in ex.task("reservations", seed)["brief"] else "day"
        checks = [
            ["distinct", "confirmed.day,venue,seat,guest", "holds.day,venue,seat,guest"],
            ["bag", "rates.day,venue,seat,cents", "holds.day,venue,seat,cents"],
            ["sum", f"holds.guest,{scope},cents", f"bills.guest,{scope},total"],
        ]
        self.assert_perfect("reservations", seed, checks)
        checks[0][0] = "bag"
        result = ex.score("reservations", seed, {"checks": checks})
        self.assertLess(result["accepted"], result["controls"])

    def test_invalid_answers_earn_nothing(self):
        trivial = ["bag", "played.file", "played.file"]
        bad = [None, [], {}, {"checks": [trivial], "extra": 0}, {"checks": [trivial] * 11}]
        bad += [{"checks": a} for a in ([], "bad", {}, [None], [trivial, []], [
            ["bag", "played.file", "index.file", "extra"]
        ])]
        for op, a, b in [
            ("eval", "index.file", "played.file"), ("bag", [], False),
            ("sum", "index.gate", "played.gate"), ("bag", "index.file", "played.file,gate"),
            ("bag", "index.file,file", "played.file,file"), ("bag", "unknown.x", "index.file"),
            ("bag", "index.__class__", "index.file"), ("bag", "x" * 100000, "index.file"),
        ]:
            bad.append({"checks": [[op, a, b]]})
        for answer in bad:
            result = ex.score("platformer", 0, answer)
            self.assertFalse(result["valid"])
            self.assertEqual((result["accepted"], result["caught"]), (0, 0))

    def test_bad_configuration_and_broken_oracle_fail_closed(self):
        for topic, seed in (("absent", 0), ([], 0), ("publish", True)):
            with self.assertRaises(ValueError):
                ex.task(topic, seed)
        with patch.object(ex, "_accept", return_value=True):
            with self.assertRaises(RuntimeError):
                ex.calibrate("inventory", 0)
