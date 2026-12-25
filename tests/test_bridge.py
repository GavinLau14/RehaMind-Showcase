import unittest
from src.bridge import _find_bridge_relation


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.rel = dict(relationId="R1", conditionCode="A",
                        approvalStatus="APPROVED", evidenceIds=["E1"])

    def find(self, *relations):
        return _find_bridge_relation({"relations": relations}, "R1", "E1", "A")

    def test_skip_wrong_relation(self):
        self.assertIs(self.find(dict(self.rel, relationId="R2"), self.rel), self.rel)

    def test_baseline_is_allowed(self):
        base = dict(self.rel, approvalStatus="BASELINE")
        self.assertIs(self.find(base), base)

    def test_pending_review(self):
        with self.assertRaises(ValueError):
            self.find(dict(self.rel, approvalStatus="PENDING"))

    def test_unrelated_condition(self):
        with self.assertRaises(ValueError):
            self.find(dict(self.rel, conditionCode="B"))

    def test_evidence_from_another_chain(self):
        with self.assertRaises(ValueError):
            self.find(dict(self.rel, evidenceIds=["E2"]))

    def test_missing_evidence(self):
        with self.assertRaises(ValueError):
            self.find(dict(self.rel, evidenceIds=None))

    def test_empty_ontology(self):
        with self.assertRaises(ValueError):
            self.find()
