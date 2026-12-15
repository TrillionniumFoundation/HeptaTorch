"""Derive the complete2371 cold coordinator from the unshortened2366 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_triangle_v1/derive.py"
PREVIOUS_SHA = "8d0782df4e0bea486622d572308797e2473874ba8a48846b91d2ecc15a3618b4"
ORIGINAL_SHA = "b19d9df57b412f3d6916899ee5858e53d280258f679f061be9cf1cf428239dfb"
DERIVED_SHA = "9e852355da4b6b3f97e7d5865f52fb7e015a41af7d11764e0d9be723239b5cdb"
EDITS = [
    [
        "\"\"\"Reconstruct the entire Int32-2360 parent and cold-build the complete no-gradient triangle successor.\"\"\"",
        "\"\"\"Reconstruct the complete triangular2366 parent and cold-build native signed Int32 unary operations.\"\"\""
    ],
    [
        "FUNCTIONS = 2366\nPREFIX = \"hianestedtriangle\"",
        "FUNCTIONS = 2371\nPREFIX = \"hianestedint32unary\""
    ],
    [
        "schema=\"heptatorch.nested-options-triangle.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-unary.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_triangle_v1/derive.py\", \"8d0782df4e0bea486622d572308797e2473874ba8a48846b91d2ecc15a3618b4\")\n        capture(CURRENT / \"nested_options_triangle_v1/build.py\", \"30eb91e705285a64fcdc273c4adaaa5463c89f9dbde503a020c2fab4b76dc7c3\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_triangle_v1\",\n            [\"--parent\", int32_source, \"--parent-admission\", output / \"int322360/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES\")\n",
        "        triangle_source = stage(\"triangle2366\", \"nested_options_triangle_v1\",\n            [\"--parent\", int32_source, \"--parent-admission\", output / \"int322360/source-admission.json\"],\n            2366, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_unary_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-triangle-2366-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-unary-2371-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_INT32_UNARY_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_TRIANGLE_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_UNARY_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_forward4944_same_image_regression_required=True)",
        "            original_forward4944_same_image_regression_required=True,\n            native_unary_imported_functions=5, native_unary_changed_existing_functions=1,\n            native_unary_no_gradient_only=True,\n            original_I64_and_Int32_complete_same_image_regressions_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_unary_previous_complete_triangle_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-unary.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2366_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
