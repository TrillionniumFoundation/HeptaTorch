#!/usr/bin/env python3
"""Bind all original source, artifact and process predicates of the complete Int32 unary2371 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_triangle_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "d3a52cf42ef604eec4395210b5b28af544b5414808ce89a02c50c71b19551759"
_spec = _util.spec_from_file_location("unary_whole_previous_triangle_binding", _previous_path)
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
        "2366",
        "2371",
        10
    ],
    [
        "nestedtriangle_2371",
        "nestedint32unary_2371",
        2
    ],
    [
        "hianestedtriangle",
        "hianestedint32unary",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_INT32_UNARY_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_v1/derive.py",
        "tools/current_runtime/nested_options_int32_unary_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_v1/compose.py",
        "tools/current_runtime/nested_options_int32_unary_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-triangle.cold-pair.v1",
        "heptatorch.nested-options-int32-unary.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_triangle_v1/binding.py\",\n                dict(sha256=\"d3a52cf42ef604eec4395210b5b28af544b5414808ce89a02c50c71b19551759\"))\n",
        1
    ],
    [
        "        triangle_binding_derivation=BINDING_DERIVATION,\n",
        "        triangle_binding_derivation=TRIANGLE_BINDING_DERIVATION,\n        int32_unary_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit complete nested triangular2371 source/cold profile\"",
        "\"explicit complete signed Int32 unary2371 source/cold profile\"",
        1
    ],
    [
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-triangle.cold-build.v1\"\n",
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-unary.cold-build.v1\"\n         and candidate[\"native_unary_imported_functions\"] == 5\n         and candidate[\"native_unary_changed_existing_functions\"] == 1\n         and candidate[\"native_unary_no_gradient_only\"] is True\n         and candidate[\"original_I64_and_Int32_complete_same_image_regressions_required\"] is True\n",
        1
    ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _a != _b and _derived.count(_a) == _count
    _derived = _derived.replace(_a, _b)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert _inverse.count(_b) == _count
    _inverse = _inverse.replace(_b, _a)
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "84f0d581a9fb678bd20d0b29e0f8be866d1046e8867ac438ba4208d6facc7ec4"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-unary-2371-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
