"""Derive the complete2380 cold coordinator from the unshortened2371 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_unary_v1/derive.py"
PREVIOUS_SHA = "1cd9b567b137607e3d2ed589c64e1cad018265b7159b85f93d90afe2b4eade80"
ORIGINAL_SHA = "9e852355da4b6b3f97e7d5865f52fb7e015a41af7d11764e0d9be723239b5cdb"
DERIVED_SHA = "15a2af6fd7d5c63173dbdf43df4cc5a86c4ecaf45e423e1533467874dd5c7822"
EDITS = [
    [
        "\"\"\"Reconstruct the complete triangular2366 parent and cold-build native signed Int32 unary operations.\"\"\"",
        "\"\"\"Reconstruct the complete nested/unary2371 parent and cold-build original60011 triangular graph integration.\"\"\""
    ],
    [
        "FUNCTIONS = 2371\nPREFIX = \"hianestedint32unary\"",
        "FUNCTIONS = 2380\nPREFIX = \"hianestedtrianglead\""
    ],
    [
        "schema=\"heptatorch.nested-options-int32-unary.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-triangle-ad.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_unary_v1/derive.py\", \"1cd9b567b137607e3d2ed589c64e1cad018265b7159b85f93d90afe2b4eade80\")\n        capture(CURRENT / \"nested_options_int32_unary_v1/build.py\", \"40ef14fa4dfa64463991a9309370fcf4f4590c016e15b3fd809e2a9acd4fc7d7\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_unary_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES\")\n",
        "        unary_source = stage(\"unary2371\", \"nested_options_int32_unary_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            2371, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_triangle_ad_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-unary-2371-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-triangle-ad-2380-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_UNARY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_TRIANGLE_AD_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_UNARY_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_TRIANGLE_AD_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_I64_and_Int32_complete_same_image_regressions_required=True)",
        "            original_I64_and_Int32_complete_same_image_regressions_required=True,\n            native_triangle_ad_imported_functions=5, native_triangle_ad_fallback_aliases=4,\n            native_triangle_ad_changed_existing_functions=6,\n            original_triangle_AD906_same_image_regression_required=True,\n            mixed_generic57_and_typed217_221_graphs_require_independent_tests=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("triangle_ad_previous_complete_unary_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-triangle-ad.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2371_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
