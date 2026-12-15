#!/usr/bin/env python3
"""Select the unchanged complete2371 source, both cold builds and original artifact reader."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
READER_PATH = ROOT / "tests/nested_options_int32_unary_v1/binding.py"
READER_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"
_reader_bytes = READER_PATH.read_bytes()
assert hashlib.sha256(_reader_bytes).hexdigest() == READER_SHA
_spec = importlib.util.spec_from_file_location("qualification2371_complete_original_cold_binding", READER_PATH)
_reader = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_reader)
assert _reader.PROFILES == {"nestedint32unary_2371": {"functions": 2371, "prefix": "hianestedint32unary"}}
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
