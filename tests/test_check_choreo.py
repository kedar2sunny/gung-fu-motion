import copy
import json
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/gung-fu-motion/scripts"
sys.path.insert(0, str(SCRIPTS))
import check_choreo as cc  # noqa: E402

GOOD = {"end": 20, "A": [{"f": 0, "stance": "chung_sik"}, {"f": 9, "L": "opp:head-0.12"}],
        "B": [{"f": 0, "R": [0.5, 0, 1.4]}, {"f": 9, "kick": "opp:ribs-0.08"}, {"f": 12, "kick": None}]}


class CheckChoreo(unittest.TestCase):
    def setUp(self):
        self.stances = cc.load_stances()
        self.data = copy.deepcopy(GOOD)

    def assertProblem(self, text):
        self.assertTrue(any(text in e for e in cc.check(self.data, self.stances)))

    def test_good(self):
        self.assertEqual(cc.check(self.data, self.stances), [])

    def test_shipped_files(self):
        files = sorted((SCRIPTS / "choreo").glob("*.json"))
        self.assertTrue(files)
        for p in files:
            with self.subTest(p.name):
                self.assertEqual(cc.check(json.loads(p.read_text(encoding="utf-8")), self.stances), [])

    def test_unknown_stance(self):
        self.data["A"][0]["stance"] = "horse"
        self.assertProblem("unknown stance")

    def test_unknown_target(self):
        self.data["A"][1]["L"] = "opp:nose"
        self.assertProblem("unknown target")

    def test_frames_out_of_order(self):
        self.data["B"][1]["f"] = 0
        self.assertProblem("frames must increase")

    def test_key_after_end(self):
        self.data["end"] = 5
        self.assertProblem("after end")

    def test_typo_in_field(self):
        self.data["A"][1]["wasit"] = 10
        self.assertProblem("unknown field")

    def test_missing_fighter(self):
        del self.data["B"]
        self.assertProblem("B needs a list")


if __name__ == "__main__":
    unittest.main()
