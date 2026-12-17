#!/usr/bin/env python3
"""Whole original2260 entrypoint with only its strict successor admission updated."""
import hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE_ENTRY=HERE.parent/"rankn_strided_chained_autograd_regression_v1/native.py"
BASE_ENTRY_SHA="be36a17bbd7e98ccfbc8b7a1512ca9097883f02eb80404e08cc0c6d0336a46f2"
_raw=BASE_ENTRY.read_bytes()
if hashlib.sha256(_raw).hexdigest()!=BASE_ENTRY_SHA:
    raise ValueError("whole original2260 regression entrypoint")
_before=b'ADMISSION_SHA="593d9fd16ca180559938e086e461c5afccc6e3e02ac5ac361db707f7ea5c60f1"'
_after=b'ADMISSION_SHA="d8f9a2a0a078958b126b856a49bdc48e51be00d1e0c92c0cf1277065f6555cd7"'
if _raw.count(_before)!=1 or _after in _raw:
    raise ValueError("one exact new strict admission identity")
_source=_raw.replace(_before,_after)
if _source.count(_after)!=1 or _source.replace(_after,_before)!=_raw or BASE_ENTRY.read_bytes()!=_raw:
    raise ValueError("entire previous entrypoint recovered unchanged")
LEGACY_ENTRYPOINT_DERIVATION=dict(original_sha256=BASE_ENTRY_SHA,
    derived_sha256=hashlib.sha256(_source).hexdigest(),before=_before.decode(),after=_after.decode(),
    complete_original_inverse=True,numerical_and_owner_functions_unchanged=True)
_scope={"__name__":"layout2436_unchanged_direct_view_regressions","__file__":str(HERE/"native.py")}
exec(compile(_source,str(HERE/"derived-native.py"),"exec"),_scope)
for _key,_value in _scope.items():
    if not _key.startswith("__"):
        globals()[_key]=_value
if __name__=="__main__":
    main()
