#!/usr/bin/env python3
"""Bind complete2409, both whole source parents, every ancestor and both independent cold builds."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_expand_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "e006fd91bbbd9001968278fa9e924824ea76788331a3818ad2e69453683fe13a"
_spec = _util.spec_from_file_location("publicad2409_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "f00b9bbc401933448b126d5e2c392e3e60b716581559a0920e7188dda9d0fa25"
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
INT32_EXPAND_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "PROFILES = {\"nestedint32expand_2405\": {\"functions\": 2405, \"prefix\": \"hianestedint32expand\"}}",
    "PROFILES = {\"nestedint32publicad_2409\": {\"functions\": 2409, \"prefix\": \"hianestedint32publicad\"}}",
    1
  ],
  [
    "and candidate[\"functions\"] == 2405 and candidate[\"prefix\"] == \"hianestedint32expand\"",
    "and candidate[\"functions\"] == 2409 and candidate[\"prefix\"] == \"hianestedint32publicad\"",
    1
  ],
  [
    "\"complete independently built2405 candidate\"",
    "\"complete independently built2409 candidate\"",
    1
  ],
  [
    "gate.check(first, second, 2405, candidate[\"prefix\"])",
    "gate.check(first, second, 2409, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2405, candidate[\"prefix\"])",
    "gate.bind(build, 2409, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2405, candidate[\"prefix\"])",
    "gate.bind(first, 2409, candidate[\"prefix\"])",
    1
  ],
  [
    "\"explicit complete retained Int32 expand, reduction, triangle, binary and F32 graph2405 source/cold profile\"",
    "\"explicit complete Int32 retained views, reduction, triangle, binary and F32 public AD2409 source/cold profile\"",
    1
  ],
  [
    "profile=\"nestedint32expand_2405\", functions=2405",
    "profile=\"nestedint32publicad_2409\", functions=2409",
    1
  ],
  [
    "PASS_NESTED_OPTIONS_INT32_EXPAND_NATIVE_BUILD_ONLY",
    "PASS_NESTED_OPTIONS_INT32_PUBLIC_AD_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_expand_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_v1/derive.py",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_expand_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_v1/compose.py",
    1
  ],
  [
    "heptatorch.nested-options-int32-expand.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_COLD_PAIR",
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_PUBLIC_AD_COLD_PAIR",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_expand_v1/binding.py\",\n                dict(sha256=\"e006fd91bbbd9001968278fa9e924824ea76788331a3818ad2e69453683fe13a\"))\n",
    1
  ],
  [
    "        int32_expand_binding_derivation=BINDING_DERIVATION,\n",
    "        int32_expand_binding_derivation=INT32_EXPAND_BINDING_DERIVATION,\n        int32_public_ad_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-expand.cold-build.v1\"\n",
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad.cold-build.v1\"\n         and candidate[\"native_F32_public_AD_original_gateway_and_emitter_functions\"] == 3\n         and candidate[\"native_F32_public_AD_current_dispatch_fallbacks\"] == 1\n         and candidate[\"native_F32_public_AD_changed_existing_functions\"] == 1\n         and candidate[\"complete_original2405_and_F32_2388_source_inverses_required\"] is True\n         and candidate[\"common2384_source_and_admission_identical\"] is True\n         and candidate[\"complete_60016_and_all_original_dispatch_routes_retained\"] is True\n         and candidate[\"F32_public_AD_request_version\"] == 2\n         and candidate[\"F32_public_AD_rank_bounds\"] == [2, 4]\n         and candidate[\"original_F32_version1_and_Half_BFloat16_kernels_unchanged\"] is True\n         and candidate[\"original_F32_5436_same_graph_and_boundary_lifetimes_required\"] is True\n         and candidate[\"full_mixed_new_public_F32_and_Int32_same_session_controls_required\"] is True\n         and candidate[\"native_F32_public_AD_v2_added_functions\"] == 4\n         and candidate[\"native_F32_public_AD_v2_changed_functions\"] == 1\n         and candidate[\"explicit_version2_only\"] is True\n         and candidate[\"original_version1_numeric_and_refusal_bodies_unchanged\"] is True\n         and candidate[\"full2384_source_and_admission_reexecuted\"] is True\n         and candidate[\"same_generic57_F32_engine_exposed_at217_and221\"] is True\n         and candidate[\"Half_typed_VJP_triangle_traversal_extended\"] is False\n         and candidate[\"original_and_new_complete_same_graph_regressions_required\"] is True\n",
    1
  ],
  [
    "          \"int32trianglereduction2400\"} <= set(candidate[\"processes\"]),",
    "          \"int32trianglereduction2400\", \"int32expand2405\", \"f32publicad2388\"} <= set(candidate[\"processes\"]),",
    1
  ],
  [
    "    need(inverse == admission and reconstructed == inputs.read(application / \"composed/aggregate.hepta\")",
    "    need(composer.canonical(inverse) == composer.canonical(admission)\n         and reconstructed == inputs.read(application / \"composed/aggregate.hepta\")",
    1
  ],
  [
    "    reconstructed, inverse = composer.compose(*(Path(arguments[name]) for name in (\"parent\", \"parent_admission\")))",
    "    need(composer.ARGUMENTS == (\"parent\", \"parent_admission\", \"ad_parent\", \"ad_admission\"),\n         \"all four complete Int32 and F32 parent source/admission inputs\")\n    reconstructed, inverse = composer.compose(*(Path(arguments[name]) for name in composer.ARGUMENTS))",
    1
  ]
]
_derived = _original_bytes
_positions = []
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _a != _b and _count > 0 and _derived.count(_a) == _count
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "f9770645a9af47ecb36a80e7defd051463ad4726f851a2354eae1656866f3fbf"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original2405_and_all_ancestor_admissions_reexecuted=True,
    complete_original_F32_2388_source_and_admission_reexecuted=True,
    common2384_source_and_admission_bytes_equal_required=True,
    complete_60016_dispatch_retained_in_new_F32_fallback_required=True,
    complete_JSON_ABI_admission_equal_without_omitting_fields=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-int32-public-ad2409-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
