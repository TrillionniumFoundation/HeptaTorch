"""Whole original capacity2409 cold coordinator plus complete2378/2379 and the exact2413 union."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_capacity_v1/derive.py"
PREVIOUS_SHA = "000ba12381c25cc86d995b9a775885b410ecccbd2ef6feb79b0a4df5fa9582e8"
ORIGINAL_SHA = "3e9c70c60331664e8cba6eb5995b1ae643d176ed10b8e7dcf011be10e4905416"
DERIVED_SHA = "b30493642ab6ad6bcb2358cc54a1625ce3f9cc624787237bff1c600717caec01"
EDITS = [
    [
        "\"\"\"Reconstruct every complete2409 ancestor and cold-build the one-function capacity successor.\"\"\"",
        "\"\"\"Reconstruct complete capacity2409 and empty2379 before cold-building the exact private-layout union2413.\"\"\"",
        1
    ],
    [
        "FUNCTIONS = 2409",
        "FUNCTIONS = 2413",
        1
    ],
    [
        "PREFIX = \"hianestedint32publicadcapacity\"",
        "PREFIX = \"hianestedint32publicadcapacitylayout\"",
        1
    ],
    [
        "schema=\"heptatorch.nested-options-int32-public-ad-capacity.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-public-ad-capacity-layout.cold-build.v1\", status=\"BUILDING\",",
        1
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_capacity_v1/derive.py\", \"000ba12381c25cc86d995b9a775885b410ecccbd2ef6feb79b0a4df5fa9582e8\")\n        capture(CURRENT / \"nested_options_int32_public_ad_capacity_v1/build.py\", \"220e455bfbfb1add187ece596dd4ff23cb83ad6146938ad73b13ef94ccde76ab\")\n",
        1
    ],
    [
        "        publicad_source = stage(\"int32publicad2409\", \"nested_options_int32_public_ad_v1\",\n            [\"--parent\", int32_expand_source, \"--parent-admission\", output / \"int32expand2405/source-admission.json\",\n             \"--ad-parent\", f32_public_ad_source, \"--ad-admission\", output / \"f32publicad2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_capacity_v1\",\n            [\"--parent\", publicad_source, \"--parent-admission\", output / \"int32publicad2409/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES\")\n",
        "        publicad_source = stage(\"int32publicad2409\", \"nested_options_int32_public_ad_v1\",\n            [\"--parent\", int32_expand_source, \"--parent-admission\", output / \"int32expand2405/source-admission.json\",\n             \"--ad-parent\", f32_public_ad_source, \"--ad-admission\", output / \"f32publicad2388/source-admission.json\"],\n            2409, \"PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES\")\n        capacity_source = stage(\"capacity2409\", \"nested_options_int32_public_ad_capacity_v1\",\n            [\"--parent\", publicad_source, \"--parent-admission\", output / \"int32publicad2409/source-admission.json\"],\n            2409, \"PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES\")\n        layout_source = stage(\"binarylayout2378\", \"nested_options_int32_binary_layout_v1\",\n            [\"--parent\", binary_source, \"--parent-admission\", output / \"binary2375/source-admission.json\"],\n            2378, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_SOURCE_INVERSES\")\n        empty_source = stage(\"binaryempty2379\", \"nested_options_int32_binary_empty_layout_v1\",\n            [\"--parent\", layout_source, \"--parent-admission\", output / \"binarylayout2378/source-admission.json\"],\n            2379, \"PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_capacity_layout_v1\",\n            [\"--parent\", capacity_source, \"--parent-admission\", output / \"capacity2409/source-admission.json\",\n             \"--layout-parent\", empty_source, \"--layout-admission\", output / \"binaryempty2379/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\")\n",
        1
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-capacity-2409-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-capacity-layout-2413-v1\",",
        1
    ],
    [
        "status=\"PASS_COMPLETE2409_CAPACITY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_COMPLETE2413_CAPACITY_LAYOUT_NATIVE_BUILD_ONLY\", native_application_built=True,",
        1
    ],
    [
        "report.update(status=\"FAIL_COMPLETE2409_CAPACITY_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_COMPLETE2413_CAPACITY_LAYOUT_BUILD\", error_type=type(error).__name__, error=str(error))",
        1
    ],
    [
        "            original_failed_run_requalified=False)",
        "            original_failed_run_requalified=False,\n            native_private_binary_layout_functions=4, native_private_binary_layout_changed_functions=1,\n            private_binary_layout_tensor_callee_edits=1, unchanged_capacity2409_parent_functions=2408,\n            complete_capacity2409_and_empty2379_and_common2375_sources_reconstructed=True,\n            complete_capacity2409_parent_source_sha256=\"fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169\",\n            complete_original_capacity_planner_and_Owner10_19_unchanged=True,\n            original_I64_F32_layout_and_whole_nonempty_suffix_unchanged=True,\n            empty_C_extension_source_present=True,\n            full_binary_contract=\"HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS\",\n            all_original_binary_boundary_resource_and_capacity2409_same_image_gates_required=True,\n            original2379_or_capacity2409_numerical_qualification_transferred=False)",
        1
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("layout2413_complete_capacity2409_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived, positions = original, []
    for before, after, count in EDITS:
        a, b = before.encode(), after.encode()
        assert type(count) is int and count > 0 and a != b and derived.count(a) == count
        cursor = 0
        for _ in range(count):
            position = derived.index(a, cursor)
            derived = derived[:position] + b + derived[position + len(a):]
            positions.append((position, a, b))
            cursor = position + len(b)
    inverse = derived
    for position, before, after in reversed(positions):
        assert inverse[position:position + len(after)] == after
        inverse = inverse[:position] + before + inverse[position + len(after):]
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-capacity-layout.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original_capacity2409_and_all_original_ancestors_reconstructed=True,
        complete_original2379_2378_and_fixed2375_inverses_required=True,
        exact_capacity2409_and_common2375_source_SHA_required=True,
        all2408_other_native_bodies_and_actual_Owner10_19_unchanged_required=True,
        original20MiB_and_all_binary_and_capacity_populations_required=True,
        numerical_qualification_transferred=False)
