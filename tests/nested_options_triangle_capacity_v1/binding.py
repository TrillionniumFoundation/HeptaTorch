#!/usr/bin/env python3
"""Bind every original artifact/process predicate of the full capacity2366 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_triangle_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "d3a52cf42ef604eec4395210b5b28af544b5414808ce89a02c50c71b19551759"
_spec = _util.spec_from_file_location("capacity_whole_previous2366_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "fdd9a6ae52dc79272c1fdba3c2a63e3071dace338ce3ffa5a30d1c00976589f8"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "nestedtriangle_2366",
        "nestedtrianglecapacity_2366",
        2
    ],
    [
        "hianestedtriangle",
        "hianestedtrianglecapacity",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY",
        "PASS_NESTED_TRIANGLE_CAPACITY_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_v1/derive.py",
        "tools/current_runtime/nested_options_triangle_capacity_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_v1/compose.py",
        "tools/current_runtime/nested_options_triangle_capacity_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-triangle.cold-pair.v1",
        "heptatorch.nested-options-triangle-capacity.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_COLD_PAIR",
        "PASS_COMPLETE_NESTED_TRIANGLE_CAPACITY_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_triangle_v1/binding.py\",\n                dict(sha256=\"d3a52cf42ef604eec4395210b5b28af544b5414808ce89a02c50c71b19551759\"))\n",
        1
    ],
    [
        "        triangle_binding_derivation=BINDING_DERIVATION,\n",
        "        triangle_binding_derivation=TRIANGLE_BINDING_DERIVATION,\n        capacity_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit complete nested triangular2366 source/cold profile\"",
        "\"explicit complete capacity2366 source/cold profile\"",
        1
    ],
    [
        "candidate[\"schema\"] == \"heptatorch.nested-options-triangle.cold-build.v1\"",
        "candidate[\"schema\"] == \"heptatorch.nested-options-triangle-capacity.cold-build.v1\"",
        1
    ],
    [
        "         and candidate[\"original_forward4944_same_image_regression_required\"] is True,\n",
        "         and candidate[\"original_forward4944_same_image_regression_required\"] is True\n         and candidate[\"native_capacity_changed_functions\"] == 1\n         and candidate[\"native_capacity_added_functions\"] == 0\n         and candidate[\"exact_capacity_parent_source_sha256\"] == \"23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7\"\n         and candidate[\"original20MiB_resource_limit_retained\"] is True\n         and candidate[\"original_failed_run_requalified\"] is False,\n",
        1
    ]
]
_derived, _positions = _original_bytes, []
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert type(_count) is int and _count > 0 and _a != _b and _derived.count(_a) == _count
    _cursor = 0
    for _ in range(_count):
        _position = _derived.index(_a, _cursor)
        _derived = _derived[:_position] + _b + _derived[_position + len(_a):]
        _positions.append((_position, _a, _b))
        _cursor = _position + len(_b)
_inverse = _derived
for _position, _before, _after in reversed(_positions):
    assert _inverse[_position:_position + len(_after)] == _after
    _inverse = _inverse[:_position] + _before + _inverse[_position + len(_after):]
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "89f2d181bff6e060f20fbb4115c666cd5abee61192eb4b4b61315c593b23d56b"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":capacity2366-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
