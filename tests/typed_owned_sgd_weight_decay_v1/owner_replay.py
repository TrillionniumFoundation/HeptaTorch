#!/usr/bin/env python3
"""Read every recorded native owned-SGD Owner back from the shared lossless CAS."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CAS_SHA = "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    root = args.records.resolve(strict=True)
    report_path = root / "report.json"
    report_pin = identity(report_path)
    report = json.loads(report_path.read_text())
    need(report["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD_WEIGHT_DECAY",
         "this replay requires a completed native subset; failed diagnostics remain separate")
    helper_path = args.repository / "tests/rankn_views/owner_cas.py"
    helper_pin = identity(helper_path)
    need(helper_pin["sha256"] == CAS_SHA, "exact maintained lossless CAS reader")
    spec = importlib.util.spec_from_file_location("typed_sgd_replay_cas", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    reader = helper.Reader(root / "owner-cas")
    observations = logical_bytes = 0
    input_pins = {str(report_path): report_pin, str(helper_path): helper_pin}
    seen_cases = set()
    for case in report["cases"]:
        name = case["id"]
        need(name in report["selected_case_ids"] and name not in seen_cases, "one completed selected case")
        seen_cases.add(name)
        path = root / name / "owners.json"
        input_pins[str(path)] = identity(path)
        rows = json.loads(path.read_text())
        need(len(rows) == case["owner_observations"] == 154, "all native case Owner observations retained")
        previous = 0
        for row in rows:
            digest, length, frame = row["sha256"], row["length"], row["frame"]
            need(re.fullmatch("[0-9a-f]{64}", digest) is not None, "literal Owner SHA256")
            need(previous <= frame <= case["frames"] and length > 0, "ordered whole Owner witnesses")
            raw = reader.get(digest, length)
            need(len(raw) == length and hashlib.sha256(raw).hexdigest() == digest, "every complete physical Owner")
            previous = frame
            observations += 1
            logical_bytes += length
    need(seen_cases == set(report["selected_case_ids"])
         and len(seen_cases) == report["cases_executed"], "complete selected case census")
    owner_paths = list((root / "owner-cas/owners").glob("*.json"))
    block_paths = list((root / "owner-cas/blocks").glob("*.gz"))
    need({p.stem for p in owner_paths} == reader.used_owners, "all Owner manifests accounted")
    need({p.stem for p in block_paths} == reader.used_blocks, "all lossless blocks accounted")
    storage = report["owner_storage"]
    need(observations == storage["actual_observations"]
         and logical_bytes == storage["cumulative_raw_bytes"]
         and len(reader.used_owners) == storage["unique_owners"]
         and len(reader.used_blocks) == storage["unique_blocks"]
         and sum(p.stat().st_size for p in block_paths) == storage["stored_compressed_block_bytes"],
         "all physical evidence denominators equal the native report")
    need(all(identity(Path(path)) == pin for path, pin in input_pins.items()), "all replay inputs unchanged")
    result = dict(schema="heptatorch.typed-owned-sgd-weight-decay.owner-replay.v1", status="PASS_COMPLETE_RECORDED_OWNER_READBACK",
        cases=len(seen_cases), owner_observations=observations, cumulative_raw_bytes=logical_bytes,
        unique_owners=len(reader.used_owners), unique_blocks=len(reader.used_blocks),
        all_selected_case_snapshots_read=True, exact_manifest_and_block_census=True,
        native_report=report_pin, cas_reader=helper_pin, producer=identity(Path(__file__)),
        actual_native_executed=False, actual_torch_executed=False, numerical_qualification_claimed=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
