#!/usr/bin/env python3
"""Execute or fully replay every complete F64 clone-chain case and Owner predicate."""
import hashlib as _hashlib
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
_ORIGINAL = _ROOT/"tests/f64_clone_autograd_smoke_v1/run.py"
_ORIGINAL_SHA = "0ff7820f230d4141099690a94a90418e4aa156b451c141bff19c70335852af73"
_raw = _ORIGINAL.read_bytes()
if _hashlib.sha256(_raw).hexdigest()!=_ORIGINAL_SHA:
    raise ValueError("entire fixed original native/replay driver")
_source = _raw.decode()
_edits = [
    ('"""Run or fully replay the two-case native F64 clone diagnostic, retaining every failure."""',
     '"""Run or fully replay all twelve native F64 clone-chain cases, retaining every failure."""',1),
    ("PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS","PASS_TWELVE_NATIVE_F64_CLONE_CHAIN_DIAGNOSTICS",3),
    ('expected["cases"]==expected["sessions"]==2','expected["cases"]==expected["sessions"]==12',1),
    ("len(results)==len(finished)==2","len(results)==len(finished)==12",1),
    ("both actual diagnostic sessions completed","all twelve actual diagnostic sessions completed",1),
    ("heptatorch.f64-clone-smoke.","heptatorch.f64-clone-chain.",1),
    ("cases=2,sessions=","cases=12,sessions=",1),
    ("actual_backward_calls=0 if failures else 6,prefix_rollbacks=0 if failures else 16,",
     "actual_backward_calls=0 if failures else 36,prefix_rollbacks=0 if failures else 134,",1),
    ("first_clone_forward_graph_metadata_observed=True",
     "all_clone_chain_forward_graph_metadata_observed=True",1),
]
for _a,_b,_count in _edits:
    if _source.count(_a)!=_count or _b in _source:
        raise ValueError("one complete all-population driver specialization: "+_a)
    _source=_source.replace(_a,_b)
_inverse=_source
for _a,_b,_count in reversed(_edits):
    if _inverse.count(_b)!=_count:raise ValueError("complete native/pure driver inverse cardinality")
    _inverse=_inverse.replace(_b,_a)
if _inverse.encode()!=_raw or _ORIGINAL.read_bytes()!=_raw:
    raise ValueError("every original complete native/replay driver byte restored")
DRIVER_DERIVATION=dict(original_sha256=_ORIGINAL_SHA,
    effective_sha256=_hashlib.sha256(_source.encode()).hexdigest(),
    complete_original_file_inverse=True,
    all_original_source_custody_transport_cold_reference_and_replay_equality_predicates_preserved=True,
    all_twelve_cases_required_without_selection=True,
    edits=[dict(before=a,after=b,occurrences=n) for a,b,n in _edits])
_scope=dict(__name__="f64_clone_chain_complete_original_driver",__file__=str(_Path(__file__).resolve()))
exec(compile(_source,str(_ORIGINAL)+":clone-chain-population","exec",dont_inherit=True,optimize=0),_scope)
main=_scope["main"]
if __name__=="__main__":
    raise SystemExit(main())
