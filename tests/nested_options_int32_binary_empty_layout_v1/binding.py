#!/usr/bin/env python3
"""Bind every original artifact/source/cold predicate of the complete2379 empty-layout candidate."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_binary_layout_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "a545ffe4681806428449c3b3e8c301f1bd601cf2461b59e6a6efcfcc62465ccf"
_spec = _util.spec_from_file_location("empty_layout_whole_previous_layout_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "cafa5a88441b35f03387f44b38556ca20d3bcb80b1b52f27ebb51505696e5252"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
BINARY_BINDING_DERIVATION = _previous.BINARY_BINDING_DERIVATION
LAYOUT_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "2378",
        "2379",
        10
    ],
    [
        "nestedint32binarylayout_2379",
        "nestedint32binaryemptylayout_2379",
        2
    ],
    [
        "hianestedint32binarylayout",
        "hianestedint32binaryemptylayout",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_INT32_BINARY_LAYOUT_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_binary_layout_v1/derive.py",
        "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_binary_layout_v1/compose.py",
        "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-int32-binary-layout.cold-pair.v1",
        "heptatorch.nested-options-int32-binary-empty-layout.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_binary_layout_v1/binding.py\",\n                dict(sha256=\"a545ffe4681806428449c3b3e8c301f1bd601cf2461b59e6a6efcfcc62465ccf\"))\n",
        1
    ],
    [
        "        int32_binary_layout_binding_derivation=BINDING_DERIVATION,\n",
        "        int32_binary_layout_binding_derivation=LAYOUT_BINDING_DERIVATION,\n        int32_binary_empty_layout_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit complete signed Int32 binary-layout2379 source/cold profile\"",
        "\"explicit complete signed Int32 binary-empty-layout2379 source/cold profile\"",
        1
    ],
    [
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-binary-layout.cold-build.v1\"\n         and candidate[\"native_binary_layout_imported_functions\"] == 3\n         and candidate[\"native_binary_layout_changed_existing_functions\"] == 1\n         and candidate[\"original_current_I64_and_F32_layout_bodies_unchanged\"] is True\n         and candidate[\"existing_C_byte_domain_gap_preserved\"] is True\n         and candidate[\"full_binary_contract\"] == \"HOLD\"\n",
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-binary-empty-layout.cold-build.v1\"\n         and candidate[\"native_binary_layout_imported_functions\"] == 3\n         and candidate[\"native_binary_layout_changed_existing_functions\"] == 1\n         and candidate[\"original_current_I64_and_F32_layout_bodies_unchanged\"] is True\n         and candidate[\"existing_C_byte_domain_gap_preserved\"] is False\n         and candidate[\"empty_C_extension_source_present\"] is True\n         and candidate[\"native_binary_empty_layout_imported_functions\"] == 1\n         and candidate[\"native_binary_empty_layout_changed_existing_functions\"] == 1\n         and candidate[\"nonempty_whole_original_suffix_preserved\"] is True\n         and candidate[\"additional_empty_boundary_regressions_required\"] is True\n         and candidate[\"full_binary_contract\"] == \"HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS\"\n",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "aaf41dacfe44df40c32496d37664cf3051078f4438cb5d21944db8efc953845a"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-binary-empty-layout-2379-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
