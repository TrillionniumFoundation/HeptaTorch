"""Retain the complete nested/training/dual cold builder and add both exact logical source layers."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_dual_options_v1/derive.py"
PREVIOUS_SHA = "e6a1b7bf8a191d05fe44977f2a6df67d54efc08f7ab6f255e10e83cc14551ef9"
ORIGINAL_SHA = "5d2d8ec46a92b56bd3e1b6bd92baea6168c96e48c2b2abe59ea3ec4708d4d9e2"
DERIVED_SHA = "3055fff1dc3d454e3959260dc28071b8a596770c520ab755ec222a6bf1de73db"
EDITS = [
    [
        "\"\"\"Reconstruct all exact source donors and cold-build the combined nested dual options image.\"\"\"",
        "\"\"\"Reconstruct all exact source donors and cold-build the complete nested logical2345 image.\"\"\""
    ],
    [
        "FUNCTIONS = 2330\nPREFIX = \"hianesteddual\"",
        "FUNCTIONS = 2345\nPREFIX = \"hianestedlogical\""
    ],
    [
        "schema=\"heptatorch.nested-dual-options.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-options-logical.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_dual_options_v1/derive.py\", \"e6a1b7bf8a191d05fe44977f2a6df67d54efc08f7ab6f255e10e83cc14551ef9\")\n        capture(CURRENT / \"nested_dual_options_v1/build.py\", \"9db15cf79ef9bf2dbad0e2eb4123ce00a6f2a6e3fba324aa0467ca39d7e90726\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"nested_dual_options_v1\",\n            [\"--parent\", dual_training, \"--parent-admission\", output / \"training2307/source-admission.json\",\n             \"--base\", training_base, \"--donor\", cross_donor,\n             \"--donor-admission\", output / \"nested2230/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_DUAL_OPTIONS_SOURCE_INVERSES\")\n",
        "        nested_source = stage(\"nested2330\", \"nested_dual_options_v1\",\n            [\"--parent\", dual_training, \"--parent-admission\", output / \"training2307/source-admission.json\",\n             \"--base\", training_base, \"--donor\", cross_donor,\n             \"--donor-admission\", output / \"nested2230/source-admission.json\"],\n            2330, \"PASS_COMPLETE_NESTED_DUAL_OPTIONS_SOURCE_INVERSES\")\n        logical_donor = stage(\"logical2322\", \"rankn_logical_reduce230_v1\",\n            [\"--parent\", training_donor], 2322, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        axes_donor = stage(\"axes2332\", \"rankn_logical_axes231_v1\",\n            [\"--parent\", logical_donor], 2332, \"PASS_COMPLETE_SOURCE_INVERSE\")\n        corrected = stage(\"composed\", \"nested_options_logical_v1\",\n            [\"--parent\", nested_source, \"--parent-admission\", output / \"nested2330/source-admission.json\",\n             \"--options\", training_donor, \"--logical\", logical_donor,\n             \"--logical-admission\", output / \"logical2322/source-admission.json\",\n             \"--axes\", axes_donor, \"--axes-admission\", output / \"axes2332/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_OPTIONS_LOGICAL_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-dual-options2330-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-options-logical2345-v1\","
    ],
    [
        "status=\"PASS_NESTED_DUAL_OPTIONS_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_OPTIONS_LOGICAL_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_NESTED_DUAL_OPTIONS_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_OPTIONS_LOGICAL_BUILD\", error_type=type(error).__name__, error=str(error))"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("logical_previous_nested_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-logical.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        exact_nested2330_and_logical2322_and_axes2332_donors_reconstructed=True,
        numerical_qualification_transferred=False)
