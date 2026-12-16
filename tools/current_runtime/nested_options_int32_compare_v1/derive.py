"""Whole acquire2440 coordinator followed by private Int32 comparisons and two new complete cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_acquire_v1/derive.py"
PREVIOUS_SHA = "37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e"
ORIGINAL_SHA = "9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269"
DERIVED_SHA = "5f809325dd4d99dba1340ca5eb9082968584d4c450a549759e424a9c7f69cae7"
EDITS = [
  [
    "\"\"\"Reconstruct the whole typed2440 source and cold-build explicit public acquire without changing getters.\"\"\"",
    "\"\"\"Reconstruct complete acquire2440 and cold-build private signed32 comparisons twice.\"\"\"",
    1
  ],
  [
    "FUNCTIONS = 2440",
    "FUNCTIONS = 2444",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicadacquire\"",
    "PREFIX = \"hianestedint32compare\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-compare.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_acquire_v1/derive.py\", \"37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e\")\n        capture(CURRENT / \"nested_options_int32_public_ad_acquire_v1/build.py\", \"2f8c0e9c21c6ac36454c1d9d210785ff8d78d2c33b0331fbc9a14230c3319313\")\n",
    1
  ],
  [
    "            FUNCTIONS, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")",
    "            2440, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_acquire_v1\",\n            [\"--parent\", typed_parent, \"--parent-admission\", output / \"typed2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\")\n",
    "        acquire_parent = stage(\"acquire2440\", \"nested_options_int32_public_ad_acquire_v1\",\n            [\"--parent\", typed_parent, \"--parent-admission\", output / \"typed2440/source-admission.json\"],\n            2440, \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_compare_v1\",\n            [\"--parent\", acquire_parent, \"--parent-admission\", output / \"acquire2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2444_INT32_COMPARE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-acquire-2440-v1\"",
    "\"--name\", \"nested-options-int32-compare-2444-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2444_INT32_COMPARE_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2440_PUBLIC_ACQUIRE_BUILD\",",
    "status=\"FAIL_COMPLETE2444_INT32_COMPARE_BUILD\",",
    1
  ],
  [
    "unchanged_original_typed2440_functions=2439",
    "intermediate_acquire2440_unchanged_original_typed2440_functions=2439",
    1
  ],
  [
    "            original_typed2440_cold_or_numerical_qualification_transferred=False)",
    "            original_typed2440_cold_or_numerical_qualification_transferred=False,\n            native_int32_comparison_added_functions=4,\n            native_int32_comparison_changed_functions=1,\n            native_int32_comparison_command_callee_edits=1,\n            unchanged_original_acquire2440_functions=2439,\n            complete_original_acquire2440_source_and_admission_reexecuted=True,\n            complete_original_acquire2440_source_inverse_required=True,\n            int32_comparison_opcode=153, int32_comparison_version=1,\n            int32_comparison_actions=[\"eq\", \"ne\", \"lt\", \"le\", \"gt\", \"ge\"],\n            int32_comparison_input_dtype=7, int32_comparison_input_width=4,\n            int32_comparison_output_dtype=1, int32_comparison_output_width=1,\n            int32_comparison_geometry_width=8,\n            original_I64_comparison_math_and_Bool_layout_bodies_unchanged=True,\n            full_original_I64_comparison2566_inputs15396_calls_required=True,\n            full_original_I64_comparison8_raw_controls_required=True,\n            original_comparison24MiB6_allocation_failures_and6_recoveries_required=True,\n            full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required=True,\n            all_original_acquire2440_populations_required_on_this_successor=True,\n            original_acquire2440_numerical_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32compare2444_complete_original_acquire2440_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-compare.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        entire_acquire2440_builder_and_every_original_ancestor_reconstructed=True,
        complete_original2440_source_and_full_admission_reexecuted=True,
        complete_original2440_source_inverse_required=True,
        original_typed_and_acquire2440_stage_function_counts_retained=True,
        intermediate_original_typed2440_unchanged_body_count_explicitly_scoped=True,
        all_original_getter_VJP_clone_layout_reduction_and_resource_obligations_retained=True,
        all_original_I64_and_new_Int32_comparison_same_image_populations_required=True,
        original_I64_comparison_math_and_Bool_layout_bodies_unchanged_required=True,
        original_comparison24MiB6_allocation_failures_and6_recoveries_required=True,
        all_original_raw_Owner_and_private_reference_custody_required=True,
        numerical_qualification_transferred=False)
