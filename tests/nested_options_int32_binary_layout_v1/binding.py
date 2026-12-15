#!/usr/bin/env python3
"""Bind every original artifact/source/cold predicate of the complete2378 private-layout candidate."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_binary_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "0151c54b6130c3b1668cc1ef11a460fec46ec4424866ab41ba6e2d48ff14d4da"
_spec = _util.spec_from_file_location("layout_whole_previous_binary_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "bc7d2d8f3ed3eb35e37d95f7e21447c49514b57989cbed54d4852ef22d56db52"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
BINARY_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "2375",
        "2378",
        10
    ],
    [
        "nestedint32binary_2378",
        "nestedint32binarylayout_2378",
        2
    ],
    [
        "hianestedint32binary",
        "hianestedint32binarylayout",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_INT32_BINARY_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_INT32_BINARY_LAYOUT_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_binary_v1/derive.py",
        "tools/current_runtime/nested_options_int32_binary_layout_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_binary_v1/compose.py",
        "tools/current_runtime/nested_options_int32_binary_layout_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-int32-binary.cold-pair.v1",
        "heptatorch.nested-options-int32-binary-layout.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_binary_v1/binding.py\",\n                dict(sha256=\"0151c54b6130c3b1668cc1ef11a460fec46ec4424866ab41ba6e2d48ff14d4da\"))\n",
        1
    ],
    [
        "        int32_binary_binding_derivation=BINDING_DERIVATION,\n",
        "        int32_binary_binding_derivation=BINARY_BINDING_DERIVATION,\n        int32_binary_layout_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit complete signed Int32 binary2378 source/cold profile\"",
        "\"explicit complete signed Int32 binary-layout2378 source/cold profile\"",
        1
    ],
    [
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-binary.cold-build.v1\"\n",
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-binary-layout.cold-build.v1\"\n         and candidate[\"native_binary_layout_imported_functions\"] == 3\n         and candidate[\"native_binary_layout_changed_existing_functions\"] == 1\n         and candidate[\"original_current_I64_and_F32_layout_bodies_unchanged\"] is True\n         and candidate[\"existing_C_byte_domain_gap_preserved\"] is True\n         and candidate[\"full_binary_contract\"] == \"HOLD\"\n",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "cafa5a88441b35f03387f44b38556ca20d3bcb80b1b52f27ebb51505696e5252"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-binary-layout-2378-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
