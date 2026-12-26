"""Keep the advertised example paired with the current six-stage source entry."""
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "tools/current_runtime/ordinary_hia_current96_entry_r46_v1"


class Current96ExampleEntry(unittest.TestCase):
    def test_example_pins_match_published_entry(self):
        spec = importlib.util.spec_from_file_location(
            "current96_example", ROOT / "examples/current96_tensor.py"
        )
        example = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(example)
        raw = (ENTRY / "FINAL96.json").read_bytes()
        self.assertEqual(example.INDEX_BYTES, len(raw))
        self.assertEqual(example.INDEX_SHA256, hashlib.sha256(raw).hexdigest())
        expected = json.loads((ENTRY / "INPUTS.json").read_bytes())["expected_native"]
        self.assertEqual(example.NATIVE_BYTES, expected["bytes"])
        self.assertEqual(example.NATIVE_SHA256, expected["sha256"])


if __name__ == "__main__":
    unittest.main()
