#!/usr/bin/env python3
"""Bind the complete2409 capacity successor, entire original2409 ancestry and both cold builds."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "nested_options_int32_public_ad_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "e97e9e980d314807b0a86c1797e7b4a45f9a389573272e4305bbf315dc6b7c88"
_spec = _util.spec_from_file_location("capacity2409_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "f9770645a9af47ecb36a80e7defd051463ad4726f851a2354eae1656866f3fbf"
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
INT32_PUBLIC_AD_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
  [
    "nestedint32publicad_2409",
    "nestedint32publicadcapacity_2409",
    2
  ],
  [
    "hianestedint32publicad",
    "hianestedint32publicadcapacity",
    2
  ],
  [
    "PASS_NESTED_OPTIONS_INT32_PUBLIC_AD_NATIVE_BUILD_ONLY",
    "PASS_COMPLETE2409_CAPACITY_NATIVE_BUILD_ONLY",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_public_ad_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/derive.py",
    1
  ],
  [
    "tools/current_runtime/nested_options_int32_public_ad_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/compose.py",
    1
  ],
  [
    "heptatorch.nested-options-int32-public-ad.cold-pair.v1",
    "heptatorch.nested-options-int32-public-ad-capacity.cold-pair.v1",
    1
  ],
  [
    "PASS_COMPLETE_NESTED_OPTIONS_INT32_PUBLIC_AD_COLD_PAIR",
    "PASS_COMPLETE2409_CAPACITY_COLD_PAIR",
    1
  ],
  [
    "    inputs.read(HERE / \"binding.py\")\n",
    "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/nested_options_int32_public_ad_v1/binding.py\",\n                dict(sha256=\"e97e9e980d314807b0a86c1797e7b4a45f9a389573272e4305bbf315dc6b7c88\"))\n",
    1
  ],
  [
    "        int32_public_ad_binding_derivation=BINDING_DERIVATION,\n",
    "        int32_public_ad_binding_derivation=INT32_PUBLIC_AD_BINDING_DERIVATION,\n        int32_public_ad_capacity_binding_derivation=BINDING_DERIVATION,\n",
    1
  ],
  [
    "\"explicit complete Int32 retained views, reduction, triangle, binary and F32 public AD2409 source/cold profile\"",
    "\"explicit complete capacity2409 Int32 retained views, reduction, triangle, binary and F32 public AD source/cold profile\"",
    1
  ],
  [
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad.cold-build.v1\"\n",
    "         and candidate[\"schema\"] == \"heptatorch.nested-options-int32-public-ad-capacity.cold-build.v1\"\n         and candidate[\"native_capacity_changed_functions\"] == 1\n         and candidate[\"native_capacity_added_functions\"] == 0\n         and candidate[\"unchanged_capacity_parent_functions\"] == 2408\n         and candidate[\"complete_original2409_source_and_admission_reexecuted\"] is True\n         and candidate[\"original_single_capacity_patch_unchanged\"] is True\n         and candidate[\"original20MiB_resource_limit_retained\"] is True\n         and candidate[\"original2366_capacity_numerical_qualification_transferred\"] is False\n         and candidate[\"original_failed_run_requalified\"] is False\n",
    1
  ],
  [
    "    need(composer.ARGUMENTS == (\"parent\", \"parent_admission\", \"ad_parent\", \"ad_admission\"),\n         \"all four complete Int32 and F32 parent source/admission inputs\")\n",
    "    need(composer.ARGUMENTS == (\"parent\", \"parent_admission\"),\n         \"the complete2409 source/admission containing both full Int32 and F32 original inputs\")\n",
    1
  ],
  [
    "          \"int32trianglereduction2400\", \"int32expand2405\", \"f32publicad2388\"} <= set(candidate[\"processes\"]),",
    "          \"int32trianglereduction2400\", \"int32expand2405\", \"f32publicad2388\", \"int32publicad2409\"} <= set(candidate[\"processes\"]),",
    1
  ],
  [
    "         and identity(reconstructed)[\"sha256\"] == candidate[\"source_sha256\"],\n",
    "         and identity(reconstructed)[\"sha256\"] == candidate[\"source_sha256\"]\n         and admission[\"complete_original2409_source_reconstructed\"]\n         and admission[\"complete_original2409_admission_reexecuted\"]\n         and admission[\"complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted\"]\n         and admission[\"changed_parent_functions\"] == [\"storage_capacity\"]\n         and admission[\"added_functions\"] == []\n         and admission[\"unchanged_parent_functions\"] == 2408\n         and admission[\"original_capacity_patch_bytes_unchanged\"]\n         and admission[\"original_resource_limit_bytes\"] == 20 << 20\n         and admission[\"original_resource_comparison_unchanged\"]\n         and not admission[\"original2366_capacity_numerical_qualification_transferred\"],\n",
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
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "b4395693c35c474dcda1b01804e7016ff82698cab263a08ad2cabf696001a86b"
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
    complete_original2409_and_all_original_ancestor_admissions_reexecuted=True,
    original_single_capacity_patch_and_all2408_other_bodies_unchanged_required=True,
    original20MiB_resource_limit_and_full4944_804_3997_gates_required=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":complete-int32-public-ad-capacity2409-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
