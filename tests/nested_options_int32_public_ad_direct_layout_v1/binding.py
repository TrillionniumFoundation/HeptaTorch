#!/usr/bin/env python3
"""Bind complete2461 and preserve the whole acquire2440 source/artifact reader with explicit historical domain scope."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_acquire_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
_spec = _util.spec_from_file_location("direct_layout2461_whole_original_acquire2440_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359"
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
INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION
INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "\"nestedint32publicadacquire_2440\"",
    "\"nestedint32publicaddirectlayout_2461\"",
    2
  ],
  [
    "PROFILES = {\"nestedint32publicaddirectlayout_2461\": {\"functions\": 2440, \"prefix\": \"hianestedint32publicadacquire\"}}",
    "PROFILES = {\"nestedint32publicaddirectlayout_2461\": {\"functions\": 2461, \"prefix\": \"hianestedint32publicaddirectlayout\"}}",
    1
  ],
  [
    "PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "candidate[\"functions\"] == 2440 and candidate[\"prefix\"] == \"hianestedint32publicadacquire\"",
    "candidate[\"functions\"] == 2461 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayout\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1",
    1
  ],
  [
    "candidate[\"typed_direct_first_gradient_version\"]",
    "candidate[\"original_contiguous_direct_first_gradient_version\"]",
    1
  ],
  [
    "candidate[\"typed_user_view_first_gradient_version\"]",
    "candidate[\"original_contiguous_user_view_first_gradient_version\"]",
    1
  ],
  [
    "candidate[\"direct_noncontiguous_leaf_implementation_still_missing\"]",
    "candidate[\"intermediate_acquire2440_direct_noncontiguous_leaf_implementation_still_missing\"]",
    1
  ],
  [
    "candidate[\"unchanged_original_typed2440_functions\"]",
    "candidate[\"intermediate_acquire2440_unchanged_original_typed2440_functions\"]",
    1
  ],
  [
    "candidate[\"all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged\"]",
    "candidate[\"intermediate_acquire2440_all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged\"]",
    1
  ],
  [
    "candidate[\"full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required\"]",
    "candidate[\"historical_acquire2440_full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required\"]",
    1
  ],
  [
    "         and candidate[\"original_typed2440_cold_or_numerical_qualification_transferred\"] is False,",
    "         and candidate[\"original_typed2440_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"native_direct_layout_changed_functions\"] == 9\n         and candidate[\"native_direct_layout_private_functions\"] == 21\n         and candidate[\"native_direct_layout_authored_helpers\"] == 9\n         and candidate[\"native_direct_layout_complete_parent_clones\"] == 12\n         and candidate[\"unchanged_acquire2440_functions\"] == 2431\n         and candidate[\"complete_acquire2440_source_sha256\"] ==\n             \"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e\"\n         and candidate[\"complete_original_acquire2440_source_and_admission_reexecuted\"] is True\n         and candidate[\"complete_original_acquire2440_source_inverse_required\"] is True\n         and candidate[\"complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"] is True\n         and candidate[\"complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved\"] is True\n         and candidate[\"new_noncontiguous_direct_leaf_source_present\"] is True\n         and candidate[\"new_noncontiguous_public_user_view_source_present\"] is False\n         and candidate[\"current_first_gradient_Version_depends_on_actual_leaf_layout\"] is True\n         and candidate[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"] is True\n         and candidate[\"old_global_gradient_optimizer_parameter_domain_unchanged\"] is True\n         and candidate[\"original_four_nonC_direct_refusals_require_explicit_current_domain_successes\"] is True\n         and candidate[\"original_frozen_refusal_sources_and_history_must_remain_unchanged\"] is True\n         and candidate[\"complete_original_unaffected_populations_and_current_layout_192_reference_required\"] is True\n         and candidate[\"complete_original_resource_limits_and_whole_Owner_rollback_required\"] is True\n         and candidate[\"actual_final_planner_units_required_without_a_fixed_count\"] is True\n         and candidate[\"original_acquire2440_cold_or_numerical_qualification_transferred\"] is False,",
    1
  ],
  [
    "\"complete independently built2440 candidate with every full2439 and original intermediate predicate retained\"",
    "\"complete independently built2461 candidate with all acquire2440 and earlier intermediate predicates retained\"",
    1
  ],
  [
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py\"",
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py\"",
    1
  ],
  [
    "\"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\", \"typed2440\"} <= set(candidate[\"processes\"])",
    "\"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\", \"typed2440\", \"acquire2440\"} <= set(candidate[\"processes\"])",
    1
  ],
  [
    "    acquire_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py\"\n",
    "    direct2461_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py\"\n    need(str(direct2461_composer_path) in candidate[\"inputs\"], \"executed complete direct-layout successor constructor\")\n    inputs.read(direct2461_composer_path, dict(bytes=25437,\n        sha256=\"ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3\"))\n    inputs.read(direct2461_composer_path, candidate[\"inputs\"][str(direct2461_composer_path)])\n    direct2461_composer = load(direct2461_composer_path, \"direct_layout2461_whole_current_source_replay\")\n    direct2461_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    direct2461_arguments = direct2461_admission[\"arguments\"]\n    need(direct2461_composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"whole acquire2440 source and its entire original admission\")\n    direct2461_reconstructed, direct2461_inverse = direct2461_composer.compose(\n        *(Path(direct2461_arguments[name]) for name in direct2461_composer.ARGUMENTS))\n    need(direct2461_admission[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-direct-layout.source.v1\"\n         and direct2461_admission[\"status\"] == \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\"\n         and direct2461_admission[\"functions\"] == 2461 and direct2461_admission[\"parent_functions\"] == 2440\n         and direct2461_admission[\"prefix\"] == candidate[\"prefix\"]\n         and direct2461_admission[\"parent\"][\"sha256\"] ==\n             \"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e\"\n         and direct2461_admission[\"complete_original2440_and_every_ancestor_constructor_reexecuted\"]\n         and direct2461_admission[\"complete_original2440_admission_equal_without_omitting_fields\"]\n         and direct2461_admission[\"complete_parent_inverse\"]\n         and direct2461_admission[\"complete_parent_inverse_identity\"] == direct2461_admission[\"parent\"]\n         and direct2461_admission[\"changed_parent_functions\"] == list(direct2461_composer.CHANGED)\n         and direct2461_admission[\"added_functions\"] == list(direct2461_composer.ADDED)\n         and len(direct2461_composer.CHANGED) == 9 and len(direct2461_composer.ADDED) == 21\n         and direct2461_admission[\"unchanged_parent_functions\"] == 2431\n         and len(direct2461_admission[\"complete_function_inverses\"]) == 9\n         and len(direct2461_admission[\"complete_parent_clones\"]) == 12\n         and len(direct2461_admission[\"complete_original_backward_regions\"]) == 3\n         and len(direct2461_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and len(direct2461_admission[\"complete_Owner_support\"][\"definitions\"]) == 10\n         and direct2461_admission[\"complete_Owner_support\"][\"whole_transaction_unit_unchanged\"]\n         and direct2461_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and direct2461_admission[\"complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"]\n         and direct2461_admission[\"complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved\"]\n         and direct2461_admission[\"all_original_resource_limits_and_unaffected_numerical_populations_required\"]\n         and direct2461_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and direct2461_admission[\"new_noncontiguous_direct_leaf_source_present\"] is True\n         and direct2461_admission[\"new_noncontiguous_public_user_view_source_present\"] is False\n         and direct2461_admission[\"original_optimizer_noncontiguous_parameter_domain_not_extended\"] is True\n         and direct2461_admission[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"] is True\n         and direct2461_admission[\"current_first_gradient_Version_depends_on_actual_leaf_layout\"] is True\n         and direct2461_admission[\"no_session_family_selector\"] and direct2461_admission[\"source_only\"]\n         and not direct2461_admission[\"native_built\"] and not direct2461_admission[\"native_executed\"]\n         and not direct2461_admission[\"actual_Torch_executed\"]\n         and not direct2461_admission[\"old_image_evidence_transferred\"] and not direct2461_admission[\"runtime_qualified\"],\n         \"entire direct-only candidate, complete all-parent inverses and unchanged resources/Owner/public-view scope\")\n    direct2461_patch = direct2461_admission[\"complete_direct_layout_source_admission\"]\n    need(direct2461_patch[\"schema\"] == \"heptatorch.typed-triangle60011-direct-layout.source.v1\"\n         and direct2461_patch[\"status\"] == \"PASS_COMPLETE2461_DIRECT_LAYOUT_PARENT_AND_FUNCTION_INVERSES\"\n         and direct2461_patch[\"functions\"] == 2461 and direct2461_patch[\"parent_functions\"] == 2440\n         and direct2461_patch[\"source\"] == direct2461_admission[\"source\"]\n         and direct2461_patch[\"parent\"] == direct2461_admission[\"parent\"]\n         and direct2461_patch[\"complete_parent_inverse\"]\n         and direct2461_patch[\"complete_parent_inverse_identity\"] == direct2461_admission[\"parent\"]\n         and direct2461_patch[\"complete_parent_generation_is_receiving_constructor_responsibility\"]\n         and direct2461_patch[\"changed_parent_functions\"] == direct2461_admission[\"changed_parent_functions\"]\n         and direct2461_patch[\"added_functions\"] == direct2461_admission[\"added_functions\"]\n         and direct2461_patch[\"complete_function_inverses\"] == direct2461_admission[\"complete_function_inverses\"]\n         and direct2461_patch[\"complete_parent_clones\"] == direct2461_admission[\"complete_parent_clones\"]\n         and direct2461_patch[\"complete_original_backward_regions\"] == direct2461_admission[\"complete_original_backward_regions\"]\n         and direct2461_patch[\"complete_Owner_support\"] == direct2461_admission[\"complete_Owner_support\"]\n         and direct2461_patch[\"complete_frozen_HIA_source_framing\"] == direct2461_admission[\"complete_frozen_HIA_source_framing\"]\n         and direct2461_patch[\"complete_frozen_HIA_source_framing\"] ==\n             direct2461_admission[\"complete_static_preflight\"][\"complete_frozen_HIA_source_framing\"]\n         and direct2461_patch[\"complete_native_call_audit\"] == direct2461_admission[\"complete_native_call_audit\"]\n         and len(direct2461_patch[\"retained_complete_native_policies\"]) == 89\n         and direct2461_patch[\"native_contract\"] == direct2461_admission[\"native_contract\"]\n         and direct2461_patch[\"actual_private_Torch_probe\"] == direct2461_admission[\"actual_private_Torch_probe\"]\n         and not direct2461_patch[\"native_built\"] and not direct2461_patch[\"native_executed\"]\n         and not direct2461_patch[\"actual_Torch_executed\"]\n         and not direct2461_patch[\"old_numerical_or_resource_qualification_transferred\"]\n         and not direct2461_patch[\"runtime_qualified\"],\n         \"entire native patch, actual-layout observer provenance and no transferred numerical qualification\")\n    direct2461_contract = direct2461_admission[\"native_contract\"]\n    need(direct2461_contract[\"leaf_enable_opcode\"] == 202 and direct2461_contract[\"leaf_enable_version\"] == 1\n         and direct2461_contract[\"forward_opcode\"] == 60011 and direct2461_contract[\"forward_version\"] == 2\n         and direct2461_contract[\"backward_opcodes\"] == [217, 221] and direct2461_contract[\"backward_version\"] == 3\n         and direct2461_contract[\"dtypes\"] == [5, 6] and direct2461_contract[\"rank_domain\"] == [5, 64]\n         and direct2461_contract[\"nonzero_logical_elements\"] == [1, 262144]\n         and direct2461_contract[\"max_triangle_depth\"] == 64\n         and direct2461_contract[\"new_public_noncontiguous_as_strided_views\"] is False\n         and direct2461_contract[\"old_public_view_constructor_and_scatter_unchanged\"] is True\n         and direct2461_contract[\"numerical_raw16_copy\"] is True\n         and direct2461_contract[\"gradient_version_reset\"] is False\n         and direct2461_contract[\"synthetic_tensor_identity\"] is False\n         and direct2461_contract[\"original_gradient_reference_protocol\"] is True\n         and direct2461_contract[\"original_public_gradient_getter_idempotence\"] is True\n         and direct2461_contract[\"old_optimizer_domain_unchanged\"] is True\n         and direct2461_contract[\"noncontiguous_optimizer_parameter_support\"] is False\n         and direct2461_contract[\"old_global_tb220_grad_valid_unchanged\"] is True\n         and direct2461_contract[\"retained_all_original_F32_I64_Int32_paths\"] is True\n         and direct2461_contract[\"original_Owner_transaction_clone_and_rollback_unchanged\"] is True,\n         \"exact actual direct-leaf wire and bounded full-geometry/allocation/Version semantics\")\n    direct2461_migration = direct2461_admission[\"explicit_current_domain_migration\"]\n    need(direct2461_migration[\"historical_requirement\"] == \"atomic_unsupported_noncontiguous_direct_leaf_refusal\"\n         and direct2461_migration[\"historical_value\"] is True\n         and direct2461_migration[\"historical_parent_source_sha256\"] == direct2461_admission[\"parent\"][\"sha256\"]\n         and direct2461_migration[\"original_frozen_refusal_source_and_actual_history_must_remain_unchanged\"]\n         and direct2461_migration[\"original_four_legal_nonC_direct_leaf_refusals_require_fresh_current_domain_successes\"]\n         and direct2461_migration[\"all_original_contiguous_direct_and_user_view_populations_still_required\"]\n         and direct2461_migration[\"all_unsupported_new_public_noncontiguous_view_paths_still_require_atomic_refusals\"]\n         and direct2461_migration[\"original_whole_Owner_rollback_and_resource_limits_unchanged\"]\n         and direct2461_migration[\"current_domain_test_executed\"] is False,\n         \"explicit historical refusal direct2461_migration, no relaxed user-view or rollback condition\")\n    need(direct2461_composer.canonical(direct2461_inverse) == direct2461_composer.canonical(direct2461_admission)\n         and direct2461_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(direct2461_reconstructed) == direct2461_admission[\"source\"]\n         and identity(direct2461_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final2461 native source byte and whole admission independently reconstructed\")\n\n    acquire_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py\"\n",
    1
  ],
  [
    "    acquire_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])",
    "    acquire_admission = inputs.json(application / \"acquire2440/source-admission.json\", candidate[\"child_reports\"][\"acquire2440\"])",
    1
  ],
  [
    "         and acquire_admission[\"prefix\"] == candidate[\"prefix\"]",
    "         and acquire_admission[\"prefix\"] == \"hianestedint32publicadacquire\"",
    1
  ],
  [
    "         and acquire_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(acquire_reconstructed) == acquire_admission[\"source\"]\n         and identity(acquire_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and acquire_reconstructed == inputs.read(application / \"acquire2440/aggregate.hepta\")\n         and identity(acquire_reconstructed) == acquire_admission[\"source\"]\n         and identity(acquire_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"acquire2440\"][\"sha256\"]\n         and identity(acquire_reconstructed) == direct2461_admission[\"parent\"]\n         and direct2461_composer.canonical(acquire_admission) ==\n             direct2461_composer.canonical(direct2461_admission[\"complete_original_acquire2440_source_admission\"])\n         and direct2461_composer.canonical(acquire_admission[\"required_same_image_tests\"]) ==\n             direct2461_composer.canonical(direct2461_admission[\"complete_historical_parent_requirements\"]),\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = acquire_reconstructed, acquire_inverse, acquire_admission\n",
    "    for path, fact in direct2461_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = direct2461_reconstructed, direct2461_inverse, direct2461_admission\n",
    1
  ],
  [
    "gate.check(first, second, 2440, candidate[\"prefix\"])",
    "gate.check(first, second, 2461, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2440, candidate[\"prefix\"])",
    "gate.bind(build, 2461, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2440, candidate[\"prefix\"])",
    "gate.bind(first, 2461, candidate[\"prefix\"])",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_acquire_v1/binding.py\",\n                dict(sha256=\"fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1\"))\n",
    1
  ],
  [
    "        int32_public_ad_acquire_binding_derivation=BINDING_DERIVATION,",
    "        int32_public_ad_acquire_binding_derivation=INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION,\n        int32_public_ad_direct_layout_binding_derivation=BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2440 public acquire, typed triangle, clone reserve and all original public AD source/cold profile",
    "explicit complete2461 direct leaf layout, full acquire2440, typed triangle and all original source/cold profiles",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-acquire.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2440_PUBLIC_ACQUIRE_COLD_PAIR",
    "PASS_COMPLETE2461_DIRECT_LAYOUT_COLD_PAIR",
    1
  ],
  [
    "profile=\"nestedint32publicaddirectlayout_2461\", functions=2440",
    "profile=\"nestedint32publicaddirectlayout_2461\", functions=2461",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "8127e2dcf8e3b110482981b002b275bc3945189094718c1897cb91f7f53a4726"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original_acquire2440_and_every_ancestor_admission_reexecuted=True,
    complete_original_acquire2440_source_inverse_required=True,
    complete_original_acquire2440_admission_equal_without_omitting_fields=True,
    historical_C_only_first_gradient_Version_and_original_domain_claims_explicitly_scoped=True,
    all_original_unaffected_populations_and_explicit_current_domain_migration_required=True,
    new_public_noncontiguous_view_domain_not_enabled=True,
    all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained=True,
    original_exact720_count3_and_three_release_populations_required=True,
    all_original_resource_limits_and_unchanged_populations_required=True,
    original20MiB_and128MiB_limits_unchanged_required=True,
    full_actual_planner_units_and_artifacts_bound_without_a_fixed_count=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-direct-layout2461-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
