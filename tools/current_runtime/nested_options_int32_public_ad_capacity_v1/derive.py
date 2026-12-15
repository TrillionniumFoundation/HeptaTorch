"""Whole original2409 cold builder with exactly one explicit capacity-source stage."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_v1/derive.py"
PREVIOUS_SHA = "68914171ab9aa0d4ebffe5a1d4169c1d53baeaab9d02c22b6fafb7cfc8937b56"
ORIGINAL_SHA = "cd09af248fa85654b24874fa8dd4043f2b0cbe522268bd1443985d5f1b8e34e5"
DERIVED_SHA = "3e9c70c60331664e8cba6eb5995b1ae643d176ed10b8e7dcf011be10e4905416"
EDITS = [
    [
        "\"\"\"Reconstruct complete2405 and original F32 public AD2388 over the exact2384 common source.\"\"\"",
        "\"\"\"Reconstruct every complete2409 ancestor and cold-build the one-function capacity successor.\"\"\"",
        1
    ],
    [
        "PREFIX = \"hianestedint32publicad\"",
        "PREFIX = \"hianestedint32publicadcapacity\"",
        1
    ],
    [
        "schema=\"heptatorch.nested-options-int32-public-ad.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-public-ad-capacity.cold-build.v1\", status=\"BUILDING\",",
        1
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_v1/derive.py\", \"68914171ab9aa0d4ebffe5a1d4169c1d53baeaab9d02c22b6fafb7cfc8937b56\")\n        capture(CURRENT / \"nested_options_int32_public_ad_v1/build.py\", \"7443b38e1a3cfe63b4435acab2ea05f9b2f2b7033a059ffb595da46e180d1e8e\")\n",
        1
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_v1\",\n            [\"--parent\", int32_expand_source, \"--parent-admission\", output / \"int32expand2405/source-admission.json\",\n             \"--ad-parent\", f32_public_ad_source, \"--ad-admission\", output / \"f32publicad2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES\")\n",
        "        publicad_source = stage(\"int32publicad2409\", \"nested_options_int32_public_ad_v1\",\n            [\"--parent\", int32_expand_source, \"--parent-admission\", output / \"int32expand2405/source-admission.json\",\n             \"--ad-parent\", f32_public_ad_source, \"--ad-admission\", output / \"f32publicad2388/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_capacity_v1\",\n            [\"--parent\", publicad_source, \"--parent-admission\", output / \"int32publicad2409/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES\")\n",
        1
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-2409-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-capacity-2409-v1\",",
        1
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_INT32_PUBLIC_AD_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_COMPLETE2409_CAPACITY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        1
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_INT32_PUBLIC_AD_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_COMPLETE2409_CAPACITY_BUILD\", error_type=type(error).__name__, error=str(error))",
        1
    ],
    [
        "            original_and_new_complete_same_graph_regressions_required=True)",
        "            original_and_new_complete_same_graph_regressions_required=True,\n            native_capacity_changed_functions=1, native_capacity_added_functions=0,\n            unchanged_capacity_parent_functions=2408,\n            complete_original2409_source_and_admission_reexecuted=True,\n            original_single_capacity_patch_unchanged=True,\n            original20MiB_resource_limit_retained=True,\n            original2366_capacity_numerical_qualification_transferred=False,\n            original_failed_run_requalified=False)",
        1
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("capacity_original_complete2409_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-capacity.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2409_and_all_original_ancestors_reconstructed=True,
        complete_original2405_F32_2388_and_common2384_inverses_retained=True,
        exact_original_capacity_body_inverse_required=True,
        all2408_other_native_bodies_and_actual_Owner_unit_unchanged_required=True,
        original20MiB_resource_limit_and_complete4944_804_3997_same_image_gates_required=True,
        numerical_qualification_transferred=False)
