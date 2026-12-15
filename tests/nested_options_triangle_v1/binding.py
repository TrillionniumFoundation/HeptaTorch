#!/usr/bin/env python3
"""Bind every original source, artifact and process of the complete triangular2366 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "a6abaddeb4b238ffcbf0982007cbd05b3e93c4e74c4f706e601d9039c0953214"
_spec = _util.spec_from_file_location("triangle_whole_previous_int32_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "145028f2b77c1d7287f1c801b786d0276c4ca4092ccd7f8a3b6a30b300b20692"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "2360",
        "2366",
        10
    ],
    [
        "nestedint32_2366",
        "nestedtriangle_2366",
        2
    ],
    [
        "hianestedint32",
        "hianestedtriangle",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_INT32_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_v1/derive.py",
        "tools/current_runtime/nested_options_triangle_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_v1/compose.py",
        "tools/current_runtime/nested_options_triangle_v1/compose.py",
        1
    ],
    [
        "(\"parent\", \"parent_admission\", \"captured\", \"owned\", \"triangle_base\", \"triangle_base_admission\", \"indices\", \"indices_admission\", \"donor\", \"donor_admission\", \"triangle\", \"triangle_admission\")",
        "(\"parent\", \"parent_admission\")",
        1
    ],
    [
        "heptatorch.nested-options-int32.cold-pair.v1",
        "heptatorch.nested-options-triangle.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_v1/binding.py\",\n                dict(sha256=\"a6abaddeb4b238ffcbf0982007cbd05b3e93c4e74c4f706e601d9039c0953214\"))\n",
        1
    ],
    [
        "        int32_binding_derivation=BINDING_DERIVATION,\n",
        "        int32_binding_derivation=INT32_BINDING_DERIVATION,\n        triangle_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit nested Int32-2366 source/cold profile\"",
        "\"explicit complete nested triangular2366 source/cold profile\"",
        1
    ],
    [
        "         and \"source_constructor_mutation\" not in candidate,\n",
        "         and \"source_constructor_mutation\" not in candidate\n         and candidate[\"schema\"] == \"heptatorch.nested-options-triangle.cold-build.v1\"\n         and candidate[\"native_triangle_imported_functions\"] == 5\n         and candidate[\"native_triangle_router_aliases\"] == 1\n         and candidate[\"native_triangle_changed_existing_functions\"] == 1\n         and candidate[\"native_triangle_no_gradient_only\"] is True\n         and candidate[\"original_forward4944_same_image_regression_required\"] is True,\n",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "fdd9a6ae52dc79272c1fdba3c2a63e3071dace338ce3ffa5a30d1c00976589f8"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-triangle-2366-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
