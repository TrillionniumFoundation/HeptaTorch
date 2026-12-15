"""Derive the complete2384 cold coordinator from the unshortened2380 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_triangle_ad_v1/derive.py"
PREVIOUS_SHA = "3c97ed1152df6c3556b75e91bca5bf8b917cbcbb2583fc3acf5f4c8023f2fbc6"
ORIGINAL_SHA = "15a2af6fd7d5c63173dbdf43df4cc5a86c4ecaf45e423e1533467874dd5c7822"
DERIVED_SHA = "87225cbb222137dc8e4ea15d14abab24a3c890da2352a3d95cde2117de7dd83d"
EDITS = [
    [
        "\"\"\"Reconstruct the complete nested/unary2371 parent and cold-build original60011 triangular graph integration.\"\"\"",
        "\"\"\"Reconstruct both complete sibling sources and cold-build signed Int32 binary plus original triangular AD.\"\"\""
    ],
    [
        "FUNCTIONS = 2380\nPREFIX = \"hianestedtrianglead\"",
        "FUNCTIONS = 2384\nPREFIX = \"hianestedbinarytrianglead\""
    ],
    [
        "schema=\"heptatorch.nested-options-triangle-ad.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-binary-triangle-ad.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_triangle_ad_v1/derive.py\", \"3c97ed1152df6c3556b75e91bca5bf8b917cbcbb2583fc3acf5f4c8023f2fbc6\")\n        capture(CURRENT / \"nested_options_triangle_ad_v1/build.py\", \"1ccd269d295a009b8baf52be0b9869502ea5987a8fb9fee75e12d3c60303e92c\")\n        capture(CURRENT / \"nested_options_int32_binary_v1/compose.py\", \"be480bdd21eb11c04a131c1d08b5796968f632eabbeaf32b36ca3a0f17cbca60\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_triangle_ad_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_SOURCE_INVERSES\")\n",
        "        triangle_ad_source = stage(\"trianglead2380\", \"nested_options_triangle_ad_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            2380, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_SOURCE_INVERSES\")\n        binary_source = stage(\"binary2375\", \"nested_options_int32_binary_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            2375, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_binary_triangle_ad_v1\",\n            [\"--binary-parent\", binary_source, \"--binary-admission\", output / \"binary2375/source-admission.json\",\n             \"--ad-parent\", triangle_ad_source, \"--ad-admission\", output / \"trianglead2380/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-triangle-ad-2380-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-binary-triangle-ad-2384-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_TRIANGLE_AD_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_BINARY_TRIANGLE_AD_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_TRIANGLE_AD_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_BINARY_TRIANGLE_AD_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            mixed_generic57_and_typed217_221_graphs_require_independent_tests=True)",
        "            mixed_generic57_and_typed217_221_graphs_require_independent_tests=True,\n            native_binary_imported_functions=4, native_binary_changed_existing_functions=1,\n            native_binary_same_dtype_no_gradient_only=True,\n            complete_binary2375_and_triangleAD2380_source_ancestries_reconstructed=True,\n            complete_binary2375_triangleAD2380_and_common2371_inverses_required=True,\n            original_I64_and_Int32_binary_complete_same_image_regressions_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("binary_triangle_ad_complete_previous_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-binary-triangle-ad.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_both_sibling_sources_and_all_original_ancestors_reconstructed=True,
        independent_common2371_binary2375_and_triangleAD2380_inverses_required=True,
        numerical_qualification_transferred=False)
