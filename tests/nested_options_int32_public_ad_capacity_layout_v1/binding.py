#!/usr/bin/env python3
"""Bind all2413 native artifacts using the entire capacity2409 reader and both exact source parents."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_capacity_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050"
_spec = _util.spec_from_file_location("layout2413_whole_capacity2409_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "b4395693c35c474dcda1b01804e7016ff82698cab263a08ad2cabf696001a86b"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
TRIANGLE_AD_BINDING_DERIVATION = _previous.TRIANGLE_AD_BINDING_DERIVATION
BINARY_TRIANGLE_AD_BINDING_DERIVATION = _previous.BINARY_TRIANGLE_AD_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
INT32_TRIANGLE_BINDING_DERIVATION = _previous.INT32_TRIANGLE_BINDING_DERIVATION
INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION = _previous.INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION
INT32_EXPAND_BINDING_DERIVATION = _previous.INT32_EXPAND_BINDING_DERIVATION
INT32_PUBLIC_AD_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_BINDING_DERIVATION
INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "nestedint32publicadcapacity_2409",
    "nestedint32publicadcapacitylayout_2413",
    2
  ],
  [
    "hianestedint32publicadcapacity",
    "hianestedint32publicadcapacitylayout",
    2
  ],
  [
    "{\"functions\": 2409, \"prefix\": \"hianestedint32publicadcapacitylayout\"}",
    "{\"functions\": 2413, \"prefix\": \"hianestedint32publicadcapacitylayout\"}",
    1
  ],
  [
    "candidate[\"functions\"] == 2409",
    "candidate[\"functions\"] == 2413",
    1
  ],
  [
    "profile=\"nestedint32publicadcapacitylayout_2413\", functions=2409",
    "profile=\"nestedint32publicadcapacitylayout_2413\", functions=2413",
    1
  ],
  [
    "gate.check(first, second, 2409,",
    "gate.check(first, second, 2413,",
    1
  ],
  [
    "gate.bind(build, 2409,",
    "gate.bind(build, 2413,",
    1
  ],
  [
    "gate.bind(first, 2409,",
    "gate.bind(first, 2413,",
    1
  ],
  [
    "PASS_COMPLETE2409_CAPACITY_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2413_CAPACITY_LAYOUT_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/derive.py",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/compose.py",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-capacity.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-capacity-layout.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2409_CAPACITY_COLD_PAIR",
    "PASS_COMPLETE2413_CAPACITY_LAYOUT_COLD_PAIR",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_capacity_v1/binding.py\",\n                dict(sha256=\"fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050\"))\n",
    1
  ],
  [
    "        int32_public_ad_capacity_binding_derivation=BINDING_DERIVATION,\n",
    "        int32_public_ad_capacity_binding_derivation=INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION,\n        int32_public_ad_capacity_layout_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "\"explicit complete capacity2409 Int32 retained views, reduction, triangle, binary and F32 public AD source/cold profile\"",
    "\"explicit complete2413 capacity, private empty binary layout, true Int32 views and F32 public AD source/cold profile\"",
    1
  ],
  [
    "\"complete independently built2409 candidate\"",
    "\"complete independently built2413 candidate\"",
    1
  ],
  [
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-capacity.cold-build.v1\"\n",
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-capacity-layout.cold-build.v1\"\n         and candidate[\"native_private_binary_layout_functions\"] == 4\n         and candidate[\"native_private_binary_layout_changed_functions\"] == 1\n         and candidate[\"private_binary_layout_tensor_callee_edits\"] == 1\n         and candidate[\"unchanged_capacity2409_parent_functions\"] == 2408\n         and candidate[\"complete_capacity2409_and_empty2379_and_common2375_sources_reconstructed\"] is True\n         and candidate[\"complete_capacity2409_parent_source_sha256\"] ==\n             \"fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169\"\n         and candidate[\"complete_original_capacity_planner_and_Owner10_19_unchanged\"] is True\n         and candidate[\"original_I64_F32_layout_and_whole_nonempty_suffix_unchanged\"] is True\n         and candidate[\"empty_C_extension_source_present\"] is True\n         and candidate[\"full_binary_contract\"] ==\n             \"HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS\"\n         and candidate[\"all_original_binary_boundary_resource_and_capacity2409_same_image_gates_required\"] is True\n         and candidate[\"original2379_or_capacity2409_numerical_qualification_transferred\"] is False\n",
    1
  ],
  [
    "    need(composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"the complete2409 source/admission containing both full Int32 and F32 original inputs\")\n",
    "    need(composer.ARGUMENTS == (\"parent\", \"parent_admission\", \"layout_parent\", \"layout_admission\"),\n         \"all four complete capacity2409 and binary2379 source/admission inputs\")\n",
    1
  ],
  [
    "\"int32trianglereduction2400\", \"int32expand2405\", \"f32publicad2388\", \"int32publicad2409\"} <= set(candidate[\"processes\"]),",
    "\"int32trianglereduction2400\", \"int32expand2405\", \"f32publicad2388\", \"int32publicad2409\",\n          \"capacity2409\", \"binarylayout2378\", \"binaryempty2379\"} <= set(candidate[\"processes\"]),",
    1
  ],
  [
    "    reconstructed, inverse = composer.compose(*(Path(arguments[name]) for name in composer.ARGUMENTS))\n",
    "    reconstructed, inverse = composer.compose(*(Path(arguments[name]) for name in composer.ARGUMENTS))\n    capacity_admission = admission[\"complete_capacity_parent_admission\"]\n    layout_admission = admission[\"complete_layout_donor_admission\"]\n    need(admission[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-capacity-layout.source.v1\"\n         and admission[\"status\"] == \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\"\n         and admission[\"functions\"] == 2413 and admission[\"prefix\"] == candidate[\"prefix\"]\n         and admission[\"parent_functions\"] == 2409 and admission[\"donor_functions\"] == 2379\n         and admission[\"common_functions\"] == 2375\n         and admission[\"parent\"][\"sha256\"] ==\n             \"fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169\"\n         and admission[\"common\"][\"sha256\"] ==\n             \"6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd\"\n         and admission[\"complete_parent_inverse\"]\n         and admission[\"complete_donor2379_and_original2378_and2375_inverses\"]\n         and admission[\"complete_both_parent_sources_and_all_ancestor_admissions_reexecuted\"]\n         and admission[\"complete_common2375_source_bytes_equal\"]\n         and admission[\"complete_current_parent_SHA_fixed\"]\n         and admission[\"added_functions\"] == list(composer.ADDED)\n         and admission[\"changed_parent_functions\"] == [\"rankn_int32_binary_tensor\"]\n         and admission[\"unchanged_parent_functions\"] == 2408\n         and admission[\"exact_tensor_callee_edits\"] == 1\n         and admission[\"complete_original_capacity_body_unchanged\"]\n         and admission[\"original20MiB_resource_limit_retained\"]\n         and admission[\"original_allocation_deallocation_clone_and_Owner_transaction_bodies_unchanged\"]\n         and admission[\"original_current_dispatch_graph_true225_root_Storage_Version_and_release_bodies_unchanged\"]\n         and admission[\"no_session_family_selector\"]\n         and admission[\"full_binary_contract\"] ==\n             \"HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS\"\n         and layout_admission[\"complete_parent_inverse\"]\n         and layout_admission[\"entire_original2378_and_all_ancestor_admissions_reexecuted\"]\n         and not admission[\"old_image_evidence_transferred\"] and not admission[\"runtime_qualified\"],\n         \"every complete donor/layout/capacity inverse, closure and actual Owner contract\")\n",
    1
  ],
  [
    "         and admission[\"complete_original2409_source_reconstructed\"]\n         and admission[\"complete_original2409_admission_reexecuted\"]\n         and admission[\"complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted\"]\n         and admission[\"changed_parent_functions\"] == [\"storage_capacity\"]\n         and admission[\"added_functions\"] == []\n         and admission[\"unchanged_parent_functions\"] == 2408\n         and admission[\"original_capacity_patch_bytes_unchanged\"]\n         and admission[\"original_resource_limit_bytes\"] == 20 << 20\n         and admission[\"original_resource_comparison_unchanged\"]\n         and not admission[\"original2366_capacity_numerical_qualification_transferred\"],\n",
    "         and capacity_admission[\"complete_original2409_source_reconstructed\"]\n         and capacity_admission[\"complete_original2409_admission_reexecuted\"]\n         and capacity_admission[\"complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted\"]\n         and capacity_admission[\"changed_parent_functions\"] == [\"storage_capacity\"]\n         and capacity_admission[\"added_functions\"] == []\n         and capacity_admission[\"unchanged_parent_functions\"] == 2408\n         and capacity_admission[\"original_capacity_patch_bytes_unchanged\"]\n         and capacity_admission[\"original_resource_limit_bytes\"] == 20 << 20\n         and capacity_admission[\"original_resource_comparison_unchanged\"]\n         and not capacity_admission[\"original2366_capacity_numerical_qualification_transferred\"],\n",
    1
  ]
]
_derived = _original_bytes
_positions = []
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert type(_count) is int and _count > 0 and _a != _b and _derived.count(_a) == _count
    _cursor = 0
    for _ in range(_count):
        _at = _derived.index(_a, _cursor)
        _derived = _derived[:_at] + _b + _derived[_at+len(_a):]
        _positions.append((_at, _a, _b))
        _cursor = _at + len(_b)
_inverse = _derived
for _at, _a, _b in reversed(_positions):
    assert _inverse[_at:_at+len(_b)] == _b
    _inverse = _inverse[:_at] + _a + _inverse[_at+len(_b):]
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "1c4bdf3ba6b3799e361026dc622d831dec58c8ee42c6dfe58ee88ece3ebf77a2"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original_capacity2409_and_all_ancestor_admissions_reexecuted=True,
    complete_original2379_2378_and_fixed2375_inverses_required=True,
    complete_original_capacity_planner_and_all2408_other_receiving_bodies_unchanged_required=True,
    complete_Owner10_19_and_all_dependency_bodies_preserved_required=True,
    complete_JSON_ABI_admission_equal_without_omitting_fields=True,
    original20MiB_and_all_binary_and_capacity_populations_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-capacity-layout2413-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
