#!/usr/bin/env python3
"""One original BASE3 public worker with same-job source,cold,client and family reference admission."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/private_reference_cache_v1/workflow/"


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--family", choices=("arithmetic", "unary", "scalar", "comparison"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, input_path, scope = Path(args.repository), Path(args.input), Path(args.scope)
    raw = input_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("whole current workflow input SHA")
    W = json.loads(raw)
    pin = W["programs"]["read_outputs"]
    body = (root / pin["path"]).read_bytes()
    if len(body) != pin["bytes"] or hashlib.sha256(body).hexdigest() != pin["sha256"]:
        raise ValueError("whole current stopped reader identity")
    R = types.ModuleType("_expanded_native_complete_admission")
    R.__file__ = str(root / pin["path"])
    exec(compile(body, R.__file__, "exec", dont_inherit=True, optimize=0), R.__dict__)
    if R.identity(body) != {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete stopped reader Git identity")
    A, custody, S, root, scope, W, I, context = R.load_contract(
        root, input_path, args.input_sha256, scope, "native_bridge")
    import os
    A.need(dict(os.environ) == {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
           and os.uname().machine == "x86_64", "original exact BASE3 native observer")
    own = W["programs"]["native_bridge"]
    A.need(Path(__file__).absolute() == root / own["path"], "fixed complete native bridge")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    area = scope / "workers" / args.family
    A.no_links(area.parent)
    A.need(area.parent.is_dir() and not area.exists() and not area.is_symlink(), "fresh native family evidence")
    area.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-expanded-native.native-bridge.v1", status="ENTERED_ONCE",
                  family=args.family, primary_failure=None, retention_failures=[],
                  actual_native_success_proved=False, target_source_version_equivalence_qualified=False,
                  previous_eight_operation_qualification_transferred=False,
                  full_PyTorch_qualification=False, private_environment_modified=False)
    primary = None
    try:
        source = R.read_source(A, custody, S, root, scope, W, I)
        cold = R.read_cold(A, custody, S, root, scope, W, I)
        reference = R.read_reference(A, custody, root, scope, W, args.family)
        binary = cold["observed_patched_native"]
        client = source["complete_final_client_source"]
        ref = reference["complete_family_file"]["pin"]
        ref_pin = {key: ref[key] for key in ("blob_sha", "bytes", "sha256")}
        admission = dict(source=source, cold=cold, reference=reference, original_context=context,
                         all_evidence_from_same_source_and_job=True)
        report["admission_before"] = R.put_report(A, area / "admission-before.json", A.encode(admission))
        report.update(binary=binary, reference=ref, client_admission=client["client_admission"])
        spec = R.worker_spec(A, custody, root, W, args.family)
        inputs = A.Custody()
        native_input = W["families"][args.family]["native_input"]
        inputs.read(root / native_input["path"], native_input, 1 << 20)
        worker_pin = spec["worker"]
        path = root / worker_pin["path"]
        worker = A.load_module(inputs.read(path, worker_pin, 1 << 20), path,
                               "_expanded_actual_" + args.family)
        function = getattr(worker, spec["run_function"])
        if spec["argument_style"] == "admission-reference-file":
            A.need(args.family == "comparison", "fixed nine-argument comparison interface")
            returned = function(A, inputs, root, Path(binary["path"]), binary,
                Path(client["client14"]), client["client_admission"],
                dict(path=Path(ref["path"]), pin=ref_pin), area / "output")
        else:
            A.need(spec["argument_style"] == "admission-reference-pins",
                   "fixed ten-argument arithmetic,unary,scalar interfaces")
            returned = function(A, inputs, root, Path(binary["path"]), binary,
                Path(client["client14"]), client["client_admission"],
                Path(ref["path"]), ref_pin, area / "output")
        # Freeze any original ledger aliases before another read is allowed.
        returned = A.decode(A.encode(returned))
        report["complete_original_return"] = R.put_report(A, area / "native-return.json", A.encode(returned))
        actual_raw = inputs.read(area / "output" / spec["report_relative"], limit=64 << 20)
        actual = A.decode(actual_raw)
        A.need(spec["result_style"] == "readback" and returned["status"] == spec["reader_status"]
               and A.same(returned["original_report"],
                   dict(path=str(area / "output" / spec["report_relative"]), **A.identity(actual_raw)))
               and A.same(returned["report"], actual) and actual["status"] == spec["worker_status"],
               "entire original returned readback and complete saved actual worker report")
        complete_native_readback = R.read_family(
            A, inputs, root, scope, W, args.family, binary, client, reference)
        A.need(A.same(returned, complete_native_readback)
               and A.same(A.identity(A.encode(complete_native_readback)),
                   {key: report["complete_original_return"][key]
                    for key in ("blob_sha", "bytes", "sha256")}),
               "full stable native readback independently reproduced with exact retained whole bytes")
        report["complete_native_readback"] = dict(report["complete_original_return"])
        report["actual_native_success_proved"] = True
        inputs.stable()
        report["complete_worker_input_custody"] = A.decode(A.encode(inputs.files))
        after = dict(source=R.read_source(A, custody, S, root, scope, W, I),
                     cold=R.read_cold(A, custody, S, root, scope, W, I),
                     reference=R.read_reference(A, custody, root, scope, W, args.family),
                     original_context=context, all_evidence_from_same_source_and_job=True)
        A.need(A.same(after, admission), "complete current source,cold,client and private reference unchanged")
        report["admission_after"] = R.put_report(A, area / "admission-after.json", A.encode(after))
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
        report["status"] = ("PASS_COMPLETE_EXPANDED_I64_NATIVE_FAMILY" if primary is None
                            else "FAIL_COMPLETE_EXPANDED_I64_NATIVE_FAMILY")
        pin = R.put_report(A, area / "bridge-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin, family=args.family,
                              target_source_version_equivalence_qualified=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
