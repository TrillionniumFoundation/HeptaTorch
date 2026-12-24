#!/usr/bin/env python3
"""One original-BASE3 supervised I64 worker after complete same-job admission."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_incremental_native_v1/"


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--family", choices=("shift", "divrem", "public"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, input_path, scope = Path(args.repository), Path(args.input), Path(args.scope)
    raw = input_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("complete current input SHA")
    W = json.loads(raw)
    pin = W["programs"]["read_outputs"]
    body = (root / pin["path"]).read_bytes()
    if len(body) != pin["bytes"] or hashlib.sha256(body).hexdigest() != pin["sha256"]:
        raise ValueError("whole fixed stopped reader")
    R = types.ModuleType("_i64_full_current_native_admission")
    R.__file__ = str(root / pin["path"])
    exec(compile(body, R.__file__, "exec", dont_inherit=True, optimize=0), R.__dict__)
    if R.identity(body) != {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("whole reader Git identity")
    A, custody, S, root, scope, W, I, context = R.load_contract(
        root, input_path, args.input_sha256, scope, "native_bridge")
    import os
    A.need(dict(os.environ) == {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
           and os.uname().machine == "x86_64", "actual original BASE3 native observer")
    own = W["programs"]["native_bridge"]
    A.need(Path(__file__).absolute() == root / own["path"], "fixed native bridge program")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    area = scope / "workers" / args.family
    A.no_links(area.parent)
    A.need(area.parent.is_dir() and not area.exists() and not area.is_symlink(), "fresh family evidence")
    area.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-incremental.native-bridge.v1", status="ENTERED_ONCE",
                  family=args.family, primary_failure=None, retention_failures=[],
                  actual_native_success_proved=False, target_source_version_equivalence_qualified=False,
                  full_PyTorch_qualification=False, private_environment_modified=False)
    primary = None
    try:
        source = R.read_source(A, custody, root, scope, W, I)
        cold = R.read_cold(A, custody, S, root, scope, W, I)
        reference = R.read_reference(A, custody, root, scope, W)
        binary = cold["observed_patched_native"]
        reference_files = {name: dict(path=row["pin"]["path"], pin=row["pin"])
                           for name, row in reference["complete_family_files"].items()}
        admission = dict(source=source, cold=cold, reference=reference, original_context=context,
                         all_evidence_from_same_source_and_job=True)
        report["admission_before"] = A.put(area / "admission-before.json", A.encode(admission))
        report["binary"], report["references"] = binary, reference_files
        spec = R.worker_spec(A, custody, root, W, args.family)
        # Separate worker and complete admission ledgers preserve original schemas.
        inputs = A.Custody()
        worker_pin = spec["worker"]
        path = root / worker_pin["path"]
        worker = A.load_module(inputs.read(path, worker_pin, 1 << 20), path,
                               "_i64_actual_native_" + args.family)
        if args.family == "public":
            returned = worker.run_public_native(A, inputs, root, Path(binary["path"]), binary,
                                               scope / "repair/client14", reference_files, area / "output")
        else:
            family_pin = I["families"][args.family]["input"]
            FI = A.decode(inputs.read(root / family_pin["path"], family_pin, 1 << 20))
            ref = reference_files[args.family]
            returned = worker.run_native(A, inputs, FI, root, Path(binary["path"]), binary,
                                         Path(ref["path"]), ref["pin"], area / "output")
        returned = A.decode(A.encode(returned))
        report["complete_original_return"] = returned
        actual_raw = inputs.read(area / "output" / spec["report_relative"], limit=32 << 20)
        actual = A.decode(actual_raw)
        if spec["result_style"] == "wrapped":
            A.need(set(returned) == {"report", "result"} and
                   A.same(returned["report"], dict(path=str(area / "output" / spec["report_relative"]),
                                                  **A.identity(actual_raw))),
                   "entire original returned report identity")
            expected = returned["result"]
        elif spec["result_style"] == "readback":
            A.need(returned["status"] == spec["reader_status"]
                   and A.same(returned["original_report"],
                       dict(path=str(area / "output" / spec["report_relative"]), **A.identity(actual_raw))),
                   "original public worker returns its complete stopped reader result")
            expected = returned["report"]
        else:
            A.need(spec["result_style"] == "report", "one fixed native return style")
            expected = returned
        A.need(A.same(actual, expected) and actual["status"] == spec["worker_status"],
               "entire native worker return and complete saved original report")
        report["actual_native_success_proved"] = True
        report["complete_native_readback"] = R.read_family(
            A, inputs, root, scope, W, I, args.family, binary, reference_files)
        if spec["result_style"] == "readback":
            A.need(A.same(returned, report["complete_native_readback"]),
                   "entire original public stopped-reader return independently reproduced")
        inputs.stable()
        report["complete_worker_input_custody"] = inputs.files
        after = dict(source=R.read_source(A, custody, root, scope, W, I),
                     cold=R.read_cold(A, custody, S, root, scope, W, I),
                     reference=R.read_reference(A, custody, root, scope, W),
                     original_context=context, all_evidence_from_same_source_and_job=True)
        A.need(A.same(after, admission), "all complete source/cold/private reference evidence unchanged")
        report["admission_after"] = A.put(area / "admission-after.json", A.encode(after))
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                         traceback=traceback.format_exc())
    finally:
        try:
            custody.stable()
            report["complete_output_tree_before_terminal"] = R.complete_tree(
                A, custody, area, omit=("bridge-report.json",))
            report["complete_admission_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                     traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = ("PASS_COMPLETE_CURRENT_I64_NATIVE_FAMILY" if primary is None
                            else "FAIL_COMPLETE_CURRENT_I64_NATIVE_FAMILY")
        pin = A.put(area / "bridge-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin, family=args.family,
                              target_source_version_equivalence_qualified=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
