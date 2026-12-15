"""Derive the complete2378 cold coordinator from the unshortened2375 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_binary_v1/derive.py"
PREVIOUS_SHA = "6e5ff2913159328aa43dd5817f4d332b66b882392c84b1fc47d51154b1fae821"
ORIGINAL_SHA = "a8feaa62a37987e49b053eaff977bf355f90cb88f54d72c6fd09770b65dcbf30"
DERIVED_SHA = "5d472f6ef11c912eadaaf9bc1db54b5202b55144d22dbb899f2dfa573383d49a"
EDITS = [
    [
        "\"\"\"Reconstruct the complete unary2371 parent and cold-build native signed Int32 default binary operations.\"\"\"",
        "\"\"\"Reconstruct frozen binary2375 and cold-build the complete private32 stride correction.\"\"\""
    ],
    [
        "FUNCTIONS = 2375\nPREFIX = \"hianestedint32binary\"",
        "FUNCTIONS = 2378\nPREFIX = \"hianestedint32binarylayout\""
    ],
    [
        "schema=\"heptatorch.nested-options-int32-binary.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-binary-layout.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_binary_v1/derive.py\", \"6e5ff2913159328aa43dd5817f4d332b66b882392c84b1fc47d51154b1fae821\")\n        capture(CURRENT / \"nested_options_int32_binary_v1/build.py\", \"060d9ceefab816f60909c25b22a389461060354e34d9cc1f65134a2ee6ae456f\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_binary_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES\")\n",
        "        binary_source = stage(\"binary2375\", \"nested_options_int32_binary_v1\",\n            [\"--parent\", unary_source, \"--parent-admission\", output / \"unary2371/source-admission.json\"],\n            2375, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_binary_layout_v1\",\n            [\"--parent\", binary_source, \"--parent-admission\", output / \"binary2375/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-binary-2375-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-binary-layout-2378-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_BINARY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_INT32_BINARY_LAYOUT_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BINARY_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BINARY_LAYOUT_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            original_I64_and_Int32_binary_complete_same_image_regressions_required=True)",
        "            original_I64_and_Int32_binary_complete_same_image_regressions_required=True,\n            native_binary_layout_imported_functions=3, native_binary_layout_changed_existing_functions=1,\n            original_current_I64_and_F32_layout_bodies_unchanged=True,\n            existing_C_byte_domain_gap_preserved=True, full_binary_contract=\"HOLD\")"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_layout_previous_complete_binary_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-binary-layout.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2375_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
