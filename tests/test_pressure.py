import unittest

from orchestrator import exercises as ex


class PressureTest(unittest.TestCase):
    def test_overlapping_fields_cannot_mask_crossed_pairs(self):
        for topic, index, first, second, columns, missed in (
            ("expedition", 5, "rota", "visits", ["deck,courier", "bay,courier"], "crossed courier pairs"),
            ("sync", 2, "applied", "acks", ["phone,seq,edit", "user,phone,edit"], "crossed acknowledgements"),
        ):
            for seed in (0, 1, 2, 42, 2**32):
                checks = ex._sample(topic, seed, "reference", 1)[2]
                checks[index:index+1] = [["bag", first + "." + c, second + "." + c] for c in columns]
                result = ex.score(topic, seed, {"checks": checks})
                self.assertEqual(result["accepted"], result["controls"])
                self.assertEqual(result["faults"] - result["caught"], 1)
                self.assertIn(missed, result["diagnostic"])

    def test_separate_counts_miss_recovery_swaps(self):
        for topic, split, missed in (
            ("expedition", [
                ["distinct", "requests.deck,x,y", "drops.deck,x,y"],
                ["distinct", "requests.crate", "drops.crate"],
            ], "resumed crate swap on x"),
            ("sync", [
                ["distinct", "pending.user,phone,seq", "applied.user,phone,seq"],
                ["distinct", "pending.user,edit", "applied.user,edit"],
            ], "recovered edit swap by phone"),
        ):
            for seed in range(3):
                checks = ex._sample(topic, seed, "reference", 1)[2]
                result = ex.score(topic, seed, {"checks": split + checks[1:]})
                self.assertTrue(result["valid"])
                self.assertEqual(result["accepted"], result["controls"])
                self.assertEqual(result["faults"] - result["caught"], 3)
                self.assertIn(missed, result["diagnostic"])

    def test_public_example_does_not_imply_one_row_per_group(self):
        for topic, strict in (
            ("expedition", ["bag", "drops.deck,bay", "visits.deck,bay"]),
            ("sync", ["bag", "applied.user,phone,note", "refresh.user,phone,note"]),
        ):
            example = ex.task(topic, 0)["examples"][0]
            checks = ex._sample(topic, 0, "reference", 1)[2]
            candidate = {"checks": checks + [strict]}
            self.assertTrue(ex._accept(ex._parse(candidate, example), example))
            result = ex.score(topic, 0, candidate)
            self.assertEqual(result["caught"], result["faults"])
            self.assertIn("reordered", result["diagnostic"])

    def test_recovery_state_selects_the_active_source(self):
        for topic, cue, yes, no in (
            ("expedition", "still shut", "detour", "original"),
            ("sync", "rolled back", "prior", "next"),
        ):
            variants = set()
            for seed in range(3):
                brief = ex.task(topic, seed)["brief"]
                live, stale = (yes, no) if cue in brief else (no, yes)
                variants.add(live)
                checks = ex._sample(topic, seed, "reference", 1)[2]
                for check in checks:
                    check[1] = check[1].replace(live + ".", stale + ".")
                result = ex.score(topic, seed, {"checks": checks})
                self.assertTrue(result["valid"])
                self.assertEqual(result["accepted"], 0)
            self.assertEqual(variants, {yes, no})
