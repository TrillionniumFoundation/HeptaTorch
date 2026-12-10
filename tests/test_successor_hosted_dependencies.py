#!/usr/bin/env python3
"""Check that the sealed dependency names the module the frozen reader imports."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


def load(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete frozen physical reader identity")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


class SuccessorHostedDependencyTest(unittest.TestCase):
    def test_configuration_names_the_actual_frozen_tail_import(self):
        configuration = load(
            ROOT / "tools/current_runtime/successor_extensions/configure.py",
            "successor_configuration_dependency_controls")
        reader = load(ROOT / configuration.TAIL_READER,
                      "successor_actual_frozen_tail_reader",
                      configuration.TAIL_READER_SHA256)
        actual = Path(reader.lib.__file__).resolve(strict=True)
        declared = ROOT / configuration.TAIL_REPLAY
        self.assertEqual(declared, actual)
        self.assertTrue(declared.is_file())
        self.assertEqual(configuration.TAIL_REPLAY_SHA256, reader.REPLAY)
        self.assertEqual(hashlib.sha256(actual.read_bytes()).hexdigest(),
                         configuration.TAIL_REPLAY_SHA256)


if __name__ == "__main__":
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError("hosted dependency controls require CPython3.12")
    unittest.main(verbosity=2)
