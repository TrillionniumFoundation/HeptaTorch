#!/usr/bin/env python3
"""Run original training492 on integrated2322 with a complete coordinator inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "triangle_indices_training_v1/run.py"
ORIGINAL_SHA256 = "5ee894021796c1b35bacd2b3160168dd06d3b163d244fc029997c3f354ab010f"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original = ORIGINAL.read_bytes()
    if identity(original)["sha256"] != ORIGINAL_SHA256:
        raise ValueError("the complete frozen training492 coordinator changed")
    edits = [
        (b"indices", b"integrated", 7, "select the fixed integrated build rechecker and label this sibling image"),
        (b"INDICES", b"INTEGRATED", 3, "select the integrated build status and new observed gate status"),
        (b"2313", b"2322", 4, "label the exact new function-count image without changing case predicates"),
        (b"tools/current_runtime/rankn_triangle_integrated_v1", b"tools/current_runtime/triangle_integrated_v1", 1, "select the exact maintained common-image package"),
        (b'"--build-report", application / "report.json", "--output", target])',
         b'"--build-report", application / "report.json", "--output", target, "--native-sha256", lock["fixed_native_sha256"]])',
         1, "supply the explicit frozen native identity required by the common-image full reader"),
        (b"qualification_producers=pins)",
         b"qualification_producers=pins, coordinator_derivation=TRAINING_DERIVATION)",
         1, "bind the complete coordinator inverse in every new execution report"),
        (b'    (output / "processes").mkdir()\n',
         b'    (output / "processes").mkdir()\n'
         b'    dump(output / "coordinator-derivation.json", TRAINING_DERIVATION)\n'
         b'    (output / "derived-coordinator.py").write_bytes(DERIVED_COORDINATOR)\n',
         1, "retain the entire executed derived coordinator and its proof"),
        (b"previous2305_pass_transferred=False, actual_torch_executed_this_run=False,",
         b"previous2305_pass_transferred=False, previous2313_pass_transferred=False, actual_torch_executed_this_run=False,",
         1, "make the separate new native execution boundary explicit"),
    ]
    changed, audit = original, []
    for old, new, count, reason in edits:
        if changed.count(old) != count or new in changed:
            raise ValueError("exact bounded coordinator edit: " + reason)
        changed = changed.replace(old, new)
        audit.append(dict(reason=reason, occurrences=count, removed=identity(old), added=identity(new)))
    restored = changed
    for old, new, count, reason in reversed(edits):
        if restored.count(new) != count:
            raise ValueError("unique complete inverse edit: " + reason)
        restored = restored.replace(new, old)
    if restored != original:
        raise ValueError("inverse must recover the whole original training coordinator")
    proof = dict(schema="heptatorch.triangle-integrated.training-coordinator-derivation.v1",
        original=identity(original), derived=identity(changed), complete_original_inverse=True,
        original_coordinator_modified=False, original_native_gates_modified=False,
        original_populations_and_numeric_owner_exception_predicates_unchanged=True, edits=audit)
    return changed, proof


def main():
    body, proof = derive()
    namespace = dict(__file__=str(Path(__file__).resolve()), __name__="integrated2322_derived_original_training492",
                     TRAINING_DERIVATION=proof, DERIVED_COORDINATOR=body)
    exec(compile(body, str(HERE / "derived-coordinator.py"), "exec", dont_inherit=True, optimize=0), namespace)
    namespace["main"]()


if __name__ == "__main__":
    main()
