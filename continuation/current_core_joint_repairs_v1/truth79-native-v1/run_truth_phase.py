#!/usr/bin/env python3
"""Original truth79 SOURCE/native worker on an independently re-admitted same-job joint image."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/current_core_joint_repairs_v1/truth79-native-v1/workflow_support.py","blob_sha":"a216145ebe5aa5300959743b613379b6e1a3ae91","bytes":16786,"sha256":"9275ab0cfd24b73790d2513a464942e904f5e4863110c0ba718896d76b4dc288"}


def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed joint truth79 support")
    B = types.ModuleType("joint_truth79_support")
    B.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), B.__dict__)
    C, F, root = B.bootstrap(args)
    C.physical(path, SUPPORT)
    return C, F, B, root


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "native"))
    for key in ("repository", "input", "input-sha256", "scope", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C, F, B, root = bootstrap(args)
    output = C.output_directory(root, args.output)
    report = {"schema": ("heptatorch.truth-owner.actual-source.v1" if args.mode == "source"
                        else "heptatorch.tensor-truth-value.native-report.v1"),
              "status": "RUNNING", "primary": None, "retention": [],
              "actual_HIA": False, "actual_Torch": False,
              "native_numeric_qualification": False, "full_PyTorch_qualification": False,
              "native_image_modified": True, "native_image_recompiled_here": False,
              "native_execution_performed": False, "original_image_identity_used_as_acceptance": False,
              "original_native_functions_called_unchanged": True}
    package_state = None
    try:
        W, own, public, compiled, scope, JW, T, truth_input, workflow = B.bind(
            C, F, root, args, "worker", __file__)
        C.need(output == scope / "truth79" / args.mode, "exact same-job truth phase output")
        before = B.read_joint(C, F, root, W, scope, public)
        report.update(workflow_input=own, actual_public_job=public,
                      complete_compiled_python=compiled,
                      complete_joint_admission_before=before,
                      original_truth_input=W["inputs"]["truth"], original_truth_client14=T["client"])
        if args.mode == "source":
            source = F.load(C, root, W["programs"]["source"], "truth79_original_parser_source")
            report.update(source.run_source(C, F, root, W, own, output))
            C.need(report["status"] == "PASS_ACTUAL_TRUTH79_AND_COMPLETE_ORIGINAL_ENCODER_SOURCE_ONLY",
                   "all original79/395 SOURCE and original32 parser controls")
        else:
            binary = Path(before["image"]["path"])
            expected = before["image"]
            report.update(input=truth_input, actual_native_image=before["image_fact"],
                          image_source_contract=before["complete_cold_report"],
                          current_source_repair=before["complete_source_report"],
                          current_two_cold_image=expected, current_suite=W["programs"]["suite"])
            source = F.load(C, root, T["programs"]["source"], "truth_source")
            (output / "source").mkdir()
            source_report, source_fact = source.run(C, root, T, truth_input, output / "source")
            C.need(source_report["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY",
                   "all original79 actual same-package SOURCE immediately before native HIA")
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
                report["actual_HIA"] |= result["native_execution_performed"]
                rows.append({"id": case["id"], "status": result["status"], "report": result_fact,
                             "primary": result["primary"], "retention": result["retention"]})
            C.need(len(rows) == 79 and all(r["status"] == "PASS_NATIVE_TRUTH_OBSERVATION" for r in rows),
                   "all original79 cases and complete fresh wire/Owner replays")
            C.need(not any(n == "torch" or n.startswith("torch.") or n == "numpy"
                           or n.startswith("numpy.") for n in sys.modules),
                   "truth native side imports no numerical oracle")
            C.unload_package(*package_state)
            package_state = None
            report.update(status="PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH",
                          native_cases_passed=79, truth_operations_passed=395,
                          complete_original_and_fresh_native_processes=158,
                          native_execution_performed=True, complete_Owner_and_wire_replay=True)
        after = B.read_joint(C, F, root, W, scope, public)
        C.need(before == after, "whole same-job SOURCE and both cold images unchanged after truth phase")
        report["complete_joint_admission_after"] = after
        C.stable()
        report["all_fixed_inputs_after"] = list(C.WATCH.values())
    except BaseException as exc:
        report.update(status=("FAIL_ACTUAL_TRUTH79_PARSER_SOURCE_PRESERVED" if args.mode == "source"
                              else "FAIL_NATIVE_TENSOR_TRUTH_PRESERVED"),
                      native_numeric_qualification=False,
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        if package_state is not None:
            try:
                C.unload_package(*package_state)
            except BaseException as exc:
                report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("truth79_original_parser_source", "truth_readonly_original_source",
                     "truth_readonly_old_suite", "truth_readonly_new_suite",
                     "truth_source", "truth_suite", "truth_owner", "truth_original_native_functions"):
            sys.modules.pop(name, None)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = ("FAIL_ACTUAL_TRUTH79_PARSER_SOURCE_PRESERVED" if args.mode == "source"
                            else "FAIL_NATIVE_TENSOR_TRUTH_PRESERVED")
        report["native_numeric_qualification"] = False
    saved = C.put(output / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": saved,
                      "native_execution_performed": report["native_execution_performed"],
                      "full_PyTorch_qualification": False}, sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["status"] in ("PASS_ACTUAL_TRUTH79_AND_COMPLETE_ORIGINAL_ENCODER_SOURCE_ONLY",
                                    "PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH") else 1


if __name__ == "__main__":
    raise SystemExit(main())
