#!/usr/bin/env python3
"""Select the unchanged complete2360 source, both cold builds and original artifact reader."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
READER_PATH = ROOT / "tests/nested_options_int32_v1/binding.py"
READER_SHA = "a6abaddeb4b238ffcbf0982007cbd05b3e93c4e74c4f706e601d9039c0953214"
_reader_bytes = READER_PATH.read_bytes()
assert hashlib.sha256(_reader_bytes).hexdigest() == READER_SHA
_spec = importlib.util.spec_from_file_location("qualification2360_complete_original_cold_binding", READER_PATH)
_reader = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_reader)
assert _reader.PROFILES == {"nestedint32_2360": {"functions": 2360, "prefix": "hianestedint32"}}
need = _reader.need
read = _reader.read
identity = _reader.identity
WRAPPER_PROOFS = _reader.WRAPPER_PROOFS
Inputs = _reader.Inputs
admit_application = _reader.admit_application
bind_build = _reader.bind_build
PROFILES = _reader.PROFILES
BINDING_DERIVATION = _reader.BINDING_DERIVATION
_derived = _reader._derived
assert READER_PATH.read_bytes() == _reader_bytes

if __name__ == "__main__":
    _reader.main()
    assert READER_PATH.read_bytes() == _reader_bytes
