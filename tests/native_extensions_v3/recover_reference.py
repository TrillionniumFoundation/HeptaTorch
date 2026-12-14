#!/usr/bin/env python3
"""Recover exact historical reference artifacts after an executor reset.

This verifies a fresh or retained observations stream against a committed
private-collection digest. It does not claim that the private installation
has been reconstructed or scanned again.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
CUSTODY = ROOT / "validation/native-vjp1952/reference-custody.json"
CUSTODY_SHA = "edb7a2c568de41121f53e7c1db721dabd4dd489ec5e5601c3c57cf25c6c2474a"
QUALIFIERS = {
    "overlap": "d6042e9fda4c596d904cc17a72e27cfbc69c0a4a786fcc628b5d25670922e78d",
    "geometry": "7c5d310340f25d23757dfb1621069864562dafe8dbd246bdc548a25c146a2afe",
    "base_overlap": "acae15822906342a1b9f2bbfccebd4bc15222f1c100810c54ea469d642e0793a",
}


def require(value, message):
    if not value:
        raise AssertionError(message)


def read(path):
    require(path.is_file() and not path.is_symlink(), "ordinary reference artifact: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    require((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
            "reference artifact changed during read")
    return raw


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(QUALIFIERS), required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "isolated reconstruction with assertions enabled")
    custody_raw = read(CUSTODY)
    require(sha(custody_raw) == CUSTODY_SHA, "exact previously committed private collection receipt")
    custody = json.loads(custody_raw)
    require(custody["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
            and custody["complete_installation_verified_before_and_after"] is True
            and custody["fresh_staged_reference_sources_executed"] is True
            and custody["private_interpreter_executed"] is True
            and custody["wheel_members"] == 12567
            and custody["wheel"]["sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
            "complete historical private collection scope")
    original = custody["references"][args.suite]
    expected_sources = custody["source_files"]
    require(all(identity(ROOT / path) == entry for path, entry in expected_sources.items()),
            "every historical reference producer, verifier and custodian unchanged")
    producer = ROOT / ("tests/rankn_as_strided_vjp_" + args.suite + "_v1/qualify.py")
    raw = read(producer)
    require(sha(raw) == QUALIFIERS[args.suite], "whole frozen numerical reference admission")
    gate = types.ModuleType("frozen_" + args.suite + "_reference_admission")
    gate.__file__ = str(producer)
    exec(compile(raw, str(producer), "exec", dont_inherit=True, optimize=0), gate.__dict__)
    source = args.source.resolve(strict=True)
    supplied_report_raw = read(source / "report.json")
    supplied_report, rows = gate.load_reference(source)
    observations = read(source / "observations.jsonl")
    require(sha(observations) == original["observations_sha256"] == supplied_report["observations_sha256"],
            "complete reconstructed observations equal the historically verified stream digest")
    for key in ("torch_version", "cpu_capability", "threads", "source_files", "counts"):
        require(supplied_report[key] == original[key], "same complete original reference contract: " + key)
    output = args.output.resolve()
    require(not output.exists() and not output.is_relative_to(source), "fresh disjoint recovery destination")
    output.mkdir(parents=True, exist_ok=False)
    (output / "observations.jsonl").write_bytes(observations)
    # Recreate the original producer's canonical JSON bytes from its preserved
    # complete child report. This remains a historical execution record.
    original_bytes = (json.dumps(original, sort_keys=True, indent=2) + "\n").encode()
    (output / "report.json").write_bytes(original_bytes)
    recovered_report, recovered_rows = gate.load_reference(output)
    require(recovered_report == original and recovered_rows == rows,
            "entire restored reference passes the unchanged original admission")
    require(read(source / "observations.jsonl") == observations
            and read(source / "report.json") == supplied_report_raw
            and read(CUSTODY) == custody_raw and read(producer) == raw,
            "all reconstruction inputs unchanged")
    require(all(identity(ROOT / path) == entry for path, entry in expected_sources.items()),
            "all historical source producers unchanged after reconstruction")
    require("torch" not in sys.modules, "artifact reconstruction does not execute Torch")
    report = dict(schema="heptatorch.native-extensions.reference-recovery.v1",
        status="PASS_EXACT_HISTORICAL_REFERENCE_ARTIFACT_RECONSTRUCTION", suite=args.suite,
        source=str(source), historical_private_custody_receipt_sha256=CUSTODY_SHA,
        supplied_report_sha256=sha(supplied_report_raw), restored_report_sha256=sha(original_bytes),
        observations_sha256=sha(observations), observations_bytes=len(observations), cases=len(rows),
        complete_original_reference_admission_preserved=True,
        historical_reference_report_recreated=True, current_private_installation_reconstructed=False,
        current_private_installation_scanned=False, fresh_private_collection_claimed=False,
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    (output / "reconstruction.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
