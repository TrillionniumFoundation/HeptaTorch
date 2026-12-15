#!/usr/bin/env python3
"""Bind every source, artifact and process of the explicit nested dual2330 cold pair."""
import hashlib as _hashlib
import importlib.util as _util
from pathlib import Path as _Path

_previous_path = _Path(__file__).resolve().parents[1] / "dual_options_training_v1/binding.py"
_previous_bytes = _previous_path.read_bytes()
assert _hashlib.sha256(_previous_bytes).hexdigest() == "efaba166909271da24f1996814d0c6d2765a89238e2aa05a1c69ad5d275640e5"
_spec = _util.spec_from_file_location("nested_dual_whole_previous_binding", _previous_path)
_previous = _util.module_from_spec(_spec)
_spec.loader.exec_module(_previous)
_original_bytes = _previous._derived
assert _hashlib.sha256(_original_bytes).hexdigest() == "7f8fa9a35cfb4bfac0966d91f8f1cfb9d520815226c542d4dec09249014c63ab"
PREVIOUS_BINDING_DERIVATION = _previous.BINDING_DERIVATION
_edits = [
    [
        "2307",
        "2330",
        10
    ],
    [
        "dualoptions2330",
        "nesteddual2330",
        2
    ],
    [
        "hiadualoptions",
        "hianesteddual",
        2
    ],
    [
        "PASS_DUAL_OPTIONS_TRAINING_NATIVE_BUILD_ONLY",
        "PASS_NESTED_DUAL_OPTIONS_NATIVE_BUILD_ONLY",
        1
    ],
    [
        "tools/current_runtime/dual_options_training_v1/derive.py",
        "tools/current_runtime/nested_dual_options_v1/derive.py",
        1
    ],
    [
        "tools/current_runtime/dual_options_training_v1/compose.py",
        "tools/current_runtime/nested_dual_options_v1/compose.py",
        1
    ],
    [
        "(\"parent\", \"parent_admission\", \"base\", \"training\")",
        "(\"parent\", \"parent_admission\", \"base\", \"donor\", \"donor_admission\")",
        1
    ],
    [
        "heptatorch.dual-options-training.cold-pair.v1",
        "heptatorch.nested-dual-options.cold-pair.v1",
        1
    ],
    [
        "PASS_COMPLETE_DUAL_OPTIONS_TRAINING_COLD_PAIR",
        "PASS_COMPLETE_NESTED_DUAL_OPTIONS_COLD_PAIR",
        1
    ],
    [
        "    inputs.read(HERE / \"binding.py\")\n",
        "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/dual_options_training_v1/binding.py\",\n                dict(sha256=\"efaba166909271da24f1996814d0c6d2765a89238e2aa05a1c69ad5d275640e5\"))\n",
        1
    ],
    [
        "        combined_training_binding_derivation=BINDING_DERIVATION,\n",
        "        combined_training_binding_derivation=PREVIOUS_BINDING_DERIVATION,\n        nested_binding_derivation=BINDING_DERIVATION,\n",
        1
    ]
]
_derived = _original_bytes
for _before, _after, _count in _edits:
    _a, _b = _before.encode(), _after.encode()
    assert _derived.count(_a) == _count
    _derived = _derived.replace(_a, _b)
_inverse = _derived
for _before, _after, _count in reversed(_edits):
    _a, _b = _before.encode(), _after.encode()
    assert _inverse.count(_b) == _count
    _inverse = _inverse.replace(_b, _a)
assert _inverse == _original_bytes and _hashlib.sha256(_derived).hexdigest() == "d4606f17f8525c8ffb7322420612ecdeae7db71000117a1216ee845e9be2afbb"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    previous_adapter_sha256=_hashlib.sha256(_previous_bytes).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_previous_path) + ":nested-dual2330-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _previous_path.read_bytes() == _previous_bytes
