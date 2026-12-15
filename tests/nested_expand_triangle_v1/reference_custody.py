#!/usr/bin/env python3
"""Execute the complete frozen reference_custody.py predecessor through its explicit2405 source inverse."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_path = _Path(__file__).resolve().with_name("derive.py")
_raw = _path.read_bytes()
assert _hashlib.sha256(_raw).hexdigest() == "d7c223236743e19f548f25bc077e66c08ac019938cded43ecbc2b55ffb7e8de8"
_spec = _util.spec_from_file_location("triangle2405_whole_reference_custody_deriver", _path)
_deriver = _util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), _deriver.__dict__)
_source, ORIGINAL_SOURCE_DERIVATION = _deriver.derive("reference_custody.py")
assert _path.read_bytes() == _raw
exec(compile(_source, str(_Path(__file__).resolve().with_name("derived-reference_custody.py")), "exec",
             dont_inherit=True, optimize=0), globals())
