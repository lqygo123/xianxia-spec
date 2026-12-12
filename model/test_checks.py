"""用独立的内存参数验证校验器能拒绝非法输入。"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from model import check_layer0, check_layer1
from model.physics import purification_yield


class CheckRegression(unittest.TestCase):
    def test_field_and_reference_structure_contract(self):
        for case in ("extra_field", "duplicate_phase", "independent_consciousness"):
            with self.subTest(case=case), redirect_stdout(io.StringIO()):
                data = check_layer0.load_physics()
                if case == "extra_field":
                    data["units"]["primitives_schema"]["additional_fields"].append("soul")
                elif case == "duplicate_phase":
                    realms = data["cultivation_realms"]
                    realms[1]["phase"] = realms[0]["phase"]
                else:
                    data["laws"]["spirit_sense"]["consciousness_basis"] = "independent_field"
                with self.assertRaises(AssertionError):
                    check_layer0.verify_and_report(data)

    def test_layer0_constraints(self):
        for section, key, value in (
            ("tribulation", "karma_multiplier_c_k", -1),
            ("phase_barrier", "hard_bandgap_cutoff", False),
            ("phase_barrier", "default_catalyst_factor", -1),
        ):
            with self.subTest(key=key), redirect_stdout(io.StringIO()):
                data = check_layer0.load_physics()
                data["laws"][section][key] = value
                with self.assertRaises(AssertionError):
                    check_layer0.verify_and_report(data)

    def test_merit_floor_below_half_is_valid(self):
        data = check_layer0.load_physics()
        data["laws"]["tribulation"]["merit_discount_floor"] = 0.4
        with redirect_stdout(io.StringIO()):
            check_layer0.verify_and_report(data)

    def test_layer1_constraints(self):
        phys = check_layer0.load_physics()
        data = check_layer1.load_yaml("data/elements_races.yaml")
        matrix = data["element_conversion_matrix"]
        for target, changes in (
            (matrix, {"overcoming_cycle": matrix["generating_cycle"]}),
            (data["spirit_roots"][-1], {"gain": -1}),
            (data, {"races": {}}),
            (data["impedance_model"], {"neutral_source_kappa": 1.05}),
        ):
            with self.subTest(changes=changes), patch.dict(target, changes), redirect_stdout(io.StringIO()):
                with patch.object(check_layer1, "load_yaml", side_effect=[phys, data]):
                    with self.assertRaises(AssertionError):
                        check_layer1.verify_and_report()

    def test_negative_loss_cannot_balance_the_books(self):
        def invalid_yield(eta1, eta2, alpha):
            return 2 if eta2 == 0.85 else purification_yield(eta1, eta2, alpha)

        with patch.object(check_layer1, "purification_yield", invalid_yield), redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(AssertionError, "严格提纯"):
                check_layer1.verify_and_report()

    def test_purification_domain(self):
        self.assertEqual(purification_yield(0.5, 0.5, 0.4), 1)
        for args in ((0, 0.5, 1), (0.7, 0.6, 1), (0.7, 1, 1), (0.4, 0.6, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                purification_yield(*args)
