"""Derive the complete2366 cold coordinator from the unshortened2360 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_v1/derive.py"
PREVIOUS_SHA = "5c486e72cfe7243ea5fa60ce49121dd38b707fc83cbd3d69132383dc68b09a2a"
ORIGINAL_SHA = "ffa4ded18daedea3e2ac83f4b2c9e2230831ba47f07fba508af30a9105e80069"
DERIVED_SHA = "b19d9df57b412f3d6916899ee5858e53d280258f679f061be9cf1cf428239dfb"
EDITS = [
    [
        "\"\"\"Reconstruct all exact receiving and triangle donors and cold-build the complete Int32 fill successor.\"\"\"",
        "\"\"\"Reconstruct the entire Int32-2360 parent and cold-build the complete no-gradient triangle successor.\"\"\""
    ],
    [
        "FUNCTIONS = 2360\nPREFIX = \"hianestedint32\"",
        "FUNCTIONS = 2366\nPREFIX = \"hianestedtriangle\""
    ],
    [
        "schema=\"heptatorch.nested-options-int32.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-triangle.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_v1/derive.py\", \"5c486e72cfe7243ea5fa60ce49121dd38b707fc83cbd3d69132383dc68b09a2a\")\n        capture(CURRENT / \"nested_options_int32_v1/build.py\", \"3af7a21363326302c05b668109a8f512f8e5669d48de80463c9c522332fb8e3a\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_v1\",\n            [\"--parent\", logical_source, \"--parent-admission\", output / \"logical2345/source-admission.json\",\n             \"--captured\", captured_source, \"--owned\", owned_source,\n             \"--triangle-base\", triangle_base,\n             \"--triangle-base-admission\", output / \"triangle2305/source-admission.json\",\n             \"--indices\", index_donor, \"--indices-admission\", output / \"indices2313/source-admission.json\",\n             \"--donor\", int32_donor, \"--donor-admission\", output / \"int32donor2323/source-admission.json\",\n             \"--triangle\", triangle_donor, \"--triangle-admission\", output / \"triangle2322/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES\")\n",
        "        int32_source = stage(\"int322360\", \"nested_options_int32_v1\",\n            [\"--parent\", logical_source, \"--parent-admission\", output / \"logical2345/source-admission.json\",\n             \"--captured\", captured_source, \"--owned\", owned_source,\n             \"--triangle-base\", triangle_base,\n             \"--triangle-base-admission\", output / \"triangle2305/source-admission.json\",\n             \"--indices\", index_donor, \"--indices-admission\", output / \"indices2313/source-admission.json\",\n             \"--donor\", int32_donor, \"--donor-admission\", output / \"int32donor2323/source-admission.json\",\n             \"--triangle\", triangle_donor, \"--triangle-admission\", output / \"triangle2322/source-admission.json\"],\n            2360, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_triangle_v1\",\n            [\"--parent\", int32_source, \"--parent-admission\", output / \"int322360/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-2360-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-triangle-2366-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_TRIANGLE_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_six_dtype_full_same_image_regressions_required=True)",
        "            original_six_dtype_full_same_image_regressions_required=True,\n            native_triangle_imported_functions=5, native_triangle_router_aliases=1,\n            native_triangle_changed_existing_functions=1, native_triangle_no_gradient_only=True,\n            original_forward4944_same_image_regression_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("triangle_previous_complete_int32_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-triangle.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2360_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
