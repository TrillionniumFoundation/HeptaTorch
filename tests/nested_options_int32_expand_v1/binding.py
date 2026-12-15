#!/usr/bin/env python3
"""Bind the full2405 true retained-view image, complete2400 ancestry and both original cold populations."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_triangle_reduction_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "ba6947715734df196300d654b63801c7897241ef1706ba8ca9b35980c64dac10"
_spec = _util.spec_from_file_location("int32_expand_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "a1666b126e50c2e17060dd3b92036a80c8c501ea620394fc2782ad74e6601907"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
TRIANGLE_AD_BINDING_DERIVATION = _previous.TRIANGLE_AD_BINDING_DERIVATION
BINARY_TRIANGLE_AD_BINDING_DERIVATION = _previous.BINARY_TRIANGLE_AD_BINDING_DERIVATION
INT32_TRIANGLE_BINDING_DERIVATION = _previous.INT32_TRIANGLE_BINDING_DERIVATION
INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "PROFILES = {\"nestedint32trianglereduction_2400\": {\"functions\": 2400, \"prefix\": \"hianestedint32trianglereduction\"}}",
    "PROFILES = {\"nestedint32expand_2405\": {\"functions\": 2405, \"prefix\": \"hianestedint32expand\"}}",
    1
  ],
  [
    "and candidate[\"functions\"] == 2400 and candidate[\"prefix\"] == \"hianestedint32trianglereduction\"",
    "and candidate[\"functions\"] == 2405 and candidate[\"prefix\"] == \"hianestedint32expand\"",
    1
  ],
  [
    "\"complete independently built2400 candidate\"",
    "\"complete independently built2405 candidate\"",
    1
  ],
  [
    "gate.check(first, second, 2400, candidate[\"prefix\"])",
    "gate.check(first, second, 2405, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2400, candidate[\"prefix\"])",
    "gate.bind(build, 2405, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2400, candidate[\"prefix\"])",
    "gate.bind(first, 2405, candidate[\"prefix\"])",
    1
  ],
  [
    "\"explicit complete Int32 reduction and tril/triu, binary and F32 graph2400 source/cold profile\"",
    "\"explicit complete retained Int32 expand, reduction, triangle, binary and F32 graph2405 source/cold profile\"",
    1
  ],
  [
    "profile=\"nestedint32trianglereduction_2400\", functions=2400",
    "profile=\"nestedint32expand_2405\", functions=2405",
    1
  ],
  [
    "PASS_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_NATIVE_BUILD_ONLY",
    "PASS_NESTED_OPTIONS_INT32_EXPAND_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_triangle_reduction_v1/derive.py",
    "tools/current_runtime/nested_options_int32_expand_v1/derive.py",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_triangle_reduction_v1/compose.py",
    "tools/current_runtime/nested_options_int32_expand_v1/compose.py",
    1
  ],
  [
    "heptatorch.nested-options-int32-triangle-reduction.cold-pair.v1",
    "heptatorch.nested-options-int32-expand.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_REDUCTION_COLD_PAIR",
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_COLD_PAIR",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_triangle_reduction_v1/binding.py\",\n                dict(sha256=\"ba6947715734df196300d654b63801c7897241ef1706ba8ca9b35980c64dac10\"))\n",
    1
  ],
  [
    "        int32_triangle_reduction_binding_derivation=BINDING_DERIVATION,\n",
    "        int32_triangle_reduction_binding_derivation=INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION,\n        int32_expand_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-triangle-reduction.cold-build.v1\"\n",
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-expand.cold-build.v1\"\n         and candidate[\"native_int32_expand_private_functions\"] == 5\n         and candidate[\"native_int32_expand_changed_existing_functions\"] == 1\n         and candidate[\"complete_int32_expand_root_policy_count\"] == 13\n         and candidate[\"retained_int32_expand_real_root\"] is True\n         and candidate[\"int32_expand_source_and_target_mixed_dispatch\"] is True\n         and candidate[\"complete_original2400_and_all_ancestor_admissions_reexecuted\"] is True\n         and candidate[\"original_expand_and_new_Int32_retained_view_same_image_regressions_required\"] is True\n",
    1
  ],
  [
    "          \"unary2371\", \"binary2375\", \"trianglead2380\", \"binarytrianglead2384\", \"int32triangle2388\"} <= set(candidate[\"processes\"]),",
    "          \"unary2371\", \"binary2375\", \"trianglead2380\", \"binarytrianglead2384\", \"int32triangle2388\",\n          \"int32trianglereduction2400\"} <= set(candidate[\"processes\"]),",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "f00b9bbc401933448b126d5e2c392e3e60b716581559a0920e7188dda9d0fa25"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_original2400_and_all_original_ancestor_admissions_reexecuted=True,
    complete_true225_and_unchanged_root_Storage_Version_release_required=True,
    both_expand_as_mixed_dtype_directions_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-expand2405-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
