"""Derive the complete2388 cold coordinator from every byte of the complete2384 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_binary_triangle_ad_v1/derive.py"
PREVIOUS_SHA = "2a266a5e103412979cd31100599fa10da4eaab5a3e2ad5b76d3cba224eb136b7"
ORIGINAL_SHA = "87225cbb222137dc8e4ea15d14abab24a3c890da2352a3d95cde2117de7dd83d"
DERIVED_SHA = "b68a86f66074eaeb2fd8814d0f457dc8692a4dfa8b63e2c0865494b0eacea720"
EDITS = [
    [
        "\"\"\"Reconstruct both complete sibling sources and cold-build signed Int32 binary plus original triangular AD.\"\"\"",
        "\"\"\"Reconstruct the complete2384 parent and cold-build explicit F32 public AD version2.\"\"\""
    ],
    [
        "FUNCTIONS = 2384\nPREFIX = \"hianestedbinarytrianglead\"",
        "FUNCTIONS = 2388\nPREFIX = \"hianestedf32publicad\""
    ],
    [
        "schema=\"heptatorch.nested-options-binary-triangle-ad.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.f32-public-autograd-v2.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_binary_triangle_ad_v1/derive.py\", \"2a266a5e103412979cd31100599fa10da4eaab5a3e2ad5b76d3cba224eb136b7\")\n        capture(CURRENT / \"nested_options_binary_triangle_ad_v1/build.py\", \"6b44ebf5a0f6602b71a9dda956011d0c3d11c2aac8919bd566adcf5bbb091ad3\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_binary_triangle_ad_v1\",\n            [\"--binary-parent\", binary_source, \"--binary-admission\", output / \"binary2375/source-admission.json\",\n             \"--ad-parent\", triangle_ad_source, \"--ad-admission\", output / \"trianglead2380/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES\")\n",
        "        complete_parent = stage(\"binarytrianglead2384\", \"nested_options_binary_triangle_ad_v1\",\n            [\"--binary-parent\", binary_source, \"--binary-admission\", output / \"binary2375/source-admission.json\",\n             \"--ad-parent\", triangle_ad_source, \"--ad-admission\", output / \"trianglead2380/source-admission.json\"],\n            2384, \"PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"f32_public_autograd_v2\",\n            [\"--parent\", complete_parent, \"--parent-admission\", output / \"binarytrianglead2384/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-binary-triangle-ad-2384-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"f32-public-autograd-2388-v2\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_BINARY_TRIANGLE_AD_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_F32_PUBLIC_AD_V2_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_BINARY_TRIANGLE_AD_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_F32_PUBLIC_AD_V2_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_I64_and_Int32_binary_complete_same_image_regressions_required=True)",
        "            original_I64_and_Int32_binary_complete_same_image_regressions_required=True,\n            native_F32_public_AD_v2_added_functions=4, native_F32_public_AD_v2_changed_functions=1,\n            explicit_version2_only=True, original_version1_numeric_and_refusal_bodies_unchanged=True,\n            full2384_source_and_admission_reexecuted=True,\n            same_generic57_F32_engine_exposed_at217_and221=True,\n            Half_typed_VJP_triangle_traversal_extended=False,\n            original_and_new_complete_same_graph_regressions_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("f32_public_ad_v2_complete_previous_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.f32-public-autograd-v2.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        full2384_source_and_admission_reexecuted_before_extension=True,
        explicit_version2_only=True, original_version1_numerical_and_refusal_bodies_unchanged=True,
        Half_typed_VJP_triangle_traversal_extended=False,
        numerical_qualification_transferred=False)
