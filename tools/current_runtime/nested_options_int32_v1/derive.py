"""Derive the complete2360 cold coordinator from the unshortened2345 builder."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_logical_v1/derive.py"
PREVIOUS_SHA = "09dce19cca5abd11de96470db576b9f7af130704c7b3171d1e20d0a4459538b8"
ORIGINAL_SHA = "3055fff1dc3d454e3959260dc28071b8a596770c520ab755ec222a6bf1de73db"
DERIVED_SHA = "ffa4ded18daedea3e2ac83f4b2c9e2230831ba47f07fba508af30a9105e80069"
EDITS = [
    [
        "\"\"\"Reconstruct all exact source donors and cold-build the complete nested logical2345 image.\"\"\"",
        "\"\"\"Reconstruct all exact receiving and triangle donors and cold-build the complete Int32 fill successor.\"\"\""
    ],
    [
        "FUNCTIONS = 2345\nPREFIX = \"hianestedlogical\"",
        "FUNCTIONS = 2360\nPREFIX = \"hianestedint32\""
    ],
    [
        "schema=\"heptatorch.nested-options-logical.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_logical_v1/derive.py\", \"09dce19cca5abd11de96470db576b9f7af130704c7b3171d1e20d0a4459538b8\")\n        capture(CURRENT / \"nested_options_logical_v1/build.py\", \"9bf1d93088077d8b9fa7c0a7abe4a189d352b95179b921bb718a5da71160952f\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_logical_v1\",\n            [\"--parent\", nested_source, \"--parent-admission\", output / \"nested2330/source-admission.json\",\n             \"--options\", training_donor, \"--logical\", logical_donor,\n             \"--logical-admission\", output / \"logical2322/source-admission.json\",\n             \"--axes\", axes_donor, \"--axes-admission\", output / \"axes2332/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_LOGICAL_SOURCE_INVERSES\")\n",
        "        logical_source = stage(\"logical2345\", \"nested_options_logical_v1\",\n            [\"--parent\", nested_source, \"--parent-admission\", output / \"nested2330/source-admission.json\",\n             \"--options\", training_donor, \"--logical\", logical_donor,\n             \"--logical-admission\", output / \"logical2322/source-admission.json\",\n             \"--axes\", axes_donor, \"--axes-admission\", output / \"axes2332/source-admission.json\"],\n            2345, \"PASS_COMPLETE_NESTED_OPTIONS_LOGICAL_SOURCE_INVERSES\")\n        captured_source = source(\"captured2299\", Path(training[\"sources\"][\"captured\"][\"path\"]), 2299)\n        owned_source = source(\"owned2269\", Path(training[\"sources\"][\"combined\"][\"path\"]), 2269)\n        triangle_base = stage(\"triangle2305\", \"triangle_captured_training_v1\",\n            [\"--parent\", captured_source, \"--triangle-parent\", owned_source],\n            2305, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        index_donor = stage(\"indices2313\", \"rankn_triangle_indices_v1\",\n            [\"--parent\", triangle_base], 2313, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        int32_donor = stage(\"int32donor2323\", \"rankn_triidx32_v1\",\n            [\"--parent\", index_donor], 2323, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        triangle_donor = stage(\"triangle2322\", \"triangle_integrated_v1\",\n            [\"--parent\", triangle_base], 2322, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        corrected = stage(\"composed\", \"nested_options_int32_v1\",\n            [\"--parent\", logical_source, \"--parent-admission\", output / \"logical2345/source-admission.json\",\n             \"--captured\", captured_source, \"--owned\", owned_source,\n             \"--triangle-base\", triangle_base,\n             \"--triangle-base-admission\", output / \"triangle2305/source-admission.json\",\n             \"--indices\", index_donor, \"--indices-admission\", output / \"indices2313/source-admission.json\",\n             \"--donor\", int32_donor, \"--donor-admission\", output / \"int32donor2323/source-admission.json\",\n             \"--triangle\", triangle_donor, \"--triangle-admission\", output / \"triangle2322/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-logical2345-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-2360-v1\","
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_LOGICAL_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_INT32_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_LOGICAL_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "            all_inputs_unchanged=True, source_constructor_mutation=False)",
        "            all_inputs_unchanged=True, repository_source_constructor_files_modified=False,\n            inherited_factory_paths_extended=True, native_dataflow_functions_changed=4,\n            native_dataflow_literal_edits=5,\n            native_fill_changed_functions=1, native_fill_private_functions=3,\n            original_six_dtype_full_same_image_regressions_required=True)"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_previous_complete_logical_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert derived.count(a) == 1 and b not in derived, before
        derived = derived.replace(a, b, 1)
    inverse = derived
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        assert inverse.count(b) == 1, after
        inverse = inverse.replace(b, a, 1)
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived, dict(schema="heptatorch.nested-options-int32.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        exact_nested2345_and_original_triangle_and_Int32_donors_reconstructed=True,
        numerical_qualification_transferred=False)
