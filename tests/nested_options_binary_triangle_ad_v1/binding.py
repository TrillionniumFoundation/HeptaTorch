#!/usr/bin/env python3
"""Bind the complete2384 image, both sibling source inverses and both original cold-build artifact populations."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_triangle_ad_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "b9a4bf2d307f5f89787004fb252f4f8c8c0eea3513b8257e9e83a20d55b96ab2"
_spec = _util.spec_from_file_location("binary_triangle_ad_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "a61aba47a3d95dea25a2ee8633b4744bea35ef797f3de64a2ea3b613374587a7"
PREVIOUS_BINDING_DERIVATION = _previous.PREVIOUS_BINDING_DERIVATION
NESTED_BINDING_DERIVATION = _previous.NESTED_BINDING_DERIVATION
LOGICAL_BINDING_DERIVATION = _previous.LOGICAL_BINDING_DERIVATION
INT32_BINDING_DERIVATION = _previous.INT32_BINDING_DERIVATION
TRIANGLE_BINDING_DERIVATION = _previous.TRIANGLE_BINDING_DERIVATION
UNARY_BINDING_DERIVATION = _previous.UNARY_BINDING_DERIVATION
TRIANGLE_AD_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "PROFILES = {\"nestedtrianglead_2380\": {\"functions\": 2380, \"prefix\": \"hianestedtrianglead\"}}",
        "PROFILES = {\"nestedbinarytrianglead_2384\": {\"functions\": 2384, \"prefix\": \"hianestedbinarytrianglead\"}}",
        1
    ],
    [
        "and candidate[\"functions\"] == 2380 and candidate[\"prefix\"] == \"hianestedtrianglead\"",
        "and candidate[\"functions\"] == 2384 and candidate[\"prefix\"] == \"hianestedbinarytrianglead\"",
        1
    ],
    [
        "\"complete independently built2380 candidate\"",
        "\"complete independently built2384 candidate\"",
        1
    ],
    [
        "gate.check(first, second, 2380, candidate[\"prefix\"])",
        "gate.check(first, second, 2384, candidate[\"prefix\"])",
        1
    ],
    [
        "gate.bind(build, 2380, candidate[\"prefix\"])",
        "gate.bind(build, 2384, candidate[\"prefix\"])",
        1
    ],
    [
        "gate.bind(first, 2380, candidate[\"prefix\"])",
        "gate.bind(first, 2384, candidate[\"prefix\"])",
        1
    ],
    [
        "\"explicit complete original F32 triangular graph2380 source/cold profile\"",
        "\"explicit complete Int32 binary and F32 triangular graph2384 source/cold profile\"",
        1
    ],
    [
        "profile=\"nestedtrianglead_2380\", functions=2380",
        "profile=\"nestedbinarytrianglead_2384\", functions=2384",
        1
    ],
    [
        "PASS_NESTED_OPTIONS_TRIANGLE_AD_NATIVE_BUILD_ONLY",
        "PASS_NESTED_OPTIONS_BINARY_TRIANGLE_AD_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_ad_v1/derive.py",
        "tools/current_runtime/nested_options_binary_triangle_ad_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/nested_options_triangle_ad_v1/compose.py",
        "tools/current_runtime/nested_options_binary_triangle_ad_v1/compose.py",
        1
    ],
    [
        "heptatorch.nested-options-triangle-ad.cold-pair.v1",
        "heptatorch.nested-options-binary-triangle-ad.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_COLD_PAIR",
        "PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_triangle_ad_v1/binding.py\",\n                dict(sha256=\"b9a4bf2d307f5f89787004fb252f4f8c8c0eea3513b8257e9e83a20d55b96ab2\"))\n",
        1
    ],
    [
        "        triangle_ad_binding_derivation=BINDING_DERIVATION,\n",
        "        triangle_ad_binding_derivation=TRIANGLE_AD_BINDING_DERIVATION,\n        binary_triangle_ad_binding_derivation=BINDING_DERIVATION,\n",
        1
    ],
    [
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-triangle-ad.cold-build.v1\"\n",
        "         and candidate[\"schema\"] == \"heptatorch.nested-options-binary-triangle-ad.cold-build.v1\"\n         and candidate[\"native_binary_imported_functions\"] == 4\n         and candidate[\"native_binary_changed_existing_functions\"] == 1\n         and candidate[\"native_binary_same_dtype_no_gradient_only\"] is True\n         and candidate[\"complete_binary2375_and_triangleAD2380_source_ancestries_reconstructed\"] is True\n         and candidate[\"complete_binary2375_triangleAD2380_and_common2371_inverses_required\"] is True\n         and candidate[\"original_I64_and_Int32_binary_complete_same_image_regressions_required\"] is True\n",
        1
    ],
    [
        "composer.compose(*(Path(arguments[name]) for name in (\"parent\", \"parent_admission\")))",
        "composer.compose(*(Path(arguments[name]) for name in\n        (\"binary_parent\", \"binary_admission\", \"ad_parent\", \"ad_admission\")))",
        1
    ],
    [
        "need({\"native1\", \"native2\", \"partition1\", \"partition2\", \"composed\"} <= set(candidate[\"processes\"]),",
        "need({\"native1\", \"native2\", \"partition1\", \"partition2\", \"composed\",\n          \"unary2371\", \"binary2375\", \"trianglead2380\"} <= set(candidate[\"processes\"]),",
        1
    ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _a != _b and _count > 0 and _derived.count(_a) == _count
    _derived = _derived.replace(_a, _b)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert _inverse.count(_b) == _count
    _inverse = _inverse.replace(_b, _a)
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "a91eae4ab9d3513589b594c35096e109573bcc3e2c29dd027a42379856988d7d"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    complete_both_sibling_and_common_source_admissions_reexecuted=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-binary-triangle-ad2384-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
