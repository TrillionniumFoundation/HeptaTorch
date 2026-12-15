"""Whole original2366 cold builder with exactly one explicit capacity-source stage."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_triangle_v1/derive.py"
PREVIOUS_SHA = "8d0782df4e0bea486622d572308797e2473874ba8a48846b91d2ecc15a3618b4"
ORIGINAL_SHA = "b19d9df57b412f3d6916899ee5858e53d280258f679f061be9cf1cf428239dfb"
DERIVED_SHA = "b70e63d48146120a3310312b62176a08ca36ba8e4473755d84820069056b3e55"
EDITS = [
    [
        "\"\"\"Reconstruct the entire Int32-2360 parent and cold-build the complete no-gradient triangle successor.\"\"\"",
        "\"\"\"Reconstruct the exact failed2366 parent and cold-build the complete capacity-planner successor.\"\"\"",
        1
    ],
    [
        "PREFIX = \"hianestedtriangle\"",
        "PREFIX = \"hianestedtrianglecapacity\"",
        1
    ],
    [
        "schema=\"heptatorch.nested-options-triangle.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-triangle-capacity.cold-build.v1\", status=\"BUILDING\",",
        1
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_triangle_v1/derive.py\", \"8d0782df4e0bea486622d572308797e2473874ba8a48846b91d2ecc15a3618b4\")\n        capture(CURRENT / \"nested_options_triangle_v1/build.py\", \"30eb91e705285a64fcdc273c4adaaa5463c89f9dbde503a020c2fab4b76dc7c3\")\n",
        1
    ],
    [
        "        corrected = stage(\"composed\", \"nested_options_triangle_v1\",\n            [\"--parent\", int32_source, \"--parent-admission\", output / \"int322360/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES\")\n",
        "        triangle_source = stage(\"triangle2366\", \"nested_options_triangle_v1\",\n            [\"--parent\", int32_source, \"--parent-admission\", output / \"int322360/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_triangle_capacity_v1\",\n            [\"--parent\", triangle_source, \"--parent-admission\", output / \"triangle2366/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_TRIANGLE_CAPACITY_SOURCE_INVERSES\")\n",
        1
    ],
    [
        "\"--name\", \"nested-options-triangle-2366-v1\"",
        "\"--name\", \"nested-options-triangle-capacity-2366-v1\"",
        1
    ],
    [
        "status=\"PASS_NESTED_OPTIONS_TRIANGLE_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_TRIANGLE_CAPACITY_NATIVE_BUILD_ONLY\", native_application_built=True,",
        1
    ],
    [
        "report.update(status=\"FAIL_NESTED_OPTIONS_TRIANGLE_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_TRIANGLE_CAPACITY_BUILD\", error_type=type(error).__name__, error=str(error))",
        1
    ],
    [
        "            original_forward4944_same_image_regression_required=True)",
        "            original_forward4944_same_image_regression_required=True,\n            native_capacity_changed_functions=1, native_capacity_added_functions=0,\n            exact_capacity_parent_source_sha256=\"23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7\",\n            original20MiB_resource_limit_retained=True,\n            original_failed_run_requalified=False)",
        1
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("capacity_original_complete2366_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-triangle-capacity.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        complete_original2366_parent_and_all_original_donors_reconstructed=True,
        exact_capacity_parent_source_sha256="23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7",
        numerical_qualification_transferred=False)
