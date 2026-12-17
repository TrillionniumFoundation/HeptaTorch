"""Run every original four-case engine/transport predicate with the full2713 binding."""
import hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2712_f64_factory_successor_v1/adapter.py"
ORIGINAL_SHA="caa4893b518c35c44ba517b2696c134521891f8da6a70320b4879d54b9569c84"
def derive():
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("complete original2712 driver adapter")
    spec=importlib.util.spec_from_file_location("layout_frozen_original_driver_adapter",ORIGINAL)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    source,prior=old.derive()
    if ORIGINAL.read_bytes()!=raw:raise ValueError("original adapter changed")
    return source,dict(whole_original_effective_file_unchanged=True,original_wrapper_sha256=ORIGINAL_SHA,
        original_complete_driver_inverse=prior,only_external_complete_binding_is_successor=True)
def load():
    spec=importlib.util.spec_from_file_location("layout_actual2713_binding",HERE/"binding.py")
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    source,proof=derive();value=types.ModuleType("layout_full_original_fourcase_driver")
    value.__file__=str(ROOT/"tests/common2699_f64_factory_successor_v1/run.py")
    value.__dict__["_SUCCESSOR_BINDING"]=b
    exec(compile(source,str(ORIGINAL)+":same-whole-driver","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,proof
