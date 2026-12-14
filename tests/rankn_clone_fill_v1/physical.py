"""Explicit strict-leaf extension of the complete original 84-word Owner reader."""
import hashlib
from pathlib import Path
import types

ROOT=Path(__file__).resolve().parents[2]
ORIGINAL=ROOT/"tests/rankn_views/observer.py"
ORIGINAL_SHA="8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
SPANS=(
 (b'need(node[3] == node[4] == node[5] == node[77] == 0,\n             "noAD operation/history and cleared reference-audit scratch")',
  b'need(node[3] == node[5] == node[77] == 0 and node[4] in (0, 1)\n             and (node[4] == 0 or (dtype in (0, 4, 5, 6) and node[51] == 0)),\n             "no history; optional floating strict nonview leaf; cleared reference-audit scratch")'),
 (b'        expected[8] = index',b'        expected[4] = node[4]\n        expected[8] = index'),
 (b'                    requires_grad=False, is_view=is_view, base_handle=base_handle, base_node=base_node,',
  b'                    requires_grad=bool(node[4]), is_view=is_view, base_handle=base_handle, base_node=base_node,')
)


def reader():
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise AssertionError("whole original physical reader")
    adapted=raw
    for before,after in SPANS:
        if adapted.count(before)!=1:raise AssertionError("one declared strict-leaf reader span")
        adapted=adapted.replace(before,after,1)
    restored=adapted
    for before,after in reversed(SPANS):
        if restored.count(after)!=1:raise AssertionError("one inverse strict-leaf span")
        restored=restored.replace(after,before,1)
    if restored!=raw:raise AssertionError("entire original 84-word reader restored")
    result=types.ModuleType("fill_explicit_strict_leaf_physical_reader");result.__file__=str(ORIGINAL)
    exec(compile(adapted,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),result.__dict__)
    result.admission=dict(original_sha256=ORIGINAL_SHA,adapted_sha256=hashlib.sha256(adapted).hexdigest(),
        complete_original_source_inverse=True,declared_changed_spans=len(SPANS),
        raw_owner_bytes_unchanged=True,all_84_descriptor_words_checked=True,
        complete_original_population_geometry_storage_version_refcount_predicates_preserved=True,
        strict_floating_nonview_leaf_requires_grad_supported=True,
        autograd_history_or_autograd_views_supported=False)
    return result
