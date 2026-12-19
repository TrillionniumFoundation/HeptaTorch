#!/usr/bin/env python3
"""Extend the exact complete common3692 runtime with default-dtype Adam step state."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11877133, sha256="24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3")
PROOF = dict(bytes=691935, sha256="4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870")
SAVED = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
BASIS_LOCK = dict(bytes=65704, sha256="608f87c671391400bcb6e4381724d5fd51da0413ad2d0043801ce3e473016928")
CHANGED = ("owned_adam_new_step", "owned_adam_step_exponent", "owned_adam_apply")
ADDED = ("adam_default_previous_step_exponent", "adam_default_f64_step_exponent", "adam_default_increment_step")
IDENTITY = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in IDENTITY),
         "stable complete input: " + str(path))
    return raw

def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(read(path) == raw, "complete written source")

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def package_inputs(root, lock_name, expected_lock=None):
    root = Path(root).resolve(strict=True)
    lock_raw = read(root / lock_name)
    if expected_lock is not None:
        need(pin(lock_raw) == expected_lock, "whole immutable package lock")
    lock = json.loads(lock_raw)
    expected = {**lock["files"], lock_name: pin(lock_raw)}
    paths = list(root.rglob("*"))
    need(all(not p.is_symlink() for p in paths), "no package symlinks")
    names = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
    need(names == set(expected), "exact complete package population")
    result = {}
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
             "canonical package path")
        raw = read(root / name)
        need(pin(raw) == wanted and stat.S_IMODE((root / name).stat().st_mode) == 0o644,
             "complete source bytes and permissions: " + name)
        result[name] = raw
    return result

def full_inverse(candidate, original, before, current, helpers, changed):
    need(candidate.endswith(helpers), "exact complete helper suffix")
    restored = candidate[:-len(helpers)]
    for name in reversed(CHANGED):
        need(restored.count(changed[name]) == 1, "one entire changed function for inverse")
        restored = restored.replace(changed[name], before[name].encode(), 1)
    need(restored == original, "whole common3692 source recovers byte for byte")
    need(set(current) == set(before) | set(ADDED) and len(current) == 3695 and
         {name for name in before if current[name] != before[name]} == set(CHANGED),
         "exact three replaced and three added functions; all3689 other functions unchanged")

def compose(parent, output, basis_package, actual_parent):
    inputs = package_inputs(HERE, "source-lock.json")
    need(len(inputs) == 12 and inputs["basis-common3692-source-lock.json"] ==
         read(Path(basis_package) / "source-lock.json"), "whole frozen original353 package lock")
    basis = package_inputs(basis_package, "source-lock.json", BASIS_LOCK)
    need(len(basis) == 353, "all353 original source files and permissions")
    original_parent = read(parent)
    need(pin(original_parent) == SAVED, "exact whole Saved3595 source")
    actual = read(actual_parent)
    need(pin(actual) == PARENT, "exact whole existing common3692 build source")
    record = json.loads(inputs["composition.json"])
    need(record["parent"] == {**PARENT, "functions": 3692} and
         record["changed_functions"] == list(CHANGED) and record["added_functions"] == list(ADDED),
         "frozen exact complete mutation inventory")
    basis_root = Path(basis_package).resolve(strict=True)
    check_root = basis_root / "basis-mse3619-v5/basis-v4/basis-core3617"
    C = module(check_root / "basis-call-checker.py", "adam3695_original_calls")
    S = module(check_root / "basis-source-checker.py", "adam3695_original_source")
    A = module(check_root / "basis-ssa-slot-checker.py", "adam3695_original_slots")
    B = module(check_root / "basis-dense-builder.py", "adam3695_original_dense")
    before = C.functions(actual.decode())
    need(len(before) == 3692, "all3692 complete original actual functions")
    # Admit all complete old bodies before any modified source is generated or written.
    for name in CHANGED:
        need(before[name].encode() == inputs["original/" + name + ".hepta"] and
             pin(before[name].encode()) == record["originals"][name],
             "complete original actual common3692 function: " + name)
    output = Path(output).resolve()
    need(output != HERE and HERE not in output.parents and output != basis_root and
         basis_root not in output.parents, "fresh output outside both immutable packages")
    output.mkdir(parents=True, exist_ok=False)
    previous = module(basis_root / "compose.py", "adam3695_complete_original3692")
    original, previous_proof = previous.compose(parent, output / "common3692")
    previous_raw = encode(previous_proof)
    need(original == actual and pin(original) == PARENT and pin(previous_raw) == PROOF and
         previous_proof["functions"] == 3692 and previous_proof["all_inputs_unchanged"] and
         previous_proof["all_original_source_controls_reexecuted"] and
         len(previous_proof["all_seventeen_whole_source_inverses"]) == 17 and
         all(row["complete_byte_inverse"] for row in previous_proof["all_seventeen_whole_source_inverses"]) and
         previous_proof["source_inputs"] == {name: pin(raw) for name, raw in sorted(basis.items())},
         "full original common3692 composer, all original controls, all17 inverses, and full actual source reproduced")
    write(output / "common3692/source-admission.json", previous_raw)
    changed = {name: inputs["changed/" + name + ".hepta"] for name in CHANGED}
    for name in CHANGED:
        need(pin(changed[name]) == record["changed"][name] and
             set(C.functions(changed[name].decode())) == {name}, "one exact changed function")
    helpers = inputs["helpers.hepta"]
    added = C.functions(helpers.decode())
    need(tuple(added) == ADDED and b"".join(body.encode() for body in added.values()) == helpers and
         pin(helpers) == record["helpers"] and not set(added) & set(before),
         "complete exact helper suffix without hidden source")
    alias = before["owned_adam_step_exponent"].replace(
        "fn owned_adam_step_exponent(", "fn adam_default_previous_step_exponent(", 1)
    need(added[ADDED[0]] == alias and alias.replace(
        "fn adam_default_previous_step_exponent(", "fn owned_adam_step_exponent(", 1) ==
         before["owned_adam_step_exponent"], "whole original F32 exponent body inverse")
    donor = before["owned_rmsprop_default_new_step"]
    need(pin(donor.encode()) == {k: record["donor_default_new_step"][k] for k in ("bytes", "sha256")} and
         donor.replace("fn owned_rmsprop_default_new_step(", "fn owned_adam_new_step(", 1).encode() ==
         changed["owned_adam_new_step"], "whole proven default dtype constructor and original ownership retained")
    candidate = original
    for name in CHANGED:
        body = before[name].encode()
        need(candidate.count(body) == 1, "one whole original source replacement")
        candidate = candidate.replace(body, changed[name], 1)
    candidate += helpers
    current = C.functions(candidate.decode())
    full_inverse(candidate, original, before, current, helpers, changed)
    need(len(candidate) == 11881356, "exact whole successor source length")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3695 and
         {name: body.decode() for name, body in dense["definitions"].items()} == current,
         "original strict complete parser consumes every successor source byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "original SSA ceiling: " + name)
        highest = max(highest, slot)
    calls = C.check_calls(before, current)
    controls = []
    def reject(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted Adam source admitted: " + name)
    missing = dict(current)
    del missing[ADDED[0]]
    reject("missing_exact_F32_predecessor", lambda: C.check_calls(before, missing))
    wrong = dict(current)
    wrong["owned_adam_apply"] = wrong["owned_adam_apply"].replace(
        'call(v119,v126) {"function":"adam_default_increment_step"}',
        'call(v119) {"function":"adam_default_increment_step"}', 1)
    need(wrong != current, "real increment ABI mutation")
    reject("increment_wrong_ABI", lambda: C.check_calls(before, wrong))
    reject("duplicate_F64_helper", lambda: B.parse_source(candidate + added[ADDED[1]].encode()))
    corrupted = candidate.replace(changed["owned_adam_new_step"],
                                  before["owned_adam_new_step"].encode(), 1)
    reject("removed_default_dtype_constructor", lambda: full_inverse(
        corrupted, original, before, C.functions(corrupted.decode()), helpers, changed))
    need(len(controls) == 4, "all four actual source corruption controls")
    for root, captured in ((HERE, inputs), (basis_root, basis)):
        for name, raw in captured.items():
            need(read(root / name) == raw and stat.S_IMODE((root / name).stat().st_mode) == 0o644,
                 "every complete source and mode unchanged")
    need(read(parent) == original_parent and read(actual_parent) == actual, "both whole immutable parent sources unchanged")
    write(output / "aggregate.hepta", candidate)
    report = dict(
        schema="heptatorch.adam-default-step3695.source.v1",
        status="PASS_COMPLETE_ADAM_DEFAULT_STEP3695_SOURCE_ONLY",
        parent=PARENT, parent_proof=PROOF, saved_parent=SAVED, source=pin(candidate), functions=3695,
        changed_functions=list(CHANGED), added_functions=list(ADDED), unchanged_parent_functions=3689,
        complete_original_functions_verified_before_mutation=True, actual_original_source_reproduced=True,
        whole_common3692_source_inverse=True, exact_original_F32_exponent_alias_inverse=True,
        original_parameter_and_pow_math_unchanged=True, original_step_exponent_domain_unchanged=True,
        all40_Adagrad_bodies_unchanged=True, all22_MSE_bodies_unchanged=True,
        all_RMSprop_math_and_default_dtype_bodies_unchanged=True,
        complete_original_common3692_composer_executed=True, all_original_source_controls_reexecuted=True,
        complete_original_common3692_source_proof=previous_proof,
        all_seventeen_parent_whole_source_inverses=previous_proof["all_seventeen_whole_source_inverses"],
        source_inputs={name: pin(raw) for name, raw in sorted(inputs.items())},
        original_basis_source_inputs={name: pin(raw) for name, raw in sorted(basis.items())},
        negative_controls=controls, complete_call_ABI_and_DAG=calls,
        dense_envelope={name: dense[name] for name in ("functions", "blocks", "instructions")},
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        all_inputs_unchanged=True, all_source_modes_preserved=True, source_inputs_only=True,
        native_compilation_executed=False, fixed_torch_reference_executed=False,
        numerical_tests_executed=False, numerical_qualification_transferred=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False,
        old_Adagrad48_cases_and_original_reference_unchanged=True,
        original_failure_evidence_retained=True)
    return candidate, report

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("parent", "basis-package", "actual-parent", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    raw, proof = compose(args.parent, args.output, args.basis_package, args.actual_parent)
    encoded = encode(proof)
    write(args.output / "source-admission.json", encoded)
    print(json.dumps(dict(status=proof["status"], source=pin(raw), functions=3695,
                         source_proof=pin(encoded), unchanged_functions=3689,
                         complete_original3692_proof=PROOF, source_controls=4)), flush=True)

if __name__ == "__main__":
    main()
