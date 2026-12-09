#!/usr/bin/env python3
"""Admit a separately named CPU profile without changing any original guard predicate."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DONOR = HERE.parent / "f64_sqrt_exha_amd"
OLD_CONTRACT = "a62949d84eca866e6b82e54d9dedbd249ac0a5e6e952aa1fa59d4daab901e1fc"
OLD_GUARD = "a270eafba00ab7498e9092d4a9cf301204eb27711ea755b768d1332427582a80"
OLD_MODEL = "AMD EPYC 9V74 80-Core Processor"
MODEL = "AMD RYZEN AI MAX+ 395 w/ Radeon 8060S"
EDITS = (
    ('HERE = Path(__file__).resolve().parent',
     'HERE = Path(__file__).resolve().parent.parent / "f64_sqrt_exha_amd"'),
    ('contract = json.loads((HERE / "source-contract.json").read_bytes())',
     'contract = json.loads((Path(__file__).resolve().parent / "measured-profile-contract.json").read_bytes())'),
)
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("explicit Ryzen EXHA profile: " + message)


def admit():
    old_contract = (DONOR / "source-contract.json").read_bytes()
    old_guard = (DONOR / "profile_guard.py").read_bytes()
    need(sha(old_contract) == OLD_CONTRACT and sha(old_guard) == OLD_GUARD,
         "complete unchanged original EPYC profile and guard")
    new_contract = (HERE / "measured-profile-contract.json").read_bytes()
    need(old_contract.count(OLD_MODEL.encode()) == 1
         and new_contract == old_contract.replace(OLD_MODEL.encode(), MODEL.encode(), 1),
         "only the explicit CPU model binding differs in the complete contract")
    original, actual = json.loads(old_contract), json.loads(new_contract)
    restored = json.loads(new_contract)
    restored["profile"]["model_name"] = OLD_MODEL
    need(restored == original and actual["profile"]["model_name"] == MODEL,
         "complete contract JSON inverse with all numerical and dispatch pins retained")
    candidate = old_guard
    for before, after in EDITS:
        need(candidate.count(before.encode()) == 1, "unique original guard path binding")
        candidate = candidate.replace(before.encode(), after.encode(), 1)
    guard = (HERE / "profile_guard.py").read_bytes()
    need(guard == candidate, "complete unchanged observation and refusal predicates")
    inverse = guard
    for before, after in reversed(EDITS):
        need(inverse.count(after.encode()) == 1, "unique derived guard inverse binding")
        inverse = inverse.replace(after.encode(), before.encode(), 1)
    need(inverse == old_guard, "complete original guard inverse")
    return dict(schema="heptatorch.f64-packet-exha-ryzen-profile-source.v1",
        status="SOURCE_VERIFIED_ACTUAL_PROFILE_MEASUREMENT_REQUIRED",
        old_contract_sha256=OLD_CONTRACT, old_guard_sha256=OLD_GUARD,
        selected_contract_sha256=sha(new_contract), selected_guard_sha256=sha(guard),
        original_model=OLD_MODEL, selected_model=MODEL,
        complete_contract_inverse=True, complete_guard_inverse=True,
        guard_path_binding_changes=2, validation_predicates_removed=0,
        whole_original_primitive_table_retained=True,
        selected_primitive_sha256=actual["primitive_sha256"],
        dispatch_selection_changed=False, native_numerical_source_changed=False,
        numerical_success_transferred=False, original_profile_refusal_reclassified=False,
        native_or_reference_execution_by_admission=False, full_pytorch_rewrite_complete=False)


if __name__ == "__main__":
    print(json.dumps(admit(), sort_keys=True))
