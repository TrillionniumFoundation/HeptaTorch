#!/usr/bin/env python3
"""Bind the full explicit-acquire2440 successor and preserve the entire typed2440 source/artifact reader."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_typed_triangle_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "4c5e72a947353e1aec297dd970e6159228528b79109a4f931aaa0b3f027b32ad"
_spec = _util.spec_from_file_location("acquire2440_whole_original_typed2440_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "d2ac8d1536af40e1678e5edc96583f567f19fe98a9241c2ffa6ded55b85cd41b"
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
INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION
INT32_PUBLIC_AD_CLONE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CLONE_BINDING_DERIVATION
INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "nestedint32publicadtypedtriangle_2440",
    "nestedint32publicadacquire_2440",
    2
  ],
  [
    "\"hianestedint32publicadtypedtriangle\"",
    "\"hianestedint32publicadacquire\"",
    2
  ],
  [
    "PASS_COMPLETE2440_TYPED_TRIANGLE_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-typed-triangle.cold-build.v2",
    "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1",
    1
  ],
  [
    "candidate[\"unchanged_clone2413_functions\"]",
    "candidate[\"intermediate_typed2440_unchanged_clone2413_functions\"]",
    1
  ],
  [
    "candidate[\"complete_original_F32_paths_and_all_previous_public_versions_preserved\"]",
    "candidate[\"intermediate_typed2440_complete_original_F32_paths_and_all_previous_public_versions_preserved\"]",
    1
  ],
  [
    "         and candidate[\"typed2440_numerical_or_actual_Torch_qualification_transferred\"] is False,\n",
    "         and candidate[\"typed2440_numerical_or_actual_Torch_qualification_transferred\"] is False\n         and candidate[\"native_explicit_public_acquire_changed_functions\"] == 1\n         and candidate[\"native_explicit_public_acquire_added_functions\"] == 0\n         and candidate[\"unchanged_original_typed2440_functions\"] == 2439\n         and candidate[\"complete_original_typed2440_source_and_admission_reexecuted\"] is True\n         and candidate[\"complete_original_typed2440_source_inverse_required\"] is True\n         and candidate[\"explicit_public_acquire_opcode\"] == 221\n         and candidate[\"explicit_public_acquire_version\"] == 2\n         and candidate[\"explicit_public_acquire_action\"] == 12\n         and candidate[\"explicit_public_acquire_amount\"] == 1\n         and candidate[\"all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged\"] is True\n         and candidate[\"existing_action11_refusal_and_all_original_version_domains_unchanged\"] is True\n         and candidate[\"complete_typed_version3_outer_and_F32_version2_fallback_preserved\"] is True\n         and candidate[\"original_exact720_public_count3_and_three_releases_required\"] is True\n         and candidate[\"checked_getter_temporary_references_must_not_consume_existing_public_holds\"] is True\n         and candidate[\"full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required\"] is True\n         and candidate[\"original_typed2440_cold_or_numerical_qualification_transferred\"] is False,\n",
    1
  ],
  [
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/derive.py\"",
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py\"",
    1
  ],
  [
    "\"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\"} <= set(candidate[\"processes\"])",
    "\"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\", \"typed2440\"} <= set(candidate[\"processes\"])",
    1
  ],
  [
    "    typed_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py\"\n",
    "    acquire_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py\"\n    need(str(acquire_composer_path) in candidate[\"inputs\"], \"executed complete public-acquire successor constructor\")\n    inputs.read(acquire_composer_path, dict(bytes=20844,\n        sha256=\"e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303\"))\n    inputs.read(acquire_composer_path, candidate[\"inputs\"][str(acquire_composer_path)])\n    acquire_composer = load(acquire_composer_path, \"acquire2440_whole_current_source_replay\")\n    acquire_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    acquire_arguments = acquire_admission[\"arguments\"]\n    need(acquire_composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"both complete final2440 source and its whole original admission\")\n    acquire_reconstructed, acquire_inverse = acquire_composer.compose(\n        *(Path(acquire_arguments[name]) for name in acquire_composer.ARGUMENTS))\n    need(acquire_admission[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-acquire.source.v1\"\n         and acquire_admission[\"status\"] == \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\"\n         and acquire_admission[\"functions\"] == 2440 and acquire_admission[\"parent_functions\"] == 2440\n         and acquire_admission[\"prefix\"] == candidate[\"prefix\"]\n         and acquire_admission[\"complete_original2440_and_every_ancestor_constructor_reexecuted\"]\n         and acquire_admission[\"complete_original2440_admission_equal_without_omitting_fields\"]\n         and acquire_admission[\"complete_parent_inverse\"]\n         and acquire_admission[\"complete_parent_inverse_identity\"] == acquire_admission[\"parent\"]\n         and acquire_admission[\"changed_parent_functions\"] == [\"f32_public_ad_v2_command\"]\n         and acquire_admission[\"added_functions\"] == [] and acquire_admission[\"unchanged_parent_functions\"] == 2439\n         and set(acquire_admission[\"complete_function_inverses\"]) == {\"f32_public_ad_v2_command\"}\n         and len(acquire_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and acquire_admission[\"original_all_getters_and_existing_acquire_and_drop_bodies_unchanged\"]\n         and acquire_admission[\"original_action11_refusal_and_existing_other_domains_unchanged\"]\n         and acquire_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and acquire_admission[\"complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved\"]\n         and acquire_admission[\"direct_noncontiguous_leaf_implementation_still_missing\"]\n         and acquire_admission[\"all_original_resource_limits_and_numerical_populations_required\"]\n         and acquire_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and acquire_admission[\"no_session_family_selector\"]\n         and acquire_admission[\"source_only\"] and not acquire_admission[\"native_built\"]\n         and not acquire_admission[\"native_executed\"] and not acquire_admission[\"actual_Torch_executed\"]\n         and not acquire_admission[\"old_image_evidence_transferred\"] and not acquire_admission[\"runtime_qualified\"],\n         \"entire actual final successor, all original bodies and complete source/Owner/resource obligations\")\n    acquire_patch = acquire_admission[\"complete_public_acquire_source_admission\"]\n    need(acquire_patch[\"schema\"] == \"heptatorch.f32-explicit-public-acquire.source.v1\"\n         and acquire_patch[\"status\"] == \"PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_PARENT_AND_FUNCTION_INVERSES\"\n         and acquire_patch[\"functions\"] == 2440 and acquire_patch[\"parent_functions\"] == 2440\n         and acquire_patch[\"source\"] == acquire_admission[\"source\"]\n         and acquire_patch[\"parent\"] == acquire_admission[\"parent\"]\n         and acquire_patch[\"complete_parent_identity_bound\"] and acquire_patch[\"complete_parent_inverse\"]\n         and acquire_patch[\"complete_parent_inverse_identity\"] == acquire_admission[\"parent\"]\n         and acquire_patch[\"complete_parent_generation_is_receiving_constructor_responsibility\"]\n         and acquire_patch[\"complete_function_inverses\"] == acquire_admission[\"complete_function_inverses\"]\n         and acquire_patch[\"complete_typed_outer_and_F32_fallback\"] ==\n             acquire_admission[\"complete_typed_outer_and_F32_fallback\"]\n         and acquire_patch[\"native_contract\"] == acquire_admission[\"native_contract\"]\n         and acquire_patch[\"native_contract\"][\"opcode\"] == 221 and acquire_patch[\"native_contract\"][\"version\"] == 2\n         and acquire_patch[\"native_contract\"][\"action\"] == 12 and acquire_patch[\"native_contract\"][\"dtype\"] == 0\n         and acquire_patch[\"native_contract\"][\"rank_domain\"] == [2, 3, 4]\n         and acquire_patch[\"native_contract\"][\"additional_owned_references\"] == 1\n         and acquire_patch[\"native_contract\"][\"already_public_Tensor_required\"]\n         and acquire_patch[\"native_contract\"][\"all_other_operand_words_zero\"]\n         and acquire_patch[\"native_contract\"][\"getter91_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"getter217v2_action2_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"getter221v2_action2_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"typed_v1_and_v3_getters_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"old_actions1_to10_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"old_action11_refusal_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"opcode217_action12_still_refused\"]\n         and acquire_patch[\"native_contract\"][\"public_acquire_implementation_reused_unchanged\"]\n         and acquire_patch[\"native_contract\"][\"whole_Owner_clone_and_commit_rollback_unchanged\"]\n         and acquire_patch[\"actual_original_artifact_diagnostic\"] == acquire_admission[\"actual_original_artifact_diagnostic\"]\n         and not acquire_patch[\"native_built\"] and not acquire_patch[\"native_executed\"]\n         and not acquire_patch[\"actual_Torch_executed\"]\n         and not acquire_patch[\"old_numerical_or_resource_qualification_transferred\"]\n         and not acquire_patch[\"runtime_qualified\"],\n         \"exact explicit acquisition contract, unchanged getters and preserved actual failed-artifact provenance\")\n    need(acquire_composer.canonical(acquire_inverse) == acquire_composer.canonical(acquire_admission)\n         and acquire_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(acquire_reconstructed) == acquire_admission[\"source\"]\n         and identity(acquire_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final native source byte and every complete source-admission field independently reexecuted\")\n\n    typed_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py\"\n",
    1
  ],
  [
    "    typed_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n",
    "    typed_admission = inputs.json(application / \"typed2440/source-admission.json\", candidate[\"child_reports\"][\"typed2440\"])\n",
    1
  ],
  [
    "typed_admission[\"functions\"] == 2440 and typed_admission[\"prefix\"] == candidate[\"prefix\"]",
    "typed_admission[\"functions\"] == 2440 and typed_admission[\"prefix\"] == \"hianestedint32publicadtypedtriangle\"",
    1
  ],
  [
    "typed_base_admission[\"functions\"] == 2439 and typed_base_admission[\"prefix\"] == candidate[\"prefix\"]",
    "typed_base_admission[\"functions\"] == 2439 and typed_base_admission[\"prefix\"] == \"hianestedint32publicadtypedtriangle\"",
    1
  ],
  [
    "         and typed_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(typed_reconstructed) == typed_admission[\"source\"]\n         and identity(typed_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and typed_reconstructed == inputs.read(application / \"typed2440/aggregate.hepta\")\n         and identity(typed_reconstructed) == typed_admission[\"source\"]\n         and identity(typed_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"typed2440\"][\"sha256\"]\n         and identity(typed_reconstructed) == acquire_admission[\"parent\"]\n         and acquire_composer.canonical(typed_admission) ==\n             acquire_composer.canonical(acquire_admission[\"complete_original_typed2440_source_admission\"]),\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = typed_reconstructed, typed_inverse, typed_admission\n",
    "    for path, fact in acquire_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = acquire_reconstructed, acquire_inverse, acquire_admission\n",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_typed_triangle_v1/binding.py\",\n                dict(sha256=\"4c5e72a947353e1aec297dd970e6159228528b79109a4f931aaa0b3f027b32ad\"))\n",
    1
  ],
  [
    "        int32_public_ad_typed_triangle_binding_derivation=BINDING_DERIVATION,",
    "        int32_public_ad_typed_triangle_binding_derivation=INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION,\n        int32_public_ad_acquire_binding_derivation=BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2440 typed triangle, clone reserve, all private layouts and all original public AD source/cold profile",
    "explicit complete2440 public acquire, typed triangle, clone reserve and all original public AD source/cold profile",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-typed-triangle.cold-pair.v2",
    "heptatorch.nested-options-int32-public-ad-acquire.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2440_TYPED_TRIANGLE_COLD_PAIR",
    "PASS_COMPLETE2440_PUBLIC_ACQUIRE_COLD_PAIR",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original_typed2440_and_every_ancestor_admission_reexecuted=True,
    complete_original2440_source_inverse_required=True,
    complete_original2440_admission_equal_without_omitting_fields=True,
    intermediate_typed2440_original_F32_body_claims_scoped_without_weakening_predicates=True,
    original_getters_and_existing_acquire_and_drop_bodies_unchanged_required=True,
    original_exact720_count3_and_three_release_populations_required=True,
    all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained=True,
    all_original_resource_limits_and_numerical_populations_required=True,
    original20MiB_and128MiB_limits_unchanged_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-public-acquire2440-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
