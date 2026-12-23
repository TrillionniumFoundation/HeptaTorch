#!/usr/bin/env python3
"""Independent source33/unary12 byte, denominator, and physical-input postcheck."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def nine(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("evidence", "controls", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    assert all(x.is_absolute() and x.resolve() == x for x in (args.evidence, args.controls, args.output))
    args.output.mkdir(parents=True, exist_ok=False)
    report_raw = (args.evidence / "report.json").read_bytes()
    report = json.loads(report_raw)
    raw = (args.evidence / "source33/report.json").read_bytes()
    full = json.loads(raw)
    assert report["status"] == "PASS_UNARY12_SOURCE_BINDING_OTHER15_HELD"
    assert pin(raw) == report["after"]["report"]
    assert (report["before"]["passed"], report["before"]["failed"]) == (16, 17)
    assert (report["after"]["passed"], report["after"]["failed"]) == (18, 15)
    assert full["status"] == "FAIL_SOURCE_PREFLIGHT"
    assert len(full["stages"]) == 33 and len(full["failures"]) == 15
    assert sum(x["status"] == "PASS_SOURCE_ADMISSION_ONLY" for x in full["stages"]) == 18
    assert (full["original_group_count"], full["original_case_count"],
            full["mandatory_f64_cases"], full["mandatory_f64_sessions"]) == (35, 16365, 1124, 1175)
    assert not full["native_executable_executed"] and not full["numerical_execution_performed"]
    baseline_raw = Path(report["baseline"]).read_bytes()
    assert pin(baseline_raw) == report["before"]["report"]
    baseline = json.loads(baseline_raw)
    assert [x["name"] for x in full["stages"]] == [x["name"] for x in baseline["stages"]]
    assert full["failures"] == [n for n in baseline["failures"] if n not in report["closed_source_stages"]]
    cumulative = (args.evidence / "preflight-parameter-and-metadata.py").read_bytes()
    executed = (args.evidence / "preflight-parameter-metadata-unary12.py").read_bytes()
    binding = json.loads((args.evidence / "preflight-unary12-binding.json").read_bytes())
    assert pin(cumulative) == binding["original"] and pin(executed) == binding["derived"]
    restored = executed
    for row in reversed(binding["changes"]):
        before, after = row["before"].encode(), row["after"].encode()
        assert restored.count(after) == 1
        restored = restored.replace(after, before, 1)
    assert restored == cumulative and binding["changed_provider_sites"] == 4
    assert binding["changed_stage_assertions"] == 0

    products = args.evidence / "unary12-current"
    derivation_raw = (products / "derivation-report.json").read_bytes()
    assert pin(derivation_raw) == report["source_derivation_report"]
    derivation = json.loads(derivation_raw)
    inverse_rows = []
    for relative, row in derivation["observers"].items():
        name = relative.split("/")[1]
        actual = (products / (name + "-derived.py")).read_bytes()
        original = (products / (name + "-original.py")).read_bytes()
        assert pin(actual) == row["derived"] and pin(original) == row["original"]
        assert Path(report["consumer"]).joinpath(relative).read_bytes() == original
        backward = actual
        for item in reversed(row["stages"]):
            stage = item["stage"]
            assert sha(backward) == stage["derived_sha256"]
            for edit in reversed(stage["replacements"]):
                after, before = edit["after"].encode(), edit["before"].encode()
                assert edit["count"] == 1 and backward.count(after) == 1
                backward = backward.replace(after, before, 1)
            assert sha(backward) == stage["original_sha256"]
        assert backward == original
        forward = original
        for item in row["stages"]:
            stage = item["stage"]
            assert sha(forward) == stage["original_sha256"]
            for edit in stage["replacements"]:
                before, after = edit["before"].encode(), edit["after"].encode()
                assert forward.count(before) == 1
                forward = forward.replace(before, after, 1)
            assert sha(forward) == stage["derived_sha256"]
        assert forward == actual
        inverse_rows.append(dict(path=relative, original=pin(original), derived=pin(actual),
                                 forward_and_reverse_complete_bytes_equal=True))
    controls_raw = (args.controls / "report.json").read_bytes()
    controls = json.loads(controls_raw)
    assert controls["status"] == "PASS_SOURCE_CONTROLS"
    assert controls["mutation_control_count"] == len(controls["mutation_controls"]) == 6
    assert len(controls["original_complete_observer_roundtrips"]) == 2
    for row in controls["mutation_controls"]:
        assert row["status"] == "PASS_EXPECTED_REJECTION"
        assert row["expected_error"] in row["actual_error"]
        assert pin((args.controls / (row["name"] + ".py")).read_bytes()) == row["mutated_observer"]

    bound = {}
    for base in (args.evidence, args.controls):
        records = json.loads((base / "inputs-after.json").read_bytes())
        for path, row in records.items():
            assert path not in bound or bound[path] == row
            bound[path] = row
    for spelling, expected in bound.items():
        path = Path(spelling)
        first = path.lstat()
        assert path.resolve(strict=True) == path and stat.S_ISREG(first.st_mode) and first.st_nlink == 1
        digest, size = hashlib.sha256(), 0
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
        last = path.lstat()
        assert nine(first) == nine(last) == expected["physical9"], spelling
        assert stat.S_IMODE(last.st_mode) == expected["mode"], spelling
        assert (size, digest.hexdigest()) == (expected["bytes"], expected["sha256"]), spelling
    result = dict(
        schema="heptatorch.root64.unary12.independent-postcheck.v1",
        status="PASS_SOURCE_BINDING_POSTCHECK",
        original_source33_report=pin(raw), wrapper_report=pin(report_raw),
        controls_report=pin(controls_raw), actual_source33_passed=18,
        actual_source33_held=15, original_stages=33, original_groups=35,
        original_cases=16365, mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        preflight_complete_byte_inverse=True, original_observer_roundtrips=inverse_rows,
        original_controller_and_all_numeric_predicates_retained=True,
        unique_inputs_rehashed_with_complete_physical9=len(bound),
        all_recorded_inputs_unchanged=True, native_execution_performed=False,
        numerical_qualification_transferred=False, default_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)
    save(args.output / "report.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
