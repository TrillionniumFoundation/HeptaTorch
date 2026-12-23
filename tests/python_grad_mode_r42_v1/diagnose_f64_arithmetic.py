"""Explicit known-failure F64 arithmetic diagnostics, not the scoped mode gate.

Run this file directly with the same native binary/hash environment variables.
Failures remain ordinary failures, not skips or expected failures. These cases
do not modify, extend or substitute for the frozen production client.
"""

from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_native as native_checks

ht = native_checks.ht


class F64ArithmeticDiagnostics(unittest.TestCase):
    setUpClass = classmethod(native_checks.NativeGradientModeTests.setUpClass.__func__)
    setUp = native_checks.NativeGradientModeTests.setUp
    tearDown = native_checks.NativeGradientModeTests.tearDown

    def test_lowrank_addition_respects_no_grad(self):
        leaf = self.session.tensor([2., 3.], dtype=ht.float64, requires_grad=True)
        with ht.no_grad():
            output = leaf + leaf
        self.assertFalse(output.requires_grad)

    def test_lowrank_negation_respects_no_grad(self):
        leaf = self.session.tensor([2., 3.], dtype=ht.float64, requires_grad=True)
        with ht.no_grad():
            output = -leaf
        self.assertFalse(output.requires_grad)

    def test_lowrank_selfmul_publishes_in_both_modes(self):
        leaf = self.session.tensor([2., 3.], dtype=ht.float64, requires_grad=True)
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                with ht.set_grad_enabled(enabled):
                    output = leaf * leaf
                self.assertIs(output.requires_grad, enabled)
                self.assertEqual(output.tolist(), [4., 9.])


if __name__ == "__main__":
    unittest.main()
