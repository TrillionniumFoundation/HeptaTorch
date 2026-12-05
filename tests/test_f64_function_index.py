#!/usr/bin/env python3
"""Check indexed HIA function lookup against its original regex semantics."""
import importlib.util
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "f64_strided_project", ROOT / "tools/current_runtime/opt_in_f64_unary_strided/project.py")
PROJECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROJECT)


def original_body(source, name):
    matches = list(re.finditer(rb"^fn " + name.encode() + rb"\(", source, re.M))
    if len(matches) != 1:
        raise ValueError("expected one native function: " + name)
    start = matches[0].start()
    return source[start:source.index(b"\nend\n", start) + 5]


class FunctionIndexTests(unittest.TestCase):
    def compare_lookup(self, source, name):
        try:
            expected = original_body(source, name)
        except ValueError as error:
            with self.assertRaises(ValueError) as actual:
                PROJECT.body(source, name)
            self.assertEqual(str(actual.exception), str(error))
        else:
            self.assertEqual(PROJECT.body(source, name), expected)

    def test_declaration_order_and_complete_body_bytes(self):
        raw = (b"hia-asm.v1 test\n" + b"".join(
            b"fn function_" + str(index).encode() + b"() -> (u64) entry(start)\n"
            b"block start()\n  result:u64 = const() {\"value\":" + str(index).encode() +
            b"}\n  ret(result)\nend\n" for index in range(256)))
        for index in range(255, -1, -1):
            self.compare_lookup(raw, "function_" + str(index))

    def test_duplicate_missing_and_unterminated_functions(self):
        for raw, name in ((b"fn a()\nend\nfn a()\nend\n", "a"),
                          (b"fn a()\nend\n", "b"),
                          (b"fn a()\nmissing\n", "a"),
                          (b"fn a()\nend\nfn b()\nmissing\n", "a"),
                          (b"fn a()\nend\nfn b()\nmissing\n", "b")):
            self.compare_lookup(raw, name)

    def test_cache_is_bound_to_complete_source_bytes_and_bounded(self):
        PROJECT.function_offsets.cache_clear()
        originals = []
        for index in range(12):
            raw = b"fn same_name()\n" + str(index).encode() + b"\nend\n"
            originals.append(raw)
            self.compare_lookup(raw, "same_name")
        self.assertLessEqual(PROJECT.function_offsets.cache_info().currsize, 4)
        for raw in originals:
            self.compare_lookup(raw, "same_name")


if __name__ == "__main__":
    unittest.main()
