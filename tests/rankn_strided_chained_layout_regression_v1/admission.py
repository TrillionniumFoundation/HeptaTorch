"""Complete original direct-view admission with the exact2436 source/image binding."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE_ADMISSION=HERE.parent/"rankn_strided_chained_autograd_regression_v1/admission.py"
BASE_ADMISSION_SHA="593d9fd16ca180559938e086e461c5afccc6e3e02ac5ac361db707f7ea5c60f1"
ADMISSION_SPEC=HERE/"admission-edits.json"
_original=BASE_ADMISSION.read_bytes();_specraw=ADMISSION_SPEC.read_bytes();_spec=json.loads(_specraw)
if hashlib.sha256(_original).hexdigest()!=BASE_ADMISSION_SHA or _spec["original_sha256"]!=BASE_ADMISSION_SHA:
    raise ValueError("entire original shared numerical-regression admission")
_source=_original
for _edit in _spec["edits"]:
    _before,_after=_edit["before"].encode(),_edit["after"].encode()
    if _source.count(_before)!=_edit["count"] or _after in _source:
        raise ValueError("whole counted admission specialization")
    _source=_source.replace(_before,_after)
_inverse=_source
for _edit in reversed(_spec["edits"]):
    _before,_after=_edit["before"].encode(),_edit["after"].encode()
    if _inverse.count(_after)!=_edit["count"]:
        raise ValueError("whole admission inverse cardinality")
    _inverse=_inverse.replace(_after,_before)
if _inverse!=_original or BASE_ADMISSION.read_bytes()!=_original or ADMISSION_SPEC.read_bytes()!=_specraw:
    raise ValueError("complete original admission restored and stable")
ADMISSION_DERIVATION=dict(original=dict(bytes=len(_original),sha256=BASE_ADMISSION_SHA),
    specification=dict(bytes=len(_specraw),sha256=hashlib.sha256(_specraw).hexdigest()),
    derived=dict(bytes=len(_source),sha256=hashlib.sha256(_source).hexdigest()),
    complete_original_inverse=True,numerical_predicates_changed=False)
_scope={"__name__":"layout2436_complete_original_shared_admission","__file__":str(HERE/"admission.py"),
    "BASE_ADMISSION":BASE_ADMISSION,"ADMISSION_SPEC":ADMISSION_SPEC,"ADMISSION_DERIVATION":ADMISSION_DERIVATION}
exec(compile(_source,str(HERE/"derived-admission.py"),"exec"),_scope)
for _key,_value in _scope.items():
    if not _key.startswith("__"):
        globals()[_key]=_value
