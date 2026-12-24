#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/truth_owner_readonly_successor_v1/native-workflow-v1/workflow_support.py","blob_sha":"a63925e27c6fa022302ea50958321b21b3ba41e5","bytes":7426,"sha256":"02fab6c5786b8a075fea23467e397870960cbf271a328960b17f7250ef07a47d"}


def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed truth workflow support")
    F = types.ModuleType("truth_readonly_workflow_support")
    F.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), F.__dict__)
    C, root = F.bootstrap(args.repository)
    C.physical(path, SUPPORT)
    return C, F, root


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "repair", "cold", "binary", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C, F, root = bootstrap(args)
    output = C.output_directory(root, args.output)
    report = {"schema": "heptatorch.tensor-truth-value.native-report.v1",
              "status": "RUNNING", "primary": None, "retention": [],
              "full_PyTorch_qualification": False,
              "native_image_modified": True, "native_image_recompiled_here": False,
              "native_execution_performed": False,
              "original_image_identity_used_as_acceptance": False,
              "original_native_functions_called_unchanged": True}
    package_state = None
    try:
        W, own, public, compiled = F.inputs(C, root, args.input, args.input_sha256, "native", __file__)
        C.need(public["GITHUB_JOB"] == "native", "this actual native job only")
        E = F.load(C, root, W["programs"]["reader"], "truth_current_complete_outputs")
        repair, cold, binary = Path(args.repair), Path(args.cold), Path(args.binary)
        C.need(repair.is_absolute() and repair.resolve(strict=True) == repair
               and cold == repair.parent / "cold" and output == repair.parent / "truth-native"
               and binary == cold / "cold-a/native/heptatorch",
               "exact same-job source repair, complete colds and selected fresh image")
        qualified = E.read_cold(C, F, root, W, repair, cold)
        expected = qualified["image"]
        image_raw, image_fact = C.physical(binary, expected)
        C.need(image_raw.startswith(b"\x7fELF") and binary.resolve(strict=True) == binary,
               "complete actual new patched executable")
        Tpin = W["inputs"]["truth"]
        actual_root, T, input_fact = C.load_inputs(root, root / Tpin["path"], Tpin["sha256"])
        C.need(actual_root == root, "exact original truth client root")
        report.update(input=input_fact, workflow_input=own, actual_public_job=public,
                      actual_native_image=image_fact, image_source_contract=qualified["fact"],
                      current_source_repair=qualified["source_report"], current_two_cold_image=expected,
                      current_suite=W["programs"]["suite"], complete_compiled_python=compiled,
                      original_truth_input=Tpin, original_truth_client14=T["client"])
        source = F.load(C, root, T["programs"]["source"], "truth_source")
        (output / "source").mkdir()
        source_report, source_fact = source.run(C, root, T, input_fact, output / "source")
        C.need(source_report["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY",
               "all original79 actual same-package SOURCE before HIA")
        report["actual_same_run_source"] = source_fact
        S = F.load(C, root, W["programs"]["suite"], "truth_suite")
        N = F.load(C, root, T["programs"]["native"], "truth_original_native_functions")
        H, name, old_path = C.load_package(root, T)
        package_state = (name, old_path)
        OWNER = F.load(C, root, T["owner_observer"], "truth_owner")
        rows = []
        report["cases"] = rows
        for case in S.fixed_cases(root, T):
            result, result_fact = N.one_case(C, S, H, OWNER, binary, expected["sha256"], output, case)
            report["native_execution_performed"] |= result["native_execution_performed"]
            rows.append({"id": case["id"], "status": result["status"], "report": result_fact,
                         "primary": result["primary"], "retention": result["retention"]})
        C.need(len(rows) == 79 and all(r["status"] == "PASS_NATIVE_TRUTH_OBSERVATION" for r in rows),
               "all original79 native cases and original complete fresh wire/Owner replays")
        C.need(not any(n == "torch" or n.startswith("torch.") or n == "numpy"
                       or n.startswith("numpy.") for n in sys.modules),
               "truth native side imports no numerical oracle")
        C.stable()
        report.update(status="PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH",
                      native_cases_passed=79, truth_operations_passed=395,
                      complete_original_and_fresh_native_processes=158,
                      native_execution_performed=True, complete_Owner_and_wire_replay=True,
                      all_fixed_inputs_after=list(C.WATCH.values()))
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_TENSOR_TRUTH_PRESERVED",
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        if package_state is not None:
            try:
                C.unload_package(*package_state)
            except BaseException as exc:
                report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("truth_source", "truth_suite", "truth_owner",
                     "truth_original_native_functions", "truth_current_complete_outputs"):
            sys.modules.pop(name, None)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = "FAIL_NATIVE_TENSOR_TRUTH_PRESERVED"
    result = C.put(output / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": result,
                      "full_PyTorch_qualification": False}, sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["status"] == "PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH" else 1


if __name__ == "__main__":
    raise SystemExit(main())
