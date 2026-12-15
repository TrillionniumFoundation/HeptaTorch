#!/usr/bin/env python3
"""Whole original88 predicates; extend only the frozen producer-file inventory."""
import hashlib,types
from pathlib import Path
import support as _support
_HERE=Path(__file__).resolve().parent
_PATH=_HERE/"frozen/execution_support_v2.py";_ORIGINAL=_PATH.read_bytes()
_support.need(hashlib.sha256(_ORIGINAL).hexdigest()=="0afa747da3922c10290e77f23eb9926bb0614935476001d21b571a6eb9594138","entire frozen88 action/custody source")
_BEFORE='"frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py")'
_AFTER='"frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py","frozen/build_binding_v2.py","frozen/execution_support_v2.py","frozen/original2230_build_binding.py","frozen/original2230_execution_adapter.py","frozen/original2230_execution_support.py","add_binding/build_binding.py","add_binding/artifact_adapter.py","add_binding/frozen/build_binding_v2.py","add_binding/frozen/build_binding_v3.py","add_binding/frozen/artifact_adapter2230.py","add_binding/frozen/artifact_reader.py","add_binding/frozen/build_binding2280.py")'
_support.need(_ORIGINAL.count(_BEFORE.encode())==1,"one entire original producer tuple")
_DERIVED=_ORIGINAL.replace(_BEFORE.encode(),_AFTER.encode(),1)
_support.need(_DERIVED.count(_AFTER.encode())==1 and _DERIVED.replace(_AFTER.encode(),_BEFORE.encode(),1)==_ORIGINAL,"complete original88 action/census source inverse")
DERIVATION=dict(schema="heptatorch.cross-family-terminal-add.inherited88-producer-adapter.v1",
    original_sha256=hashlib.sha256(_ORIGINAL).hexdigest(),derived_sha256=hashlib.sha256(_DERIVED).hexdigest(),
    whole_original_source_inverse=True,only_producer_census_extended=True,
    all_original88_numerical_owner_release_rollback_and_500_backward_denominators_unchanged=True)
_module=types.ModuleType("inherited88_original_execution_support");_module.__file__=str(_PATH)
exec(compile(_DERIVED,str(_PATH)+":full-Add-build-custody","exec",dont_inherit=True,optimize=0),_module.__dict__)
for _name,_value in _module.__dict__.items():
 if not _name.startswith("__"):globals()[_name]=_value
