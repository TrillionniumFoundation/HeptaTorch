#!/usr/bin/env python3
"""Exercise real fixed fixtures, isolation failures, and the complete source inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("execution_inputs_controls_" + name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def verify_derivation(proof, raw):
    parent = (HERE / proof["parent"]).read_bytes()
    if sha(parent) != proof["parent_sha256"] or sha(raw) != proof["derived_sha256"]:
        raise ValueError("complete preparer or runner source identity")
    for edit in reversed(proof["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        if raw.count(after) != edit["count"] or edit["count"] != 1:
            raise ValueError("unique complete source inverse anchor")
        raw = raw.replace(after, before, 1)
    if raw != parent or not proof["whole_file_inverse_exact"]:
        raise ValueError("complete unchanged parent source inverse")


def run(repository, output):
    library, common = load("execution_inputs"), load("profile")
    proof = json.loads((HERE / "execution-preparation-derivation.json").read_bytes())
    if proof["execution_input_helper_sha256"] != sha((HERE / "execution_inputs.py").read_bytes()):
        raise ValueError("exact production fixture materializer")
    for role in ("preparer", "runner"):
        row = proof[role]
        verify_derivation(row, (HERE / row["derived"]).read_bytes())
    repository = repository.resolve(strict=True)
    output = output.absolute()
    if output.exists() or output.is_relative_to(repository):
        raise ValueError("new independent controls output")
    output.mkdir(parents=True)
    inputs = common.Inputs()
    pins = library.collect(repository, inputs.bind)
    positive = output / "positive"
    candidate = positive / "candidate"
    candidate.mkdir(parents=True)
    for relative in pins:
        if relative in library.INTENTS:
            continue
        target = candidate / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repository / relative, target)
        target.chmod(0o600)
    already_prepared = candidate / next(name for name in sorted(pins) if name not in library.INTENTS)
    already_prepared.chmod(pins[already_prepared.relative_to(candidate).as_posix()]["mode"])
    inputs.bind(already_prepared)
    bound_identity = library.identity(already_prepared)
    actual = library.materialize(repository, positive, {}, {}, inputs)
    if library.identity(already_prepared) != bound_identity:
        raise ValueError("already prepared and bound fixture identity changed")
    for relative, pin in pins.items():
        target = candidate / relative
        if sha(target.read_bytes()) != pin["sha256"] or stat.S_IMODE(target.stat().st_mode) != pin["mode"]:
            raise ValueError("entire positive fixture did not retain its original contract")
    if [name for name, row in actual["files"].items() if row["created"]] != sorted(library.INTENTS):
        raise ValueError("only the two actually missing historical intents are restored")
    rejected = []

    def reject(name, function):
        try:
            function()
        except (ValueError, AssertionError, OSError) as error:
            rejected.append(dict(name=name, error_type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("accepted corrupt input: " + name)

    for role in ("preparer", "runner"):
        row = proof[role]
        reject(role + "-changed-source", lambda row=row: verify_derivation(
            row, (HERE / row["derived"]).read_bytes() + b"\n"))
    first = sorted(pins)[0]
    broken = output / "wrong-candidate-bytes"
    target = broken / "candidate" / first
    target.parent.mkdir(parents=True)
    target.write_bytes(b"not the original fixed input\n")
    reject("existing-candidate-byte-change", lambda: library.materialize(
        repository, broken, {}, {}, common.Inputs()))
    linked = output / "symlinked-candidate"
    target = linked / "candidate" / first
    target.parent.mkdir(parents=True)
    target.symlink_to(repository / first)
    reject("candidate-aliases-original", lambda: library.materialize(
        repository, linked, {}, {}, common.Inputs()))
    hardlinked = output / "hardlinked-candidate"
    target = hardlinked / "candidate" / first
    target.parent.mkdir(parents=True)
    private_origin = output / "private-hardlink-source"
    private_origin.write_bytes((repository / first).read_bytes())
    target.hardlink_to(private_origin)
    reject("candidate-shared-inode", lambda: library.materialize(
        repository, hardlinked, {}, {}, common.Inputs()))
    reject("source-checkout-as-output", lambda: library.materialize(
        repository, repository, {}, {}, common.Inputs()))
    reject("relative-parent-escape", lambda: library.relative_path("../outside"))
    inputs.recheck()
    report = dict(schema="heptatorch.successor.original35-execution-input-controls.v1",
                  status="PASS_FIXED_EXECUTION_INPUTS_AND_SOURCE_CONTROLS",
                  actual_input_preparation=actual, rejected=rejected, controls=len(rejected),
                  all_original_input_bytes_and_modes_preserved=True,
                  inputs=inputs.records, numerical_expectations_modified=False,
                  native_executed=False, Torch_executed=False, full_pytorch_rewrite_complete=False)
    with (output / "report.json").open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    value = run(args.repository, args.output)
    print(json.dumps(dict(status=value["status"], controls=value["controls"],
                          fixed_files=value["actual_input_preparation"]["files_count"])))


if __name__ == "__main__":
    main()
