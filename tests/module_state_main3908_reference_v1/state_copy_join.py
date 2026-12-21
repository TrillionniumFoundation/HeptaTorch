#!/usr/bin/env python3
"""Original supervised fixed-wheel process and complete native/reference join."""
import argparse
import json
import sys
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/main3908_module_state_v1"
_common = (PACKAGE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "745044ba302f6ca8e5666eb851eb5412b3a1e75db1291b2972aece992a90372a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_reference_common")
C.__file__ = str(PACKAGE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def join(native, reference):
    C.need(native["status"] == "PASS_STATE_COPY_NATIVE55_ONLY"
           and len(native["cases"]) == len(native["sessions"]) == 55
           and reference["status"] == "PASS_STATE_COPY_FIXED_REFERENCE41_ONLY"
           and len(reference["cases"]) == 41, "complete distinct native/reference populations")
    left = {row["id"]: row for row in native["cases"]}
    C.need(len(left) == 55, "unique original native cases")
    rows = []
    for expected in reference["cases"]:
        actual = left[expected["id"]]
        ordinary = expected["kind"] in ("copy", "views")
        before = actual["before"] if ordinary else actual["before_destination"]
        after = actual["after"] if ordinary else actual["after_destination"]
        for phase, value in (("before", before), ("after", after)):
            source = expected[phase]
            for key in ("shape", "strides", "numel", "offset", "requires_grad", "physical_hex"):
                C.need(value[key] == source[key], "complete actual shared reference field: " + key)
        C.need(after["version"] == before["version"] + 1
               and expected["after"]["version"] == expected["before"]["version"] + 1
               and before["storage"] == after["storage"]
               and before["version_handle"] == after["version_handle"]
               and before["token"] == after["token"],
               "both actual executions preserve handles and increment shared Version for every copy")
        if ordinary:
            C.need(set(actual["all_named_actual_tensors"]) == set(expected["all_named_tensors"]),
                   "all shared alias targets are retained")
            for name, target in actual["all_named_actual_tensors"].items():
                wanted = expected["all_named_tensors"][name]
                for key in ("shape", "strides", "numel", "offset", "requires_grad", "physical_hex"):
                    C.need(target[key] == wanted[key], "complete shared alias field: " + name + "/" + key)
        rows.append({"id": expected["id"], "complete_native": actual,
                     "complete_reference": expected, "matched_exactly": True})
    C.need(len(rows) == 41 and len(native["cases"]) - len(rows) == 14,
           "14 primitive-specific refusals remain native-only, not silently discarded")
    return rows


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    for name in ("python", "native-a", "native-b", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is True, "fixed reference execution remains disabled")
    for pin in spec["reference_inputs"].values():
        inputs.bind(C.relative(ROOT, pin["path"]), pin)
    helper_pin = spec["dependencies"]["reference_custody"]
    helper = inputs.module(C.relative(ROOT, helper_pin["path"]), helper_pin, "state_copy_join_custody")
    supervisor_pin = spec["dependencies"]["supervisor"]
    supervisor = inputs.module(C.relative(ROOT, supervisor_pin["path"]), supervisor_pin,
                               "state_copy_join_original_supervisor")
    python = a.python.resolve(strict=True)
    inputs.bind(python)
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh complete reference output")
    out.mkdir(parents=True)
    child, execution = out / "reference", out / "execution"
    child.mkdir(); execution.mkdir()
    report = {"schema": "heptatorch.state-copy60200.native-reference-join.v1", "status": "FAIL",
              "full_copy_or_load_state_dict": False, "native_Owner_claimed_from_Torch": False}
    try:
        native = [C.decode(inputs.bind(root / "report.json")) for root in (a.native_a, a.native_b)]
        C.need(native[0]["native"] == native[1]["native"]
               and native[0]["candidate_source"] == native[1]["candidate_source"] == spec["candidate_source"],
               "both actual cold images match this source")
        argv = [str(python), "-B", str(HERE / "state_copy_reference.py"), "--output", str(child)]
        receipt = helper.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)
        C.write(execution / "process.json", receipt)
        reference = C.decode(inputs.bind(child / "report.json"))
        report["complete_reference_custody"] = helper.read(
            ROOT, child, execution, reference, inputs.bind,
            "tests/module_state_main3908_reference_v1/state_copy_reference.py", False)
        report["complete_actual_reference"] = reference
        report["complete_actual_process"] = receipt
        report["complete_comparisons"] = [join(value, reference) for value in native]
        C.need(len(report["complete_comparisons"]) == 2
               and all(len(rows) == 41 for rows in report["complete_comparisons"]),
               "all82 exact cross-execution common semantic comparisons")
        report.update(status="PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY",
                      complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
    print(json.dumps({"status": report["status"], "exact_common_comparisons": 82}, sort_keys=True))


if __name__ == "__main__":
    main()
