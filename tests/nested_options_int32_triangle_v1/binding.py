#!/usr/bin/env python3
"""Bind the entire2388 image, its complete2384 inverse and both original cold artifact populations."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_binary_triangle_ad_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "e06eeac297dcde3a5a28bbe778948b76aadace82dae10322293ddb3a99a55465"
_spec = _util.spec_from_file_location("int32_triangle_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "a91eae4ab9d3513589b594c35096e109573bcc3e2c29dd027a42379856988d7d"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
TRIANGLE_AD_BINDING_DERIVATION = _previous.TRIANGLE_AD_BINDING_DERIVATION
BINARY_TRIANGLE_AD_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "PROFILES = {\"nestedbinarytrianglead_2384\": {\"functions\": 2384, \"prefix\": \"hianestedbinarytrianglead\"}}",
    "PROFILES = {\"nestedint32triangle_2388\": {\"functions\": 2388, \"prefix\": \"hianestedint32triangle\"}}",
    1
  ],
  [
    "and candidate[\"functions\"] == 2384 and candidate[\"prefix\"] == \"hianestedbinarytrianglead\"",
    "and candidate[\"functions\"] == 2388 and candidate[\"prefix\"] == \"hianestedint32triangle\"",
    1
  ],
  [
    "\"complete independently built2384 candidate\"",
    "\"complete independently built2388 candidate\"",
    1
  ],
  [
    "gate.check(first, second, 2384, candidate[\"prefix\"])",
    "gate.check(first, second, 2388, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(build, 2384, candidate[\"prefix\"])",
    "gate.bind(build, 2388, candidate[\"prefix\"])",
    1
  ],
  [
    "gate.bind(first, 2384, candidate[\"prefix\"])",
    "gate.bind(first, 2388, candidate[\"prefix\"])",
    1
  ],
  [
    "\"explicit complete Int32 binary and F32 triangular graph2384 source/cold profile\"",
    "\"explicit complete Int32 tril/triu, binary and F32 triangular graph2388 source/cold profile\"",
    1
  ],
  [
    "profile=\"nestedbinarytrianglead_2384\", functions=2384",
    "profile=\"nestedint32triangle_2388\", functions=2388",
    1
  ],
  [
    "PASS_NESTED_OPTIONS_BINARY_TRIANGLE_AD_NATIVE_BUILD_ONLY",
    "PASS_NESTED_OPTIONS_INT32_TRIANGLE_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "tools/current_runtime/nested_options_binary_triangle_ad_v1/derive.py",
    "tools/current_runtime/nested_options_int32_triangle_v1/derive.py",
    1
  ],
  [
    "tools/current_runtime/nested_options_binary_triangle_ad_v1/compose.py",
    "tools/current_runtime/nested_options_int32_triangle_v1/compose.py",
    1
  ],
  [
    "heptatorch.nested-options-binary-triangle-ad.cold-pair.v1",
    "heptatorch.nested-options-int32-triangle.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_COLD_PAIR",
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_TRIANGLE_COLD_PAIR",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_binary_triangle_ad_v1/binding.py\",\n                dict(sha256=\"e06eeac297dcde3a5a28bbe778948b76aadace82dae10322293ddb3a99a55465\"))\n",
    1
  ],
  [
    "        binary_triangle_ad_binding_derivation=BINDING_DERIVATION,\n",
    "        binary_triangle_ad_binding_derivation=BINARY_TRIANGLE_AD_BINDING_DERIVATION,\n        int32_triangle_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-binary-triangle-ad.cold-build.v1\"\n",
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-triangle.cold-build.v1\"\n         and candidate[\"native_int32_triangle_imported_functions\"] == 4\n         and candidate[\"native_int32_triangle_changed_existing_functions\"] == 1\n         and candidate[\"native_int32_triangle_no_gradient_only\"] is True\n         and candidate[\"original_triangle_mask_and_fill_unchanged\"] is True\n         and candidate[\"complete_union2384_and_all_original_source_ancestries_reconstructed\"] is True\n         and candidate[\"original_six_dtype_and_new_Int32_triangle_same_image_regressions_required\"] is True\n",
    1
  ],
  [
    "composer.compose(*(Path(arguments[name]) for name in\n        (\"binary_parent\", \"binary_admission\", \"ad_parent\", \"ad_admission\")))",
    "composer.compose(*(Path(arguments[name]) for name in (\"parent\", \"parent_admission\")))",
    1
  ],
  [
    "          \"unary2371\", \"binary2375\", \"trianglead2380\"} <= set(candidate[\"processes\"]),",
    "          \"unary2371\", \"binary2375\", \"trianglead2380\", \"binarytrianglead2384\"} <= set(candidate[\"processes\"]),",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "f3cd6b5e4067b56179114668e096761d322dc1f813a03ea87d636e5f31354738"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_union2384_and_all_original_ancestor_admissions_reexecuted=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-int32-triangle2388-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
