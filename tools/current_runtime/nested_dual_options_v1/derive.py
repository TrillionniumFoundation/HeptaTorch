"""Whole dual-options cold builder with the explicit scoped nested-source extension."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "dual_options_training_v1/derive.py"
PREVIOUS_SHA = "bffc25beb57e03a736c798a7da6adbc1ca2f57a5d3f82154dadfe873d20001f4"
ORIGINAL_SHA = "421756f1aa437a0d92445817bb9b1aca566e3b301b38b35e5fddd0b9f27be752"
DERIVED_SHA = "5d2d8ec46a92b56bd3e1b6bd92baea6168c96e48c2b2abe59ea3ec4708d4d9e2"
EDITS = [
    [
        "\"\"\"Reconstruct both exact source branches and cold-build their combined dual options image.\"\"\"",
        "\"\"\"Reconstruct all exact source donors and cold-build the combined nested dual options image.\"\"\""
    ],
    [
        "FUNCTIONS = 2307\nPREFIX = \"hiadualoptions\"",
        "FUNCTIONS = 2330\nPREFIX = \"hianesteddual\""
    ],
    [
        "schema=\"heptatorch.dual-options-training.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.nested-dual-options.cold-build.v1\", status=\"BUILDING\","
    ],
    [
        "        capture(HERE / \"derive.py\")\n",
        "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"dual_options_training_v1/derive.py\", \"bffc25beb57e03a736c798a7da6adbc1ca2f57a5d3f82154dadfe873d20001f4\")\n        capture(CURRENT / \"dual_options_training_v1/build.py\", \"130868d5bf4685e840298391f8f520e55aa73c7e31e8845390aa677a0d5d473a\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"dual_options_training_v1\",\n            [\"--parent\", dual_source, \"--parent-admission\", output / \"dual2182/source-admission.json\",\n             \"--base\", training_base, \"--training\", training_donor],\n            FUNCTIONS, \"PASS_COMPLETE_DUAL_AND_TRAINING_SOURCE_INVERSES\")\n",
        "        dual_training = stage(\"training2307\", \"dual_options_training_v1\",\n            [\"--parent\", dual_source, \"--parent-admission\", output / \"dual2182/source-admission.json\",\n             \"--base\", training_base, \"--training\", training_donor],\n            2307, \"PASS_COMPLETE_DUAL_AND_TRAINING_SOURCE_INVERSES\")\n        cross_first = stage(\"nested2228\", \"cross_family_views_v1\",\n            [\"--parent\", training_base], 2228, \"PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY\")\n        cross_role = stage(\"nested2230role\", \"cross_family_views_v2\",\n            [\"--parent\", training_base, \"--first\", cross_first],\n            2230, \"PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY\")\n        cross_donor = stage(\"nested2230\", \"cross_family_views_v3\",\n            [\"--parent\", training_base, \"--current\", cross_role],\n            2230, \"PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY\")\n        corrected = stage(\"composed\", \"nested_dual_options_v1\",\n            [\"--parent\", dual_training, \"--parent-admission\", output / \"training2307/source-admission.json\",\n             \"--base\", training_base, \"--donor\", cross_donor,\n             \"--donor-admission\", output / \"nested2230/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE_NESTED_DUAL_OPTIONS_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"dual-options-training2307-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"nested-dual-options2330-v1\","
    ],
    [
        "status=\"PASS_DUAL_OPTIONS_TRAINING_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_NESTED_DUAL_OPTIONS_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_DUAL_OPTIONS_TRAINING_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_NESTED_DUAL_OPTIONS_BUILD\", error_type=type(error).__name__, error=str(error))"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("nested_previous_training_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-dual-options.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        exact_training2307_and_cross2230_donors_reconstructed=True,
        numerical_qualification_transferred=False)
