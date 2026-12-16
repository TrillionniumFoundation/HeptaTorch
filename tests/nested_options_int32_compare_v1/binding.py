#!/usr/bin/env python3
"""Bind complete2444 comparisons while retaining the entire acquire2440 source and artifact reader."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_acquire_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
_spec = _util.spec_from_file_location("int32compare2444_whole_original_acquire2440_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
TRIANGLE_AD_BINDING_DERIVATION = _previous.TRIANGLE_AD_BINDING_DERIVATION
BINARY_TRIANGLE_AD_BINDING_DERIVATION = _previous.BINARY_TRIANGLE_AD_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
INT32_TRIANGLE_BINDING_DERIVATION = _previous.INT32_TRIANGLE_BINDING_DERIVATION
INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION = _previous.INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION
INT32_EXPAND_BINDING_DERIVATION = _previous.INT32_EXPAND_BINDING_DERIVATION
INT32_PUBLIC_AD_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_BINDING_DERIVATION
INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION
INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION
INT32_PUBLIC_AD_CLONE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_CLONE_BINDING_DERIVATION
INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION
INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "PROFILES = {\"nestedint32publicadacquire_2440\": {\"functions\": 2440, \"prefix\": \"hianestedint32publicadacquire\"}}",
    "PROFILES = {\"nestedint32compare_2444\": {\"functions\": 2444, \"prefix\": \"hianestedint32compare\"}}",
    1
  ],
  [
    "candidate[\"status\"] == \"PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY\"",
    "candidate[\"status\"] == \"PASS_COMPLETE2444_INT32_COMPARE_NATIVE_BUILD_ONLY\"",
    1
  ],
  [
    "candidate[\"functions\"] == 2440 and candidate[\"prefix\"] == \"hianestedint32publicadacquire\"",
    "candidate[\"functions\"] == 2444 and candidate[\"prefix\"] == \"hianestedint32compare\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1",
    "heptatorch.nested-options-int32-compare.cold-build.v1",
    1
  ],
  [
    "candidate[\"unchanged_original_typed2440_functions\"]",
    "candidate[\"intermediate_acquire2440_unchanged_original_typed2440_functions\"]",
    1
  ],
  [
    "         and candidate[\"original_typed2440_cold_or_numerical_qualification_transferred\"] is False,\n",
    "         and candidate[\"original_typed2440_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"native_int32_comparison_added_functions\"] == 4\n         and candidate[\"native_int32_comparison_changed_functions\"] == 1\n         and candidate[\"native_int32_comparison_command_callee_edits\"] == 1\n         and candidate[\"unchanged_original_acquire2440_functions\"] == 2439\n         and candidate[\"complete_original_acquire2440_source_and_admission_reexecuted\"] is True\n         and candidate[\"complete_original_acquire2440_source_inverse_required\"] is True\n         and candidate[\"int32_comparison_opcode\"] == 153 and candidate[\"int32_comparison_version\"] == 1\n         and candidate[\"int32_comparison_actions\"] == [\"eq\", \"ne\", \"lt\", \"le\", \"gt\", \"ge\"]\n         and candidate[\"int32_comparison_input_dtype\"] == 7 and candidate[\"int32_comparison_input_width\"] == 4\n         and candidate[\"int32_comparison_output_dtype\"] == 1 and candidate[\"int32_comparison_output_width\"] == 1\n         and candidate[\"int32_comparison_geometry_width\"] == 8\n         and candidate[\"original_I64_comparison_math_and_Bool_layout_bodies_unchanged\"] is True\n         and candidate[\"full_original_I64_comparison2566_inputs15396_calls_required\"] is True\n         and candidate[\"full_original_I64_comparison8_raw_controls_required\"] is True\n         and candidate[\"original_comparison24MiB6_allocation_failures_and6_recoveries_required\"] is True\n         and candidate[\"full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required\"] is True\n         and candidate[\"all_original_acquire2440_populations_required_on_this_successor\"] is True\n         and candidate[\"original_acquire2440_numerical_qualification_transferred\"] is False,\n",
    1
  ],
  [
    "complete independently built2440 candidate with every full2439 and original intermediate predicate retained",
    "complete independently built2444 comparison candidate with all original acquire2440 and ancestor predicates retained",
    1
  ],
  [
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py\"",
    "    builder_path = ROOT / \"tools/current_runtime/nested_options_int32_compare_v1/derive.py\"",
    1
  ],
  [
    "\"layout2413\", \"clone2413\", \"typed2440\"} <= set(candidate[\"processes\"])",
    "\"layout2413\", \"clone2413\", \"typed2440\", \"acquire2440\"} <= set(candidate[\"processes\"])",
    1
  ],
  [
    "    acquire_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py\"\n",
    "    compare_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_compare_v1/compose.py\"\n    need(str(compare_composer_path) in candidate[\"inputs\"],\n         \"executed complete private Int32 comparison constructor\")\n    inputs.read(compare_composer_path, dict(bytes=21477,\n        sha256=\"d89dbb5bc222ebf73fdc043aac6162ee2dbd42170859b25db2b27efe61f18168\"))\n    inputs.read(compare_composer_path, candidate[\"inputs\"][str(compare_composer_path)])\n    compare_composer = load(compare_composer_path, \"int32compare2444_complete_source_replay\")\n    compare_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    compare_arguments = compare_admission[\"arguments\"]\n    need(compare_composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"entire acquire2440 source and whole admission inputs\")\n    compare_reconstructed, compare_inverse = compare_composer.compose(\n        *(Path(compare_arguments[name]) for name in compare_composer.ARGUMENTS))\n    need(compare_admission[\"schema\"] == \"heptatorch.nested-options-int32-compare.source.v1\"\n         and compare_admission[\"status\"] == \"PASS_COMPLETE2444_INT32_COMPARE_SOURCE_INVERSES\"\n         and compare_admission[\"functions\"] == 2444 and compare_admission[\"parent_functions\"] == 2440\n         and compare_admission[\"prefix\"] == candidate[\"prefix\"]\n         and compare_admission[\"complete_original2440_and_every_ancestor_constructor_reexecuted\"]\n         and compare_admission[\"complete_original2440_admission_equal_without_omitting_fields\"]\n         and compare_admission[\"complete_parent_inverse\"]\n         and compare_admission[\"complete_parent_inverse_identity\"] == compare_admission[\"parent\"]\n         and compare_admission[\"changed_parent_functions\"] == [\"rankn_i64_compare_command\"]\n         and compare_admission[\"added_functions\"] == [\"rankn_int32_compare_combine\",\n             \"rankn_int32_compare_fill\", \"rankn_int32_compare_tensor\", \"rankn_int32_compare_dispatch\"]\n         and compare_admission[\"unchanged_parent_functions\"] == 2439\n         and len(compare_admission[\"whole_original_function_inverses\"]) == 4\n         and len(compare_admission[\"complete_Owner_import_body_identities\"]) == 19\n         and compare_admission[\"original_I64_comparison_math_and_Bool_layout_bodies_unchanged\"]\n         and compare_admission[\"original_all_getters_and_existing_acquire_and_drop_bodies_unchanged\"]\n         and compare_admission[\"complete_original_clone_planner_and_Owner10_19_preserved\"]\n         and compare_admission[\"complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved\"]\n         and compare_admission[\"direct_noncontiguous_leaf_implementation_still_missing\"]\n         and compare_admission[\"all_original_resource_limits_and_numerical_populations_required\"]\n         and compare_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and compare_admission[\"original_comparison_resource_limit_bytes\"] == 24 << 20\n         and compare_admission[\"no_session_family_selector\"]\n         and compare_admission[\"source_only\"] and not compare_admission[\"native_built\"]\n         and not compare_admission[\"native_executed\"] and not compare_admission[\"actual_Torch_executed\"]\n         and not compare_admission[\"old_image_evidence_transferred\"] and not compare_admission[\"runtime_qualified\"],\n         \"entire new comparison source, complete parent inverse, Owner imports and all original obligations\")\n    compare_patch = compare_admission[\"complete_int32_comparison_source_admission\"]\n    need(compare_patch[\"schema\"] == \"heptatorch.int32-compare.complete-source.v1\"\n         and compare_patch[\"status\"] == \"PASS_COMPLETE_INT32_COMPARE_PARENT_AND_FUNCTION_INVERSES\"\n         and compare_patch[\"functions\"] == 2444 and compare_patch[\"parent_functions\"] == 2440\n         and compare_patch[\"parent_profile\"] == \"nestedint32publicadacquire_2440\"\n         and compare_patch[\"parent\"] == compare_admission[\"parent\"]\n         and compare_patch[\"source\"] == compare_admission[\"source\"]\n         and compare_patch[\"complete_parent_inverse\"]\n         and compare_patch[\"added_functions\"] == compare_admission[\"added_functions\"]\n         and compare_patch[\"changed_functions\"] == compare_admission[\"changed_parent_functions\"]\n         and compare_patch[\"new_opcodes\"] == []\n         and compare_patch[\"whole_original_function_inverses\"] == compare_admission[\"whole_original_function_inverses\"]\n         and len(compare_patch[\"complete_original_I64_compare\"]) == 12\n         and len(compare_patch[\"complete_existing_raw_layout_and_constructor_bodies\"]) == 7\n         and len(compare_patch[\"original_fixed_helper_identities\"]) == 19\n         and compare_patch[\"entire_private_views_inverse\"][\"complete_original_function_inverse\"]\n         and compare_patch[\"complete_call_audit\"] == compare_admission[\"complete_native_call_audit\"]\n         and compare_patch[\"complete_outer_dispatch_closure\"] == compare_admission[\"complete_actual_outer_dispatch_closure\"]\n         and compare_patch[\"opcode\"] == 153 and compare_patch[\"version\"] == 1\n         and compare_patch[\"actions\"] == {\"1\":\"eq\", \"2\":\"ne\", \"3\":\"lt\", \"4\":\"le\", \"5\":\"gt\", \"6\":\"ge\"}\n         and compare_patch[\"input_dtype_id\"] == 7 and compare_patch[\"input_dtype_width\"] == 4\n         and compare_patch[\"output_dtype_id\"] == 1 and compare_patch[\"output_dtype_width\"] == 1\n         and compare_patch[\"geometry_width\"] == 8\n         and compare_patch[\"signed32_comparisons\"] and compare_patch[\"canonical_Bool_results\"]\n         and compare_patch[\"old_I64_math_and_Bool_layout_bodies_unchanged\"]\n         and compare_patch[\"original_header_handle_publication_and_error_predicates_retained\"]\n         and compare_patch[\"input_and_output_ownership_policies_unchanged\"]\n         and compare_patch[\"same_dtype_no_gradient_only\"]\n         and compare_patch[\"source_only\"] and not compare_patch[\"native_executed\"]\n         and not compare_patch[\"actual_Torch_executed\"] and not compare_patch[\"runtime_qualified\"],\n         \"complete signed32-to-Bool body inverses and precise dtype, geometry, dispatch and source scope\")\n    need(compare_composer.canonical(compare_inverse) == compare_composer.canonical(compare_admission)\n         and compare_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(compare_reconstructed) == compare_admission[\"source\"]\n         and identity(compare_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every complete current source byte and admission field independently reconstructed\")\n\n    acquire_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py\"\n",
    1
  ],
  [
    "    acquire_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])",
    "    acquire_admission = inputs.json(application / \"acquire2440/source-admission.json\", candidate[\"child_reports\"][\"acquire2440\"])",
    1
  ],
  [
    "acquire_admission[\"prefix\"] == candidate[\"prefix\"]",
    "acquire_admission[\"prefix\"] == \"hianestedint32publicadacquire\"",
    1
  ],
  [
    "         and acquire_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(acquire_reconstructed) == acquire_admission[\"source\"]\n         and identity(acquire_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and acquire_reconstructed == inputs.read(application / \"acquire2440/aggregate.hepta\")\n         and identity(acquire_reconstructed) == acquire_admission[\"source\"]\n         and identity(acquire_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"acquire2440\"][\"sha256\"]\n         and identity(acquire_reconstructed) == compare_admission[\"parent\"]\n         and compare_composer.canonical(acquire_admission) ==\n             compare_composer.canonical(compare_admission[\"complete_original_acquire2440_source_admission\"]),\n",
    1
  ],
  [
    "    reconstructed, inverse, admission = acquire_reconstructed, acquire_inverse, acquire_admission\n",
    "    for path, fact in compare_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = compare_reconstructed, compare_inverse, compare_admission\n",
    1
  ],
  [
    "gate.check(first, second, 2440, candidate[\"prefix\"])",
    "gate.check(first, second, 2444, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2440, candidate[\"prefix\"])",
    "gate.bind(build, 2444, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2440, candidate[\"prefix\"])",
    "gate.bind(first, 2444, candidate[\"prefix\"])",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_acquire_v1/binding.py\",\n                dict(sha256=\"fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1\"))\n",
    1
  ],
  [
    "        int32_public_ad_acquire_binding_derivation=BINDING_DERIVATION,",
    "        int32_public_ad_acquire_binding_derivation=INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION,\n        int32_comparison_binding_derivation=BINDING_DERIVATION,",
    1
  ],
  [
    "explicit complete2440 public acquire, typed triangle, clone reserve and all original public AD source/cold profile",
    "explicit complete2444 private signed32 comparisons and complete acquire2440 ancestry source/cold profile",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-acquire.cold-pair.v1",
    "heptatorch.nested-options-int32-compare.cold-pair.v1",
    1
  ],
  [
    "status=\"PASS_COMPLETE2440_PUBLIC_ACQUIRE_COLD_PAIR\"",
    "status=\"PASS_COMPLETE2444_INT32_COMPARE_COLD_PAIR\"",
    1
  ],
  [
    "profile=\"nestedint32publicadacquire_2440\", functions=2440, native=str(binary)",
    "profile=\"nestedint32compare_2444\", functions=2444, native=str(binary)",
    1
  ]
]
_derived = _original_bytes
_positions = []
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert type(_count) is int and _count > 0 and _a != _b and _derived.count(_a) == _count
    _cursor = 0
    for _ in range(_count):
        _at = _derived.index(_a, _cursor)
        _derived = _derived[:_at] + _b + _derived[_at+len(_a):]
        _positions.append((_at, _a, _b))
        _cursor = _at + len(_b)
_inverse = _derived
for _at, _a, _b in reversed(_positions):
    assert _inverse[_at:_at+len(_b)] == _b
    _inverse = _inverse[:_at] + _a + _inverse[_at+len(_b):]
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "bbdd1681d4d2901cf8434d4571fb0f7721819fd835f5ccf50fdc1633f02f475f"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original_acquire2440_and_every_ancestor_admission_reexecuted=True,
    complete_original2440_source_inverse_required=True,
    complete_original2440_admission_equal_without_omitting_fields=True,
    intermediate_original_typed2440_unchanged_body_count_explicitly_scoped=True,
    artifact_first_return_and_same_Inputs_candidate_ABI_unchanged=True,
    complete_actual_comparison_source_and_full_native_closures_bound=True,
    original_I64_comparison_math_and_Bool_layout_bodies_unchanged_required=True,
    all_original_I64_and_new_Int32_comparison_same_image_populations_required=True,
    original_comparison24MiB6_allocation_failures_and6_recoveries_required=True,
    all_original_typed_binary_layout_reduction_clone_acquire_and_Owner_obligations_retained=True,
    all_original_resource_limits_and_numerical_populations_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-int32-compare2444-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
