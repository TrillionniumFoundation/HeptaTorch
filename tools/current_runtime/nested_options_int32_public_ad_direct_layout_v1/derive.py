"""Whole acquire2440 builder followed by one direct-layout layer and two complete fresh cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_acquire_v1/derive.py"
PREVIOUS_SHA = "37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e"
ORIGINAL_SHA = "9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269"
DERIVED_SHA = "7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a"
EDITS = [
  [
    "\"\"\"Reconstruct the whole typed2440 source and cold-build explicit public acquire without changing getters.\"\"\"",
    "\"\"\"Reconstruct all acquire2440 sources and cold-build real direct leaf layouts twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2440\n",
    "FUNCTIONS = 2461\n",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicadacquire\"",
    "PREFIX = \"hianestedint32publicaddirectlayout\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_acquire_v1/derive.py\", \"37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e\")\n        capture(CURRENT / \"nested_options_int32_public_ad_acquire_v1/build.py\", \"2f8c0e9c21c6ac36454c1d9d210785ff8d78d2c33b0331fbc9a14230c3319313\")\n",
    1
  ],
  [
    "        typed_parent = stage(\"typed2440\", \"nested_options_int32_public_ad_typed_triangle_v1\",\n            [\"--parent\", clone_parent, \"--parent-admission\", output / \"clone2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_acquire_v1\",\n            [\"--parent\", typed_parent, \"--parent-admission\", output / \"typed2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\")\n",
    "        typed_parent = stage(\"typed2440\", \"nested_options_int32_public_ad_typed_triangle_v1\",\n            [\"--parent\", clone_parent, \"--parent-admission\", output / \"clone2413/source-admission.json\"],\n            2440, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")\n        acquire_parent = stage(\"acquire2440\", \"nested_options_int32_public_ad_acquire_v1\",\n            [\"--parent\", typed_parent, \"--parent-admission\", output / \"typed2440/source-admission.json\"],\n            2440, \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-acquire-2440-v1\"",
    "\"--name\", \"nested-options-int32-public-ad-direct-layout-2461-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2440_PUBLIC_ACQUIRE_BUILD\",",
    "status=\"FAIL_COMPLETE2461_DIRECT_LAYOUT_BUILD\",",
    1
  ],
  [
    "typed_direct_first_gradient_version=0, typed_user_view_first_gradient_version=1,",
    "original_contiguous_direct_first_gradient_version=0, original_contiguous_user_view_first_gradient_version=1,",
    1
  ],
  [
    "direct_noncontiguous_leaf_implementation_still_missing=True,",
    "intermediate_acquire2440_direct_noncontiguous_leaf_implementation_still_missing=True,",
    1
  ],
  [
    "unchanged_original_typed2440_functions=2439,",
    "intermediate_acquire2440_unchanged_original_typed2440_functions=2439,",
    1
  ],
  [
    "all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged=True,",
    "intermediate_acquire2440_all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged=True,",
    1
  ],
  [
    "full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required=True,",
    "historical_acquire2440_full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required=True,",
    1
  ],
  [
    "            original_typed2440_cold_or_numerical_qualification_transferred=False)",
    "            original_typed2440_cold_or_numerical_qualification_transferred=False,\n            native_direct_layout_changed_functions=9, native_direct_layout_private_functions=21,\n            native_direct_layout_authored_helpers=9, native_direct_layout_complete_parent_clones=12,\n            unchanged_acquire2440_functions=2431,\n            complete_acquire2440_source_sha256=\"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e\",\n            complete_original_acquire2440_source_and_admission_reexecuted=True,\n            complete_original_acquire2440_source_inverse_required=True,\n            complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,\n            complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,\n            new_noncontiguous_direct_leaf_source_present=True,\n            new_noncontiguous_public_user_view_source_present=False,\n            current_first_gradient_Version_depends_on_actual_leaf_layout=True,\n            no_gradient_Version_reset_or_synthetic_Tensor_identity=True,\n            old_global_gradient_optimizer_parameter_domain_unchanged=True,\n            original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,\n            original_frozen_refusal_sources_and_history_must_remain_unchanged=True,\n            complete_original_unaffected_populations_and_current_layout_192_reference_required=True,\n            complete_original_resource_limits_and_whole_Owner_rollback_required=True,\n            actual_final_planner_units_required_without_a_fixed_count=True,\n            original_acquire2440_cold_or_numerical_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("direct_layout2461_complete_acquire2440_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout.builder-derivation.v1",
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
        numerical_qualification_transferred=False)
