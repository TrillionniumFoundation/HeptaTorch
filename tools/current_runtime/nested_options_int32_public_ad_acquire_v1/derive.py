"""Whole typed2440 coordinator followed by one explicit-acquire layer and two fresh complete cold builds."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "nested_options_int32_public_ad_typed_triangle_v1/derive.py"
PREVIOUS_SHA = "e7ba09f0684f14d48cff95a6abae8dd1201f45a6b2d52502d4151cc98666ee55"
ORIGINAL_SHA = "ef1b42ae303283accfe8d59fec88f36bc5f756776df481eb7af7d5dafe3cb4d7"
DERIVED_SHA = "9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269"
EDITS = [
  [
    "\"\"\"Reconstruct complete clone2413 and typed2435, restore whole2439, and cold-build direct-first2440.\"\"\"",
    "\"\"\"Reconstruct the whole typed2440 source and cold-build explicit public acquire without changing getters.\"\"\"",
    1
  ],
  [
    "PREFIX = \"hianestedint32publicadtypedtriangle\"",
    "PREFIX = \"hianestedint32publicadacquire\"",
    1
  ],
  [
    "schema=\"heptatorch.nested-options-int32-public-ad-typed-triangle.cold-build.v2\", status=\"BUILDING\",",
    "schema=\"heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1\", status=\"BUILDING\",",
    1
  ],
  [
    "        capture(HERE / \"derive.py\")\n",
    "        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"nested_options_int32_public_ad_typed_triangle_v1/derive.py\", \"e7ba09f0684f14d48cff95a6abae8dd1201f45a6b2d52502d4151cc98666ee55\")\n        capture(CURRENT / \"nested_options_int32_public_ad_typed_triangle_v1/build.py\", \"a525ac11a632b2c57be820d4660d656c88fa249bc432ddf706daa8d5a3df4a2b\")\n",
    1
  ],
  [
    "        corrected = stage(\"composed\", \"nested_options_int32_public_ad_typed_triangle_v1\",\n            [\"--parent\", clone_parent, \"--parent-admission\", output / \"clone2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")\n",
    "        typed_parent = stage(\"typed2440\", \"nested_options_int32_public_ad_typed_triangle_v1\",\n            [\"--parent\", clone_parent, \"--parent-admission\", output / \"clone2413/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES\")\n        corrected = stage(\"composed\", \"nested_options_int32_public_ad_acquire_v1\",\n            [\"--parent\", typed_parent, \"--parent-admission\", output / \"typed2440/source-admission.json\"],\n            FUNCTIONS, \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES\")\n",
    1
  ],
  [
    "\"--name\", \"nested-options-int32-public-ad-typed-triangle-2440-v2\"",
    "\"--name\", \"nested-options-int32-public-ad-acquire-2440-v1\"",
    1
  ],
  [
    "status=\"PASS_COMPLETE2440_TYPED_TRIANGLE_NATIVE_BUILD_ONLY\",",
    "status=\"PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY\",",
    1
  ],
  [
    "status=\"FAIL_COMPLETE2440_TYPED_TRIANGLE_BUILD\",",
    "status=\"FAIL_COMPLETE2440_PUBLIC_ACQUIRE_BUILD\",",
    1
  ],
  [
    "unchanged_clone2413_functions=2408",
    "intermediate_typed2440_unchanged_clone2413_functions=2408",
    1
  ],
  [
    "complete_original_F32_paths_and_all_previous_public_versions_preserved=True",
    "intermediate_typed2440_complete_original_F32_paths_and_all_previous_public_versions_preserved=True",
    1
  ],
  [
    "            typed2440_numerical_or_actual_Torch_qualification_transferred=False)",
    "            typed2440_numerical_or_actual_Torch_qualification_transferred=False,\n            native_explicit_public_acquire_changed_functions=1,\n            native_explicit_public_acquire_added_functions=0,\n            unchanged_original_typed2440_functions=2439,\n            complete_original_typed2440_source_and_admission_reexecuted=True,\n            complete_original_typed2440_source_inverse_required=True,\n            explicit_public_acquire_opcode=221, explicit_public_acquire_version=2,\n            explicit_public_acquire_action=12, explicit_public_acquire_amount=1,\n            all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged=True,\n            existing_action11_refusal_and_all_original_version_domains_unchanged=True,\n            complete_typed_version3_outer_and_F32_version2_fallback_preserved=True,\n            original_exact720_public_count3_and_three_releases_required=True,\n            checked_getter_temporary_references_must_not_consume_existing_public_holds=True,\n            full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required=True,\n            original_typed2440_cold_or_numerical_qualification_transferred=False)",
    1
  ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("acquire2440_complete_original_typed2440_builder", PREVIOUS)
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
    return derived, dict(schema="heptatorch.nested-options-int32-public-ad-acquire.builder-derivation.v1",
        previous_builder_derivation=prior_proof, previous_adapter_sha256=PREVIOUS_SHA,
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=n) for a, b, n in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        entire_typed2440_builder_and_every_original_ancestor_reconstructed=True,
        complete_original2440_source_and_full_admission_reexecuted=True,
        complete_original2440_source_inverse_required=True,
        original_getters_and_original_public_lifetime_bodies_unchanged_required=True,
        all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained=True,
        intermediate_typed2440_original_F32_body_claims_scoped_without_weakening_predicates=True,
        original_exact720_three_owned_references_and_all_complete_populations_required=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        original20MiB_and128MiB_limits_unchanged_required=True,
        numerical_qualification_transferred=False)
