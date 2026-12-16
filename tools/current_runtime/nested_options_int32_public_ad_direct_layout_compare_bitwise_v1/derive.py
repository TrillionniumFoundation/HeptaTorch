"""Derive the complete2468 CFG-corrected builder through both entire preserved source-building bodies."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_direct_layout_compare_v1/derive.py"
PREVIOUS_SHA = "7fc279822833fc8152cbd44147725725c4b7e49d2e36583ea89460fdb642c078"
ORIGINAL_SHA = "395ae38419fb69d3d669db9afd5f1a9ad4cbe9411710c7a3b229a5ddf05ddb8e"
DERIVED_SHA = "33af453022599395419795e752496500450d922e813453cb201aa90b1f693458"
INTERMEDIATE_SHA = "79be3729d570aa6cad376b18a47b2c25e5b1034c7188fb124711ee1a253067aa"
INTERMEDIATE_EDITS = 11
EDITS = [
  [
    "\"\"\"Reconstruct both complete2440 descendants and cold-build their exact2465 union twice.\"\"\"",
    "\"\"\"Reconstruct whole2465 and strict fixed2440 bitwise sources, then cold-build their exact2468 union twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2465\n",
    "FUNCTIONS = 2468\n",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicaddirectlayoutcompare\"",
    "PREFIX = \"hianestedint32publicaddirectlayoutcomparebitwise\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_compare_v1/derive.py\", \"7fc279822833fc8152cbd44147725725c4b7e49d2e36583ea89460fdb642c078\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_compare_v1/build.py\", \"88df7cef31af661734190efd8dc9175314e4e4cf8c7ed6166b135782acf5cd9c\")\n",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_v1\",\n            [\"--parent\", direct_parent, \"--parent-admission\", output / \"direct2461/source-admission.json\",\n             \"--comparison-parent\", comparison_parent,\n             \"--comparison-admission\", output / \"compare2444/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES\")\n",
    "        union_parent = stage(\"union2465\", \"nested_options_int32_public_ad_direct_layout_compare_v1\",\n            [\"--parent\", direct_parent, \"--parent-admission\", output / \"direct2461/source-admission.json\",\n             \"--comparison-parent\", comparison_parent,\n             \"--comparison-admission\", output / \"compare2444/source-admission.json\"],\n            2465, \"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES\")\n        run(\"bitwise2443\", CURRENT / \"rankn_int32_bitwise_v1/patch.py\",\n            [\"--parent\", acquire_parent, \"--output\", output / \"bitwise2443\"])\n        child_report(\"bitwise2443\", output / \"bitwise2443/source-admission.json\",\n                     \"PASS_COMPLETE_INT32_BITWISE_PARENT_AND_FUNCTION_INVERSES\")\n        bitwise_source = source(\"bitwise2443\", output / \"bitwise2443/aggregate.hepta\", 2443)\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"nested-options-int32-public-ad-direct-layout-compare-2465-v1\"",
    "\"nested-options-int32-public-ad-direct-layout-compare-bitwise-2468-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_NATIVE_BUILD_ONLY\"",
    "status=\"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_NATIVE_BUILD_ONLY\"",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2465_DIRECT_LAYOUT_COMPARE_BUILD\"",
    "status=\"FAIL_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_BUILD\"",
    1
  ],
  [
    "            current_common2440_changed_functions=10, current_common2440_added_functions=25,\n            current_common2440_unchanged_functions=2430,\n            current_direct2461_unchanged_functions=2460,\n            current_compare2444_unchanged_functions=2435,\n",
    "            intermediate_union2465_common2440_changed_functions=10, intermediate_union2465_common2440_added_functions=25,\n            intermediate_union2465_common2440_unchanged_functions=2430,\n            intermediate_union2465_direct2461_unchanged_functions=2460,\n            intermediate_union2465_compare2444_unchanged_functions=2435,\n",
    1
  ],
  [
    "            original2461_or2444_cold_or_numerical_qualification_transferred=False)",
    "            original2461_or2444_cold_or_numerical_qualification_transferred=False,\n            native_int32_bitwise_private_functions=3, native_int32_bitwise_changed_functions=1,\n            native_int32_bitwise_command_callee_edits=1,\n            complete_original2465_and_bitwise2443_and_common2440_sources_reexecuted=True,\n            complete_original2465_bitwise2443_and_common2440_source_inverses_required=True,\n            strict_fixed2440_bitwise_patch_unmodified=True,\n            current_common2440_changed_functions=11, current_common2440_added_functions=28,\n            current_common2440_unchanged_functions=2429,\n            current_union2465_unchanged_functions=2464,\n            current_bitwise2443_unchanged_functions=2433,\n            current_direct2461_unchanged_functions=2459,\n            current_compare2444_unchanged_functions=2434,\n            int32_bitwise_opcode=158, int32_bitwise_version=1,\n            int32_bitwise_actions=[\"bitwise_and\", \"bitwise_or\", \"bitwise_xor\"],\n            int32_bitwise_input_dtype=7, int32_bitwise_output_dtype=7,\n            int32_bitwise_input_width=4, int32_bitwise_output_width=4,\n            int32_bitwise_geometry_width=8, int32_bitwise_same_dtype_no_gradient_only=True,\n            current_corrected_Int32_binary_and_empty_layout_reused=True,\n            original_I64_bitwise_math_layout_response_and_fallback_unchanged=True,\n            complete_original_I64_bitwise_inputs=2559, complete_original_I64_bitwise_action_calls=7677,\n            complete_original_I64_bitwise_successful_outputs=7485,\n            complete_original_I64_bitwise_broadcast_refusals=192,\n            complete_original_I64_bitwise_lifetimes=12,\n            complete_original_I64_bitwise_same_frame_successes=3,\n            complete_original_I64_bitwise_late_failures=8,\n            original_bitwise_resource_limit_bytes=56 << 20,\n            complete_original_I64_bitwise_resource_failures=3,\n            complete_original_I64_bitwise_resource_recoveries=3,\n            all_original_and_new_bitwise_full_private_reference_and_raw_Owner_gates_required=True,\n            complete_original2465_direct_layout_comparison_and_prior_populations_required=True,\n            actual_same_Owner_direct_layout_AD_comparison_bitwise_both_orders_required=True,\n            original2465_or2443_source_cold_or_numerical_qualification_transferred=False)",
    1
  ],
  [
    "\"\"\"Reconstruct whole2465 and strict fixed2440 bitwise sources, then cold-build their exact2468 union twice.\"\"\"",
    "\"\"\"Reconstruct all complete union sources, remove exactly two proved dead blocks, and cold-build full2468 twice.\"\"\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v2",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\")\n",
    "        cfg2468_intermediate = stage(\"bitwise2468\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"nested-options-int32-public-ad-direct-layout-compare-bitwise-2468-v1\"",
    "\"nested-options-int32-public-ad-direct-layout-compare-bitwise-CFG-2468-v2\"",
    1
  ],
  [
    "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2468_BITWISE_CFG_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "FAIL_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_BUILD",
    "FAIL_COMPLETE2468_BITWISE_CFG_BUILD",
    1
  ],
  [
    "            current_union2465_unchanged_functions=2464,",
    "            intermediate_bitwise2468_union2465_unchanged_functions=2464,",
    1
  ],
  [
    "            current_direct2461_unchanged_functions=2459,",
    "            intermediate_bitwise2468_direct2461_unchanged_functions=2459,",
    1
  ],
  [
    "            original2465_or2443_source_cold_or_numerical_qualification_transferred=False)",
    "            original2465_or2443_source_cold_or_numerical_qualification_transferred=False,\n            complete_intermediate2468_source_reconstructed_before_CFG=True,\n            complete_intermediate2468_source_inverse_required=True,\n            native_CFG_changed_functions=2, native_CFG_added_functions=0,\n            current_union2465_changed_functions=3, current_union2465_unchanged_functions=2462,\n            current_direct2461_changed_functions=4, current_direct2461_unchanged_functions=2457,\n            complete_corrected2465_source_independently_reconstructed=True,\n            complete_CFG_and_bitwise_source_transformations_commute=True,\n            all2468_function_CFGs_have_only_reachable_blocks=True,\n            all_original_reachable_instruction_bytes_and_callable_ABIs_unchanged=True,\n            original_failed2461_source_and_build_not_reclassified=True,\n            unit_compiler_AB_qualification_not_transferred=True,\n            dense_bound_operand_layout_IEEE_correction_not_in_this_image=True,\n            complete_current_source_and_same_image_numeric_and_resource_gates_required=True)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("bitwise2468_whole_original2465_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived, positions = original, []
    intermediate = None
    intermediate_position_count = None
    for edit_index, (before, after, count) in enumerate(EDITS):
        a, b = before.encode(), after.encode()
        assert type(count) is int and count > 0 and a != b and derived.count(a) == count
        cursor = 0
        for _ in range(count):
            position = derived.index(a, cursor)
            derived = derived[:position] + b + derived[position + len(a):]
            positions.append((position, a, b))
            cursor = position + len(b)
        if edit_index + 1 == INTERMEDIATE_EDITS:
            intermediate = derived
            intermediate_position_count = len(positions)
            assert len(intermediate) == 50856 and hashlib.sha256(intermediate).hexdigest() == INTERMEDIATE_SHA
    assert intermediate is not None and intermediate_position_count is not None
    inverse_intermediate = derived
    for position, before, after in reversed(positions[intermediate_position_count:]):
        assert inverse_intermediate[position:position + len(after)] == after
        inverse_intermediate = inverse_intermediate[:position] + before + inverse_intermediate[position + len(after):]
    assert inverse_intermediate == intermediate
    inverse = derived
    for position, before, after in reversed(positions):
        assert inverse[position:position + len(after)] == after
        inverse = inverse[:position] + before + inverse[position + len(after):]
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.builder-derivation.v2",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2465_and_every_ancestor_source_and_admission_reexecuted=True,
        complete_original2465_bitwise2443_and_common2440_source_inverses_required=True,
        strict_fixed2440_bitwise_patch_unmodified=True,
        historical_intermediate_function_counts_explicitly_scoped=True,
        complete_original_reachable_direct_layout_comparison_and_full_Owner10_19_bodies_preserved=True,
        all_original_and_new_same_image_populations_and_explicit_domain_migrations_required=True,
        original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged_required=True,
        complete_actual_planner_units_bound_without_a_fixed_count=True,
        full_original_I64_bitwise2559_7677_lifetime_rollback_and_resource_matrix_required=True,
        full_new_Int32_bitwise_actual_private_reference_and_physical_Owner_replay_required=True,
        complete_intermediate2468_builder_inverse=True,
        complete_intermediate2468_builder_identity=dict(bytes=len(intermediate), sha256=INTERMEDIATE_SHA),
        complete_intermediate2468_builder_edit_count=INTERMEDIATE_EDITS,
        complete_CFG_builder_edit_count=len(EDITS)-INTERMEDIATE_EDITS,
        both_full_builder_body_inverses_verified=True,
        complete_two_dead_blocks_only_and_full2468_CFG_required=True,
        complete_original_failed2461_build_not_reclassified=True,
        actual_unit_compiler_AB_does_not_qualify_whole_image=True,
        numerical_qualification_transferred=False)
