#!/usr/bin/env python3
"""Bind every original source, artifact and process predicate of the complete triangular AD2380 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_unary_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"
_spec = _util.spec_from_file_location("triangle_ad_whole_previous_unary_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "84f0d581a9fb678bd20d0b29e0f8be866d1046e8867ac438ba4208d6facc7ec4"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "PROFILES = {\"nestedint32unary_2371\": {\"functions\": 2371, \"prefix\": \"hianestedint32unary\"}}",
        "PROFILES = {\"nestedtrianglead_2380\": {\"functions\": 2380, \"prefix\": \"hianestedtrianglead\"}}",
        1
    ],
    [
        "and candidate[\"functions\"] == 2371 and candidate[\"prefix\"] == \"hianestedint32unary\"",
        "and candidate[\"functions\"] == 2380 and candidate[\"prefix\"] == \"hianestedtrianglead\"",
        1
    ],
    [
        "\"complete independently built2371 candidate\"",
        "\"complete independently built2380 candidate\"",
        1
    ],
    [
        "gate.check(first, second, 2371, candidate[\"prefix\"])",
        "gate.check(first, second, 2380, candidate[\"prefix\"])",
        1
    ],
    [
        "gate.bind(build, 2371, candidate[\"prefix\"])",
        "gate.bind(build, 2380, candidate[\"prefix\"])",
        1
    ],
    [
        "gate.bind(first, 2371, candidate[\"prefix\"])",
        "gate.bind(first, 2380, candidate[\"prefix\"])",
        1
    ],
    [
        "\"explicit complete signed Int32 unary2371 source/cold profile\"",
        "\"explicit complete original F32 triangular graph2380 source/cold profile\"",
        1
    ],
    [
        "profile=\"nestedint32unary_2371\", functions=2371",
        "profile=\"nestedtrianglead_2380\", functions=2380",
        1
    ],
    [
        "PASS_NESTED_OPTIONS_INT32_UNARY_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_TRIANGLE_AD_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_unary_v1/derive.py",
        "tools/current_runtime/nested_options_triangle_ad_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_int32_unary_v1/compose.py",
        "tools/current_runtime/nested_options_triangle_ad_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-int32-unary.cold-pair.v1",
        "heptatorch.nested-options-triangle-ad.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_unary_v1/binding.py\",\n                dict(sha256=\"cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b\"))\n",
        1
    ],
    [
        "        int32_unary_binding_derivation=BINDING_DERIVATION,\n",
        "        int32_unary_binding_derivation=UNARY_BINDING_DERIVATION,\n        triangle_ad_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-unary.cold-build.v1\"\n",
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-triangle-ad.cold-build.v1\"\n         and candidate[\"native_triangle_ad_imported_functions\"] == 5\n         and candidate[\"native_triangle_ad_fallback_aliases\"] == 4\n         and candidate[\"native_triangle_ad_changed_existing_functions\"] == 6\n         and candidate[\"original_triangle_AD906_same_image_regression_required\"] is True\n         and candidate[\"mixed_generic57_and_typed217_221_graphs_require_independent_tests\"] is True\n",
        1
    ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _a != _b and _derived.count(_a) == _count
    _derived = _derived.replace(_a, _b)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert _inverse.count(_b) == _count
    _inverse = _inverse.replace(_b, _a)
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "a61aba47a3d95dea25a2ee8633b4744bea35ef797f3de64a2ea3b613374587a7"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-triangle-ad-2380-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
