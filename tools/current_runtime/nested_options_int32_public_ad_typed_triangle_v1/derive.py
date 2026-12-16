"""Whole clone2413 coordinator with the complete2439 inverse and two final2440 cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_clone_v1/derive.py"
PREVIOUS_SHA = "3565cdee8ba9fc426a1d11629612b76160ca9ac8a7955c29e848af0e94b49d24"
ORIGINAL_SHA = "476473424c0bc2e21cc8ede6c3e3529b1615c064a64094a33a9a041f4ed10e87"
DERIVED_SHA = "ef1b42ae303283accfe8d59fec88f36bc5f756776df481eb7af7d5dafe3cb4d7"
EDITS = [
  [
    "\"\"\"Reconstruct the complete frozen2413 parent and cold-build one bounded pool-reserve successor.\"\"\"",
    "\"\"\"Reconstruct complete clone2413 and typed2435, restore whole2439, and cold-build direct-first2440.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2413\nPREFIX = \"hianestedint32publicadclone\"",
    "FUNCTIONS = 2440\nPREFIX = \"hianestedint32publicadtypedtriangle\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-clone.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-typed-triangle.cold-build.v2\", status=\"BUILDING\",",
    1
  ],
  [
    "    \"layout2413\": (2413, \"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\"),",
    "    \"layout2413\": (2413, \"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\"),\n    \"clone2413\": (2413, \"74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9\"),",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_clone_v1/derive.py\", \"3565cdee8ba9fc426a1d11629612b76160ca9ac8a7955c29e848af0e94b49d24\")\n        capture(CURRENT / \"nested_options_int32_public_ad_clone_v1/build.py\", \"090b6fcd15b33b1f72df546707a775c68e3ee18810bdcf6f94d23f3d01112694\")\n",
    1
  ],
  [
    "        layout_parent = stage(\"layout2413\", \"nested_options_int32_public_ad_capacity_layout_v1\",\n            [\"--parent\", capacity_source, \"--parent-admission\", output / \"capacity2409/source-admission.json\",\n             \"--layout-parent\", empty_source, \"--layout-admission\", output / \"binaryempty2379/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_clone_v1\",\n            [\"--parent\", layout_parent, \"--parent-admission\", output / \"layout2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CLONE_SOURCE_INVERSES\")\n",
    "        layout_parent = stage(\"layout2413\", \"nested_options_int32_public_ad_capacity_layout_v1\",\n            [\"--parent\", capacity_source, \"--parent-admission\", output / \"capacity2409/source-admission.json\",\n             \"--layout-parent\", empty_source, \"--layout-admission\", output / \"binaryempty2379/source-admission.json\"],\n            2413, \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\")\n        clone_parent = stage(\"clone2413\", \"nested_options_int32_public_ad_clone_v1\",\n            [\"--parent\", layout_parent, \"--parent-admission\", output / \"layout2413/source-admission.json\"],\n            2413, \"PASS_COMPLETE2413_CLONE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_typed_triangle_v1\",\n            [\"--parent\", clone_parent, \"--parent-admission\", output / \"clone2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-clone-2413-v1\"",
    "\"--name\", \"nested-options-int32-public-ad-typed-triangle-2440-v2\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2413_CLONE_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2440_TYPED_TRIANGLE_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2413_CLONE_BUILD\",",
    "status=\"FAIL_COMPLETE2440_TYPED_TRIANGLE_BUILD\",",
    1
  ],
  [
    "Half_typed_VJP_triangle_traversal_extended=False",
    "intermediate_clone2413_Half_typed_VJP_triangle_traversal_extended=False",
    1
  ],
  [
    "unchanged_original2413_functions=2412",
    "intermediate_clone2413_unchanged_original2413_functions=2412",
    1
  ],
  [
    "original_allocation_clone_migrate_release_ABI_and_bodies_unchanged=True",
    "intermediate_clone2413_original_allocation_clone_migrate_release_ABI_and_bodies_unchanged=True",
    1
  ],
  [
    "unchanged_capacity2409_parent_functions=2408",
    "intermediate_layout2413_unchanged_capacity2409_parent_functions=2408",
    1
  ],
  [
    "explicit_version2_only=True",
    "original_F32_public_AD_explicit_version2_only=True",
    1
  ],
  [
    "            original2413_numerical_qualification_transferred=False)",
    "            original2413_numerical_qualification_transferred=False,\n            native_typed_triangle_added_functions=27, native_typed_triangle_changed_functions=5,\n            native_typed_triangle_authored_helpers=12,\n            intermediate2439_native_typed_triangle_complete_clones=10,\n            native_typed_triangle_final_unchanged_original_clones=9,\n            native_typed_triangle_original_fallbacks=5, unchanged_clone2413_functions=2408,\n            complete_clone2413_typed2435_and_common2409_source_inverses_required=True,\n            complete_clone2413_parent_source_sha256=\"74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9\",\n            complete_clone_planner_and_all_four_private_binary_helpers_preserved=True,\n            complete_original_F32_paths_and_all_previous_public_versions_preserved=True,\n            typed_triangle60011_request_version=2, typed_backward217_221_request_version=3,\n            typed_triangle_dtypes=[5, 6], typed_triangle_storage_width=2,\n            typed_triangle_rank_bounds=[5, 64], typed_triangle_depth_max=64,\n            Half_typed_VJP_triangle_traversal_extended=True,\n            native_direct_first_changed_intermediate_functions=4,\n            native_direct_first_added_functions=1,\n            complete_intermediate2439_source_inverse_required=True,\n            complete_original_view_first_binding_scatter_and_IEEE_regions_preserved=True,\n            typed_direct_first_gradient_version=0, typed_user_view_first_gradient_version=1,\n            stable_per_triangle_origin_provenance_required=True,\n            direct_noncontiguous_leaf_implementation_still_missing=True,\n            original_and_new_typed_Storage_Version_IEEE_gradient_and_alias_gates_required=True,\n            all_original_and_new_typed_numerical_Owner_lifetime_and_resource_populations_required=True,\n            standalone_typed2435_cold_build_not_required=True,\n            no_separate2439_cold_build_required=True,\n            typed2440_numerical_or_actual_Torch_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("typedtriangle2440_complete_clone2413_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-typed-triangle.builder-derivation.v2",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_clone2413_typed2435_common2409_and_all_original_ancestors_reconstructed=True,
        exact_actual_clone2413_source_SHA_required=True,
        original_clone2413_intermediate_claims_scoped_without_weakening_predicates=True,
        complete_two_parent_and_common_source_inverses_required=True,
        all2408_unchanged_clone_bodies_and_actual_Owner10_19_required=True,
        complete_clone_planner_and_four_private_binary_helpers_preserved_required=True,
        intermediate2439_all26_typed_helpers_clones_aliases_and_five_complete_gateways_preserved_required=True,
        final2440_direct_first_four_body_and_one_helper_source_inverse_required=True,
        complete_intermediate2439_source_and_all_three_original_parent_inverses_required=True,
        complete_old_view_first_layout_scatter_and_IEEE_regions_preserved_required=True,
        no_separate2439_cold_build_required=True,
        original4944_and906_and_both12_resource_gates_required=True,
        original20MiB_and128MiB_limits_unchanged_required=True,
        all_original_and_new_typed_numeric_Owner_lifetime_resource_gates_required=True,
        numerical_qualification_transferred=False)
