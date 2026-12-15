"""Derive the full2405 cold coordinator from the complete2400 builder without deleting any old stage."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_triangle_reduction_v1/derive.py"
PREVIOUS_SHA = "426e75ca849d266bd9d250d373edbf06b64800d61f817619004c03781225b17f"
ORIGINAL_SHA = "94fe90b105ae7a12c45087ab628bdf0c25b0868eb560a63a066bad60b79b12b4"
DERIVED_SHA = "adefd23b1e0c3518da040b62931ed13fe0df190d3aa91686c8562438596fb911"
EDITS = [
  [
    "\"\"\"Reconstruct the full2388 parent and complete2396 sibling and cold-build their2400 native union.\"\"\"",
    "\"\"\"Reconstruct the complete2400 parent and cold-build genuine Int32 retained expand views.\"\"\""
  ],
  [
    "FUNCTIONS = 2400\nPREFIX = \"hianestedint32trianglereduction\"",
    "FUNCTIONS = 2405\nPREFIX = \"hianestedint32expand\""
  ],
  [
    "schema=\"heptatorch.nested-options-int32-triangle-reduction.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-expand.cold-build.v1\", status=\"BUILDING\","
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_triangle_reduction_v1/derive.py\", \"426e75ca849d266bd9d250d373edbf06b64800d61f817619004c03781225b17f\")\n        capture(CURRENT / \"nested_options_int32_triangle_reduction_v1/build.py\", \"79262a48643bb8ac2b3cf446a7587a7bdc4854a67576a6b8638b9d069cea2eca\")\n"
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_triangle_reduction_v1\",\n            [\"--parent\", int32_triangle_source, \"--parent-admission\", output / \"int32triangle2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_SOURCE_INVERSES\")\n",
    "        int32_reduction_source = stage(\"int32trianglereduction2400\", \"nested_options_int32_triangle_reduction_v1\",\n            [\"--parent\", int32_triangle_source, \"--parent-admission\", output / \"int32triangle2388/source-admission.json\"],\n            2400, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_expand_v1\",\n            [\"--parent\", int32_reduction_source, \"--parent-admission\", output / \"int32trianglereduction2400/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_SOURCE_INVERSES\")\n"
  ],
  [
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-triangle-reduction-2400-v1\",",
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-expand-2405-v1\","
  ],
  [
    "status=\"PASS_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_NATIVE_BUILD_ONLY\", native_application_built=True,",
    "status=\"PASS_NESTED_OPTIONS_INT32_EXPAND_NATIVE_BUILD_ONLY\", native_application_built=True,"
  ],
  [
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_BUILD\", error_type=type(error).__name__, error=str(error))",
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_EXPAND_BUILD\", error_type=type(error).__name__, error=str(error))"
  ],
  [
    "            original_I64_and_full_new_Int32_reduction_same_image_regressions_required=True)",
    "            original_I64_and_full_new_Int32_reduction_same_image_regressions_required=True,\n            native_int32_expand_private_functions=5, native_int32_expand_changed_existing_functions=1,\n            complete_int32_expand_root_policy_count=13, retained_int32_expand_real_root=True,\n            int32_expand_source_and_target_mixed_dispatch=True,\n            complete_original2400_and_all_ancestor_admissions_reexecuted=True,\n            original_expand_and_new_Int32_retained_view_same_image_regressions_required=True)"
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_expand_complete_previous_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-expand.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2400_and_all_original_ancestors_reconstructed=True,
        complete_true225_and_unchanged_root_Storage_Version_release_required=True,
        both_expand_as_mixed_dtype_directions_required=True,
        numerical_qualification_transferred=False)
