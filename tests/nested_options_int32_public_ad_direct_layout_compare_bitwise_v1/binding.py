#!/usr/bin/env python3
"""Bind complete2468 after exact CFG correction while replaying both complete predecessor artifact-reader bodies."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_direct_layout_compare_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "128c505c8ef4af0e96dfe9f60caffc4414167d82e91dba76356d04dcb2e22eb7"
_spec = _util.spec_from_file_location("bitwise2468_whole_original_union2465_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "7c14d4b650ee31e21d67397b9425087c1ad66dda8aeea827f0c90787dd26d1db"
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
INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION
INT32_PUBLIC_AD_DIRECT_LAYOUT_COMPARE_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "\"nestedint32publicaddirectlayoutcompare_2465\"",
    "\"nestedint32publicaddirectlayoutcomparebitwise_2468\"",
    2
  ],
  [
    "PROFILES = {\"nestedint32publicaddirectlayoutcomparebitwise_2468\": {\"functions\": 2465, \"prefix\": \"hianestedint32publicaddirectlayoutcompare\"}}",
    "PROFILES = {\"nestedint32publicaddirectlayoutcomparebitwise_2468\": {\"functions\": 2468, \"prefix\": \"hianestedint32publicaddirectlayoutcomparebitwise\"}}",
    1
  ],
  [
    "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "candidate[\"functions\"] == 2465 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayoutcompare\"",
    "candidate[\"functions\"] == 2468 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayoutcomparebitwise\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v1",
    1
  ],
  [
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py\"\n",
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py\"\n",
    1
  ],
  [
    "candidate[\"current_common2440_changed_functions\"]",
    "candidate[\"intermediate_union2465_common2440_changed_functions\"]",
    1
  ],
  [
    "candidate[\"current_common2440_added_functions\"]",
    "candidate[\"intermediate_union2465_common2440_added_functions\"]",
    1
  ],
  [
    "candidate[\"current_common2440_unchanged_functions\"]",
    "candidate[\"intermediate_union2465_common2440_unchanged_functions\"]",
    1
  ],
  [
    "candidate[\"current_direct2461_unchanged_functions\"]",
    "candidate[\"intermediate_union2465_direct2461_unchanged_functions\"]",
    1
  ],
  [
    "candidate[\"current_compare2444_unchanged_functions\"]",
    "candidate[\"intermediate_union2465_compare2444_unchanged_functions\"]",
    1
  ],
  [
    "          \"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\", \"typed2440\", \"acquire2440\"} <= set(candidate[\"processes\"]),",
    "          \"capacity2409\", \"binarylayout2378\", \"binaryempty2379\", \"layout2413\", \"clone2413\", \"typed2440\", \"acquire2440\",\n          \"direct2461\", \"compare2444\", \"union2465\", \"bitwise2443\"} <= set(candidate[\"processes\"]),",
    1
  ],
  [
    "    union2465_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n",
    "    union2465_admission = inputs.json(application / \"union2465/source-admission.json\", candidate[\"child_reports\"][\"union2465\"])\n",
    1
  ],
  [
    "union2465_admission[\"functions\"] == 2465 and union2465_admission[\"prefix\"] == candidate[\"prefix\"]",
    "union2465_admission[\"functions\"] == 2465 and union2465_admission[\"prefix\"] == \"hianestedint32publicaddirectlayoutcompare\"",
    1
  ],
  [
    "         and union2465_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(union2465_reconstructed) == union2465_admission[\"source\"]\n         and identity(union2465_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],",
    "         and union2465_reconstructed == inputs.read(application / \"union2465/aggregate.hepta\")\n         and identity(union2465_reconstructed) == union2465_admission[\"source\"]\n         and identity(union2465_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"union2465\"][\"sha256\"],",
    1
  ],
  [
    "gate.check(first, second, 2465, candidate[\"prefix\"])",
    "gate.check(first, second, 2468, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2465, candidate[\"prefix\"])",
    "gate.bind(build, 2468, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2465, candidate[\"prefix\"])",
    "gate.bind(first, 2468, candidate[\"prefix\"])",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_direct_layout_compare_v1/binding.py\",\n                dict(bytes=24489, sha256=\"128c505c8ef4af0e96dfe9f60caffc4414167d82e91dba76356d04dcb2e22eb7\"))\n",
    1
  ],
  [
    "        int32_public_ad_direct_layout_compare_binding_derivation=BINDING_DERIVATION,",
    "        int32_public_ad_direct_layout_compare_binding_derivation=INT32_PUBLIC_AD_DIRECT_LAYOUT_COMPARE_BINDING_DERIVATION,\n        int32_public_ad_direct_layout_compare_bitwise_binding_derivation=BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2465 direct-layout/comparison union, both complete sibling sources and all original source/cold profiles",
    "explicit complete2468 direct-layout/comparison/bitwise union with all complete parent source/cold profiles",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_COLD_PAIR",
    "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_COLD_PAIR",
    1
  ],
  [
    "profile=\"nestedint32publicaddirectlayoutcomparebitwise_2468\", functions=2465",
    "profile=\"nestedint32publicaddirectlayoutcomparebitwise_2468\", functions=2468",
    1
  ],
  [
    "         and candidate[\"original2461_or2444_cold_or_numerical_qualification_transferred\"] is False,",
    "         and candidate[\"original2461_or2444_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"native_int32_bitwise_private_functions\"] == 3\n         and candidate[\"native_int32_bitwise_changed_functions\"] == 1\n         and candidate[\"native_int32_bitwise_command_callee_edits\"] == 1\n         and candidate[\"complete_original2465_and_bitwise2443_and_common2440_sources_reexecuted\"] is True\n         and candidate[\"complete_original2465_bitwise2443_and_common2440_source_inverses_required\"] is True\n         and candidate[\"strict_fixed2440_bitwise_patch_unmodified\"] is True\n         and candidate[\"current_common2440_changed_functions\"] == 11\n         and candidate[\"current_common2440_added_functions\"] == 28\n         and candidate[\"current_common2440_unchanged_functions\"] == 2429\n         and candidate[\"current_union2465_unchanged_functions\"] == 2464\n         and candidate[\"current_bitwise2443_unchanged_functions\"] == 2433\n         and candidate[\"current_direct2461_unchanged_functions\"] == 2459\n         and candidate[\"current_compare2444_unchanged_functions\"] == 2434\n         and candidate[\"int32_bitwise_opcode\"] == 158\n         and candidate[\"int32_bitwise_version\"] == 1\n         and candidate[\"int32_bitwise_actions\"] == [\"bitwise_and\",\"bitwise_or\",\"bitwise_xor\"]\n         and candidate[\"int32_bitwise_input_dtype\"] == 7\n         and candidate[\"int32_bitwise_output_dtype\"] == 7\n         and candidate[\"int32_bitwise_input_width\"] == 4\n         and candidate[\"int32_bitwise_output_width\"] == 4\n         and candidate[\"int32_bitwise_geometry_width\"] == 8\n         and candidate[\"int32_bitwise_same_dtype_no_gradient_only\"] is True\n         and candidate[\"current_corrected_Int32_binary_and_empty_layout_reused\"] is True\n         and candidate[\"original_I64_bitwise_math_layout_response_and_fallback_unchanged\"] is True\n         and candidate[\"complete_original_I64_bitwise_inputs\"] == 2559\n         and candidate[\"complete_original_I64_bitwise_action_calls\"] == 7677\n         and candidate[\"complete_original_I64_bitwise_successful_outputs\"] == 7485\n         and candidate[\"complete_original_I64_bitwise_broadcast_refusals\"] == 192\n         and candidate[\"complete_original_I64_bitwise_lifetimes\"] == 12\n         and candidate[\"complete_original_I64_bitwise_same_frame_successes\"] == 3\n         and candidate[\"complete_original_I64_bitwise_late_failures\"] == 8\n         and candidate[\"original_bitwise_resource_limit_bytes\"] == 58720256\n         and candidate[\"complete_original_I64_bitwise_resource_failures\"] == 3\n         and candidate[\"complete_original_I64_bitwise_resource_recoveries\"] == 3\n         and candidate[\"all_original_and_new_bitwise_full_private_reference_and_raw_Owner_gates_required\"] is True\n         and candidate[\"complete_original2465_direct_layout_comparison_and_prior_populations_required\"] is True\n         and candidate[\"actual_same_Owner_direct_layout_AD_comparison_bitwise_both_orders_required\"] is True\n         and candidate[\"original2465_or2443_source_cold_or_numerical_qualification_transferred\"] is False,",
    1
  ],
  [
    "    union2465_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py\"\n",
    "    bitwise2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py\"\n    need(str(bitwise2468_composer_path) in candidate[\"inputs\"],\n         \"the complete2468 union producer was executed by this candidate build\")\n    inputs.read(bitwise2468_composer_path, dict(bytes=38888,\n        sha256=\"05e6318b9960a988c0b32d680157bdb95f5e279ff4222b3b0feb5e99253a9b14\"))\n    inputs.read(bitwise2468_composer_path, candidate[\"inputs\"][str(bitwise2468_composer_path)])\n    bitwise2468_composer = load(bitwise2468_composer_path, \"bitwise2468_complete_current_source_replay\")\n    bitwise2468_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    bitwise2468_arguments = bitwise2468_admission[\"arguments\"]\n    need(bitwise2468_composer.ARGUMENTS == (\"parent\", \"parent_admission\", \"bitwise_parent\", \"bitwise_admission\")\n         and Path(bitwise2468_arguments[\"parent\"]).resolve(strict=True) == application / \"union2465/aggregate.hepta\"\n         and Path(bitwise2468_arguments[\"parent_admission\"]).resolve(strict=True) == application / \"union2465/source-admission.json\"\n         and Path(bitwise2468_arguments[\"bitwise_parent\"]).resolve(strict=True) == application / \"bitwise2443/aggregate.hepta\"\n         and Path(bitwise2468_arguments[\"bitwise_admission\"]).resolve(strict=True) == application / \"bitwise2443/source-admission.json\",\n         \"all four complete source inputs belong to this actual candidate build\")\n    bitwise2468_reconstructed, bitwise2468_inverse = bitwise2468_composer.compose(\n        *(Path(bitwise2468_arguments[name]) for name in bitwise2468_composer.ARGUMENTS))\n    need(bitwise2468_admission[\"schema\"] ==\n             \"heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v1\"\n         and bitwise2468_admission[\"status\"] == \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\"\n         and bitwise2468_admission[\"functions\"] == 2468 and bitwise2468_admission[\"prefix\"] == candidate[\"prefix\"]\n         and bitwise2468_admission[\"parent_functions\"] == 2465\n         and bitwise2468_admission[\"bitwise_functions\"] == 2443 and bitwise2468_admission[\"common_functions\"] == 2440\n         and bitwise2468_admission[\"common_parent\"][\"sha256\"] ==\n             \"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e\"\n         and bitwise2468_admission[\"complete_original2465_and_all_ancestor_constructors_reexecuted\"]\n         and bitwise2468_admission[\"complete_original_admissions_equal_without_omitting_fields\"]\n         and bitwise2468_admission[\"strict_fixed2440_bitwise_patch_unmodified\"]\n         and bitwise2468_admission[\"complete_parent_inverse\"]\n         and bitwise2468_admission[\"complete_parent_inverse_identity\"] == bitwise2468_admission[\"parent\"]\n         and bitwise2468_admission[\"complete_bitwise_parent_inverse\"]\n         and bitwise2468_admission[\"complete_bitwise_parent_inverse_identity\"] == bitwise2468_admission[\"bitwise_parent\"]\n         and bitwise2468_admission[\"complete_common_parent_inverse\"]\n         and bitwise2468_admission[\"complete_common_parent_inverse_identity\"] == bitwise2468_admission[\"common_parent\"]\n         and bitwise2468_admission[\"complete_common_inverse_through_each_parent\"]\n         and bitwise2468_admission[\"changed_parent_functions\"] == list(bitwise2468_composer.CHANGED)\n         and bitwise2468_admission[\"added_functions\"] == list(bitwise2468_composer.ADDED)\n         and len(bitwise2468_composer.CHANGED) == 1 and len(bitwise2468_composer.ADDED) == 3\n         and len(bitwise2468_admission[\"changed_bitwise_parent_functions\"]) == 10\n         and len(bitwise2468_admission[\"added_bitwise_parent_functions\"]) == 25\n         and len(bitwise2468_admission[\"changed_common_functions\"]) == 11\n         and len(bitwise2468_admission[\"added_common_functions\"]) == 28\n         and bitwise2468_admission[\"unchanged_parent_functions\"] == 2464\n         and bitwise2468_admission[\"unchanged_bitwise_parent_functions\"] == 2433\n         and bitwise2468_admission[\"unchanged_common_functions\"] == 2429\n         and bitwise2468_admission[\"disjoint_nine_plus_one_plus_one_changes_and_twenty_one_plus_four_plus_three_additions\"],\n         \"whole2468 source and both whole parent inverses recover the exact same2440 source\")\n    need(len(bitwise2468_admission[\"complete_bitwise_function_inverses\"]) == 4\n         and len(bitwise2468_admission[\"complete_original_bitwise_dispatcher_inverse\"][\"edits\"]) == 1\n         and len(bitwise2468_admission[\"complete_original_bitwise_fixed_helpers\"]) == 33\n         and len(bitwise2468_admission[\"complete_original_I64_bitwise_math_layout_response_and_fallback\"]) == 5\n         and len(bitwise2468_admission[\"complete_original_I64_comparison_math_and_layout\"]) == 11\n         and len(bitwise2468_admission[\"complete_original_direct_layout_function_inverses\"]) == 9\n         and len(bitwise2468_admission[\"complete_original_direct_layout_parent_clones\"]) == 12\n         and len(bitwise2468_admission[\"complete_original_comparison_function_inverses\"]) == 4\n         and len(bitwise2468_admission[\"complete_original_backward_regions\"]) == 3\n         and len(bitwise2468_admission[\"complete_Owner_support\"][\"definitions\"]) == 10\n         and len(bitwise2468_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and bitwise2468_admission[\"complete_Owner_support\"][\"aggregate_imports\"] ==\n             bitwise2468_admission[\"complete_Owner_import_body_identities\"]\n         and bitwise2468_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and bitwise2468_admission[\"complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"]\n         and bitwise2468_admission[\"original_I64_comparison_math_and_Bool_layout_bodies_unchanged\"]\n         and bitwise2468_admission[\"complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved\"]\n         and bitwise2468_admission[\"new_noncontiguous_direct_leaf_source_present\"] is True\n         and bitwise2468_admission[\"new_noncontiguous_public_user_view_source_present\"] is False\n         and bitwise2468_admission[\"original_optimizer_noncontiguous_parameter_domain_not_extended\"] is True\n         and bitwise2468_admission[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"] is True\n         and bitwise2468_admission[\"current_first_gradient_Version_depends_on_actual_leaf_layout\"] is True\n         and bitwise2468_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and bitwise2468_admission[\"original_comparison_resource_limit_bytes\"] == 24 << 20\n         and bitwise2468_admission[\"original_bitwise_resource_limit_bytes\"] == 56 << 20\n         and bitwise2468_admission[\"no_session_family_selector\"] and bitwise2468_admission[\"source_only\"]\n         and not any(bitwise2468_admission[name] for name in\n             (\"native_built\", \"native_executed\", \"actual_Torch_executed\",\n              \"old_image_evidence_transferred\", \"runtime_qualified\", \"full_pytorch_rewrite_complete\")),\n         \"all complete old math, native policies, Owner units, original resource limits and direct-only domain remain\")\n    bitwise2468_contract = bitwise2468_admission[\"native_bitwise_contract\"]\n    need((bitwise2468_contract[\"opcode\"], bitwise2468_contract[\"version\"]) == (158, 1)\n         and bitwise2468_contract[\"actions\"] == {\"1\":\"bitwise_and\", \"2\":\"bitwise_or\", \"3\":\"bitwise_xor\"}\n         and (bitwise2468_contract[\"input_dtype_id\"], bitwise2468_contract[\"output_dtype_id\"],\n              bitwise2468_contract[\"input_dtype_width\"], bitwise2468_contract[\"output_dtype_width\"],\n              bitwise2468_contract[\"geometry_width\"]) == (7, 7, 4, 4, 8)\n         and bitwise2468_contract[\"same_dtype_no_gradient_only\"] is True\n         and bitwise2468_contract[\"new_opcodes\"] == []\n         and bitwise2468_contract[\"maximum_rank\"] == 64\n         and bitwise2468_contract[\"maximum_nonempty_output_elements\"] == 262144\n         and bitwise2468_contract[\"current_corrected_Int32_binary_and_empty_layout_reused\"],\n         \"only the explicit same-Int32 no-gradient three-action domain is added\")\n    bitwise2468_requirement = bitwise2468_admission[\"complete_original_bitwise_same_image_requirement\"]\n    need(bitwise2468_requirement == {\n        \"pairs\":2559, \"action_calls\":7677, \"successful_outputs\":7485, \"broadcast_refusals\":192,\n        \"lifecycle_cases\":12, \"same_frame_successes\":3, \"late_failure_cases\":8,\n        \"allocation_limit_bytes\":56 << 20, \"actual_allocation_failures\":3, \"same_child_recovered_outputs\":3,\n        \"complete_original_population_and_controls_required\":True,\n        \"complete_new_Int32_adaptation_required\":True,\n        \"full_new_actual_private_reference_and_raw_Owner_replay_required\":True},\n         \"complete original2559 I64 cases, full new Int32 adaptation and real56MiB allocation/recovery gates\")\n    bitwise2468_original = inputs.json(application / \"bitwise2443/source-admission.json\",\n                                       candidate[\"child_reports\"][\"bitwise2443\"])\n    need(bitwise2468_composer.canonical(bitwise2468_original) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"complete_original2443_bitwise_source_admission\"])\n         and identity(inputs.read(application / \"bitwise2443/aggregate.hepta\")) ==\n             bitwise2468_admission[\"bitwise_parent\"] == bitwise2468_original[\"source\"]\n         and candidate[\"sources\"][\"bitwise2443\"][\"sha256\"] == bitwise2468_admission[\"bitwise_parent\"][\"sha256\"],\n         \"complete physically retained bitwise source and its unchanged original admission\")\n    need(bitwise2468_composer.canonical(bitwise2468_inverse) == bitwise2468_composer.canonical(bitwise2468_admission)\n         and bitwise2468_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(bitwise2468_reconstructed) == bitwise2468_admission[\"source\"]\n         and identity(bitwise2468_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final2468 native source byte and every complete current admission field independently reproduced\")\n\n    union2465_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py\"\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = union2465_reconstructed, union2465_inverse, union2465_admission\n",
    "    need(bitwise2468_composer.canonical(union2465_admission) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"complete_original2465_source_admission\"])\n         and identity(union2465_reconstructed) == bitwise2468_admission[\"parent\"]\n         and bitwise2468_composer.canonical(acquire_admission) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"complete_original_acquire2440_source_admission\"])\n         and identity(acquire_reconstructed) == bitwise2468_admission[\"common_parent\"]\n         and bitwise2468_composer.canonical(union2465_admission[\"explicit_current_domain_migration\"]) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"explicit_current_domain_migration\"])\n         and bitwise2468_composer.canonical(union2465_admission[\"complete_frozen_HIA_source_framing\"]) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"complete_frozen_HIA_source_framing\"])\n         and bitwise2468_composer.canonical(union2465_admission[\"required_same_image_tests\"]) ==\n             bitwise2468_composer.canonical(bitwise2468_admission[\"complete_historical2465_requirements\"]),\n         \"the whole original2465 reader path agrees with every final parent/common identity and untouched old requirement\")\n    for path, fact in bitwise2468_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = bitwise2468_reconstructed, bitwise2468_inverse, bitwise2468_admission\n",
    1
  ],
  [
    "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2468_BITWISE_CFG_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v2",
    1
  ],
  [
    "candidate[\"current_union2465_unchanged_functions\"]",
    "candidate[\"intermediate_bitwise2468_union2465_unchanged_functions\"]",
    1
  ],
  [
    "candidate[\"current_direct2461_unchanged_functions\"]",
    "candidate[\"intermediate_bitwise2468_direct2461_unchanged_functions\"]",
    1
  ],
  [
    "         and candidate[\"original2465_or2443_source_cold_or_numerical_qualification_transferred\"] is False,\n",
    "         and candidate[\"original2465_or2443_source_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"complete_intermediate2468_source_reconstructed_before_CFG\"] is True\n         and candidate[\"complete_intermediate2468_source_inverse_required\"] is True\n         and candidate[\"native_CFG_changed_functions\"] == 2 and candidate[\"native_CFG_added_functions\"] == 0\n         and candidate[\"current_union2465_changed_functions\"] == 3\n         and candidate[\"current_union2465_unchanged_functions\"] == 2462\n         and candidate[\"current_direct2461_changed_functions\"] == 4\n         and candidate[\"current_direct2461_unchanged_functions\"] == 2457\n         and candidate[\"complete_corrected2465_source_independently_reconstructed\"] is True\n         and candidate[\"complete_CFG_and_bitwise_source_transformations_commute\"] is True\n         and candidate[\"all2468_function_CFGs_have_only_reachable_blocks\"] is True\n         and candidate[\"all_original_reachable_instruction_bytes_and_callable_ABIs_unchanged\"] is True\n         and candidate[\"original_failed2461_source_and_build_not_reclassified\"] is True\n         and candidate[\"unit_compiler_AB_qualification_not_transferred\"] is True\n         and candidate[\"dense_bound_operand_layout_IEEE_correction_not_in_this_image\"] is True\n         and candidate[\"complete_current_source_and_same_image_numeric_and_resource_gates_required\"] is True,\n",
    1
  ],
  [
    "\"direct2461\", \"compare2444\", \"union2465\", \"bitwise2443\"} <= set(candidate[\"processes\"])",
    "\"direct2461\", \"compare2444\", \"union2465\", \"bitwise2443\", \"bitwise2468\"} <= set(candidate[\"processes\"])",
    1
  ],
  [
    "    bitwise2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py\"\n",
    "    bitwise2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py\"\n",
    1
  ],
  [
    "    bitwise2468_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n",
    "    bitwise2468_admission = inputs.json(application / \"bitwise2468/source-admission.json\", candidate[\"child_reports\"][\"bitwise2468\"])\n",
    1
  ],
  [
    "         and bitwise2468_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(bitwise2468_reconstructed) == bitwise2468_admission[\"source\"]\n         and identity(bitwise2468_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and bitwise2468_reconstructed == inputs.read(application / \"bitwise2468/aggregate.hepta\")\n         and identity(bitwise2468_reconstructed) == bitwise2468_admission[\"source\"]\n         and identity(bitwise2468_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"bitwise2468\"][\"sha256\"],\n",
    1
  ],
  [
    "    bitwise2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py\"\n",
    "    cfg2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py\"\n    need(str(cfg2468_composer_path) in candidate[\"inputs\"],\n         \"the whole final CFG-corrected union constructor was executed by the current build\")\n    inputs.read(cfg2468_composer_path, dict(bytes=26810,\n        sha256=\"c1ca366ed60f0c6f67dfd0153f59bf23007154ebb29d8ef53c4d976ff18f155f\"))\n    inputs.read(cfg2468_composer_path, candidate[\"inputs\"][str(cfg2468_composer_path)])\n    cfg2468_composer = load(cfg2468_composer_path, \"cfg2468_complete_final_source_replay\")\n    cfg2468_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    cfg2468_arguments = cfg2468_admission[\"arguments\"]\n    need(cfg2468_composer.ARGUMENTS == (\"parent\", \"parent_admission\", \"bitwise_parent\", \"bitwise_admission\")\n         and Path(cfg2468_arguments[\"parent\"]).resolve(strict=True) == application / \"union2465/aggregate.hepta\"\n         and Path(cfg2468_arguments[\"parent_admission\"]).resolve(strict=True) == application / \"union2465/source-admission.json\"\n         and Path(cfg2468_arguments[\"bitwise_parent\"]).resolve(strict=True) == application / \"bitwise2443/aggregate.hepta\"\n         and Path(cfg2468_arguments[\"bitwise_admission\"]).resolve(strict=True) == application / \"bitwise2443/source-admission.json\",\n         \"all four complete current parent artifacts and admissions are actual build inputs\")\n    cfg2468_reconstructed, cfg2468_inverse = cfg2468_composer.compose(\n        *(Path(cfg2468_arguments[name]) for name in cfg2468_composer.ARGUMENTS))\n    need(cfg2468_admission[\"schema\"] ==\n             \"heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v2\"\n         and cfg2468_admission[\"status\"] == \"PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES\"\n         and cfg2468_admission[\"functions\"] == 2468 and cfg2468_admission[\"prefix\"] == candidate[\"prefix\"]\n         and cfg2468_admission[\"parent_functions\"] == 2465\n         and cfg2468_admission[\"bitwise_functions\"] == 2443 and cfg2468_admission[\"common_functions\"] == 2440\n         and cfg2468_admission[\"intermediate_functions\"] == 2468\n         and cfg2468_admission[\"complete_original2465_2443_2440_and_intermediate2468_sources_reexecuted\"]\n         and cfg2468_admission[\"complete_original_admission_objects_preserved_without_omitting_fields\"]\n         and cfg2468_admission[\"changed_parent_functions\"] == list(cfg2468_composer.CHANGED)\n         and cfg2468_admission[\"added_functions\"] == list(cfg2468_composer.ADDED)\n         and len(cfg2468_composer.CHANGED) == 3 and len(cfg2468_composer.ADDED) == 3\n         and cfg2468_admission[\"unchanged_parent_functions\"] == 2462\n         and len(cfg2468_admission[\"changed_bitwise_parent_functions\"]) == 10\n         and len(cfg2468_admission[\"added_bitwise_parent_functions\"]) == 25\n         and cfg2468_admission[\"unchanged_bitwise_parent_functions\"] == 2433\n         and len(cfg2468_admission[\"changed_common_functions\"]) == 11\n         and len(cfg2468_admission[\"added_common_functions\"]) == 28\n         and cfg2468_admission[\"unchanged_common_functions\"] == 2429\n         and cfg2468_admission[\"changed_intermediate_functions\"] == list(cfg2468_composer.CFG_CHANGED)\n         and cfg2468_admission[\"added_intermediate_functions\"] == []\n         and cfg2468_admission[\"unchanged_intermediate_functions\"] == 2466\n         and cfg2468_admission[\"current_direct2461_unchanged_functions\"] == 2457\n         and cfg2468_admission[\"current_compare2444_unchanged_functions\"] == 2434,\n         \"the complete final structural correction and every actual parent body census\")\n    need(cfg2468_admission[\"complete_intermediate_inverse\"]\n         and cfg2468_admission[\"complete_intermediate_inverse_identity\"] == cfg2468_admission[\"intermediate\"]\n         and cfg2468_admission[\"complete_parent_inverse\"]\n         and cfg2468_admission[\"complete_parent_inverse_identity\"] == cfg2468_admission[\"parent\"]\n         and cfg2468_admission[\"complete_bitwise_parent_inverse\"]\n         and cfg2468_admission[\"complete_bitwise_parent_inverse_identity\"] == cfg2468_admission[\"bitwise_parent\"]\n         and cfg2468_admission[\"complete_common_parent_inverse\"]\n         and cfg2468_admission[\"complete_common_parent_inverse_identity\"] == cfg2468_admission[\"common_parent\"]\n         and cfg2468_admission[\"complete_corrected2465_inverse\"]\n         and cfg2468_admission[\"complete_corrected2465_inverse_identity\"] == cfg2468_admission[\"corrected2465_source\"]\n         and cfg2468_admission[\"complete_direct2461_inverse\"] and cfg2468_admission[\"complete_compare2444_inverse\"]\n         and cfg2468_admission[\"complete_CFG_and_bitwise_transformations_commute_on_the_whole_parent\"],\n         \"every whole source parent, intermediate and independent corrected2465 inverse\")\n    cfg2468_structural = cfg2468_admission[\"complete_CFG_source_admission\"]\n    need(cfg2468_structural[\"schema\"] == \"heptatorch.typed-triangle-direct-CFG.source.v1\"\n         and cfg2468_structural[\"status\"] == \"PASS_EXACT_TWO_DEAD_BLOCKS_AND_WHOLE_PARENT_INVERSE\"\n         and cfg2468_structural[\"parent\"] == cfg2468_admission[\"intermediate\"]\n         and cfg2468_structural[\"source\"] == cfg2468_admission[\"source\"]\n         and cfg2468_structural[\"changed_parent_functions\"] == list(cfg2468_composer.CFG_CHANGED)\n         and cfg2468_structural[\"added_functions\"] == cfg2468_structural[\"removed_functions\"] == []\n         and cfg2468_structural[\"unchanged_parent_functions\"] == 2466\n         and cfg2468_structural[\"complete_parent_inverse_identity\"] == cfg2468_admission[\"intermediate\"]\n         and len(cfg2468_structural[\"complete_function_inverses\"]) == 2\n         and all(row[\"full_original_inverse\"] and row[\"full_reachable_bytes_unchanged\"]\n                 for row in cfg2468_structural[\"complete_function_inverses\"].values())\n         and cfg2468_structural[\"every_current_block_reachable\"]\n         and cfg2468_structural[\"all_reachable_instruction_bytes_and_callable_ABIs_unchanged\"]\n         and cfg2468_structural[\"entire_call_graph_unchanged\"],\n         \"the entire independently executed two-function structural source proof\")\n    need(len(cfg2468_admission[\"complete_current_CFG\"]) == 2468\n         and all(not row[\"unreachable\"] for row in cfg2468_admission[\"complete_current_CFG\"].values())\n         and cfg2468_admission[\"complete_current_CFG\"] == cfg2468_structural[\"current_full_source_CFG\"]\n         and cfg2468_admission[\"entire_actual_source_CFG_checked\"]\n         and cfg2468_admission[\"all2468_functions_have_only_reachable_blocks\"]\n         and cfg2468_admission[\"all_reachable_instruction_bytes_and_callable_ABIs_unchanged\"]\n         and cfg2468_admission[\"entire_native_call_graph_unchanged\"]\n         and cfg2468_admission[\"only_two_unreachable_terminal_blocks_removed\"]\n         and cfg2468_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and len(cfg2468_admission[\"complete_Owner_support\"][\"definitions\"]) == 10\n         and len(cfg2468_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and cfg2468_admission[\"full_original_I64_bitwise_and_comparison_math_and_layout_bodies_preserved\"]\n         and cfg2468_admission[\"original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged\"]\n         and cfg2468_admission[\"new_noncontiguous_public_user_view_source_present\"] is False\n         and cfg2468_admission[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"]\n         and cfg2468_admission[\"dense_bound_operand_layout_IEEE_correction_not_in_this_image\"]\n         and cfg2468_admission[\"exact_compiler_unit_AB_does_not_transfer_whole_image_qualification\"]\n         and not cfg2468_admission[\"original_failed2461_image_reclassified\"]\n         and cfg2468_admission[\"source_only\"] and not cfg2468_admission[\"native_built\"]\n         and not cfg2468_admission[\"native_executed\"] and not cfg2468_admission[\"actual_Torch_executed\"]\n         and not cfg2468_admission[\"old_image_evidence_transferred\"] and not cfg2468_admission[\"runtime_qualified\"],\n         \"complete current CFG, unchanged Owner/math/resource policy and unexecuted numerical scope\")\n    need(cfg2468_composer.canonical(cfg2468_inverse) == cfg2468_composer.canonical(cfg2468_admission)\n         and cfg2468_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(cfg2468_reconstructed) == cfg2468_admission[\"source\"]\n         and identity(cfg2468_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"]\n         and identity(cfg2468_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"composed\"][\"sha256\"],\n         \"all actual current source bytes and complete final admission independently reexecuted\")\n\n    bitwise2468_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py\"\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = bitwise2468_reconstructed, bitwise2468_inverse, bitwise2468_admission\n",
    "    need(cfg2468_composer.canonical(bitwise2468_admission) ==\n             cfg2468_composer.canonical(cfg2468_admission[\"complete_intermediate2468_source_admission\"])\n         and identity(bitwise2468_reconstructed) == cfg2468_admission[\"intermediate\"]\n         and identity(union2465_reconstructed) == cfg2468_admission[\"parent\"]\n         and identity(acquire_reconstructed) == cfg2468_admission[\"common_parent\"]\n         and identity(direct2461_reconstructed) == cfg2468_admission[\"complete_direct2461_inverse_identity\"]\n         and identity(inputs.read(application / \"compare2444/aggregate.hepta\")) ==\n             cfg2468_admission[\"complete_compare2444_inverse_identity\"]\n         and cfg2468_composer.canonical(bitwise2468_admission[\"required_same_image_tests\"]) ==\n             cfg2468_composer.canonical(cfg2468_admission[\"complete_original_same_image_requirements\"]),\n         \"every whole old reader path agrees with the final CFG proof and preserves all old test obligations\")\n    for path, fact in cfg2468_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = cfg2468_reconstructed, cfg2468_inverse, cfg2468_admission\n",
    1
  ],
  [
    "        complete_comparison_source_reader_derivation=union2465_comparison_binding.BINDING_DERIVATION,\n",
    "        complete_comparison_source_reader_derivation=union2465_comparison_binding.BINDING_DERIVATION,\n        complete_final_CFG_source_inverse_reexecuted=True,\n        complete_corrected2465_source_inverse_reexecuted=True,\n        complete_current_CFG_functions=2468,\n        complete_intermediate2468_source_admission=identity(read(application / \"bitwise2468/source-admission.json\")),\n        actual_compiler_unit_AB_not_transferred_to_this_image=True,\n",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-pair.v2",
    1
  ],
  [
    "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_COLD_PAIR",
    "PASS_COMPLETE2468_BITWISE_CFG_COLD_PAIR",
    1
  ]
]
_derived = _original_bytes
_positions = []
_intermediate = None
_intermediate_position_count = None
for _edit_index, (_before, _after, _count) in enumerate(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert type(_count) is int and _count > 0 and _a != _b and _derived.count(_a) == _count
    _cursor = 0
    for _ in range(_count):
        _at = _derived.index(_a, _cursor)
        _derived = _derived[:_at] + _b + _derived[_at+len(_a):]
        _positions.append((_at, _a, _b))
        _cursor = _at + len(_b)
    if _edit_index + 1 == 27:
        _intermediate = _derived
        _intermediate_position_count = len(_positions)
        assert len(_intermediate) == 103791 and _hashlib.sha256(_intermediate).hexdigest() == \
            "4c8cb5395fca8dca299067d496614cb8ba33f4b610601dc452ca42d2136511ad"
assert _intermediate is not None and _intermediate_position_count is not None
_intermediate_inverse = _derived
for _at, _a, _b in reversed(_positions[_intermediate_position_count:]):
    assert _intermediate_inverse[_at:_at+len(_b)] == _b
    _intermediate_inverse = _intermediate_inverse[:_at] + _a + _intermediate_inverse[_at+len(_b):]
assert _intermediate_inverse == _intermediate
_inverse = _derived
for _at, _a, _b in reversed(_positions):
    assert _inverse[_at:_at+len(_b)] == _b
    _inverse = _inverse[:_at] + _a + _inverse[_at+len(_b):]
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "e1678636346bd1750f887c6839c99d5510b276f01aea5c8f5624b4badd463c50"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original2465_and_every_ancestor_admission_reexecuted=True,
    complete_original2465_bitwise2443_and_common2440_source_inverses_required=True,
    complete_original_admission_equal_without_omitting_fields=True,
    strict_fixed2440_bitwise_patch_unmodified=True,
    historical_intermediate_function_counts_explicitly_scoped=True,
    current_actual_builder_pointer_to_complete2468_derive_required=True,
    complete_original_reachable_direct_layout_comparison_and_Owner10_19_bodies_preserved=True,
    entire_corrected88716_byte2465_reader_and_all13_helper_definitions_preserved=True,
    all_original_unaffected_populations_and_explicit_current_domain_migration_required=True,
    new_public_noncontiguous_view_domain_not_enabled=True,
    original_exact720_count3_and_three_release_populations_required=True,
    all_original_resource_limits_and_complete_Owner_rollback_preserved=True,
    original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged_required=True,
    full_actual_planner_units_and_artifacts_bound_without_a_fixed_count=True,
    full_original_I64_bitwise2559_7677_lifetime_rollback_and_resource_matrix_required=True,
    full_new_Int32_bitwise_actual_private_reference_and_physical_Owner_replay_required=True,
    all_original2465_populations_on_this_exact_successor_image_required=True,
    complete_intermediate2468_reader_inverse=True,
    complete_intermediate2468_reader_identity=dict(bytes=len(_intermediate), sha256=_hashlib.sha256(_intermediate).hexdigest()),
    complete_intermediate2468_reader_edits=27, complete_CFG_reader_edits=14,
    complete_final_CFG_source_and_corrected2465_inverse_required=True,
    every_final_function_CFG_checked_before_partition=True,
    original_failed2461_image_not_reclassified=True,
    actual_compiler_unit_AB_does_not_qualify_whole_image=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-direct-compare-bitwise-CFG2468-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
