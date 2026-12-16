"""Derive the complete2379 cold coordinator from the unshortened2378 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_binary_layout_v1/derive.py"
PREVIOUS_SHA = "a41b3d955893de4076fd89c2647b0251f390bdd95511f80fd45d5272938811c5"
ORIGINAL_SHA = "5d472f6ef11c912eadaaf9bc1db54b5202b55144d22dbb899f2dfa573383d49a"
DERIVED_SHA = "427a780b47d5cb12d901095a4b550ebc71666123231a761ac1b50501f9b5c874"
EDITS = [
    [
        "\"\"\"Reconstruct frozen binary2375 and cold-build the complete private32 stride correction.\"\"\"",
        "\"\"\"Reconstruct complete2378 and cold-build its width4 empty-layout extension.\"\"\""
    ],
    [
        "FUNCTIONS = 2378\nPREFIX = \"hianestedint32binarylayout\"",
        "FUNCTIONS = 2379\nPREFIX = \"hianestedint32binaryemptylayout\""
    ],
    [
        "schema=\"heptatorch.nested-options-int32-binary-layout.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-binary-empty-layout.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_binary_layout_v1/derive.py\", \"a41b3d955893de4076fd89c2647b0251f390bdd95511f80fd45d5272938811c5\")\n        capture(CURRENT / \"nested_options_int32_binary_layout_v1/build.py\", \"c964f011df6078e1ca5a403b028b805c9c3ac51bd098c70e2304f758ac3bff2d\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_binary_layout_v1\",\n            [\"--parent\", binary_source, \"--parent-admission\", output / \"binary2375/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_SOURCE_INVERSES\")\n",
        "        layout_source = stage(\"layout2378\", \"nested_options_int32_binary_layout_v1\",\n            [\"--parent\", binary_source, \"--parent-admission\", output / \"binary2375/source-admission.json\"],\n            2378, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_binary_empty_layout_v1\",\n            [\"--parent\", layout_source, \"--parent-admission\", output / \"layout2378/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-binary-layout-2378-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-binary-empty-layout-2379-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_BINARY_LAYOUT_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BINARY_LAYOUT_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            existing_C_byte_domain_gap_preserved=True, full_binary_contract=\"HOLD\")",
        "            existing_C_byte_domain_gap_preserved=False, empty_C_extension_source_present=True,\n            native_binary_empty_layout_imported_functions=1, native_binary_empty_layout_changed_existing_functions=1,\n            nonempty_whole_original_suffix_preserved=True,\n            additional_empty_boundary_regressions_required=True,\n            full_binary_contract=\"HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS\")"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_empty_previous_complete_layout_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-binary-empty-layout.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2378_parent_and_all_original_donors_reconstructed=True,
        numerical_qualification_transferred=False)
