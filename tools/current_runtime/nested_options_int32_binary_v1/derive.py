"""Derive the complete2375 cold coordinator from the unshortened2371 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_unary_v1/derive.py"
PREVIOUS_SHA = "1cd9b567b137607e3d2ed589c64e1cad018265b7159b85f93d90afe2b4eade80"
ORIGINAL_SHA = "9e852355da4b6b3f97e7d5865f52fb7e015a41af7d11764e0d9be723239b5cdb"
DERIVED_SHA = "a8feaa62a37987e49b053eaff977bf355f90cb88f54d72c6fd09770b65dcbf30"
EDITS = [
    [
        "\"\"\"Reconstruct the complete triangular2366 parent and cold-build native signed Int32 unary operations.\"\"\"",
        "\"\"\"Reconstruct the complete unary2371 parent and cold-build native signed Int32 default binary operations.\"\"\""
    ],
    [
        "FUNCTIONS = 2371\nPREFIX = \"hianestedint32unary\"",
        "FUNCTIONS = 2375\nPREFIX = \"hianestedint32binary\""
    ],
    [
        "schema=\"heptatorch.nested-options-int32-unary.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-binary.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_unary_v1/derive.py\", \"1cd9b567b137607e3d2ed589c64e1cad018265b7159b85f93d90afe2b4eade80\")\n        capture(CURRENT / \"nested_options_int32_unary_v1/build.py\", \"40ef14fa4dfa64463991a9309370fcf4f4590c016e15b3fd809e2a9acd4fc7d7\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_unary_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES\")\n",
        "        unary_source = stage(\"unary2371\", \"nested_options_int32_unary_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            2371, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_binary_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-unary-2371-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-binary-2375-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_UNARY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_INT32_BINARY_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_UNARY_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BINARY_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_I64_and_Int32_complete_same_image_regressions_required=True)",
        "            original_I64_and_Int32_complete_same_image_regressions_required=True,\n            native_binary_imported_functions=4, native_binary_changed_existing_functions=1,\n            native_binary_same_dtype_no_gradient_only=True,\n            original_I64_and_Int32_binary_complete_same_image_regressions_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_binary_previous_complete_unary_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-binary.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2371_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
