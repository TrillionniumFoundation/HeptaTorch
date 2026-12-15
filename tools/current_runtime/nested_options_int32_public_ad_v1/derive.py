"""Derive the entire2409 two-cold coordinator without removing any complete2405 source stage."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_expand_v1/derive.py"
PREVIOUS_SHA = "1b07e30d6973b46da0f20849b7fb619e7989485d01d0d5a55d72b7d9ad4ad39f"
ORIGINAL_SHA = "adefd23b1e0c3518da040b62931ed13fe0df190d3aa91686c8562438596fb911"
DERIVED_SHA = "cd09af248fa85654b24874fa8dd4043f2b0cbe522268bd1443985d5f1b8e34e5"
EDITS = [
  [
    "\"\"\"Reconstruct the complete2400 parent and cold-build genuine Int32 retained expand views.\"\"\"",
    "\"\"\"Reconstruct complete2405 and original F32 public AD2388 over the exact2384 common source.\"\"\""
  ],
  [
    "FUNCTIONS = 2405\nPREFIX = \"hianestedint32expand\"",
    "FUNCTIONS = 2409\nPREFIX = \"hianestedint32publicad\""
  ],
  [
    "schema=\"heptatorch.nested-options-int32-expand.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad.cold-build.v1\", status=\"BUILDING\","
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_expand_v1/derive.py\", \"1b07e30d6973b46da0f20849b7fb619e7989485d01d0d5a55d72b7d9ad4ad39f\")\n        capture(CURRENT / \"nested_options_int32_expand_v1/build.py\", \"faf6de211008687d82d439e69fdc04a308fb9edae7420bba397785d92fe6fe5a\")\n"
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_expand_v1\",\n            [\"--parent\", int32_reduction_source, \"--parent-admission\", output / \"int32trianglereduction2400/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_SOURCE_INVERSES\")\n",
    "        int32_expand_source = stage(\"int32expand2405\", \"nested_options_int32_expand_v1\",\n            [\"--parent\", int32_reduction_source, \"--parent-admission\", output / \"int32trianglereduction2400/source-admission.json\"],\n            2405, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_SOURCE_INVERSES\")\n        f32_public_ad_source = stage(\"f32publicad2388\", \"f32_public_autograd_v2\",\n            [\"--parent\", union_source, \"--parent-admission\", output / \"binarytrianglead2384/source-admission.json\"],\n            2388, \"PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_v1\",\n            [\"--parent\", int32_expand_source, \"--parent-admission\", output / \"int32expand2405/source-admission.json\",\n             \"--ad-parent\", f32_public_ad_source, \"--ad-admission\", output / \"f32publicad2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES\")\n"
  ],
  [
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-expand-2405-v1\",",
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-2409-v1\","
  ],
  [
    "status=\"PASS_NESTED_OPTIONS_INT32_EXPAND_NATIVE_BUILD_ONLY\", native_application_built=True,",
    "status=\"PASS_NESTED_OPTIONS_INT32_PUBLIC_AD_NATIVE_BUILD_ONLY\", native_application_built=True,"
  ],
  [
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_EXPAND_BUILD\", error_type=type(error).__name__, error=str(error))",
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_PUBLIC_AD_BUILD\", error_type=type(error).__name__, error=str(error))"
  ],
  [
    "            original_expand_and_new_Int32_retained_view_same_image_regressions_required=True)",
    "            original_expand_and_new_Int32_retained_view_same_image_regressions_required=True,\n            native_F32_public_AD_original_gateway_and_emitter_functions=3,\n            native_F32_public_AD_current_dispatch_fallbacks=1,\n            native_F32_public_AD_changed_existing_functions=1,\n            complete_original2405_and_F32_2388_source_inverses_required=True,\n            common2384_source_and_admission_identical=True,\n            complete_60016_and_all_original_dispatch_routes_retained=True,\n            F32_public_AD_request_version=2, F32_public_AD_rank_bounds=[2, 4],\n            original_F32_version1_and_Half_BFloat16_kernels_unchanged=True,\n            original_F32_5436_same_graph_and_boundary_lifetimes_required=True,\n            full_mixed_new_public_F32_and_Int32_same_session_controls_required=True,\n            native_F32_public_AD_v2_added_functions=4,\n            native_F32_public_AD_v2_changed_functions=1,\n            explicit_version2_only=True,\n            original_version1_numeric_and_refusal_bodies_unchanged=True,\n            full2384_source_and_admission_reexecuted=True,\n            same_generic57_F32_engine_exposed_at217_and221=True,\n            Half_typed_VJP_triangle_traversal_extended=False,\n            original_and_new_complete_same_graph_regressions_required=True)"
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("publicad2409_original2405_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert a != b and derived.count(a) == 1 and b not in derived, before
        derived = derived.replace(a, b, 1)
    inverse = derived
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        assert inverse.count(b) == 1, after
        inverse = inverse.replace(b, a, 1)
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2405_and_all_ancestor_stages_preserved=True,
        complete_original_F32_2388_donor_reconstructed=True,
        common2384_source_and_admission_bytes_equal_required=True,
        complete_60016_dispatch_retained_in_new_F32_fallback_required=True,
        numerical_qualification_transferred=False)
