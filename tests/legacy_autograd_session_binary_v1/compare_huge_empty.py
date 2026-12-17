#!/usr/bin/env python3
"""Compare original huge-empty Torch capture with recorded native protocol controls.

This is a receipt comparison, not another execution or independent native-frame
replay. Native control transport lives in the implementation evidence archive.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def key(value):
    return (value["dtype"], tuple(value["shape"]), tuple(value["strides"]),
            value["offset"], value["storage_elements"], value["physical_hex"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--native-control", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    args = parser.parse_args()
    root = args.reference
    raw = (root / "observations.jsonl").read_bytes()
    report = json.loads((root / "report.json").read_bytes())
    process = json.loads((root / "process.json").read_bytes())
    stdout, stderr = (root / "process.stdout").read_bytes(), (root / "process.stderr").read_bytes()
    need(sha(raw) == report["observations_sha256"] ==
         "ff0a093413fda08dd2cc66acb25396e61739b37693502c8d5d2e4eba9be4e6bd" and report["cases"] == 6,
         "all six fresh original Int32 observations from the pinned complete producer")
    need(report["status"] == "PASS_RANKN_INT32_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["layout_conversion_used"] is False, "fixed original-only Torch capture")
    need(process["exit_code"] == 0 and process["command"][1:3] == ["-I", "-B"]
         and process["stdout_bytes"] == len(stdout) and process["stderr_bytes"] == len(stderr) == 0
         and json.loads(stdout) == report, "original successful process and exact output")
    need(sha((Path(__file__).resolve().with_name("huge_empty_reference.py")).read_bytes()) ==
         report["sources"]["huge_empty_reference.py"] ==
         "55d7244960ba25b072fd4f00539d84f68b3d2b75c84fd0c4b6ba4c8b71c91e06", "actual original-only producer")
    need(sha((Path(__file__).resolve().with_name("collect_huge_empty_reference.py")).read_bytes()) ==
         process["collector_sha256"], "actual original collector")
    binding_path = Path(__file__).resolve().with_name("build_binding.py")
    spec = importlib.util.spec_from_file_location("current2487_geometry_comparison_binding", binding_path)
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    build = binding.bind_build(args.build_report.resolve(strict=True), args.binary.resolve(strict=True))
    control_raw = args.native_control.read_bytes()
    control = json.loads(control_raw)
    need(control["status"] == "PASS_GEOMETRY_BOUNDARIES"
         and control["native_executed"] is True and control["torch_executed"] is False
         and control["build"] == build and build["functions"] == 2487
         and control["inputs_unchanged"] and control["input_construction_refusals"] == 1
         and control["executed_operator_actions"] == 18
         and control["current_constructor_prefix_overflow_refusal_checked"]
         and control["current_constructor_policy"]["rule"] == "u64-prefix-overflow-before-trailing-zero"
         and control["current_constructor_policy"]["source_sha256"] == build["source_sha256"],
         "fresh complete2487 geometry execution, current constructor policy and entire cold/source admission")
    for path, digest in control["inputs"].items():
        need(sha(Path(path).read_bytes()) == digest, "every complete executed geometry producer remains unchanged")
    native = {key(case["left"]): case for case in control["cases"]}
    rows = [json.loads(line) for line in raw.splitlines()]
    compared, matched, rejected, narrower, construction = [], 0, 0, 0, 0
    for row in rows:
        actual = native[key(row["input"])]
        need(actual["right"]["shape"] == [] and actual["right"]["physical_hex"] == "03000000",
             "same scalar right operand")
        entry = dict(id=row["id"], native_case_id=actual["id"], input=row["input"], actions=[])
        if row["construction_status"] == "error":
            need(actual["id"] == "trailing-zero-representable-C-strides"
                 and not row["results"] and actual["actions"] == []
                 and actual["input_construction_status"] == "error"
                 and actual["expected_input_construction_status"] == actual["actual_input_construction_status"] == 2
                 and actual["legacy_expected_operation_status"] == 0
                 and actual["complete_owner_rollback"]
                 and actual["input_construction_before_sha256"] == actual["input_construction_after_sha256"]
                 and actual["input_construction_owner_bytes"] > 0
                 and actual["valid_right_operand_unchanged"] and actual["all_case_owners_released"],
                 "both current native and actual Torch reject the same overflowing input before an operator can run")
            entry.update(classification="matching_input_construction_refusal",
                         torch_exception_type=row["exception_type"], torch_message=row["message"],
                         native_input_construction_status=actual["actual_input_construction_status"],
                         complete_native_Owner_rollback=True)
            construction += 1
        else:
            need(len(row["results"]) == 3, "three actual Torch operations")
            for expected, observed in zip(row["results"], actual["actions"]):
                need(expected["action"] == observed["action"], "same action order")
                action = dict(action=expected["action"], torch_status=expected["status"],
                              native_status=observed["actual_status"])
                if expected["status"] == "success":
                    original = expected["original"]
                    action["torch_original"] = original
                    if observed["actual_status"] == 0:
                        out = observed["output"]
                        need(all(original[k] == out[k] for k in ("shape", "strides", "offset", "numel", "physical_hex")),
                             "same actual native and original Torch empty result")
                        action["classification"] = "matching_empty_result"
                        matched += 1
                    else:
                        need(observed["actual_status"] == 2 and observed["complete_owner_rollback"],
                             "narrower finite native byte-stride domain")
                        action["classification"] = "native_domain_narrower_than_torch"
                        narrower += 1
                else:
                    need(observed["actual_status"] == 2 and observed["complete_owner_rollback"], "both reject")
                    action.update(classification="both_reject", torch_exception_type=expected["exception_type"],
                                  torch_message=expected["message"])
                    rejected += 1
                entry["actions"].append(action)
        compared.append(entry)
    need((len(rows), matched, rejected, narrower, construction) == (6, 12, 3, 0, 1), "explicit full finite-domain comparison")
    result = dict(status="PASS_INT32_HUGE_EMPTY_RECEIPT_COMPARISON_CURRENT_DOMAIN", cases=compared,
                  matching_empty_operations=matched, both_reject_operations=rejected,
                  native_narrower_domain_operations=narrower, torch_input_construction_failures=construction,
                  matching_native_input_construction_refusals=construction,
                  current_constructor_policy_verified=True,
                  default_layout_compatibility_universal=False, runtime_executed_here=False,
                  native_control_frames_replayed_here=False, original_torch_process_verified=True,
                  observations_sha256=sha(raw), native_control_report_sha256=sha(control_raw),
                  comparator_sha256=sha(Path(__file__).read_bytes()))
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k != "cases"}, sort_keys=True))


if __name__ == "__main__":
    main()
