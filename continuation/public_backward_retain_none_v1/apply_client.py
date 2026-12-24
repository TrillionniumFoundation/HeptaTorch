#!/usr/bin/env python3
"""Complete client-only backward(None) derivation and actual CPython SOURCE gate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_retain_none_v1/"
UTILITY = {
    "path": "continuation/i64_incremental_native_v1/apply_composition.py",
    "blob_sha": "0091a90b0ff5c4d8b38ed9b50b091fdf45e1d4c1",
    "bytes": 24553,
    "sha256": "64e33a18a17607025d71fac8169def42442b9717555b834e7277c91c671aa00a"
}
SCHEMA = "heptatorch.public-backward-retain-none.source-input.v1"
REPORT_SCHEMA = "heptatorch.public-backward-retain-none.actual-source.v1"
STATUS = "PASS_COMPLETE_PUBLIC_BACKWARD_RETAIN_NONE_SOURCE_ONLY"


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    utility_path = root / UTILITY["path"]
    raw = utility_path.read_bytes()
    pin = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if pin != {key: UTILITY[key] for key in pin}:
        raise ValueError("complete original utility source")
    A = types.ModuleType("backward_none_original_utilities")
    A.__file__ = str(utility_path)
    exec(compile(raw, str(utility_path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.no_site == 1
           and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
           "actual isolated unoptimized CPython3.12 SOURCE")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == A.relative(root, PREFIX + "input.json"),
           "exact complete repository,cwd and SOURCE input path")
    custody = A.Custody()
    custody.read(utility_path, UTILITY, 1 << 20)
    raw_input = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw_input)["sha256"] == input_sha256, "entire caller-bound input")
    I = A.decode(raw_input)
    A.need(I["schema"] == SCHEMA and A.same(I["utility"], UTILITY)
           and set(I["programs"]) == {"apply", "controls"},
           "exact client-only source contract")
    A.need(I["programs"]["apply"]["path"] == PREFIX + "apply_client.py"
           and Path(__file__).absolute() == A.relative(root, I["programs"]["apply"]["path"]),
           "actual self-bound SOURCE producer")
    bodies = read_all(A, custody, root, I)
    A.need(bodies[I["programs"]["apply"]["path"]] == custody.read(Path(__file__).absolute(),
        I["programs"]["apply"], 1 << 20), "complete actual source entry bytes")
    return A, custody, I, root, dict(path=str(input_path), **A.identity(raw_input))


def read_all(A, custody, root, I):
    rows = I["files"]
    A.need(type(rows) is list and len(rows) == I["file_count"]
           and [row["path"] for row in rows] == sorted({row["path"] for row in rows}),
           "complete uniquely sorted source closure")
    fixed = [I["utility"], I["loader"], I["delta"], I["after_tensor"],
             I["upstream"], I["upstream_license"], *I["programs"].values(),
             *I["client_before14"].values()]
    unique = {}
    for pin in fixed:
        path = pin["path"]
        A.need(path not in unique or A.same(unique[path], pin), "one identity per declared source")
        unique[path] = pin
    A.need(A.same(rows, [unique[path] for path in sorted(unique)]),
           "no undeclared or missing complete source input")
    A.need(len(I["client_before14"]) == 14 and I["file_count"] == 22
           and I["python_count"] == 20
           and I["full_file_bytes"] == sum(row["bytes"] for row in rows),
           "exact whole source census")
    bodies = {}
    for pin in rows:
        raw = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        bodies[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
    return bodies


def derive_client14(A, custody, repository, I):
    root = Path(repository).absolute()
    bodies = read_all(A, custody, root, I)
    before = {name: bodies[pin["path"]] for name, pin in I["client_before14"].items()}
    after = dict(before)
    after["heptatorch/_tensor.py"] = bodies[I["after_tensor"]["path"]]
    delta = A.decode(bodies[I["delta"]["path"]])
    controls = A.load_module(bodies[I["programs"]["controls"]["path"]],
        A.relative(root, I["programs"]["controls"]["path"]), "backward_none_complete_source_controls")
    loader = A.load_module(bodies[I["loader"]["path"]], A.relative(root, I["loader"]["path"]),
                           "backward_none_original_canonical_client_loader")
    upstream = bodies[I["upstream"]["path"]].decode("utf-8", "strict")
    rule = "    if retain_graph is None:\n        retain_graph = create_graph\n"
    A.need(upstream.count(rule) == 2 and rule in upstream[upstream.index("def backward("):],
           "fixed whole upstream autograd retains the exact None normalization rule")
    result = controls.verify(before, after, loader, delta, root)
    A.need(result["status"] == controls.STATUS and result["whole_before_observations"] == 108
           and result["whole_after_observations"] == 108 and len(result["unchanged_observations"]) == 96
           and len(result["changed_observations"]) == 12 and result["mutant_total"] == 5
           and result["actual_CPython"] is True and result["actual_native_HIA"] is False
           and result["actual_Torch"] is False and result["gradients_computed"] is False,
           "entire fixed source population and source-only scope")
    custody.stable()
    return after, result


def read_source_report(A, custody, repository, I, input_pin, output):
    root, output = Path(repository).absolute(), Path(output).absolute()
    A.no_links(output)
    A.need(output.is_dir() and output.resolve(strict=True) == output,
           "canonical complete stopped SOURCE output")
    expected_names = sorted(["REPORT.json"] + ["client14/" + name for name in I["client_before14"]])
    A.need(A.inventory(output) == expected_names, "exact15 complete successful SOURCE output files")
    raw = custody.read(output / "REPORT.json", limit=4 << 20)
    report = A.decode(raw)
    after, controls = derive_client14(A, custody, root, I)
    emitted = {}
    for name in sorted(after):
        path = A.relative(output / "client14", name)
        observed = custody.read(path, A.identity(after[name]), 1 << 20)
        A.need(observed == after[name], "entire emitted client source bytes")
        emitted[name] = dict(path=str(path), **A.identity(observed))
    A.need(report["schema"] == REPORT_SCHEMA and report["status"] == STATUS
           and A.same(report["producer"], I["programs"]["apply"])
           and A.same(report["input"], input_pin)
           and A.same(report["complete_client14"], emitted)
           and A.same(report["complete_source_controls"], controls)
           and A.same(report["complete_original_client14"], I["client_before14"])
           and A.same(report["delta"], I["delta"]) and A.same(report["upstream"], I["upstream"]),
           "complete independently recomputed SOURCE report and emitted client14")
    A.need(report["actual_CPython"] is True and report["actual_HIA"] is False
           and report["actual_Torch"] is False and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False and report["HIA_modified"] is False,
           "no SOURCE-to-native qualification transfer")
    A.need(set(report) == {"schema", "status", "producer", "input", "complete_client14",
                          "complete_source_controls", "complete_original_client14", "delta",
                          "upstream", "actual_CPython", "actual_HIA", "actual_Torch",
                          "native_numeric_qualification", "full_PyTorch_qualification", "HIA_modified"},
           "whole fixed report field set")
    A.need(A.inventory(output) == expected_names, "entire stopped output inventory remains stable")
    custody.stable()
    return dict(schema="heptatorch.public-backward-retain-none.stopped-source.v1",
                status="PASS_COMPLETE_STOPPED_BACKWARD_RETAIN_NONE_SOURCE_ONLY",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw)),
                value=report, complete_client14=emitted,
                actual_CPython=True, actual_HIA=False, actual_Torch=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def run(A, custody, root, I, input_pin, output):
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and output.parent.resolve(strict=True) == output.parent
           and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root) and not root.is_relative_to(output),
           "fresh external complete SOURCE output")
    output.mkdir(mode=0o700)
    try:
        after, controls = derive_client14(A, custody, root, I)
        emitted = {}
        for name in sorted(after):
            path = A.relative(output / "client14", name)
            A.put(path, after[name])
            emitted[name] = dict(path=str(path), **A.identity(after[name]))
        report = dict(schema=REPORT_SCHEMA, status=STATUS, producer=I["programs"]["apply"],
                      input=input_pin, complete_client14=emitted, complete_source_controls=controls,
                      complete_original_client14=I["client_before14"], delta=I["delta"],
                      upstream=I["upstream"], actual_CPython=True, actual_HIA=False,
                      actual_Torch=False, native_numeric_qualification=False,
                      full_PyTorch_qualification=False, HIA_modified=False)
        A.put(output / "REPORT.json", A.encode(report))
        return read_source_report(A, custody, root, I, input_pin, output)
    except BaseException as error:
        failure = dict(schema=REPORT_SCHEMA, status="FAIL_PUBLIC_BACKWARD_RETAIN_NONE_SOURCE",
                       error_type=type(error).__name__, error_message=str(error),
                       traceback=traceback.format_exc(), actual_CPython=True,
                       actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
                       full_PyTorch_qualification=False, HIA_modified=False)
        try:
            A.put(output / "FAILURE.json", A.encode(failure))
        except BaseException as secondary:
            print("secondary complete failure retention error: " + repr(secondary), file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    A, custody, I, root, input_pin = bootstrap(args.repository, args.input, args.input_sha256)
    result = run(A, custody, root, I, input_pin, Path(args.output))
    summary = dict(schema=REPORT_SCHEMA, status=STATUS, report=result["report"],
                   original_observations=108, current_observations=108,
                   preserved_observations=96, changed_observations=12, rejected_mutants=5,
                   complete_client_files=14, complete_output_files=15,
                   actual_CPython=True, actual_HIA=False, actual_Torch=False,
                   native_numeric_qualification=False, full_PyTorch_qualification=False)
    sys.stdout.buffer.write(A.encode(summary))


if __name__ == "__main__":
    main()
