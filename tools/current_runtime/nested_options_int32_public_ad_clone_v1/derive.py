"""Whole frozen2413 coordinator with one explicit final source stage and two complete cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_capacity_layout_v1/derive.py"
PREVIOUS_SHA = "fc66bd4f190d2fdb4c8b7be5dff90042334074161c7642f759f6be79ed5a7a3c"
ORIGINAL_SHA = "b30493642ab6ad6bcb2358cc54a1625ce3f9cc624787237bff1c600717caec01"
DERIVED_SHA = "476473424c0bc2e21cc8ede6c3e3529b1615c064a64094a33a9a041f4ed10e87"
EDITS = [
    [
        "\"\"\"Reconstruct complete capacity2409 and empty2379 before cold-building the exact private-layout union2413.\"\"\"",
        "\"\"\"Reconstruct the complete frozen2413 parent and cold-build one bounded pool-reserve successor.\"\"\"",
        1
    ],
    [
        "PREFIX = \"hianestedint32publicadcapacitylayout\"",
        "PREFIX = \"hianestedint32publicadclone\"",
        1
    ],
    [
        "schema=\"heptatorch.nested-options-int32-public-ad-capacity-layout.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-int32-public-ad-clone.cold-build.v1\", status=\"BUILDING\",",
        1
    ],
    [
        "    \"parent2174\": (2174, PINS[\"parent\"]),\n",
        "    \"parent2174\": (2174, PINS[\"parent\"]),\n    \"layout2413\": (2413, \"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\"),\n",
        1
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_capacity_layout_v1/derive.py\", \"fc66bd4f190d2fdb4c8b7be5dff90042334074161c7642f759f6be79ed5a7a3c\")\n        capture(CURRENT / \"nested_options_int32_public_ad_capacity_layout_v1/build.py\", \"ba38f596da6025e701acc0ba314a9eec2b953867b1d56955d56cbae50a038f27\")\n",
        1
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_capacity_layout_v1\",\n            [\"--parent\", capacity_source, \"--parent-admission\", output / \"capacity2409/source-admission.json\",\n             \"--layout-parent\", empty_source, \"--layout-admission\", output / \"binaryempty2379/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\")\n",
        "        layout_parent = stage(\"layout2413\", \"nested_options_int32_public_ad_capacity_layout_v1\",\n            [\"--parent\", capacity_source, \"--parent-admission\", output / \"capacity2409/source-admission.json\",\n             \"--layout-parent\", empty_source, \"--layout-admission\", output / \"binaryempty2379/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_clone_v1\",\n            [\"--parent\", layout_parent, \"--parent-admission\", output / \"layout2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2413_CLONE_SOURCE_INVERSES\")\n",
        1
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-capacity-layout-2413-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-int32-public-ad-clone-2413-v1\",",
        1
    ],
    [
        "status=\"PASS_COMPLETE2413_CAPACITY_LAYOUT_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_COMPLETE2413_CLONE_NATIVE_BUILD_ONLY\", native_application_built=True,",
        1
    ],
    [
        "report.update(status=\"FAIL_COMPLETE2413_CAPACITY_LAYOUT_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_COMPLETE2413_CLONE_BUILD\", error_type=type(error).__name__, error=str(error))",
        1
    ],
    [
        "original_single_capacity_patch_unchanged=True,",
        "original_single_capacity_patch_source_unchanged=True,",
        1
    ],
    [
        "complete_original_capacity_planner_and_Owner10_19_unchanged=True,",
        "intermediate2413_original_capacity_planner_and_Owner10_19_unchanged=True,",
        1
    ],
    [
        "            original2379_or_capacity2409_numerical_qualification_transferred=False)",
        "            original2379_or_capacity2409_numerical_qualification_transferred=False,\n            native_clone_planner_changed_functions=1, native_clone_planner_added_functions=0,\n            unchanged_original2413_functions=2412,\n            complete_original2413_source_and_admission_reexecuted=True,\n            complete_original2413_source_sha256=\"7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09\",\n            complete_unchanged_Owner_definitions=10, complete_unchanged_Owner_imports=19,\n            pool_growth_initial_max=131072, pool_growth_after_initial_ratio=[3, 2],\n            pool_growth_alignment=16, pool_maximum_bytes=1073741824,\n            original20MiB_and128MiB_resource_limits_retained=True,\n            original_allocation_clone_migrate_release_ABI_and_bodies_unchanged=True,\n            original4944_and906_and_both12_resource_gates_required=True,\n            original2413_numerical_qualification_transferred=False)",
        1
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("clone2413_complete_frozen2413_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-clone.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2413_and_all_original_ancestors_reconstructed=True,
        exact_original2413_source_SHA_required=True,
        all2412_other_native_bodies_and_actual_Owner10_19_unchanged_required=True,
        original_allocation_clone_migrate_free_bodies_and_ABI_unchanged_required=True,
        original4944_and906_and_both12_resource_gates_required=True,
        original20MiB_and128MiB_limits_unchanged_required=True,
        numerical_qualification_transferred=False)
