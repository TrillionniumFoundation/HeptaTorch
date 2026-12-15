#!/usr/bin/env python3
"""Preserve every original88 count; add both exact predecessor reader files."""
import hashlib,types
from pathlib import Path
import support as _support
_HERE=Path(__file__).resolve().parent
_PATH=_HERE/"frozen/execution_support_v2.py"
_ORIGINAL=_PATH.read_bytes()
_support.need(hashlib.sha256(_ORIGINAL).hexdigest()=="0afa747da3922c10290e77f23eb9926bb0614935476001d21b571a6eb9594138","whole frozen88 execution support")
_BEFORE='"frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py")'
_AFTER='"frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py",\n "frozen/build_binding_v2.py","frozen/execution_support_v2.py")'
_support.need(_ORIGINAL.count(_BEFORE.encode())==1,"one complete producer census extension")
_DERIVED=_ORIGINAL.replace(_BEFORE.encode(),_AFTER.encode(),1)
_support.need(_DERIVED.count(_AFTER.encode())==1 and _DERIVED.replace(_AFTER.encode(),_BEFORE.encode(),1)==_ORIGINAL,"whole original execution support inverse")
DERIVATION=dict(schema="heptatorch.cross-depth2230.execution-producer-adapter.v3",original_sha256=hashlib.sha256(_ORIGINAL).hexdigest(),
    derived_sha256=hashlib.sha256(_DERIVED).hexdigest(),complete_original_execution_support_inverse=True,
    declared_changes=1,only_add_two_frozen_build_custody_producers=True,
    all_original88_numerical_owner_release_rollback_and_denominator_predicates_unchanged=True)
_module=types.ModuleType("cross88_original_execution_support");_module.__file__=str(_PATH)
exec(compile(_DERIVED,str(_PATH)+":additional-frozen-readers-v3","exec",dont_inherit=True,optimize=0),_module.__dict__)
for _name,_value in _module.__dict__.items():
    if not _name.startswith("__"):globals()[_name]=_value
