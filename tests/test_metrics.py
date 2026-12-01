import sys
import unittest

sys.path.insert(0, "src")
from scivqa.metrics import evidence_scores, prf  # noqa: E402
from scivqa.qa_metrics import exact_match, rouge_l, score_answers, set_f1  # noqa: E402


class EvidenceTest(unittest.TestCase):
    def test_partial(self):
        p, r, f, *_ = prf({"a", "b"}, {"a", "c", "d"})
        self.assertAlmostEqual(p, 0.5)
        self.assertAlmostEqual(r, 1 / 3)
        self.assertAlmostEqual(f, 0.4)

    def test_empty_policies(self):
        self.assertEqual(prf([], [], "one")[2], 1.0)
        self.assertEqual(prf([], [], "zero")[2], 0.0)
        self.assertIsNone(prf([], [], "skip"))

    def test_empty_pred_nonempty_gold_and_converse(self):
        self.assertEqual(prf([], ["a"], "one")[2], 0.0)
        self.assertEqual(prf(["a"], [], "one")[2], 0.0)

    def test_macro_micro_differ(self):
        preds, golds = [["a"], ["x", "y", "z", "w"]], [["a"], ["x"]]
        s = evidence_scores(preds, golds)
        self.assertAlmostEqual(s["macro_f1"], (1 + 0.4) / 2)
        self.assertAlmostEqual(s["micro_p"], 2 / 5)
        self.assertAlmostEqual(s["micro_r"], 1.0)
        self.assertAlmostEqual(s["micro_f1"], 2 * 0.4 / 1.4)

    def test_skip_drops_questions(self):
        s = evidence_scores([[], ["a"]], [[], ["a"]], "skip")
        self.assertEqual(s["n"], 1)
        self.assertEqual(s["macro_f1"], 1.0)


class AnswerTest(unittest.TestCase):
    def test_primitives(self):
        self.assertEqual(exact_match("Yes.", "yes"), 1.0)
        self.assertAlmostEqual(rouge_l("the cat sat", "the cat ran"), 2 / 3)
        self.assertAlmostEqual(set_f1("A, C", "A"), 2 / 3)
        self.assertEqual(set_f1("B", "A"), 0.0)

    def test_per_type(self):
        rows = [
            {"qa_pair_type": "infinite", "unanswerable": False},
            {"qa_pair_type": "finite binary", "unanswerable": False},
            {"qa_pair_type": "finite non-binary", "unanswerable": False},
            {"qa_pair_type": "infinite", "unanswerable": True},
        ]
        s = score_answers(["a b", "Yes", "A", "x"], ["a b", "No", "A", "x"], rows)
        self.assertEqual(s["infinite"]["rougeL"], 1.0)
        self.assertEqual(s["binary"]["em"], 0.0)
        self.assertEqual(s["non-binary"]["f1"], 1.0)
        self.assertEqual(s["unanswerable"]["em"], 1.0)


if __name__ == "__main__":
    unittest.main()
