#!/usr/bin/env python3
"""Execute every original2088 native predicate against the admitted2398 image."""
import hashlib
import importlib.util
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _load(path,name,expected=None):
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("whole new-image admission producer")
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != raw:
        raise ValueError("whole imported producer unchanged")
    return value


_derive = _load(_HERE/"derive.py","strided2398_complete_native_inverse")
admission = _load(_HERE.parent/"rankn_strided_autograd_fix_build_v1/admission.py",
    "strided2398_complete_shared_admission","b5e2720f1a3dc34b599fec700a7422f8189995ffa9aca4e449ad724b372aae45")


def fix_producer_paths():
    return [_HERE/name for name in ("native.py","derive.py","native-edits.json")]


_source, DERIVATION = _derive.derive()
_scope = dict(__name__="strided2398_original_native_predicates",__file__=str(_derive.ORIGINAL),
              admission=admission,fix_producer_paths=fix_producer_paths)
exec(compile(_source,str(_HERE/"derived-native.py"),"exec"),_scope)
for _name,_value in _scope.items():
    if not _name.startswith("__"):
        globals()[_name] = _value


if __name__ == "__main__":
    main()
