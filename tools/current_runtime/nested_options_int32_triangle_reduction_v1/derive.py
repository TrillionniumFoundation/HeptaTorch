"""Derive the full2400 cold coordinator from the complete2388 builder without deleting any old stage."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_triangle_v1/derive.py"
PREVIOUS_SHA = "29597099e47ee248ca12289cfb404d441387508097fa788dac533d0d272e5ca5"
ORIGINAL_SHA = "52424e734a8450a37f8a6ef536e2a977409c66228f6df313832ea9125832b117"
DERIVED_SHA = "94fe90b105ae7a12c45087ab628bdf0c25b0868eb560a63a066bad60b79b12b4"
EDITS = [
  [
    "\"\"\"Reconstruct the complete2384 union and cold-build private Int32 tril/triu on the full graph and binary image.\"\"\"",
    "\"\"\"Reconstruct the full2388 parent and complete2396 sibling and cold-build their2400 native union.\"\"\""
  ],
  [
    "FUNCTIONS = 2388\nPREFIX = \"hianestedint32triangle\"",
    "FUNCTIONS = 2400\nPREFIX = \"hianestedint32trianglereduction\""
  ],
  [
    "schema=\"heptatorch.nested-options-int32-triangle.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-triangle-reduction.cold-build.v1\", status=\"BUILDING\","
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_triangle_v1/derive.py\", \"29597099e47ee248ca12289cfb404d441387508097fa788dac533d0d272e5ca5\")\n        capture(CURRENT / \"nested_options_int32_triangle_v1/build.py\", \"d99a41635eaf5f4bbb3a82da94373a1c0cef4b4d0fa09ec1b760dcc617ad86f8\")\n"
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_triangle_v1\",\n            [\"--parent\", union_source, \"--parent-admission\", output / \"binarytrianglead2384/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_SOURCE_INVERSES\")\n",
    "        int32_triangle_source = stage(\"int32triangle2388\", \"nested_options_int32_triangle_v1\",\n            [\"--parent\", union_source, \"--parent-admission\", output / \"binarytrianglead2384/source-admission.json\"],\n            2388, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_triangle_reduction_v1\",\n            [\"--parent\", int32_triangle_source, \"--parent-admission\", output / \"int32triangle2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_SOURCE_INVERSES\")\n"
  ],
  [
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-triangle-2388-v1\",",
    "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-triangle-reduction-2400-v1\","
  ],
  [
    "status=\"PASS_NESTED_OPTIONS_INT32_TRIANGLE_NATIVE_BUILD_ONLY\", native_application_built=True,",
    "status=\"PASS_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_NATIVE_BUILD_ONLY\", native_application_built=True,"
  ],
  [
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_TRIANGLE_BUILD\", error_type=type(error).__name__, error=str(error))",
    "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_BUILD\", error_type=type(error).__name__, error=str(error))"
  ],
  [
    "            original_six_dtype_and_new_Int32_triangle_same_image_regressions_required=True)",
    "            original_six_dtype_and_new_Int32_triangle_same_image_regressions_required=True,\n            native_int32_reduction_imported_functions=11, native_int32_reduction_fallback_aliases=1,\n            native_int32_reduction_changed_existing_functions=1,\n            original_I64_reduction_bodies_unchanged=True, native_int32_reduction_no_gradient_only=True,\n            complete_triangle2388_reduction2396_and_common2384_inverses_required=True,\n            original_I64_and_full_new_Int32_reduction_same_image_regressions_required=True)"
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_triangle_reduction_complete_previous_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-triangle-reduction.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_triangle2388_and_all_original_ancestors_reconstructed=True,
        independent_reduction2396_and_common2384_source_inverses_required=True,
        numerical_qualification_transferred=False)
