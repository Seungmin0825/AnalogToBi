"""The shared ERC must reject incomplete and non-bipartite walks."""

import tempfile
import unittest
from pathlib import Path

from CORE_ERC import check_sequence_first_test, parse_inference_file, passes_erc
from METRIC_Validity import run_rule_validation


class TestWalkStructure(unittest.TestCase):
    def test_valid_walks(self):
        for walk in (
            "VSS R_C R1 R_C VDD",
            "CIRCUIT_Filter VSS R_C R1 R_C VDD R_C R1 R_C VSS",
            "VSS R_C R1 R_C NET1 C_C C1 C_C VDD",
        ):
            with self.subTest(walk=walk):
                self.assertTrue(passes_erc(walk.split()))

    def test_invalid_walks(self):
        for walk in (
            "",
            "CIRCUIT_Filter",
            "VSS",
            "VSS R_C VDD",
            "VSS R_C R1 R_C R2 R_C VDD",
            "R_C VSS R_C R1 R_C VDD",
            "VSS R_C R1 R_C VDD R_C",
            "VSS R_C R1 R_C VDD CIRCUIT_Filter R_C R1 R_C VSS",
        ):
            with self.subTest(walk=walk):
                self.assertTrue(check_sequence_first_test(walk.split()))
                self.assertFalse(passes_erc(walk.split()))

    def test_validity_rejects_an_invalid_hop_in_a_complete_walk(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run0.txt"
            path.write_text(
                "CIRCUIT_Filter->VSS->R_C->R1->R_C->VDD->R_C->VSS->TRUNCATE->",
                encoding="utf-8",
            )
            tokens, _ = parse_inference_file(str(path))
            self.assertTrue(run_rule_validation(tokens)["test1"])
            self.assertFalse(passes_erc(tokens))
