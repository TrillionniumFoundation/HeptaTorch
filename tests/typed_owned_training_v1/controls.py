#!/usr/bin/env python3
"""Exercise complete-population, true-view, raw-content and private-scope refusals."""
import argparse
import errno
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "owned-evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    args.output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location("owned_gate_controls", HERE / "owned_gates.py")
    gates = importlib.util.module_from_spec(spec); spec.loader.exec_module(gates)
    config = gates.POPULATIONS[0]
    source = args.owned_evidence.resolve(strict=True) / config["native"]
    report = json.loads((source / "report.json").read_bytes())
    pins = {str(path): identity(path) for path in (Path(__file__), HERE / "owned_gates.py",
                                                HERE / "verify.py", HERE / "derive.py", source / "report.json")}
    results = []

    def refuse(name, expected, invoke):
        try:
            invoke()
        except ValueError as error:
            need(expected in str(error), "unexpected control failure: " + str(error))
            results.append(dict(name=name, status="PASS_REQUIRED_REFUSAL", error=str(error)))
        else:
            raise ValueError("corrupt input was accepted: " + name)

    def matches(path, pin):
        need(identity(path) == {key: pin[key] for key in ("bytes", "sha256")}, "input changed")

    # These failures precede access to the untouched native raw tree.
    for name, mutate, expected in (
        ("missing-original-case", lambda value: value["cases"].pop(), "complete same-image native owned gate"),
        ("storage-alias-substituted-for-true-view",
         lambda value: value.update(state_view_operation="147 storage alias"),
         "whole update, skip, refusal and genuine-view denominators"),
    ):
        path = args.output / (name + ".json")
        value = json.loads((source / "report.json").read_bytes()); mutate(value)
        path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
        def load(label, requested, altered=path):
            return json.loads(altered.read_bytes()) if label == config["name"] + "-native" else json.loads(Path(requested).read_bytes())
        refuse(name, expected, lambda: gates.verify_population(config, args.owned_evidence, report["binary"],
               load, matches, identity, need, False, None))

    def copy_file(original, destination):
        try:
            os.link(original, destination)
        except OSError as error:
            if error.errno != errno.EXDEV:
                raise
            shutil.copy2(original, destination)
        return destination

    private = args.output / "corrupt-physical-block"
    shutil.copytree(source, private, copy_function=copy_file)
    block = sorted((private / "owner-cas/blocks").glob("*.gz"))[0]
    original_block = source / block.relative_to(private)
    pins[str(original_block)] = identity(original_block)
    raw = bytearray(gzip.decompress(block.read_bytes())); raw[0] ^= 1
    replacement = block.with_name(block.name + ".replacement")
    replacement.write_bytes(gzip.compress(raw, mtime=0)); replacement.replace(block)
    refuse("corrupt-complete-physical-block", "complete bounded physical block content",
           lambda: gates.bind_raw(private, report, matches, identity, need))
    results[-1].update(altered_path=str(block), original=identity(original_block), altered=identity(block))

    output = args.output / "private-success-must-not-exist.json"
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "verify.py"),
            "--application", str(args.application), "--evidence", str(args.evidence),
            "--owned-evidence", str(args.owned_evidence), "--output", str(output)]
    with (args.output / "private-scope.stdout").open("wb") as stdout, \
         (args.output / "private-scope.stderr").open("wb") as stderr:
        process = subprocess.run(argv, stdout=stdout, stderr=stderr, timeout=120, check=False)
    diagnostic = (args.output / "private-scope.stderr").read_text()
    need(process.returncode == 1 and not output.exists() and "oracle-before.json" in diagnostic,
         "observed-only local environment must fail the complete private-reference gate")
    results.append(dict(name="unqualified-private-reference", status="PASS_REQUIRED_REFUSAL",
                        exit_code=process.returncode, success_report_created=False, argv=argv))
    need(all(identity(path) == pin for path, pin in pins.items()), "all original producers and evidence unchanged")
    summary = dict(schema="heptatorch.typed-owned-training.controls.v1",
                   status="PASS_ALL_REQUIRED_INTEGRATION_REFUSALS", controls=results,
                   checked_original_inputs=pins, all_original_inputs_unchanged=True,
                   actual_native_executed=False, actual_torch_executed=False,
                   full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=summary["status"], controls=len(results)), sort_keys=True))


if __name__ == "__main__":
    main()
