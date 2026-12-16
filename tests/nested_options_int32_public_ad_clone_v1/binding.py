#!/usr/bin/env python3
"""Bind the complete2413 clone-reserve successor with the entire frozen2413 artifact reader."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_capacity_layout_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "ea0d116327312d4ed69d9937d681020fbe93173e5f87cb23663e2346847755ff"
_spec = _util.spec_from_file_location("clone2413_whole_frozen2413_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "1c4bdf3ba6b3799e361026dc622d831dec58c8ee42c6dfe58ee88ece3ebf77a2"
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
INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION
INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "nestedint32publicadcapacitylayout_2413",
    "nestedint32publicadclone_2413",
    2
  ],
  [
    "hianestedint32publicadcapacitylayout",
    "hianestedint32publicadclone",
    2
  ],
  [
    "PASS_COMPLETE2413_CAPACITY_LAYOUT_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2413_CLONE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-capacity-layout.cold-build.v1\"",
    "candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-clone.cold-build.v1\"",
    1
  ],
  [
    "candidate[\"complete_original_capacity_planner_and_Owner10_19_unchanged\"]",
    "candidate[\"intermediate2413_original_capacity_planner_and_Owner10_19_unchanged\"]",
    1
  ],
  [
    "candidate[\"original_single_capacity_patch_unchanged\"]",
    "candidate[\"original_single_capacity_patch_source_unchanged\"]",
    1
  ],
  [
    "         and candidate[\"original_forward4944_same_image_regression_required\"] is True,\n",
    "         and candidate[\"original_forward4944_same_image_regression_required\"] is True\n         and candidate[\"native_clone_planner_changed_functions\"] == 1\n         and candidate[\"native_clone_planner_added_functions\"] == 0\n         and candidate[\"unchanged_original2413_functions\"] == 2412\n         and candidate[\"complete_original2413_source_and_admission_reexecuted\"] is True\n         and candidate[\"complete_original2413_source_sha256\"] ==\n             \"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\"\n         and candidate[\"complete_unchanged_Owner_definitions\"] == 10\n         and candidate[\"complete_unchanged_Owner_imports\"] == 19\n         and candidate[\"pool_growth_initial_max\"] == 131072\n         and candidate[\"pool_growth_after_initial_ratio\"] == [3, 2]\n         and candidate[\"pool_growth_alignment\"] == 16\n         and candidate[\"pool_maximum_bytes\"] == 1073741824\n         and candidate[\"original20MiB_and128MiB_resource_limits_retained\"] is True\n         and candidate[\"original_allocation_clone_migrate_release_ABI_and_bodies_unchanged\"] is True\n         and candidate[\"original4944_and906_and_both12_resource_gates_required\"] is True\n         and candidate[\"original2413_numerical_qualification_transferred\"] is False,\n",
    1
  ],
  [
    "\"tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/derive.py\"",
    "\"tools/current_runtime/nested_options_int32_public_ad_clone_v1/derive.py\"",
    1
  ],
  [
    "          \"capacity2409\", \"binarylayout2378\", \"binaryempty2379\"} <= set(candidate[\"processes\"]),",
    "          \"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\"} <= set(candidate[\"processes\"]),",
    1
  ],
  [
    "    composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/compose.py\"\n",
    "    clone_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_clone_v1/compose.py\"\n    need(str(clone_composer_path) in candidate[\"inputs\"], \"executed bounded pool-reserve composer bound by build\")\n    inputs.read(clone_composer_path, candidate[\"inputs\"][str(clone_composer_path)])\n    clone_composer = load(clone_composer_path, \"clone2413_whole_final_composer_replay\")\n    clone_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    clone_arguments = clone_admission[\"arguments\"]\n    need(clone_composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"both complete frozen2413 source and full admission inputs\")\n    clone_reconstructed, clone_inverse = clone_composer.compose(\n        *(Path(clone_arguments[name]) for name in clone_composer.ARGUMENTS))\n    need(clone_admission[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-clone.source.v1\"\n         and clone_admission[\"status\"] == \"PASS_COMPLETE2413_CLONE_SOURCE_INVERSES\"\n         and clone_admission[\"functions\"] == 2413 and clone_admission[\"prefix\"] == candidate[\"prefix\"]\n         and clone_admission[\"parent_functions\"] == 2413\n         and clone_admission[\"parent\"][\"sha256\"] ==\n             \"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\"\n         and clone_admission[\"complete_original2413_source_and_admission_reexecuted\"]\n         and clone_admission[\"complete_parent_inverse\"]\n         and clone_admission[\"complete_parent_inverse_identity\"] == clone_admission[\"parent\"]\n         and clone_admission[\"changed_parent_functions\"] == [\"storage_capacity\"]\n         and clone_admission[\"added_functions\"] == []\n         and clone_admission[\"unchanged_parent_functions\"] == 2412\n         and clone_admission[\"complete_clone_patch\"][\"complete_receiving_source_inverse\"]\n         and clone_admission[\"complete_clone_static_proof\"][\"complete_function_inverse\"]\n         and clone_admission[\"complete_clone_static_proof\"][\"literal_source_edits\"] == 1\n         and clone_admission[\"complete_clone_static_proof\"][\"arithmetic_source_checks\"][\"complete_scalar_cases\"] == 21561\n         and len(clone_admission[\"complete_clone_static_proof\"][\"all12_preserved_policy_functions\"]) == 12\n         and clone_admission[\"complete_unchanged_capacity_callers\"]\n         and len(clone_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and clone_admission[\"complete_original_alloc_clone_migrate_release_bodies_unchanged\"]\n         and clone_admission[\"original_numerical_VJP_dispatch_true225_Storage_Version_layout_and_release_bodies_unchanged\"]\n         and clone_admission[\"original_initial_pool_and_slot_growth_unchanged\"]\n         and clone_admission[\"original_tail_discount_and1GiB_bound_unchanged\"]\n         and clone_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and clone_admission[\"original_resource_comparisons_unchanged\"]\n         and clone_admission[\"no_session_family_selector\"]\n         and not clone_admission[\"original_failed_runs_requalified\"]\n         and not clone_admission[\"old_image_evidence_transferred\"]\n         and not clone_admission[\"runtime_qualified\"],\n         \"one full planner inverse, all2412 other bodies, complete Owner10/19 and original resource contracts\")\n    need(clone_composer.canonical(clone_inverse) == clone_composer.canonical(clone_admission)\n         and clone_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(clone_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final source byte and the entire final admission independently reexecuted\")\n    composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/compose.py\"\n",
    1
  ],
  [
    "    admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n",
    "    admission = inputs.json(application / \"layout2413/source-admission.json\")\n    need(clone_composer.canonical(admission) ==\n         clone_composer.canonical(clone_admission[\"complete_original2413_source_admission\"]),\n         \"the entire original2413 admission is retained without omitted fields\")\n",
    1
  ],
  [
    "admission[\"functions\"] == 2413 and admission[\"prefix\"] == candidate[\"prefix\"]",
    "admission[\"functions\"] == 2413 and admission[\"prefix\"] == \"hianestedint32publicadcapacitylayout\"",
    1
  ],
  [
    "and reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(reconstructed)[\"sha256\"] == candidate[\"source_sha256\"]",
    "and reconstructed == inputs.read(application / \"layout2413/aggregate.hepta\")\n         and identity(reconstructed)[\"sha256\"] == candidate[\"sources\"][\"layout2413\"][\"sha256\"]\n         and identity(reconstructed) == clone_admission[\"parent\"]",
    1
  ],
  [
    "    for path, fact in admission[\"inputs\"].items():\n        inputs.read(path, fact)\n",
    "    for path, fact in admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    for path, fact in clone_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = clone_reconstructed, clone_inverse, clone_admission\n",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_capacity_layout_v1/binding.py\",\n                dict(sha256=\"ea0d116327312d4ed69d9937d681020fbe93173e5f87cb23663e2346847755ff\"))\n",
    1
  ],
  [
    "int32_public_ad_capacity_layout_binding_derivation=BINDING_DERIVATION,",
    "int32_public_ad_capacity_layout_binding_derivation=INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION,\n        int32_public_ad_clone_binding_derivation=BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2413 capacity, private empty binary layout, true Int32 views and F32 public AD source/cold profile",
    "explicit complete2413 bounded pool reserve, all inherited private layouts, true views and F32 public AD source/cold profile",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-capacity-layout.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-clone.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2413_CAPACITY_LAYOUT_COLD_PAIR",
    "PASS_COMPLETE2413_CLONE_COLD_PAIR",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "546937df56e3381bfd309b3888ae28cdfe01e2f7443e64f58402c86aa0999876"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original2413_and_all_ancestor_admissions_reexecuted=True,
    complete_original2413_parent_admission_and_each_original_predicate_retained=True,
    exact_original2413_source_SHA_required=True,
    complete_single_planner_inverse_and_all2412_other_bodies_unchanged_required=True,
    complete_Owner10_19_and_all_allocation_clone_migrate_release_bodies_preserved_required=True,
    complete_JSON_ABI_admission_equal_without_omitting_fields=True,
    original4944_and906_and_both12_resource_gates_required=True,
    original20MiB_and128MiB_limits_unchanged_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-clone-reserve2413-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
