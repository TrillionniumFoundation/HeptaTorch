#!/usr/bin/env python3
"""Bind complete2465 and preserve the whole2461 artifact reader plus both exact sibling source inverses."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_direct_layout_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b"
_spec = _util.spec_from_file_location("direct_compare2465_whole_original_direct2461_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "1d7fffad6682ed7ca28bbe8d44c5a31dcc0069ee0cbbe9e652776e797f49c86d"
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
INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION
INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "\"nestedint32publicaddirectlayout_2461\"",
    "\"nestedint32publicaddirectlayoutcompare_2465\"",
    2
  ],
  [
    "PROFILES = {\"nestedint32publicaddirectlayoutcompare_2465\": {\"functions\": 2461, \"prefix\": \"hianestedint32publicaddirectlayout\"}}",
    "PROFILES = {\"nestedint32publicaddirectlayoutcompare_2465\": {\"functions\": 2465, \"prefix\": \"hianestedint32publicaddirectlayoutcompare\"}}",
    1
  ],
  [
    "PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "candidate[\"functions\"] == 2461 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayout\"",
    "candidate[\"functions\"] == 2465 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayoutcompare\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-build.v1",
    1
  ],
  [
    "candidate[\"unchanged_acquire2440_functions\"]",
    "candidate[\"intermediate_direct2461_unchanged_acquire2440_functions\"]",
    1
  ],
  [
    "         and candidate[\"original_acquire2440_cold_or_numerical_qualification_transferred\"] is False,",
    "         and candidate[\"original_acquire2440_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"native_comparison_changed_functions\"] == 1\n         and candidate[\"native_comparison_private_functions\"] == 4\n         and candidate[\"complete_original2461_and2444_sources_and_admissions_reexecuted\"] is True\n         and candidate[\"complete_original2461_2444_and_common2440_source_inverses_required\"] is True\n         and candidate[\"both_original_strict2440_patch_contracts_unmodified\"] is True\n         and candidate[\"current_common2440_changed_functions\"] == 10\n         and candidate[\"current_common2440_added_functions\"] == 25\n         and candidate[\"current_common2440_unchanged_functions\"] == 2430\n         and candidate[\"current_direct2461_unchanged_functions\"] == 2460\n         and candidate[\"current_compare2444_unchanged_functions\"] == 2435\n         and candidate[\"original_I64_comparison_math_Bool_layout_and_24MiB_resource_limit_preserved\"] is True\n         and candidate[\"complete_original_I64_comparison_inputs\"] == 2566\n         and candidate[\"complete_original_I64_comparison_action_calls\"] == 15396\n         and candidate[\"complete_original_I64_comparison_resource_failures\"] == 6\n         and candidate[\"complete_original_I64_comparison_resource_recoveries\"] == 6\n         and candidate[\"original_comparison_resource_limit_bytes\"] == 24 << 20\n         and candidate[\"all_original_populations_and_both_new_domains_on_one_same_image_required\"] is True\n         and candidate[\"actual_same_Owner_direct_layout_AD_and_Int32_comparison_both_orders_required\"] is True\n         and candidate[\"native_int32_comparison_added_functions\"] == 4\n         and candidate[\"native_int32_comparison_changed_functions\"] == 1\n         and candidate[\"native_int32_comparison_command_callee_edits\"] == 1\n         and candidate[\"intermediate_compare2444_unchanged_original_acquire2440_functions\"] == 2439\n         and (candidate[\"int32_comparison_opcode\"], candidate[\"int32_comparison_version\"]) == (153, 1)\n         and candidate[\"int32_comparison_actions\"] == [\"eq\", \"ne\", \"lt\", \"le\", \"gt\", \"ge\"]\n         and (candidate[\"int32_comparison_input_dtype\"], candidate[\"int32_comparison_input_width\"],\n              candidate[\"int32_comparison_output_dtype\"], candidate[\"int32_comparison_output_width\"],\n              candidate[\"int32_comparison_geometry_width\"]) == (7, 4, 1, 1, 8)\n         and candidate[\"original_I64_comparison_math_and_Bool_layout_bodies_unchanged\"] is True\n         and candidate[\"full_original_I64_comparison2566_inputs15396_calls_required\"] is True\n         and candidate[\"full_original_I64_comparison8_raw_controls_required\"] is True\n         and candidate[\"original_comparison24MiB6_allocation_failures_and6_recoveries_required\"] is True\n         and candidate[\"full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required\"] is True\n         and candidate[\"historical_compare2444_all_original_acquire2440_populations_required\"] is True\n         and candidate[\"original_acquire2440_numerical_qualification_transferred\"] is False\n         and candidate[\"original2461_or2444_cold_or_numerical_qualification_transferred\"] is False,",
    1
  ],
  [
    "    direct2461_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py\"\n",
    "    union2465_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py\"\n    need(str(union2465_composer_path) in candidate[\"inputs\"],\n         \"the complete two-parent2465 source constructor was executed by this candidate build\")\n    inputs.read(union2465_composer_path, dict(bytes=41350,\n        sha256=\"64ec59129753a23c31a50044dc596da26794c212dcc3c5502f838e475a7e5f79\"))\n    inputs.read(union2465_composer_path, candidate[\"inputs\"][str(union2465_composer_path)])\n    union2465_composer = load(union2465_composer_path, \"direct_compare2465_complete_union_source_replay\")\n    union2465_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    union2465_arguments = union2465_admission[\"arguments\"]\n    need(union2465_composer.ARGUMENTS ==\n             (\"parent\", \"parent_admission\", \"comparison_parent\", \"comparison_admission\")\n         and Path(union2465_arguments[\"parent\"]).resolve(strict=True) ==\n             application / \"direct2461/aggregate.hepta\"\n         and Path(union2465_arguments[\"parent_admission\"]).resolve(strict=True) ==\n             application / \"direct2461/source-admission.json\"\n         and Path(union2465_arguments[\"comparison_parent\"]).resolve(strict=True) ==\n             application / \"compare2444/aggregate.hepta\"\n         and Path(union2465_arguments[\"comparison_admission\"]).resolve(strict=True) ==\n             application / \"compare2444/source-admission.json\",\n         \"all four actual complete sibling input paths belong to this candidate build\")\n    union2465_reconstructed, union2465_inverse = union2465_composer.compose(\n        *(Path(union2465_arguments[name]) for name in union2465_composer.ARGUMENTS))\n    need(union2465_admission[\"schema\"] ==\n             \"heptatorch.nested-options-int32-public-ad-direct-layout-compare.source.v1\"\n         and union2465_admission[\"status\"] == \"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES\"\n         and union2465_admission[\"functions\"] == 2465 and union2465_admission[\"prefix\"] == candidate[\"prefix\"]\n         and union2465_admission[\"parent_functions\"] == 2461\n         and union2465_admission[\"comparison_functions\"] == 2444\n         and union2465_admission[\"common_functions\"] == 2440\n         and union2465_admission[\"common_parent\"][\"sha256\"] ==\n             \"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e\"\n         and union2465_admission[\"complete_original_both_parents_and_every_ancestor_constructor_reexecuted\"]\n         and union2465_admission[\"complete_original_admissions_equal_without_omitting_fields\"]\n         and union2465_admission[\"both_original_strict2440_patch_contracts_unmodified\"]\n         and union2465_admission[\"complete_parent_inverse\"]\n         and union2465_admission[\"complete_parent_inverse_identity\"] == union2465_admission[\"parent\"]\n         and union2465_admission[\"complete_comparison_parent_inverse\"]\n         and union2465_admission[\"complete_comparison_parent_inverse_identity\"] == union2465_admission[\"comparison_parent\"]\n         and union2465_admission[\"complete_common_parent_inverse\"]\n         and union2465_admission[\"complete_common_parent_inverse_identity\"] == union2465_admission[\"common_parent\"]\n         and union2465_admission[\"complete_common_inverse_through_each_parent\"]\n         and union2465_admission[\"changed_parent_functions\"] == list(union2465_composer.CHANGED)\n         and union2465_admission[\"added_functions\"] == list(union2465_composer.ADDED)\n         and len(union2465_composer.CHANGED) == 1 and len(union2465_composer.ADDED) == 4\n         and union2465_admission[\"changed_comparison_parent_functions\"] == list(union2465_composer.PARENT_CHANGED)\n         and union2465_admission[\"added_comparison_parent_functions\"] == list(union2465_composer.PARENT_ADDED)\n         and len(union2465_composer.PARENT_CHANGED) == 9 and len(union2465_composer.PARENT_ADDED) == 21\n         and union2465_admission[\"changed_common_functions\"] ==\n             list(union2465_composer.PARENT_CHANGED + union2465_composer.CHANGED)\n         and union2465_admission[\"added_common_functions\"] ==\n             list(union2465_composer.PARENT_ADDED + union2465_composer.ADDED)\n         and union2465_admission[\"unchanged_parent_functions\"] == 2460\n         and union2465_admission[\"unchanged_comparison_parent_functions\"] == 2435\n         and union2465_admission[\"unchanged_common_functions\"] == 2430\n         and union2465_admission[\"disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions\"],\n         \"whole actual2465 source, both exact sibling inverses and one complete common2440 inverse\")\n    need(len(union2465_admission[\"complete_direct_layout_function_inverses\"]) == 9\n         and len(union2465_admission[\"complete_direct_layout_parent_clones\"]) == 12\n         and len(union2465_admission[\"complete_comparison_function_inverses\"]) == 4\n         and len(union2465_admission[\"complete_original_backward_regions\"]) == 3\n         and len(union2465_admission[\"complete_original_I64_comparison_math_and_layout\"]) == 11\n         and len(union2465_admission[\"complete_Owner_support\"][\"definitions\"]) == 10\n         and len(union2465_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and union2465_admission[\"complete_Owner_support\"][\"aggregate_imports\"] ==\n             union2465_admission[\"complete_Owner_import_body_identities\"]\n         and union2465_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and union2465_admission[\"complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"]\n         and union2465_admission[\"original_I64_comparison_math_and_Bool_layout_bodies_unchanged\"]\n         and union2465_admission[\"original24MiB_comparison_resource_boundary_and_full_population_preserved\"]\n         and union2465_admission[\"complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved\"]\n         and union2465_admission[\"new_noncontiguous_direct_leaf_source_present\"] is True\n         and union2465_admission[\"new_noncontiguous_public_user_view_source_present\"] is False\n         and union2465_admission[\"original_optimizer_noncontiguous_parameter_domain_not_extended\"] is True\n         and union2465_admission[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"] is True\n         and union2465_admission[\"current_first_gradient_Version_depends_on_actual_leaf_layout\"] is True\n         and union2465_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and union2465_admission[\"original_comparison_resource_limit_bytes\"] == 24 << 20\n         and union2465_admission[\"no_session_family_selector\"] and union2465_admission[\"source_only\"]\n         and not any(union2465_admission[name] for name in\n             (\"native_built\", \"native_executed\", \"actual_Torch_executed\",\n              \"old_image_evidence_transferred\", \"runtime_qualified\", \"full_pytorch_rewrite_complete\")),\n         \"every full native derivation, original Owner/resource boundary and explicit direct-only domain\")\n    union2465_comparison_binding_path = ROOT / \"tests/nested_options_int32_compare_v1/binding.py\"\n    inputs.read(union2465_comparison_binding_path, dict(bytes=18510,\n        sha256=\"216d6bb3c8b9335834595ddca34f210b18c9eeba104a37eba10e12cfccfc76ac\"))\n    union2465_comparison_binding = load(union2465_comparison_binding_path,\n                                       \"direct_compare2465_complete_original_comparison_reader\")\n    need(identity(union2465_comparison_binding._derived) == dict(bytes=69937,\n             sha256=\"bbdd1681d4d2901cf8434d4571fb0f7721819fd835f5ccf50fdc1633f02f475f\")\n         and identity(union2465_comparison_binding._original_bytes) == dict(bytes=61104,\n             sha256=\"8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359\")\n         and union2465_comparison_binding._inverse == union2465_comparison_binding._original_bytes\n         and union2465_comparison_binding.BINDING_DERIVATION[\"complete_original_source_inverse\"]\n         and len(union2465_comparison_binding.BINDING_DERIVATION[\"explicit_edits\"]) == 23\n         and not union2465_comparison_binding.BINDING_DERIVATION[\"numerical_qualification_transferred\"],\n         \"the entire original69937-byte comparison reader retains its full61104-byte inverse without claiming an old-image execution\")\n    union2465_comparison_admission = inputs.json(application / \"compare2444/source-admission.json\",\n                                                 candidate[\"child_reports\"][\"compare2444\"])\n    need(union2465_composer.canonical(union2465_comparison_admission) ==\n             union2465_composer.canonical(union2465_admission[\"complete_original_compare2444_source_admission\"])\n         and identity(inputs.read(application / \"compare2444/aggregate.hepta\")) ==\n             union2465_admission[\"comparison_parent\"] == union2465_comparison_admission[\"source\"]\n         and candidate[\"sources\"][\"compare2444\"][\"sha256\"] == union2465_admission[\"comparison_parent\"][\"sha256\"],\n         \"the entire actual right sibling source and admission remain physically retained and source-bound\")\n    need(union2465_composer.canonical(union2465_inverse) == union2465_composer.canonical(union2465_admission)\n         and union2465_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(union2465_reconstructed) == union2465_admission[\"source\"]\n         and identity(union2465_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final2465 native source byte and every current admission field independently reproduced\")\n\n    direct2461_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py\"\n",
    1
  ],
  [
    "    direct2461_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])",
    "    direct2461_admission = inputs.json(application / \"direct2461/source-admission.json\", candidate[\"child_reports\"][\"direct2461\"])",
    1
  ],
  [
    "         and direct2461_admission[\"prefix\"] == candidate[\"prefix\"]",
    "         and direct2461_admission[\"prefix\"] == \"hianestedint32publicaddirectlayout\"",
    1
  ],
  [
    "         and direct2461_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(direct2461_reconstructed) == direct2461_admission[\"source\"]\n         and identity(direct2461_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and direct2461_reconstructed == inputs.read(application / \"direct2461/aggregate.hepta\")\n         and identity(direct2461_reconstructed) == direct2461_admission[\"source\"]\n         and identity(direct2461_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"direct2461\"][\"sha256\"],\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = direct2461_reconstructed, direct2461_inverse, direct2461_admission\n",
    "    need(union2465_composer.canonical(direct2461_admission) ==\n             union2465_composer.canonical(union2465_admission[\"complete_original_direct2461_source_admission\"])\n         and identity(direct2461_reconstructed) == union2465_admission[\"parent\"]\n         and union2465_composer.canonical(acquire_admission) ==\n             union2465_composer.canonical(union2465_admission[\"complete_original_acquire2440_source_admission\"])\n         and identity(acquire_reconstructed) == union2465_admission[\"common_parent\"]\n         and union2465_composer.canonical(direct2461_admission[\"explicit_current_domain_migration\"]) ==\n             union2465_composer.canonical(union2465_admission[\"explicit_current_domain_migration\"])\n         and union2465_composer.canonical(direct2461_admission[\"complete_frozen_HIA_source_framing\"]) ==\n             union2465_composer.canonical(union2465_admission[\"complete_frozen_HIA_source_framing\"]),\n         \"the complete old reader path agrees with the final union's whole left and common source identities\")\n    for path, fact in union2465_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = union2465_reconstructed, union2465_inverse, union2465_admission\n",
    1
  ],
  [
    "gate.check(first, second, 2461, candidate[\"prefix\"])",
    "gate.check(first, second, 2465, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2461, candidate[\"prefix\"])",
    "gate.bind(build, 2465, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2461, candidate[\"prefix\"])",
    "gate.bind(first, 2465, candidate[\"prefix\"])",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_direct_layout_v1/binding.py\",\n                dict(bytes=24030, sha256=\"6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b\"))\n",
    1
  ],
  [
    "        int32_public_ad_direct_layout_binding_derivation=BINDING_DERIVATION,",
    "        int32_public_ad_direct_layout_binding_derivation=INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION,\n        int32_public_ad_direct_layout_compare_binding_derivation=BINDING_DERIVATION,\n        complete_comparison_source_reader_derivation=union2465_comparison_binding.BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2461 direct leaf layout, full acquire2440, typed triangle and all original source/cold profiles",
    "explicit complete2465 direct-layout/comparison union, both complete sibling sources and all original source/cold profiles",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2461_DIRECT_LAYOUT_COLD_PAIR",
    "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_COLD_PAIR",
    1
  ],
  [
    "profile=\"nestedint32publicaddirectlayoutcompare_2465\", functions=2461",
    "profile=\"nestedint32publicaddirectlayoutcompare_2465\", functions=2465",
    1
  ],
  [
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py\"\n",
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py\"\n",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "7c14d4b650ee31e21d67397b9425087c1ad66dda8aeea827f0c90787dd26d1db"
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
    complete_original_direct2461_and_compare2444_and_common2440_source_admissions_reexecuted=True,
    complete_both_parent_and_common_source_inverses_required=True,
    both_original_strict2440_patch_contracts_unmodified=True,
    entire_original2461_reader_and_all13_helper_definitions_preserved=True,
    complete_original_I64_2566_15396_and24MiB_resources_required=True,
    all_new_Int32_comparison_and_direct_layout_populations_on_one_same_image_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-direct-compare2465-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
