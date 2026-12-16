"""Derive complete2469 from the entire corrected2468 builder with strict whole-file inverses."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py"
PREVIOUS_SHA = "a54916a2c7c5ab91d7f34b2c0cf35e88965fd71a1db9cf8e27733589f6d441d8"
ORIGINAL_SHA = "33af453022599395419795e752496500450d922e813453cb201aa90b1f693458"
DERIVED_SHA = "2191bebe2ac1e9a6242c1d69f45d286fd4c32909f9b12a2888c81349bfd24cdf"
EDITS = [
  [
    "\"\"\"Reconstruct all complete union sources, remove exactly two proved dead blocks, and cold-build full2468 twice.\"\"\"",
    "\"\"\"Reconstruct whole2468 and mapped2462, merge their disjoint deltas, and cold-build complete2469 twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2468\n",
    "FUNCTIONS = 2469\n",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicaddirectlayoutcomparebitwise\"",
    "PREFIX = \"hianestedint32publicaddirectieeecomparebitwise\"",
    1
  ],
  [
    "\"heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.cold-build.v2\"",
    "\"heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.cold-build.v1\"",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py\", \"a54916a2c7c5ab91d7f34b2c0cf35e88965fd71a1db9cf8e27733589f6d441d8\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/build.py\", \"399657a1586ede7d48f3dd77d41db098d870773d423c55b8e443694d9384c48e\")\n",
    1
  ],
  [
    "        cfg2468_intermediate = stage(\"bitwise2468\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES\")\n",
    "        cfg2468_intermediate = stage(\"bitwise2468\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            2468, \"PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES\")\n        ieee2469_parent = stage(\"union2468\", \"nested_options_int32_public_ad_direct_layout_compare_bitwise_v1\",\n            [\"--parent\", union_parent, \"--parent-admission\", output / \"union2465/source-admission.json\",\n             \"--bitwise-parent\", bitwise_source,\n             \"--bitwise-admission\", output / \"bitwise2443/source-admission.json\"],\n            2468, \"PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES\")\n        ieee2469_sibling = stage(\"ieee2462\", \"nested_options_int32_public_ad_direct_ieee_v1\",\n            [\"--parent\", direct_parent, \"--parent-admission\", output / \"direct2461/source-admission.json\"],\n            2462, \"PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1\",\n            [\"--parent\", ieee2469_parent, \"--parent-admission\", output / \"union2468/source-admission.json\",\n             \"--ieee-parent\", ieee2469_sibling, \"--ieee-admission\", output / \"ieee2462/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"nested-options-int32-public-ad-direct-layout-compare-bitwise-CFG-2468-v2\"",
    "\"nested-options-int32-public-ad-direct-ieee-compare-bitwise-2469-v1\"",
    1
  ],
  [
    "PASS_COMPLETE2468_BITWISE_CFG_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "FAIL_COMPLETE2468_BITWISE_CFG_BUILD",
    "FAIL_COMPLETE2469_IEEE_COMPARE_BITWISE_BUILD",
    1
  ],
  [
    "            current_common2440_changed_functions=11, current_common2440_added_functions=28,",
    "            current_common2440_changed_functions=11, intermediate_union2468_common2440_added_functions=28,",
    1
  ],
  [
    "            current_union2465_changed_functions=3, current_union2465_unchanged_functions=2462,\n            current_direct2461_changed_functions=4, current_direct2461_unchanged_functions=2457,\n            complete_corrected2465_source_independently_reconstructed=True,\n            complete_CFG_and_bitwise_source_transformations_commute=True,\n            all2468_function_CFGs_have_only_reachable_blocks=True,\n            all_original_reachable_instruction_bytes_and_callable_ABIs_unchanged=True,\n            original_failed2461_source_and_build_not_reclassified=True,\n            unit_compiler_AB_qualification_not_transferred=True,\n            dense_bound_operand_layout_IEEE_correction_not_in_this_image=True,\n            complete_current_source_and_same_image_numeric_and_resource_gates_required=True)",
    "            intermediate_union2468_union2465_changed_functions=3, intermediate_union2468_union2465_unchanged_functions=2462,\n            intermediate_union2468_direct2461_changed_functions=4, intermediate_union2468_direct2461_unchanged_functions=2457,\n            complete_corrected2465_source_independently_reconstructed=True,\n            complete_CFG_and_bitwise_source_transformations_commute=True,\n            intermediate_union2468_all_function_CFGs_have_only_reachable_blocks=True,\n            intermediate_CFG2468_all_original_reachable_instruction_bytes_and_callable_ABIs_unchanged=True,\n            original_failed2461_source_and_build_not_reclassified=True,\n            unit_compiler_AB_qualification_not_transferred=True,\n            intermediate_union2468_dense_bound_operand_layout_IEEE_correction_not_in_this_image=True,\n            complete_current_source_and_same_image_numeric_and_resource_gates_required=True,\n            complete_original2468_and2462_sources_and_admissions_reexecuted=True,\n            complete_original2468_2462_and_corrected2461_source_inverses_required=True,\n            complete_original_failed2461_source_inverse_required=True,\n            mathematical_existing_functions_changed=2, mathematical_private_functions_added=1,\n            current_parent2468_unchanged_functions=2466,\n            current_parent2462_changed_functions=2, current_parent2462_added_functions=7,\n            current_parent2462_unchanged_functions=2460,\n            current_corrected2461_changed_functions=4, current_corrected2461_added_functions=8,\n            current_corrected2461_unchanged_functions=2457,\n            current_direct2461_changed_functions=6, current_direct2461_added_functions=8,\n            current_direct2461_unchanged_functions=2455,\n            current_union2465_changed_functions=5, current_union2465_added_functions=4,\n            current_union2465_unchanged_functions=2460,\n            current_common2440_added_functions=29,\n            complete_both_parent_constructions_commute_in_final_union_order=True,\n            strict_original_mathematical_and_CFG_parent_admissions_unmodified=True,\n            complete_original_operator_and_mapped_backward_transitive_bodies_preserved=True,\n            all2469_function_CFGs_have_only_reachable_blocks=True,\n            complete_original_same_layout_IEEE_body_preserved=True,\n            actual_existing_bound_operand_geometry_preserved=True,\n            dense_bound_operand_layout_IEEE_correction_present=True,\n            dense_bound_operand_layout_IEEE_correction_not_in_this_image=False,\n            original16_gradient_rows_require_exact_current_mathematical_migration=True,\n            full_current104_832_1664_and_original3104_same_image_gates_required=True,\n            all_original_comparison_bitwise_clone_and_resource_populations_required=True,\n            original2468_or2462_source_cold_or_numerical_qualification_transferred=False)",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1\",\n            [\"--parent\", ieee2469_parent, \"--parent-admission\", output / \"union2468/source-admission.json\",\n             \"--ieee-parent\", ieee2469_sibling, \"--ieee-admission\", output / \"ieee2462/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES\")\n",
    "        ieee2469_original_process_timeout = args.timeout\n        report[\"final_source_composition_budget\"] = dict(\n            schema=\"heptatorch.complete2469.final-source-composition-host-budget.v1\",\n            stage=\"composed\",original_process_timeout_seconds=ieee2469_original_process_timeout,\n            source_process_timeout_seconds=max(ieee2469_original_process_timeout,7200),\n            source_timeout_floor_seconds=7200,original_default_process_timeout_seconds=1800,\n            source_program=str((HERE / \"compose.py\").resolve(strict=True)),\n            original_failed_run=49772115422,restored_in_finally=False)\n        try:\n            args.timeout = report[\"final_source_composition_budget\"][\"source_process_timeout_seconds\"]\n            corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1\",\n                [\"--parent\", ieee2469_parent, \"--parent-admission\", output / \"union2468/source-admission.json\",\n                 \"--ieee-parent\", ieee2469_sibling, \"--ieee-admission\", output / \"ieee2462/source-admission.json\"],\n                FUNCTIONS, \"PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES\")\n        finally:\n            args.timeout = ieee2469_original_process_timeout\n            report[\"final_source_composition_budget\"][\"restored_process_timeout_seconds\"] = args.timeout\n            report[\"final_source_composition_budget\"][\"restored_in_finally\"] = True\n",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("ieee2469_entire_original2468_builder",PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert len(original) == 52319 and hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived, positions = original, []
    for before,after,count in EDITS:
        a,b = before.encode(),after.encode()
        assert type(count) is int and count > 0 and a != b and derived.count(a) == count
        cursor = 0
        for _ in range(count):
            position = derived.index(a,cursor)
            derived = derived[:position] + b + derived[position+len(a):]
            positions.append((position,a,b))
            cursor = position + len(b)
    original2469 = derived
    for before,after,count in reversed(EDITS[11:]):
        a,b = before.encode(),after.encode()
        assert original2469.count(b) == count
        original2469 = original2469.replace(b,a)
    assert len(original2469) == 55470 and hashlib.sha256(original2469).hexdigest() == \
        "a370fb6d589d1c87183a2bd6f5e7eab342c4d98b3dfa4bd285c41bd22dd151ab"
    inverse = derived
    for position,before,after in reversed(positions):
        assert inverse[position:position+len(after)] == after
        inverse = inverse[:position] + before + inverse[position+len(after):]
    literal_inverse = derived
    for before,after,count in reversed(EDITS):
        a,b = before.encode(),after.encode()
        assert literal_inverse.count(b) == count
        literal_inverse = literal_inverse.replace(b,a)
    assert inverse == literal_inverse == original
    assert len(derived) == 56495 and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived,dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.builder-derivation.v1",
        previous_builder_derivation=prior_proof,previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA,derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,complete_literal_and_position_inverses=True,
        edits=[dict(before=a,after=b,count=n) for a,b,n in EDITS],
        complete_original2468_builder_and_every_ancestor_reexecuted=True,
        complete_original2468_and_mapped2462_source_and_admission_inverses_required=True,
        original_corrected2461_and_frozen2461_common_inverses_required=True,
        strict_original_mathematical_patch_and_CFG_parent_domains_unchanged=True,
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        all_original_Owner10_19_clone_planner_and_resource_boundaries_preserved=True,
        complete_original_operator_and_mapped_backward_transitive_bodies_preserved=True,
        all_current_function_CFGs_checked_before_partition=True,
        actual_planner_units_dynamic_without_a_fixed_count=True,
        historical2468_IEEE_and_changed_count_claims_explicitly_scoped=True,
        current_operand_layout_math_source_present_without_qualification_transfer=True,
        every_original104_3104_comparison_bitwise_clone_and_resource_population_required=True,
        complete_original2469_host_budget_builder_inverse=True,
        complete_original2469_builder=dict(bytes=len(original2469),
            sha256="a370fb6d589d1c87183a2bd6f5e7eab342c4d98b3dfa4bd285c41bd22dd151ab"),
        complete_final_source_composition_budget=dict(
            stage="composed",source_program="nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py",
            minimum_host_seconds=7200,original_default_process_seconds=1800,
            original_timeout_restored_in_finally=True,
            exact_original_stage_argv_and_all_source_predicates_unchanged=True,
            all_other_source_native_compiler_and_resource_deadlines_unchanged=True,
            original_timed_out_run=49772115422),
        numerical_qualification_transferred=False)
