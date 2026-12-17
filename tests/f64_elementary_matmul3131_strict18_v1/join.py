#!/usr/bin/env python3
"""Join all original18 native public snapshots to new actual fixed Torch observations."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys

PUBLIC = {"dtype", "element_size", "shape", "numel", "strides", "storage_offset", "storage_bytes",
          "storage_hex", "logical_hex", "requires_grad", "is_leaf", "retains_grad", "is_view", "version"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "whole ordinary original input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "all original bytes unchanged during read")
    return raw


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated strict join")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native", "reference", "suite", "eleven"):
        parser.add_argument("--" + name, type=Path, required=True)
        parser.add_argument("--" + name + "-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs, raw_inputs, objects = {}, {}, {}
    for name in ("native", "reference", "suite", "eleven"):
        path = getattr(args, name)
        raw = read(path)
        need(pin(raw)["sha256"] == getattr(args, name + "_sha256"), "externally bound complete " + name)
        inputs[str(path)] = pin(raw)
        raw_inputs[name] = raw
        objects[name] = json.loads(raw)
    native, reference, suite, eleven = [objects[name] for name in ("native", "reference", "suite", "eleven")]
    need(native["status"] == "PASS_FINITE_NORMAL_CAPABILITY_INTEGER_VALUES" and native["cases"] == 18
         and not native["failed"] and len(native["rows"]) == 18 and native["native_executed"]
         and native["frames"] == 1902 and native["complete_Owner_endpoints"] == 3804,
         "whole original18 finite native population and complete Owner endpoints")
    need(native["source"] == dict(bytes=10222049, sha256="0071b4a2f82aca7735f88b1041a00b7d338b3de5f7d53bacf601e46ff12d1ffa")
         and native["native"] == dict(bytes=11702272, sha256="cd399bc100e74eee95c8bf68a8210eae7d0c6169f8ed57b76805ad6a340b889c"),
         "exact independent new3131 image")
    need(suite["status"] == "PASS_COMPLETE_FIXED_TORCH18_ELEMENTARY_MATMUL_AND_FULL_CUSTODY"
         and suite["cases"] == 18 and suite["private_files"] == 17467 and suite["official_members"] == 12567
         and suite["entire_before_after_custody_equal"] and suite["all_inputs_unchanged"]
         and suite["actual_native_reference"] == pin(raw_inputs["reference"])
         and suite["actual_eleven_report"] == pin(raw_inputs["eleven"])
         and suite["environment"] == dict(bytes=1744, sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),
         "actual independent fixed18 full original custody and identities")
    need(eleven["status"] == "PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and all(eleven["oracle_provenance"]["checks"].values())
         and reference["provenance"] == eleven["oracle_provenance"]
         and reference["original_eleven_report"] == pin(raw_inputs["eleven"])
         and reference["status"] == "PASS" and reference["cases"] == len(reference["rows"]) == 18
         and reference["actual_process"]["pid"] == eleven["actual_process"]["pid"] == suite["process"]["pid"]
         and reference["actual_process"]["argv"] == suite["process"]["argv"] == eleven["actual_process"]["argv"],
         "same actual private Torch process and all eleven original predicates")
    differences, rows = [], []
    snapshots = 0
    fields = 0

    def compare(actual, expected, label):
        nonlocal snapshots, fields
        need(set(actual) == PUBLIC | {"node_words"} and set(expected) == PUBLIC,
             "entire exact native and Torch snapshot schemas " + label)
        snapshots += 1
        for key in sorted(PUBLIC):
            fields += 1
            if actual[key] != expected[key]:
                differences.append(dict(path=label + "/" + key, native=actual[key], reference=expected[key]))

    for index, (actual, expected) in enumerate(zip(native["rows"], reference["rows"])):
        need(actual["spec"] == expected["spec"] and expected["index"] == index,
             "same complete literal case and order")
        need(actual["status"] == "PASS_CAPABILITY_AND_EXACT_INTEGER_VALUES"
             and actual["native_exit_code"] == 0 and actual["backward_statuses"] == [0, 0, 0]
             and not actual["error"] and not actual.get("cleanup_errors") and not actual.get("finish_error"),
             "whole successful actual native case")
        need(len(actual["initial"]) == len(expected["initial"]) == 2
             and set(actual["snapshots"]) == set(expected["snapshots"]) == {"elementary", "matmul"}
             and len(actual["cycles"]) == len(expected["cycles"]) == 3
             and len(actual["held"]) == len(expected["held"]) == 2,
             "entire original case observation denominator")
        before = len(differences)
        name = actual["spec"]["name"]
        for side in range(2):
            compare(actual["initial"][side], expected["initial"][side], name + "/initial/" + str(side))
        for stage in ("elementary", "matmul"):
            compare(actual["snapshots"][stage], expected["snapshots"][stage], name + "/forward/" + stage)
        for cycle in range(3):
            need(set(actual["cycles"][cycle]) == set(expected["cycles"][cycle]) == {"a", "b", "elementary", "matmul"},
                 "all four native and Torch gradients at every cycle")
            for target in ("a", "b", "elementary", "matmul"):
                compare(actual["cycles"][cycle][target], expected["cycles"][cycle][target],
                        name + "/cycle" + str(cycle) + "/" + target)
        for held in range(2):
            need(actual["held"][held]["name"] == expected["held"][held]["name"], "same held gradient order")
            compare(actual["held"][held]["snapshot"], expected["held"][held]["snapshot"],
                    name + "/held/" + actual["held"][held]["name"])
        rows.append(dict(name=name, differences=len(differences) - before,
                         status="PASS_STRICT_FIXED_TORCH" if len(differences) == before else "FAIL_STRICT_FIXED_TORCH"))
    need(snapshots == 324 and fields == 4536, "all324 complete public snapshots and all4536 fields")
    for name, original in raw_inputs.items():
        need(read(getattr(args, name)) == original, "whole actual input unchanged after strict join")
    need("torch" not in sys.modules, "strict join never imports or runs Torch")
    result = dict(schema="heptatorch.f64-elementary-matmul3131.strict-fixed18-join.v1",
                  status="FAIL_STRICT_FIXED_TORCH18" if differences else "PASS_STRICT_FIXED_TORCH18",
                  cases=18, passing_cases=sum(row["status"] == "PASS_STRICT_FIXED_TORCH" for row in rows),
                  snapshots=snapshots, public_fields=fields, rows=rows, differences=differences, inputs=inputs,
                  all_complete_inputs_unchanged=True, all_Version_stride_flags_and_bytes_compared_exactly=True,
                  numerical_tolerance_used=False, signed_zero_relaxed=False, new_native_executed=False,
                  new_Torch_executed=False, old_qualification_transferred=False,
                  independent_complete_Owner_semantic_replay=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "passing_cases", "snapshots", "public_fields")}
                     | {"differences": len(differences)}), flush=True)
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
