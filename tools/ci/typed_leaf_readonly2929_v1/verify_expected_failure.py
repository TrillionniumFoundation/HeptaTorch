#!/usr/bin/env python3
"""Verify the complete expected frozen2925 readonly-Owner failure without relabelling it PASS."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

BINDING_SHA = "99ac3f3e5c4bc01a08f67ae3c559cc2aacc5d9c4195e1de3509f410726955595"
NATIVE = dict(bytes=11067392, sha256="1f271b6f1e19c2f084739e2601dd0a0386b59d295ee94aac17f18d254f5a9d7f")
SOURCE = "9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06"
ERROR = "every Owner byte, length and liveness unchanged by readonly operation"

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(path):
    path = Path(path)
    with path.open("rb") as handle:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(handle, "sha256").hexdigest())

def read_gzip(path, expected):
    data = bytearray()
    digest = hashlib.sha256()
    with gzip.open(path, "rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
            data.extend(block)
    need(dict(bytes=len(data), sha256=digest.hexdigest()) == expected,
         "whole original Owner, gzip CRC and EOF")
    return bytes(data)

def failed_process(directory):
    request = json.loads((directory / "request.json").read_bytes())
    terminal = json.loads((directory / "terminal.json").read_bytes())
    need(terminal["argv"] == request["argv"] and terminal["exit_code"] == 1
         and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
         and terminal["timed_out"] is False, "the original expected failure is an actual complete exit1")
    for name in ("stdout", "stderr"):
        need(pin(directory / name) == terminal[name], "every complete failure stream")
    return terminal

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("baseline-output", "supervisor-process", "build", "binding", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled -I -S -B")
    root = args.baseline_output.resolve(strict=True)
    build = args.build.resolve(strict=True)
    need(pin(args.binding)["sha256"] == BINDING_SHA, "whole unmodified frozen2925 reader")
    spec = importlib.util.spec_from_file_location("readonly2925_failure_full_reader", args.binding)
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    actual_binding = binding.bind(build / "build.json", build / "native/heptatorch")
    need(actual_binding == json.loads((root / "build-binding-before.json").read_bytes())
         == json.loads((root / "build-binding-after.json").read_bytes()),
         "entire original cold before, after failure and independent readback")
    need(actual_binding["functions"] == 2925 and actual_binding["source_sha256"] == SOURCE
         and pin(build / "native/heptatorch") == NATIVE, "the frozen failing image, independently rebuilt")
    outer = failed_process(args.supervisor_process)
    inner = failed_process(root / "process")
    report = json.loads((root / "actual/report.json").read_bytes())
    need(report["status"] == "FAIL_GENERAL_RANK_LEAF4_NATIVE_LIFECYCLE"
         and report["cases"] == 0 and report["planned_cases"] == 4
         and report["layout_dtype_pairs"] == 2 and report["frames"] == 8
         and len(report["failures"]) == 1 and report["actual_native_executed"] is True
         and report["native"] == NATIVE, "exact complete original failing population result")
    failure = report["failures"][0]
    need(failure["error_type"] == "AssertionError" and failure["error"] == ERROR
         and failure["completed_native_frames"] == 8
         and failure == json.loads((root / "actual/case-0000/failure.json").read_bytes()),
         "the precise original readonly Owner predicate failed after eight real frames")
    need(not (root / "qualification.json").exists() and not (root / "native-qualification.json").exists(),
         "no successful parent numerical qualification is present")
    rows = json.loads((root / "actual/owner-snapshots.json").read_bytes())
    expected = {}
    for row in rows:
        need(row["case"] == 0, "all snapshots belong to the sole failed case")
        size = expected.setdefault(row["sha256"], row["bytes"])
        need(size == row["bytes"], "one complete Owner size per digest")
    cas = root / "actual/owners"
    need({p.name for p in cas.glob("*.bin.gz")} == {key + ".bin.gz" for key in expected},
         "all original Owner members, no omissions or extras")
    owner_bytes = {}
    for digest, size in expected.items():
        owner_bytes[digest] = read_gzip(cas / (digest + ".bin.gz"), dict(bytes=size, sha256=digest))
    need(len(rows) == report["owner_snapshots"] == 22 and len(expected) == 9
         and sum(row["bytes"] for row in rows) == report["owner_logical_bytes"]
         and sum(expected.values()) == 5592192,
         "the complete observed failure population and all original Owner bytes")
    selected = {}
    for label in ("retained-query-0:before", "retained-query-0:after"):
        matching = [row for row in rows if row["label"] == label]
        need(len(matching) == 1, "one exact readonly operation snapshot: " + label)
        selected[label] = matching[0]
    before = owner_bytes[selected["retained-query-0:before"]["sha256"]]
    after = owner_bytes[selected["retained-query-0:after"]["sha256"]]
    need(len(before) == len(after) == 699024 and len(before) % 8 == 0,
         "whole unchanged Owner extent")
    changes = []
    for offset in range(0, len(before), 8):
        left, right = struct.unpack_from("<Q", before, offset)[0], struct.unpack_from("<Q", after, offset)[0]
        if left != right:
            changes.append(dict(offset=offset, before=left, after=right))
    need(changes == [dict(offset=144192, before=3, after=5), dict(offset=160256, before=5, after=7)],
         "the exact two observed Storage/Hold generation changes, without editing Owner bytes")
    inputs = json.loads((root / "inputs-before.json").read_bytes())
    need({name: pin(name) for name in inputs} == inputs, "all original input sources and reference bytes unchanged")
    result = dict(status="PASS_EXACT_FROZEN2925_FAILURE_REPRODUCTION_AND_COMPLETE_RAW_READBACK",
        baseline_numerical_status=report["status"], baseline_numerical_qualified=False,
        complete_parent_readonly_failure_reproduced=True, planned_cases=4, completed_cases=0,
        actual_frames=8, owner_observations=22, unique_owner_files=9,
        every_unique_owner_byte_read=sum(expected.values()), owner_extent_bytes=len(before),
        exact_differing_u64=changes, complete_outer_failure_terminal=outer,
        complete_original_fixture_failure_terminal=inner, entire_cold_binding_unchanged=True,
        all_owner_length_SHA256_GZIP_CRC_EOF_checked=True,
        original_assertions_unchanged=True, parent_failure_not_relabelled=True,
        original_lost_attempt_reconstructed=False, new_independent_execution=True,
        candidate2929_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as handle:
        json.dump(result, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "baseline_numerical_qualified",
        "actual_frames", "owner_observations", "exact_differing_u64")}), flush=True)

if __name__ == "__main__":
    main()
