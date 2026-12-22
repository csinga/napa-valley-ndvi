import json
from pathlib import Path
import unittest

import ndvi as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_example(self):
        self.assertEqual(model.analyze(self.sample), json.loads(Path(__file__).with_name("result.json").read_text()))

    def test_incomplete_row(self):
        self.sample["nir"][0].pop()
        with self.assertRaises(ValueError):
            model.analyze(self.sample)

    def test_exact_breaks(self):
        self.assertEqual(model.classify(0.1,0.3),"dense")
        self.assertEqual(model.classify(0.9,0.1),"water")
        self.assertIsNone(model.classify(0,0))


if __name__ == "__main__":
    unittest.main()
