"""Numerical cross-checks for the independent binary64 expectation producer."""
import importlib.util
from pathlib import Path
import random
import struct
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("independent_binary64_oracle", HERE / "oracle.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def host(action, left, right):
    a = struct.unpack("<d", left.to_bytes(8, "little"))[0]
    b = struct.unpack("<d", right.to_bytes(8, "little"))[0]
    value = a + b if action == 1 else a - b if action == 2 else a * b
    return int.from_bytes(struct.pack("<d", value), "little")


class Binary64Oracle(unittest.TestCase):
    def test_known_boundaries(self):
        cases = (
            (1, 0x3FF0000000000000, 0x3CA0000000000000, 0x3FF0000000000000),
            (1, 0x3FF0000000000001, 0x3CA0000000000000, 0x3FF0000000000002),
            (1, 0x000FFFFFFFFFFFFF, 1, 0x0010000000000000),
            (2, 0x0010000000000000, 1, 0x000FFFFFFFFFFFFF),
            (3, 1, 0x3FE0000000000000, 0),
            (3, 3, 0x3FE0000000000000, 2),
            (3, 0x8000000000000001, 0x3FE0000000000000, 0x8000000000000000),
            (3, 0x7FEFFFFFFFFFFFFF, 0x4000000000000000, oracle.INF),
            (2, 0x7FEFFFFFFFFFFFFF, 0xFFEFFFFFFFFFFFFF, oracle.INF),
            (1, oracle.SIGN, oracle.SIGN, oracle.SIGN),
            (2, oracle.SIGN, 0, oracle.SIGN),
            (2, oracle.SIGN, oracle.SIGN, 0),
            (3, oracle.SIGN, 0xBFF0000000000000, 0),
            (1, 0x3FF0000000000000, 0xBFF0000000000000, 0),
        )
        for action, left, right, expected in cases:
            with self.subTest(action=action, left=hex(left), right=hex(right)):
                self.assertEqual(oracle.binary(action, left, right), expected)

    def test_finite_hardware_cross_check(self):
        rng = random.Random(0xF64B165)
        words = [rng.getrandbits(64) for _ in range(6000)]
        finite = [word for word in words if (word >> 52) & 2047 != 2047]
        for left, right in zip(finite[::2], finite[1::2]):
            for action in (1, 2, 3):
                self.assertEqual(oracle.binary(action, left, right), host(action, left, right),
                                 (action, hex(left), hex(right)))

    def test_exception_classification(self):
        for action in (1, 2, 3):
            self.assertEqual(oracle.binary(action, oracle.QNAN + 19, 0), oracle.QNAN)
        self.assertEqual(oracle.binary(1, oracle.INF, oracle.INF | oracle.SIGN), oracle.QNAN)
        self.assertEqual(oracle.binary(3, oracle.INF, 0), oracle.QNAN)

    def test_rejects_out_of_domain_inputs(self):
        for bad in (-1, 1 << 64, True, 1.0, "0"):
            with self.assertRaises(ValueError):
                oracle.binary(1, bad, 0)
        with self.assertRaises(ValueError):
            oracle.binary(4, 0, 0)


if __name__ == "__main__":
    unittest.main()
