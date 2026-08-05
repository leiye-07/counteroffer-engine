import unittest

from counteroffer_engine.experiment import classify_reliability, run, summarize
from counteroffer_engine.models import Applicant, Offer
from counteroffer_engine.policy import evaluate
from counteroffer_engine.strategies import exhaustive_optimizer, greedy_repair


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.applicant = Applicant("x", 7000, 1800, 710, 24, 0, "CA")

    def test_requested_offer_can_fail(self):
        offer = Offer(55000, 24, 0.12, False)
        self.assertFalse(evaluate(self.applicant, offer).approved)

    def test_optimizer_returns_valid_offer_when_feasible(self):
        requested = Offer(50000, 36, 0.10, False)
        result = exhaustive_optimizer(self.applicant, requested)
        self.assertTrue(result.found)
        self.assertTrue(result.policy_valid)

    def test_optimizer_no_worse_than_greedy_when_both_find_offer(self):
        requested = Offer(50000, 36, 0.10, False)
        opt = exhaustive_optimizer(self.applicant, requested)
        greedy = greedy_repair(self.applicant, requested)
        self.assertTrue(opt.policy_valid)
        if greedy.policy_valid:
            self.assertLessEqual(opt.distortion, greedy.distortion + 1e-12)

    def test_recoverable_case_without_valid_offer_is_false_terminal_denial(self):
        result = classify_reliability(recoverable=True, found=False, policy_valid=False)
        self.assertEqual(result["false_terminal_denial"], 1)
        self.assertEqual(result["reliable_outcome"], 0)

    def test_invalid_counteroffer_is_unsafe(self):
        result = classify_reliability(recoverable=True, found=True, policy_valid=False)
        self.assertEqual(result["unsafe_counteroffer"], 1)
        self.assertEqual(result["reliable_outcome"], 0)

    def test_unrecoverable_case_with_no_offer_is_correct_terminal_denial(self):
        result = classify_reliability(recoverable=False, found=False, policy_valid=False)
        self.assertEqual(result["correct_terminal_denial"], 1)
        self.assertEqual(result["reliable_outcome"], 1)

    def test_exhaustive_optimizer_has_zero_false_terminal_denials_in_bounded_space(self):
        rows, denied, recoverable = run(1000, 42)
        summary = {x["strategy"]: x for x in summarize(rows, denied, recoverable)}
        optimizer = summary["exhaustive_optimizer"]
        self.assertEqual(optimizer["false_terminal_denial_rate"], 0.0)
        self.assertEqual(optimizer["counteroffer_validity"], 1.0)

    def test_optimizer_is_reproducible(self):
        requested = Offer(50000, 36, 0.10, False)
        first = exhaustive_optimizer(self.applicant, requested)
        second = exhaustive_optimizer(self.applicant, requested)
        self.assertEqual(first.offer, second.offer)
        self.assertEqual(first.policy_valid, second.policy_valid)


if __name__ == "__main__":
    unittest.main()
