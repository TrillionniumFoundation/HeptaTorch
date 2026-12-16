#!/usr/bin/env python3
"""Bind complete2462 through the entire original2461 reader, whole mapped geometry, and independent CFG inverses."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_direct_layout_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert len(_previous_bytes) == 24030
assert _hashlib.sha256(_previous_bytes).hexdigest() == "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b"
_spec = _util.spec_from_file_location("direct_ieee2462_whole_original_direct2461_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert len(_original_bytes) == 74337
assert _hashlib.sha256(_original_bytes).hexdigest() == "1d7fffad6682ed7ca28bbe8d44c5a31dcc0069ee0cbbe9e652776e797f49c86d"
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
INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION = _previous.INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION
INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION = _previous.BINDING_DERIVATION

_edits = [
  [
    "\"nestedint32publicaddirectlayout_2461\"",
    "\"nestedint32publicaddirectieee_2462\"",
    2
  ],
  [
    "PROFILES = {\"nestedint32publicaddirectieee_2462\": {\"functions\": 2461, \"prefix\": \"hianestedint32publicaddirectlayout\"}}",
    "PROFILES = {\"nestedint32publicaddirectieee_2462\": {\"functions\": 2462, \"prefix\": \"hianestedint32publicaddirectieee\"}}",
    1
  ],
  [
    "\"PASS_COMPLETE2461_DIRECT_LAYOUT_NATIVE_BUILD_ONLY\"",
    "\"PASS_COMPLETE2462_DIRECT_IEEE_NATIVE_BUILD_ONLY\"",
    1
  ],
  [
    "candidate[\"functions\"] == 2461 and candidate[\"prefix\"] == \"hianestedint32publicaddirectlayout\"",
    "candidate[\"functions\"] == 2462 and candidate[\"prefix\"] == \"hianestedint32publicaddirectieee\"",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-build.v1",
    "heptatorch.nested-options-int32-public-ad-direct-ieee.cold-build.v1",
    1
  ],
  [
    "candidate[\"complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"]",
    "candidate[\"intermediate_direct2461_complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved\"]",
    1
  ],
  [
    "         and candidate[\"original_acquire2440_cold_or_numerical_qualification_transferred\"] is False,\n",
    "         and candidate[\"original_acquire2440_cold_or_numerical_qualification_transferred\"] is False\n         and candidate[\"native_direct_ieee_changed_functions\"] == 2\n         and candidate[\"native_direct_ieee_private_functions\"] == 1\n         and candidate[\"native_structural_cfg_changed_functions\"] == 2\n         and candidate[\"native_structural_cfg_private_functions\"] == 0\n         and candidate[\"final_changed_direct2461_functions\"] == 4\n         and candidate[\"final_unchanged_direct2461_functions\"] == 2457\n         and candidate[\"complete_direct2461_source_and_full_admission_reexecuted\"] is True\n         and candidate[\"complete_mapped2462_source_before_CFG_reconstructed\"] is True\n         and candidate[\"complete_original_first_binding_copy_and_Version_policy_preserved\"] is True\n         and candidate[\"complete_original_IEEE_pass_body_unchanged\"] is True\n         and candidate[\"same_layout_calls_complete_original_IEEE_pass\"] is True\n         and candidate[\"actual_bound_operand_geometry_preserved\"] is True\n         and candidate[\"all_final_HIA_blocks_reachable\"] is True\n         and candidate[\"direct2461_dead_blocks_preserved_only_in_intermediate_source\"] is True\n         and candidate[\"complete_direct104_same_image_mathematical_migration_required\"] is True\n         and candidate[\"original_direct2461_cold_or_numerical_qualification_transferred\"] is False,\n",
    1
  ],
  [
    "complete independently built2461 candidate with all acquire2440 and earlier intermediate predicates retained",
    "complete independently built2462 candidate with whole direct2461, mapped and CFG inverses and all earlier predicates retained",
    1
  ],
  [
    "builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py\"",
    "builder_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/derive.py\"",
    1
  ],
  [
    "\"clone2413\", \"typed2440\", \"acquire2440\"} <= set(candidate[\"processes\"])",
    "\"clone2413\", \"typed2440\", \"acquire2440\", \"direct2461\"} <= set(candidate[\"processes\"])",
    1
  ],
  [
    "direct2461_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])",
    "direct2461_admission = inputs.json(application / \"direct2461/source-admission.json\", candidate[\"child_reports\"][\"direct2461\"])",
    1
  ],
  [
    "direct2461_admission[\"prefix\"] == candidate[\"prefix\"]",
    "direct2461_admission[\"prefix\"] == \"hianestedint32publicaddirectlayout\"",
    1
  ],
  [
    "direct2461_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")",
    "direct2461_reconstructed == inputs.read(application / \"direct2461/aggregate.hepta\")",
    1
  ],
  [
    "identity(direct2461_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"]",
    "identity(direct2461_reconstructed)[\"sha256\"] == candidate[\"sources\"][\"direct2461\"][\"sha256\"]",
    1
  ],
  [
    "every final2461 native source byte and whole admission independently reconstructed",
    "every complete intermediate2461 source byte and whole admission independently reconstructed",
    1
  ],
  [
    "    reconstructed, inverse, admission = direct2461_reconstructed, direct2461_inverse, direct2461_admission\n",
    "    direct2462_composer_path = ROOT / \"tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/compose.py\"\n    need(str(direct2462_composer_path) in candidate[\"inputs\"], \"actual complete mapped-and-CFG source constructor\")\n    inputs.read(direct2462_composer_path, dict(bytes=30658,\n        sha256=\"6a2c5546e3e4ab5620a393eccc6e4faf6257c18838846a537916355808353097\"))\n    inputs.read(direct2462_composer_path, candidate[\"inputs\"][str(direct2462_composer_path)])\n    direct2462_composer = load(direct2462_composer_path, \"direct_ieee2462_complete_current_source_replay\")\n    direct2462_admission = inputs.json(application / \"composed/source-admission.json\", candidate[\"source_admission\"])\n    direct2462_arguments = direct2462_admission[\"arguments\"]\n    need(direct2462_composer.ARGUMENTS == (\"parent\", \"parent_admission\")\n         and set(direct2462_arguments) == set(direct2462_composer.ARGUMENTS)\n         and direct2462_arguments[\"parent\"] == str(application / \"direct2461/aggregate.hepta\")\n         and direct2462_arguments[\"parent_admission\"] == str(application / \"direct2461/source-admission.json\"),\n         \"actual complete original2461 source and proof are the current constructor inputs\")\n    direct2462_reconstructed, direct2462_inverse = direct2462_composer.compose(\n        *(Path(direct2462_arguments[name]) for name in direct2462_composer.ARGUMENTS))\n    need(direct2462_admission[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-direct-ieee.source.v1\"\n         and direct2462_admission[\"status\"] == \"PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES\"\n         and direct2462_admission[\"functions\"] == 2462 and direct2462_admission[\"parent_functions\"] == 2461\n         and direct2462_admission[\"prefix\"] == candidate[\"prefix\"]\n         and direct2462_admission[\"parent\"] == identity(direct2461_reconstructed)\n         and direct2462_admission[\"complete_original2461_and_every_ancestor_constructor_reexecuted\"]\n         and direct2462_admission[\"complete_original2461_admission_equal_without_omitting_fields\"]\n         and direct2462_admission[\"complete_parent_inverse\"]\n         and direct2462_admission[\"complete_parent_inverse_identity\"] == direct2462_admission[\"parent\"]\n         and direct2462_admission[\"changed_parent_functions\"] == list(direct2462_composer.CHANGED)\n         and direct2462_admission[\"added_functions\"] == list(direct2462_composer.ADDED)\n         and len(direct2462_composer.CHANGED) == 4 and len(direct2462_composer.ADDED) == 1\n         and direct2462_admission[\"unchanged_parent_functions\"] == 2457\n         and set(direct2462_admission[\"complete_function_inverses\"]) == set(direct2462_composer.CHANGED)\n         and direct2462_admission[\"mathematical_changed_functions\"] == list(direct2462_composer.MATH_CHANGED)\n         and direct2462_admission[\"structural_changed_functions\"] == list(direct2462_composer.CFG_CHANGED)\n         and direct2462_admission[\"every_current_block_reachable\"]\n         and len(direct2462_admission[\"complete_current_CFG\"]) == 2462\n         and all(not row[\"unreachable\"] for row in direct2462_admission[\"complete_current_CFG\"].values())\n         and direct2462_admission[\"structural_call_graph_and_reachable_bytes_unchanged\"]\n         and direct2462_admission[\"complete_original_Owner10_19_transaction_unit_and_clone_planner_preserved\"]\n         and direct2462_admission[\"complete_original_first_binding_copy_layout_and_Version_policy_preserved\"]\n         and direct2462_admission[\"complete_original_user_view_constructor_and_scatter_preserved\"]\n         and direct2462_admission[\"original_shared_IEEE_pass_body_preserved\"]\n         and direct2462_admission[\"same_layout_calls_complete_original_IEEE_pass\"]\n         and direct2462_admission[\"actual_existing_bound_operand_geometry_preserved\"]\n         and direct2462_admission[\"mathematical_two_pass_read_Version_capacity_write_single_bump_cleanup_preserved\"]\n         and direct2462_admission[\"complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved\"]\n         and direct2462_admission[\"no_gradient_Version_reset_or_synthetic_Tensor_identity\"]\n         and not direct2462_admission[\"new_noncontiguous_public_user_view_source_present\"]\n         and direct2462_admission[\"no_new_public_domain_beyond_the_complete_original2461\"]\n         and direct2462_admission[\"original_resource_limits_bytes\"] == [20 << 20, 128 << 20]\n         and direct2462_admission[\"original16_expected_gradient_rows_require_exact_current_mathematical_migration\"]\n         and direct2462_admission[\"old2461_dead_blocks_preserved_only_in_complete_intermediate_and_inverse\"]\n         and direct2462_admission[\"no_session_family_selector\"] and direct2462_admission[\"source_only\"]\n         and not direct2462_admission[\"native_built\"] and not direct2462_admission[\"native_executed\"]\n         and not direct2462_admission[\"actual_Torch_executed\"]\n         and not direct2462_admission[\"old_failed_build_or_numerical_qualification_transferred\"]\n         and not direct2462_admission[\"runtime_qualified\"],\n         \"complete mathematical correction and independently proved structural repair without changing old domains\")\n    direct2462_math = direct2462_admission[\"complete_mapped_operand_source_admission\"]\n    direct2462_cfg = direct2462_admission[\"complete_structural_CFG_source_admission\"]\n    need(direct2462_math[\"schema\"] == \"heptatorch.typed-triangle60011-direct-ieee.source.v1\"\n         and direct2462_math[\"status\"] == \"PASS_COMPLETE2462_DIRECT_IEEE_PARENT_AND_FUNCTION_INVERSES\"\n         and direct2462_math[\"functions\"] == 2462 and direct2462_math[\"parent_functions\"] == 2461\n         and direct2462_math[\"parent\"] == direct2462_admission[\"parent\"]\n         and direct2462_math[\"source\"] == direct2462_admission[\"complete_mapped2462_source_before_CFG\"]\n         and direct2462_math[\"changed_parent_functions\"] == list(direct2462_composer.MATH_CHANGED)\n         and direct2462_math[\"added_functions\"] == list(direct2462_composer.ADDED)\n         and direct2462_math[\"unchanged_parent_functions\"] == 2459\n         and direct2462_math[\"complete_parent_inverse\"]\n         and direct2462_math[\"complete_parent_inverse_identity\"] == direct2462_admission[\"parent\"]\n         and direct2462_cfg[\"schema\"] == \"heptatorch.typed-triangle-direct-CFG.source.v1\"\n         and direct2462_cfg[\"status\"] == \"PASS_EXACT_TWO_DEAD_BLOCKS_AND_WHOLE_PARENT_INVERSE\"\n         and direct2462_cfg[\"functions\"] == direct2462_cfg[\"parent_functions\"] == 2462\n         and direct2462_cfg[\"parent\"] == direct2462_math[\"source\"]\n         and direct2462_cfg[\"source\"] == direct2462_admission[\"source\"]\n         and direct2462_cfg[\"changed_parent_functions\"] == list(direct2462_composer.CFG_CHANGED)\n         and direct2462_cfg[\"added_functions\"] == direct2462_cfg[\"removed_functions\"] == []\n         and direct2462_cfg[\"unchanged_parent_functions\"] == 2460\n         and direct2462_cfg[\"complete_parent_inverse\"]\n         and direct2462_cfg[\"complete_parent_inverse_identity\"] == direct2462_math[\"source\"]\n         and direct2462_cfg[\"complete_parent_inverse_identity\"] ==\n             direct2462_admission[\"complete_intermediate_mapped_inverse_identity\"]\n         and direct2462_cfg[\"every_current_block_reachable\"]\n         and direct2462_cfg[\"all_reachable_instruction_bytes_and_callable_ABIs_unchanged\"]\n         and direct2462_cfg[\"entire_call_graph_unchanged\"]\n         and direct2462_cfg[\"complete_native_call_audit\"] == direct2462_admission[\"complete_native_call_audit\"]\n         and direct2462_cfg[\"current_full_source_CFG\"] == direct2462_admission[\"complete_current_CFG\"]\n         and direct2462_cfg[\"complete_Owner_support\"] == direct2462_math[\"complete_Owner_support\"] ==\n             direct2462_admission[\"complete_Owner_support\"] == direct2461_admission[\"complete_Owner_support\"]\n         and direct2462_admission[\"complete_Owner_import_body_identities\"] ==\n             direct2461_admission[\"complete_Owner_import_body_identities\"]\n         and len(direct2462_admission[\"complete_Owner_import_body_identities\"]) == 19,\n         \"both full intermediate inverses, all Owner10/19 policies and every final native CFG/call remain bound\")\n    need(direct2462_composer.canonical(direct2462_admission[\"complete_original_direct2461_source_admission\"]) ==\n             direct2462_composer.canonical(direct2461_admission)\n         and direct2462_composer.canonical(direct2462_math[\"complete_original2461_admission\"]) ==\n             direct2462_composer.canonical(direct2461_admission[\"complete_direct_layout_source_admission\"])\n         and direct2462_composer.canonical(direct2462_admission[\"complete_historical_parent_requirements\"]) ==\n             direct2462_composer.canonical(direct2461_admission[\"required_same_image_tests\"])\n         and direct2462_composer.canonical(direct2462_admission[\"explicit_current_domain_migration\"]) ==\n             direct2462_composer.canonical(direct2461_admission[\"explicit_current_domain_migration\"])\n         and direct2462_composer.canonical(direct2462_inverse) ==\n             direct2462_composer.canonical(direct2462_admission)\n         and direct2462_reconstructed == inputs.read(application / \"composed/aggregate.hepta\")\n         and identity(direct2462_reconstructed) == direct2462_admission[\"source\"]\n         and identity(direct2462_reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n         \"every final2462 byte and every complete original and current admission independently reconstructed\")\n    for path, fact in direct2462_admission[\"inputs\"].items():\n        inputs.read(path, fact)\n    reconstructed, inverse, admission = direct2462_reconstructed, direct2462_inverse, direct2462_admission\n",
    1
  ],
  [
    "gate.check(first, second, 2461, candidate[\"prefix\"])",
    "gate.check(first, second, 2462, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2461, candidate[\"prefix\"])",
    "gate.bind(build, 2462, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2461, candidate[\"prefix\"])",
    "gate.bind(first, 2462, candidate[\"prefix\"])",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_direct_layout_v1/binding.py\",\n                dict(sha256=\"6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b\"))\n",
    1
  ],
  [
    "        int32_public_ad_direct_layout_binding_derivation=BINDING_DERIVATION,\n",
    "        int32_public_ad_direct_layout_binding_derivation=INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION,\n        int32_public_ad_direct_ieee_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "explicit complete2461 direct leaf layout, full acquire2440, typed triangle and all original source/cold profiles",
    "explicit complete2462 real-operand IEEE and CFG, full direct2461 and all original source/cold profiles",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad-direct-layout.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-direct-ieee.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE2461_DIRECT_LAYOUT_COLD_PAIR",
    "PASS_COMPLETE2462_DIRECT_IEEE_COLD_PAIR",
    1
  ],
  [
    "profile=\"nestedint32publicaddirectieee_2462\", functions=2461",
    "profile=\"nestedint32publicaddirectieee_2462\", functions=2462",
    1
  ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _before, _after = _before.encode(), _after.encode()
    assert _before and _after and _before != _after and type(_count) is int and _count > 0
    assert _derived.count(_before) == _count
    _derived = _derived.replace(_before, _after)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _before, _after = _before.encode(), _after.encode()
    assert _inverse.count(_after) == _count
    _inverse = _inverse.replace(_after, _before)
assert _inverse == _original_bytes
assert len(_derived) == 85530
assert _hashlib.sha256(_derived).hexdigest() == "9e9fc45f822c1526a592a27e14fe43437c11b6c24871d92708e61077fa57527f"
BINDING_DERIVATION = dict(
    schema="heptatorch.nested-options-int32-public-ad-direct-ieee.binding-derivation.v1",
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original_direct2461_and_every_ancestor_admission_reexecuted=True,
    complete_original_direct2461_source_and_admission_physical_stage_preserved=True,
    complete_original_direct2461_admission_equal_without_omitting_fields=True,
    complete_intermediate_mapped2462_source_inverse_required=True,
    complete_independent_two_body_structural_CFG_inverse_required=True,
    all_final_native_blocks_entry_reachable_required=True,
    all2457_unaffected_complete_parent_functions_and_all4_existing_ABIs_preserved=True,
    historical_complete2461_accumulation_region_claim_explicitly_scoped=True,
    complete_original_first_binding_copy_layout_Version_and_public_domain_preserved=True,
    all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained=True,
    current104_actual_operand_mathematical_migration_required=True,
    complete_original3104_and_resource12_on_the_exact_current_image_required=True,
    original20MiB_and128MiB_limits_unchanged_required=True,
    full_actual_planner_units_and_artifacts_bound_without_a_fixed_count=True,
    old_failed_build_or_numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-direct-ieee2462-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
