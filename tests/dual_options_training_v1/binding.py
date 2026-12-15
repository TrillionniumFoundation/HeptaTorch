#!/usr/bin/env python3
"""Bind every source/object/process byte for the combined dual-options2307 image."""
import hashlib as _hashlib
from pathlib import Path as _Path

_original_path = _Path(__file__).resolve().parents[1] / "dual_roll_actual_v1/binding.py"
_original_bytes = _original_path.read_bytes()
assert _hashlib.sha256(_original_bytes).hexdigest() == "df107664a388096523992c9bdc0c9a784f412c7780e3b3addf604d0a9fe8054c"
_edits = [
    ("2182", "2307", 10),
    ("dualactual2307", "dualoptions2307", 2),
    ("hiadualactual228", "hiadualoptions", 2),
    ("PASS_DUAL_ROLL_ACTUAL_NATIVE_BUILD_ONLY", "PASS_DUAL_OPTIONS_TRAINING_NATIVE_BUILD_ONLY", 1),
    ("tools/current_runtime/dual_roll_actual_v1/compose.py", "tools/current_runtime/dual_options_training_v1/compose.py", 1),
    ("(\"parent\", \"dual\", \"common\", \"roll\")", "(\"parent\", \"parent_admission\", \"base\", \"training\")", 1),
    ("heptatorch.dual-roll-actual.cold-pair.v1", "heptatorch.dual-options-training.cold-pair.v1", 1),
    ("PASS_COMPLETE_DUAL_ROLL_ACTUAL_COLD_PAIR", "PASS_COMPLETE_DUAL_OPTIONS_TRAINING_COLD_PAIR", 1),
    ("    for path, fact in candidate[\"inputs\"].items():\n", "    builder_path = ROOT / \"tools/current_runtime/dual_options_training_v1/derive.py\"\n    inputs.read(builder_path)\n    builder = load(builder_path, \"dual_options_complete_builder_replay\")\n    _, builder_proof = builder.derive()\n    need(candidate[\"coordinator_derivation\"] == builder_proof,\n         \"whole original cold builder and exact combined-source derivation\")\n    for path, fact in candidate[\"inputs\"].items():\n", 1),
    ("    inputs.read(HERE / \"binding.py\")\n", "    inputs.read(HERE / \"binding.py\")\n    inputs.read(ROOT / \"tests/dual_roll_actual_v1/binding.py\",\n                dict(sha256=\"df107664a388096523992c9bdc0c9a784f412c7780e3b3addf604d0a9fe8054c\"))\n", 1),
    ("        complete_corrected_source_inverses_reexecuted=True,\n", "        complete_corrected_source_inverses_reexecuted=True,\n        combined_training_binding_derivation=BINDING_DERIVATION,\n        complete_original_builder_derivation_replayed=True,\n", 1),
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
assert _inverse == _original_bytes
assert _hashlib.sha256(_derived).hexdigest() == "7f8fa9a35cfb4bfac0966d91f8f1cfb9d520815226c542d4dec09249014c63ab"
BINDING_DERIVATION = dict(
    original_sha256=_hashlib.sha256(_original_bytes).hexdigest(),
    derived_sha256=_hashlib.sha256(_derived).hexdigest(),
    complete_original_source_inverse=True,
    explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in _edits],
    all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved=True,
    numerical_qualification_transferred=False)
exec(compile(_derived, str(_original_path) + ":dual-options2307-admission", "exec",
             dont_inherit=True, optimize=0), globals())
assert _original_path.read_bytes() == _original_bytes
