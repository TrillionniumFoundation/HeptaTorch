#!/usr/bin/env python3
"""Bind every original source, artifact and process of the complete2360 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_logical_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "05d74b99875a852e2a78486fbd3e7ffbc46529a870ebaad52826ef570c8ef80d"
_spec = _util.spec_from_file_location("int32_whole_previous_logical_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "5ad76937221c3e0008fdeb3343a8df3f0b21d16137df80a5e1eada19cc65f8d8"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "2345",
        "2360",
        10
    ],
    [
        "nestedlogical2360",
        "nestedint32_2360",
        2
    ],
    [
        "hianestedlogical",
        "hianestedint32",
        2
    ],
    [
        "PASS_NESTED_OPTIONS_LOGICAL_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_INT32_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_logical_v1/derive.py",
        "tools/current_runtime/nested_options_int32_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_logical_v1/compose.py",
        "tools/current_runtime/nested_options_int32_v1/compose.py",
        1
    ],
    [
        "(\"parent\", \"parent_admission\", \"options\", \"logical\", \"logical_admission\", \"axes\", \"axes_admission\")",
        "(\"parent\", \"parent_admission\", \"captured\", \"owned\", \"triangle_base\", \"triangle_base_admission\", \"indices\", \"indices_admission\", \"donor\", \"donor_admission\", \"triangle\", \"triangle_admission\")",
        1
    ],
    [
        "heptatorch.nested-options-logical.cold-pair.v1",
        "heptatorch.nested-options-int32.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_LOGICAL_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_logical_v1/binding.py\",\n                dict(sha256=\"05d74b99875a852e2a78486fbd3e7ffbc46529a870ebaad52826ef570c8ef80d\"))\n",
        1
    ],
    [
        "        logical_binding_derivation=BINDING_DERIVATION,\n",
        "        logical_binding_derivation=LOGICAL_BINDING_DERIVATION,\n        int32_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "\"explicit corrected dual2360 regression profile\"",
        "\"explicit nested Int32-2360 source/cold profile\"",
        1
    ],
    [
        "         and candidate[\"all_inputs_unchanged\"] and candidate[\"old_native_qualification_transferred\"] is False,\n",
        "         and candidate[\"all_inputs_unchanged\"] and candidate[\"old_native_qualification_transferred\"] is False\n         and candidate[\"repository_source_constructor_files_modified\"] is False\n         and candidate[\"inherited_factory_paths_extended\"] is True\n         and candidate[\"native_dataflow_functions_changed\"] == 4\n         and candidate[\"native_dataflow_literal_edits\"] == 5\n         and candidate[\"native_fill_changed_functions\"] == 1\n         and candidate[\"native_fill_private_functions\"] == 3\n         and candidate[\"original_six_dtype_full_same_image_regressions_required\"] is True\n         and \"source_constructor_mutation\" not in candidate,\n",
        1
    ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _derived.count(_a) == _count
    _derived = _derived.replace(_a, _b)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert _inverse.count(_b) == _count
    _inverse = _inverse.replace(_b, _a)
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "145028f2b77c1d7287f1c801b786d0276c4ca4092ccd7f8a3b6a30b300b20692"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-2360-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
