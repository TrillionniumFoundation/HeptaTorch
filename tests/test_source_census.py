"""Regression coverage for imported-call occurrences in partitioned HIA."""
import importlib.util
from pathlib import Path
import re
import unittest

PATH = Path(__file__).resolve().parents[1] / "tools/current_runtime/source_census.py"
SPEC = importlib.util.spec_from_file_location("physical_source_census", PATH)
CENSUS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CENSUS)
CALL = re.compile(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}')


def program(imports, bodies):
    return {"definitions": bodies, "imports": {name: () for name in imports},
            "signatures": {name: () for name in [*imports, *bodies]}}


class SourceCensusTests(unittest.TestCase):
    def test_to_tensor_import_and_three_local_getters(self):
        body = (b'{"function":"dptr"}\n' + b'{"function":"getw"}\n' * 3)
        parsed = program(["dptr"], {"to_tensor": body, "getw": b""})
        counts = CENSUS.call_counts(parsed, CALL)
        self.assertEqual(counts["imported_occurrences"], 1)
        self.assertEqual(counts["local_occurrences"], 3)
        self.assertEqual(counts["functions"]["to_tensor"]["local_targets"], {"getw": 3})

    def test_repeated_external_calls_are_occurrences(self):
        parsed = program(["getw", "unused"], {"caller": b'{"function":"getw"}\n' * 4})
        counts = CENSUS.call_counts(parsed, CALL)
        self.assertEqual(counts["imported_occurrences"], 4)
        self.assertEqual(counts["imported_targets"], {"getw": 4})
        self.assertEqual(counts["local_occurrences"], 0)

    def test_same_target_is_classified_in_its_own_partition(self):
        body = b'{"function":"getw"}'
        imported = CENSUS.call_counts(program(["getw"], {"caller": body}), CALL)
        local = CENSUS.call_counts(program([], {"caller": body, "getw": b""}), CALL)
        self.assertEqual((imported["imported_occurrences"], local["imported_occurrences"]), (1, 0))
        self.assertEqual((imported["local_occurrences"], local["local_occurrences"]), (0, 1))

    def test_undeclared_target_fails(self):
        with self.assertRaisesRegex(ValueError, "undeclared call"):
            CENSUS.call_counts(program([], {"caller": b'{"function":"missing"}'}), CALL)


if __name__ == "__main__":
    unittest.main()
