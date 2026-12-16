"""Whole original2461 builder, an explicit mapped/CFG layer, and two complete fresh cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_direct_layout_v1/derive.py"
PREVIOUS_SHA = "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035"
ORIGINAL_SHA = "7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a"
DERIVED_SHA = "f068987fd7cc98ce1d560171150468f0f1d0c77739dfd45378f756f9decfbdac"
EDITS = [
  [
    "\"\"\"Reconstruct all acquire2440 sources and cold-build real direct leaf layouts twice.\"\"\"",
    "\"\"\"Reconstruct whole2461, preserve real raw16 operand geometry, close CFG structure, and cold-build twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2461\n",
    "FUNCTIONS = 2462\n",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicaddirectlayout\"",
    "PREFIX = \"hianestedint32publicaddirectieee\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-direct-ieee.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_v1/derive.py\", \"c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035\")\n        capture(CURRENT / \"nested_options_int32_public_ad_direct_layout_v1/build.py\", \"483e21adf6143eca6325c8284c3b0a75e7e705cc695fbc2d69b213d4ed143489\")\n",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_layout_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\")\n",
    "        direct_parent = stage(\"direct2461\", \"nested_options_int32_public_ad_direct_layout_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            2461, \"PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_direct_ieee_v1\",\n            [\"--parent\", direct_parent, \"--parent-admission\", output / \"direct2461/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-direct-layout-2461-v1\"",
    "\"--name\", \"nested-options-int32-public-ad-direct-ieee-2462-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2462_DIRECT_IEEE_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2461_DIRECT_LAYOUT_BUILD\",",
    "status=\"FAIL_COMPLETE2462_DIRECT_IEEE_BUILD\",",
    1
  ],
  [
    "complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,",
    "intermediate_direct2461_complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,",
    1
  ],
  [
    "            original_acquire2440_cold_or_numerical_qualification_transferred=False)",
    "            original_acquire2440_cold_or_numerical_qualification_transferred=False,\n            native_direct_ieee_changed_functions=2, native_direct_ieee_private_functions=1,\n            native_structural_cfg_changed_functions=2, native_structural_cfg_private_functions=0,\n            final_changed_direct2461_functions=4, final_unchanged_direct2461_functions=2457,\n            complete_direct2461_source_and_full_admission_reexecuted=True,\n            complete_mapped2462_source_before_CFG_reconstructed=True,\n            complete_original_first_binding_copy_and_Version_policy_preserved=True,\n            complete_original_IEEE_pass_body_unchanged=True,\n            same_layout_calls_complete_original_IEEE_pass=True,\n            actual_bound_operand_geometry_preserved=True,\n            all_final_HIA_blocks_reachable=True,\n            direct2461_dead_blocks_preserved_only_in_intermediate_source=True,\n            complete_direct104_same_image_mathematical_migration_required=True,\n            original_direct2461_cold_or_numerical_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("direct_ieee2462_complete_original2461_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-direct-ieee.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        entire_direct2461_builder_and_every_original_ancestor_reconstructed=True,
        complete_original_direct2461_source_and_full_admission_reexecuted=True,
        complete_mapped2462_and_independent_CFG_inverses_required=True,
        all_original_first_binding_copy_Version_ownership_and_resource_limits_preserved=True,
        actual_mixed_operand_geometry_required_for_existing_gradient_accumulation=True,
        complete_current_source_CFG_entry_reachability_required=True,
        old2461_original_source_and_compile_failure_preserved=True,
        complete_actual_planner_units_bound_without_a_fixed_count=True,
        numerical_qualification_transferred=False)
