"""Whole2461 builder plus the exact2444 sibling and complete2465 union, with two original cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_direct_layout_v1/derive.py"
PREVIOUS_SHA = "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035"
ORIGINAL_SHA = "7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a"
DERIVED_SHA = "395ae38419fb69d3d669db9afd5f1a9ad4cbe9411710c7a3b229a5ddf05ddb8e"
EDITS = [
  [
    "\"\"\"Reconstruct all acquire2440 sources and cold-build real direct leaf layouts twice.\"\"\"",
    "\"\"\"Reconstruct both complete2440 descendants and cold-build their exact2465 union twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2461\n",
    "FUNCTIONS = 2465\n",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicaddirectlayout\"",
    "PREFIX = \"hianestedint32publicaddirectlayoutcompare\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout-compare.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_v1/derive.py\", \"c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_v1/build.py\", \"483e21adf6143eca6325c8284c3b0a75e7e705cc695fbc2d69b213d4ed143489\")\n",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\")\n",
    "        direct_parent = stage(\"direct2461\", \"nested_options_int32_public_ad_direct_layout_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            2461, \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\")\n        comparison_parent = stage(\"compare2444\", \"nested_options_int32_compare_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            2444, \"PASS_COMPLETE2444_INT32_COMPARE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_compare_v1\",\n            [\"--parent\", direct_parent, \"--parent-admission\", output / \"direct2461/source-admission.json\",\n             \"--comparison-parent\", comparison_parent,\n             \"--comparison-admission\", output / \"compare2444/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-direct-layout-2461-v1\"",
    "\"--name\", \"nested-options-int32-public-ad-direct-layout-compare-2465-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2461_DIRECT_LAYOUT_BUILD\",",
    "status=\"FAIL_COMPLETE2465_DIRECT_LAYOUT_COMPARE_BUILD\",",
    1
  ],
  [
    "            unchanged_acquire2440_functions=2431,",
    "            intermediate_direct2461_unchanged_acquire2440_functions=2431,",
    1
  ],
  [
    "            original_acquire2440_cold_or_numerical_qualification_transferred=False)",
    "            original_acquire2440_cold_or_numerical_qualification_transferred=False,\n            native_comparison_changed_functions=1, native_comparison_private_functions=4,\n            complete_original2461_and2444_sources_and_admissions_reexecuted=True,\n            complete_original2461_2444_and_common2440_source_inverses_required=True,\n            both_original_strict2440_patch_contracts_unmodified=True,\n            current_common2440_changed_functions=10, current_common2440_added_functions=25,\n            current_common2440_unchanged_functions=2430,\n            current_direct2461_unchanged_functions=2460,\n            current_compare2444_unchanged_functions=2435,\n            original_I64_comparison_math_Bool_layout_and_24MiB_resource_limit_preserved=True,\n            complete_original_I64_comparison_inputs=2566,\n            complete_original_I64_comparison_action_calls=15396,\n            complete_original_I64_comparison_resource_failures=6,\n            complete_original_I64_comparison_resource_recoveries=6,\n            original_comparison_resource_limit_bytes=24 << 20,\n            all_original_populations_and_both_new_domains_on_one_same_image_required=True,\n            actual_same_Owner_direct_layout_AD_and_Int32_comparison_both_orders_required=True,\n            native_int32_comparison_added_functions=4, native_int32_comparison_changed_functions=1,\n            native_int32_comparison_command_callee_edits=1,\n            intermediate_compare2444_unchanged_original_acquire2440_functions=2439,\n            int32_comparison_opcode=153, int32_comparison_version=1,\n            int32_comparison_actions=[\"eq\", \"ne\", \"lt\", \"le\", \"gt\", \"ge\"],\n            int32_comparison_input_dtype=7, int32_comparison_input_width=4,\n            int32_comparison_output_dtype=1, int32_comparison_output_width=1,\n            int32_comparison_geometry_width=8,\n            original_I64_comparison_math_and_Bool_layout_bodies_unchanged=True,\n            full_original_I64_comparison2566_inputs15396_calls_required=True,\n            full_original_I64_comparison8_raw_controls_required=True,\n            original_comparison24MiB6_allocation_failures_and6_recoveries_required=True,\n            full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required=True,\n            historical_compare2444_all_original_acquire2440_populations_required=True,\n            original_acquire2440_numerical_qualification_transferred=False,\n            original2461_or2444_cold_or_numerical_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("direct_compare2465_complete_direct2461_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived, positions = original, []
    for before, after, count in EDITS:
        a, b = before.encode(), after.encode()
        assert type(count) is int and count > 0 and a != b and derived.count(a) == count
        cursor = 0
        for _ in range(count):
            position = derived.index(a, cursor)
            derived = derived[:position] + b + derived[position + len(a):]
            positions.append((position, a, b))
            cursor = position + len(b)
    inverse = derived
    for position, before, after in reversed(positions):
        assert inverse[position:position + len(after)] == after
        inverse = inverse[:position] + before + inverse[position + len(after):]
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        entire_acquire2440_builder_and_every_original_ancestor_reconstructed=True,
        complete_original_acquire2440_source_and_full_admission_reexecuted=True,
        complete_original_acquire2440_source_inverse_required=True,
        historical_original_C_only_gradient_Version_and_domain_claims_explicitly_scoped=True,
        new_noncontiguous_direct_leaf_source_and_explicit_current_domain_migration_required=True,
        new_public_noncontiguous_view_domain_not_enabled=True,
        all_original_unaffected_typed_binary_layout_reduction_clone_and_Owner_obligations_retained=True,
        all_original_resource_limits_and_unchanged_populations_required=True,
        original20MiB_and128MiB_limits_unchanged_required=True,
        complete_actual_planner_units_bound_without_a_fixed_count=True,
        complete_original2461_and2444_and_common2440_sources_reexecuted=True,
        both_original_strict2440_patch_contracts_unmodified=True,
        complete_both_siblings_and_common_whole_source_inverses_required=True,
        full_I64_comparison_2566_15396_and24MiB_six_fail_six_recover_preserved=True,
        all_new_Int32_comparison_and_direct_layout_same_image_populations_required=True,
        numerical_qualification_transferred=False)
