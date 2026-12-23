#!/usr/bin/env python3
"""Actual CPython controls for a BLOCKED retained-source loader; never native."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

LOADER = json.loads("{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/load_retained.py\",\"blob_sha\":\"b74eb402c8385ec03004a3ffc0d51312cda514e0\",\"bytes\":39976,\"sha256\":\"f498d890ef0e733f8064fae2b25e6643a67728174c6270f3de168973815b534c\"}")
NAMES = (
    "complete-original-three-verifier-bodies-and-profiles",
    "all33-retained-bodies-with-original36-path-obligations",
    "missing33-of36-materialization-refused-before-any-output",
    "missing-body-cannot-be-admitted-by-boolean",
    "original-path-population-omission-refused",
    "live-HTTP-provenance-claim-refused",
    "wrong-retained-packet-row-refused",
    "same-length-physical-source-mutation-refused",
    "truncated-physical-source-refused",
    "linked-physical-source-refused",
    "three-original-verifiers-refuse-missing88-files",
    "changed-original-verifier-body-refused",
    "actual-original900s-supervisor-retains-blocked-worker",
)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def full(path, pin=None, limit=1048576):
    path = Path(path)
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size <= limit, "whole ordinary bounded SOURCE input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    need(eof == b"" and len(raw) == before.st_size <= limit
         and all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
                 for s in (opened, finished, after)), "whole EOF and stable physical SOURCE input")
    fact = dict(identity=identity(raw), physical={k: getattr(after, k) for k in fields}, complete_EOF=True)
    if pin is not None:
        need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "three complete SOURCE identities")
    return raw, fact


def save(path, value):
    raw = value if type(value) is bytes else encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(full(path, limit=16777216)[0] == raw, "complete SOURCE result physical readback")
    return identity(raw)


def record_error(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def reject(action, kind, fragment=None):
    try:
        action()
    except BaseException as error:
        need(isinstance(error, kind) and (fragment is None or fragment in str(error)),
             "expected exact refusal class and boundary")
        return record_error(error)
    raise ValueError("missing required SOURCE rejection")


def controls(L, context, output, report):
    rows = report["checks"]
    def check(name, action):
        need(name == NAMES[len(rows)], "fixed ordered retained SOURCE control")
        row = dict(name=name, status="ENTERED")
        rows.append(row)
        row["details"] = action()
        row["status"] = "PASS"
    def verify_originals():
        need(len(context["verify_regions"]) == 3, "three entire original verifiers")
        return dict(regions=context["verify_regions"], original_profiles={
            k: len(context["profiles"][k]["files"]) for k in L.KINDS},
            original_modules_invoked_for_profiles=True)
    check(NAMES[0], verify_originals)
    def available():
        need(len(context["bodies"]) == 33 and sum(map(len, context["bodies"].values())) == 1216288
             and context["missing"] == ["torch/csrc/utils/invalid_arguments.cpp", "torch/csrc/Dtype.h",
                                        "torch/csrc/DynamicTypes.cpp"],
             "all33 actual complete bodies and exactly three absent bodies")
        return dict(complete_bodies=33, complete_bytes=1216288, missing=context["missing"],
                    planned_original_pairs=44, planned_original_files=88,
                    materialized_original_files=0, placeholder_bytes_created=False)
    check(NAMES[1], available)
    def blocked():
        target = output / "must-remain-absent"
        error = reject(lambda: L.materialize(context, target), ValueError, "all36 complete")
        need(not target.exists(), "no output directory or legacy PASS reports after missing-body refusal")
        return dict(error=error, no_output_created=True)
    check(NAMES[2], blocked)
    def altered_value(key, value):
        changed = copy.deepcopy(context["inventory"])
        changed[key] = value
        return reject(lambda: L.validate_inventory(changed, context["profiles"], context["transport"]),
                      ValueError)
    check(NAMES[3], lambda: altered_value("materialization_admitted", True))
    check(NAMES[4], lambda: altered_value("fixed_sources", copy.deepcopy(context["inventory"]["fixed_sources"][:-1])))
    def wrong_provenance():
        changed = copy.deepcopy(context["inventory"]["claims"])
        changed["fresh_HTTP_performed_by_loader"] = True
        return altered_value("claims", changed)
    check(NAMES[5], wrong_provenance)
    def wrong_packet():
        row = copy.deepcopy(next(r for r in context["inventory"]["fixed_sources"]
                                 if r["source"] is not None and r["source"]["kind"] == "retained_packet"))
        row["source"]["row"] = (row["source"]["row"] + 1) % 23
        def read(pin):
            return L.pin_read(context["root"], pin)[0]
        return reject(lambda: L.resolve_provider(context["root"], row, read), ValueError,
                      "whole retained packet path")
    check(NAMES[6], wrong_packet)
    original = context["bodies"]["torch/csrc/utils/tensor_dtypes.cpp"]
    expected = L.identity(original)
    def same_length():
        path = output / "same-length.cpp"
        save(path, original)
        need(L.whole(path, expected)[0] == original, "actual full-file positive before same-length mutation")
        changed = bytes([original[0] ^ 1]) + original[1:]
        path.write_bytes(changed)
        error = reject(lambda: L.whole(path, expected), ValueError, "all three complete")
        return dict(before=expected, after=L.identity(changed), equal_length=True, error=error)
    check(NAMES[7], same_length)
    def truncated():
        path = output / "truncated.cpp"
        save(path, original[:-1])
        return reject(lambda: L.whole(path, expected), ValueError, "all three complete")
    check(NAMES[8], truncated)
    def link_control():
        target, link = output / "link-target.cpp", output / "link.cpp"
        save(target, original)
        link.symlink_to(target)
        return reject(lambda: L.whole(link, expected), ValueError, "ordinary")
    check(NAMES[9], link_control)
    def old_missing():
        directory = output / "empty-original-proof-tree"
        directory.mkdir()
        (directory / "original").mkdir()
        result = {}
        for kind in L.KINDS:
            location = directory / "original" if kind == "reference" else directory
            result[kind] = reject(lambda kind=kind, location=location: context["modules"][kind].verify(location),
                                  FileNotFoundError)
        need(not any(directory.rglob("*.json")), "original missing evidence never replaced with a summary")
        return result
    check(NAMES[10], old_missing)
    def altered_verifier():
        row = L.VERIFY[0]
        original_raw = context["complete"][row["parent"]["path"]]
        before = row["complete_body"].encode()
        after = before.replace(b"return proof", b"return None")
        need(original_raw.count(before) == 1 and before != after, "one complete actual verifier mutation")
        mutated = original_raw.replace(before, after)
        compile(mutated, "controlled-original-verifier.py", "exec", dont_inherit=True, optimize=0)
        return reject(lambda: L.verify_regions(mutated, row), ValueError, "complete unchanged original")
    check(NAMES[11], altered_verifier)
    def supervised_missing():
        target, evidence = output / "supervised-no-source", output / "supervised-blocked-evidence"
        args = argparse.Namespace(repository=context["root"], output=target, evidence=evidence)
        error = reject(lambda: L.supervise(args), ValueError, "absent body remains")
        report = json.loads(full(evidence / "supervised-report.json", limit=16777216)[0])
        receipt = json.loads(full(evidence / "process/runner.json")[0])
        child = json.loads(full(evidence / "worker/loader-report.json", limit=16777216)[0])
        need(not target.exists() and report["status"] == "FAIL" and report["retention_errors"] == []
             and receipt["exit_code"] == 1 and receipt["timeout_seconds"] == 900
             and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"]
             and not receipt.get("timed_out", False) and receipt["cleanup_errors"] == []
             and receipt["running_descendants_after_cleanup"] == []
             and child["status"] == "FAIL" and child["materialized_original_files"] == 0
             and child["missing_complete_bodies"] == context["missing"]
             and "all36 complete" in child["complete_error"]["message"],
             "actual original900s worker rejected missing files with complete failure retention")
        return dict(error=error, complete_runner=receipt, worker_error=child["complete_error"],
                    output_absent=True, actual_original_supervisor=True, actual_HTTP=False)
    check(NAMES[12], supervised_missing)
    need(len(rows) == len(NAMES) == 13 and all(r["status"] == "PASS" for r in rows),
         "all13 ordered blocked-loader controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--original-control-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.resolve(strict=True), args.output.absolute()
    need(output.resolve(strict=False) == output and not output.exists() and root not in output.parents,
         "fresh independent SOURCE output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.fixed-upstream.retained-loader-blocked-source.v1", status="FAIL",
        actual_CPython=True, actual_HTTP=False, actual_native=False, actual_Torch=False,
        actual_HIA_compiler=False, numerical_qualification=False, materialization_admitted=False,
        materialized_original_files=0, checks=[], complete_inputs={}, compiled_python=[],
        complete_primary=None, retention_errors=[])
    primary = None
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "fixed isolated actual CPython3.12 SOURCE")
        input_path = args.input.absolute()
        raw_input, input_fact = full(input_path)
        need(hashlib.sha256(raw_input).hexdigest() == args.input_sha256, "complete fixed SOURCE input identity")
        declared = json.loads(raw_input)
        need(declared["schema"] == "heptatorch.fixed-upstream.retained-loader-source-input.v1"
             and input_path == root / declared["input_path"]
             and declared["loader"] == LOADER
             and Path(__file__).resolve() == root / declared["program"]["path"],
             "actual declared source input, loader and program paths")
        pins = declared["files"]
        need(len(pins) == len({p["path"] for p in pins}) and declared["program"] in pins
             and LOADER in pins, "one exact fixed pin for all declared executable roles")
        complete = {}
        for pin in pins:
            path = root / pin["path"]
            data, fact = full(path, pin)
            complete[pin["path"]] = data
            report["complete_inputs"][pin["path"]] = fact
            if pin["path"].endswith(".py"):
                compile(data, str(path), "exec", dont_inherit=True, optimize=0)
                report["compiled_python"].append(pin)
        need(len(report["compiled_python"]) == declared["compiled_python_count"],
             "all declared complete Python inputs compiled before execution")
        module_spec = importlib.util.spec_from_file_location("actual_retained_source_loader", root / LOADER["path"])
        L = importlib.util.module_from_spec(module_spec)
        exec(compile(complete[LOADER["path"]], str(root / LOADER["path"]), "exec",
                     dont_inherit=True, optimize=0), L.__dict__)
        context = L.load_context(root)
        fixed = {p["path"]: p for p in pins}
        need(all(fixed.get(path) == pin for path, pin in context["pins"].items()),
             "all actual loader physical reads belong to complete fixed SOURCE closure")
        old_raw, old_fact = full(args.original_control_report.absolute(), limit=16777216)
        old = json.loads(old_raw)
        old_input = json.loads(complete[declared["original_controls_input"]["path"]])
        need(old["schema"] == "heptatorch.fixed-upstream.transport-source-controls.v1"
             and old["status"] == "PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS"
             and [r["name"] for r in old["checks"]] == old_input["expected_case_names"]
             and len(old["checks"]) == old["complete_checks"] == old["passed_checks"] == 35
             and all(r["status"] == "PASS" for r in old["checks"])
             and old["complete_primary_error"] is None and old["process_globals_restored"] is True
             and old["actual_CPython"] is True and old["controlled_HTTP_opener"] is True
             and old["actual_network"] is False and old["native_executed"] is False
             and old["Torch_executed"] is False and old["HIA_compiler_executed"] is False
             and old["numerical_tensor_math_performed"] is False
             and old["complete_inputs_after"] == old["complete_inputs"],
             "all35 unchanged original actual bounded transport SOURCE controls")
        old_expected = [declared["original_controls_program"], declared["original_controls_input"]] + L.ORIGINAL
        for pin in old_expected:
            need(old["complete_inputs"][pin["path"]]["identity"] ==
                 {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
                 "each original actual35 input has the complete fixed identity")
        report["original_control_report"] = dict(fact=old_fact, checks=35,
                                                complete_raw_retained_as="original-transport-source-report.json")
        save(output / "original-transport-source-report.json", old_raw)
        controls(L, context, output, report)
        report["original_whole_verify_functions"] = context["verify_regions"]
        report["all33_complete_source_bodies"] = {path: L.identity(data) for path, data in context["bodies"].items()}
        report["missing_complete_bodies"] = context["missing"]
        report["original_files_planned"] = 88
        report["original_pairs_planned"] = 44
        report["original_source_bytes_planned"] = L.ORIGINAL_SOURCE_BYTES
        report["original_HTTP_policy_unchanged"] = L.POLICY
        report["unchanged_loader_input_count"] = L.recheck(context)
        for pin in pins:
            data, fact = full(root / pin["path"], pin)
            need(data == complete[pin["path"]] and fact == report["complete_inputs"][pin["path"]],
                 "complete SOURCE inputs unchanged through controls")
        need(full(input_path)[0] == raw_input and full(args.original_control_report.absolute(), limit=16777216)[0] == old_raw,
             "whole SOURCE declaration and actual original35 report unchanged")
        report["status"] = "PASS_BLOCKED_RETAINED_SOURCE33_AND_MISSING_BODY_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["complete_primary"] = record_error(error)
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
    save(output / "source-report.json", report)
    print(json.dumps(dict(status=report["status"], checks=len(report["checks"]),
                          materialization_admitted=False, actual_HTTP=False,
                          actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
