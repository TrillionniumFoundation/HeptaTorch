#!/usr/bin/env python3
"""Recheck the accepted physical inputs and complete root64 metadata evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def read(path):
    assert path.resolve(strict=True) == path
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        first = os.fstat(fd)
        assert stat.S_ISREG(first.st_mode) and first.st_nlink == 1
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        assert physical(first) == physical(os.fstat(fd)) == physical(path.lstat())
    finally:
        os.close(fd)
    return raw, dict(pin(raw), mode=stat.S_IMODE(first.st_mode), physical9=physical(first))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert args.evidence.is_absolute() and args.output.is_absolute()
    E = args.evidence
    paths = [
        "generation-restoration-r2/current-accepted-inputs.json",
        "generation-restoration-r2/all-new-consumer-files.json",
        "owner-consumer-generation1/current-files.json",
        "metadata10-native-owner-generation1-v1/controller/inputs-after.json",
        "metadata10-native-owner-generation1-v1/outer-inputs-after.json",
    ]
    indexes, unique = {}, {}
    for relative in paths:
        raw, record = read(E / relative)
        records = json.loads(raw)
        assert isinstance(records, dict)
        for name, expected in records.items():
            assert set(expected) == {"bytes", "sha256", "mode", "physical9"}
            assert len(expected["physical9"]) == 9
            if name in unique:
                assert expected == unique[name]
            unique[name] = expected
        indexes[relative] = dict(record, records=len(records))
    assert indexes[paths[0]]["records"] == 979
    assert indexes[paths[1]]["records"] == indexes[paths[2]]["records"] == 2362
    for name, expected in unique.items():
        _, current = read(Path(name))
        assert current == expected, "complete accepted physical input changed: " + name
    native_raw, native_pin = read(E / "metadata10-native-owner-generation1-v1/controller/report.json")
    native = json.loads(native_raw)
    assert native["status"] == "PASS_ALL10_ORIGINAL_METADATA_AND_PHYSICAL_READBACK"
    assert native["native_executed"] is True and native["numerical_qualified"] is True
    assert native["all_inputs_unchanged"] is True
    counts_raw, counts_pin = read(E / "metadata10-native-owner-generation1-v1/controller/physical-readback.json")
    counts = json.loads(counts_raw)
    assert native["counts"] == counts
    exact = dict(cases=10, native_sessions=10, native_EOF_observations=20,
                 frames=791, original_assertions=814, owner_observations=228,
                 tensor_observations=152, trace_owner_archives=84)
    for name, value in exact.items():
        assert counts[name] == value
    assert counts["gradient_version_offsets_applied"] is False
    assert counts["original_compare_source_sha256"] == "4cbaf05988f7f7693423391dd6964eede6bb4baa32582a3fd0dd41e0af87e5f8"
    assert all(row["native_exit_code"] == 0 and row["native_EOFs"] == 2
               for row in counts["case_readbacks"])
    assert len(counts["case_readbacks"]) == len({row["name"] for row in counts["case_readbacks"]}) == 10
    source_raw, source_pin = read(E / "metadata10-source33-generation2-v1/report.json")
    source = json.loads(source_raw)
    assert source["passed"] == 16 and source["held"] == 17 and source["original_stages"] == 33
    assert source["source_gate_exit_code"] == 1 and source["new_input_generation_unchanged"] is True
    assert source["historical_physical_identity_continuity_claimed"] is False
    assert source["original_groups"] == 35 and source["original_cases"] == 16365
    assert source["mandatory_f64_cases"] == 1124 and source["mandatory_f64_sessions"] == 1175
    full_path = E / "metadata10-source33-generation2-v1/actual-source33/source33/report.json"
    full_raw, full_pin = read(full_path)
    assert pin(full_raw) == source["result"]["after"]["report"]
    controls_raw, controls_pin = read(E / "owner-header-proof-controls-r1/report.json")
    controls = json.loads(controls_raw)
    assert controls["status"] == "PASS" and controls["control_count"] == 6
    assert all(row["status"] == "PASS_REJECTED_BY_SEMANTIC_PROOF"
               and row["identity_pin_for_only_mutated_function_updated"] is True
               and row["bypassed_identity_check"] is False for row in controls["controls"])
    summary_raw, summary_pin = read(E / "metadata10-native-owner-generation1-v1/supervision-summary.json")
    summary = json.loads(summary_raw)
    assert summary["status"] == "PASS" and summary["exit_code"] == 0
    assert summary["cleanup_identity_validation"] == dict(proc_direct_children=[], waitid="ECHILD")
    assert summary["actual_subreaper"] and summary["all_owned_children_reaped"] and summary["all_inputs_unchanged"]
    for relative, expected in indexes.items():
        _, current = read(E / relative)
        assert current == {key: value for key, value in expected.items() if key != "records"}
    result = dict(schema="heptatorch.root64.metadata10.complete-postcheck.v1",
                  status="PASS_PHYSICAL_INPUTS_AND_ORIGINAL_EVIDENCE",
                  index_files=indexes, unique_physical_inputs=len(unique),
                  complete_input_bytes_sha_mode_and_nine_fields_unchanged=True,
                  metadata10=dict(report=native_pin, physical_readback=counts_pin, counts=exact),
                  source33=dict(summary=source_pin, full_original_report=full_pin,
                                passed=16, held=17, original_stages=33, source_gate_exit_code=1),
                  semantic_negative_controls=dict(report=controls_pin, controls=6, all_rejected=True),
                  supervision=summary_pin, original_comparison_and_reference_unchanged=True,
                  new_native_executed_by_postcheck=False, Torch_executed=False,
                  default_promotion_qualified=False)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], unique_physical_inputs=len(unique),
                          metadata10=exact, source33=dict(passed=16, held=17))), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
