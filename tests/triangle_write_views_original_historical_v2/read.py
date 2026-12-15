#!/usr/bin/env python3
"""Repeat the complete original historical final gate and every captured Owner frame."""
import argparse
from collections import OrderedDict
import json
import lzma
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry

base, image = entry.base, entry.image


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = base.read(path, expected)
        row = dict(**base.identity(raw), mode=stat.S_IMODE(path.stat().st_mode))
        base.need(self.rows.setdefault(str(path), row) == row, "same complete historical input and mode")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "native-directory", "reader-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated unoptimized original pure reader")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    report = dict(schema="heptatorch.write-views2350.original-historical-complete-pure.v1", status="RUNNING",
                  native_executed=False, Torch_executed=False, previous_PASS_transferred=False,
                  original_reports_or_comparison_predicates_modified=False,
                  all35_groups_qualified=False, default_runtime_promotion_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        directory = args.native_directory.resolve(strict=True)
        def census():
            rows = {}
            for path in sorted(directory.rglob("*")):
                base.need(not path.is_symlink(), "ordinary complete native evidence")
                if path.is_file():
                    raw = inputs.bind(path)
                    rows[str(path.relative_to(directory))] = dict(**base.identity(raw), mode=stat.S_IMODE(path.stat().st_mode))
                else:
                    base.need(path.is_dir(), "known native evidence kind")
            return rows
        original_files = census()
        inputs.bind(__file__)
        admission, profile, historical, driver = entry.install(args.admission_config, owner_only=True)
        profile.admit_build(profile.build_directory, inputs.bind)
        worker = json.loads(inputs.bind(directory / "worker-config.json"))
        base.need(worker["suite"] in ("bool27", "integral24")
                  and Path(worker["build_directory"]).resolve(strict=True) == profile.build_directory
                  and Path(worker["repository"]).resolve(strict=True) == profile.repository
                  and Path(worker["original_output"]).resolve(strict=True) == directory / "original"
                  and Path(worker["owner_directory"]).resolve(strict=True) == args.reader_directory.resolve(strict=True)
                  and worker["prepare_only"] is False, "same complete actual historical gate configuration")
        for name, pin in worker["adapter_sources"].items():
            inputs.bind(profile.repository / "tests/current_runtime_historical" / name, pin)
        observer_hook, unused, identity_proof = historical.execute_worker(worker)
        final = entry.final_qualifier(profile, historical, driver)
        result = json.loads(inputs.bind(directory / "report.json"))
        inner = json.loads(inputs.bind(directory / "original/report.json"))
        for name, pin in inner["inputs"].items():
            raw = inputs.bind(name, pin["sha256"])
            base.need(len(raw) == pin["bytes"] and ("mode" not in pin or inputs.rows[str(Path(name).resolve(strict=True))]["mode"] == pin["mode"]),
                      "every complete original native report input is unchanged")
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        qualified = final.qualify_historical(result, worker["suite"], profile.repository,
            profile.build_directory, build_sha, directory, inputs)
        sessions = 36 if worker["suite"] == "bool27" else 29
        body, inverse = entry.derive_owner_reader()
        owner_module = admission.module(body, HERE / "read.py", "exact2350_historical_complete_owner_pure",
            dict(admission=admission, sys=sys, json=json, lzma=lzma, stat=stat, struct=struct,
                 Path=Path, OrderedDict=OrderedDict, HISTORICAL_OBSERVER=observer_hook,
                 HISTORICAL_DRIVER=driver, EXPECTED_SESSIONS=sessions))
        owners = owner_module.complete_owner_replay(directory / "original", args.reader_directory, profile, inputs)
        counts = owners["counts"]
        base.need(counts["sessions"] == sessions == qualified["native_sessions"]
                  and counts["frames"] == qualified["frames"] == result["transport"]["frames"]
                  and counts["endpoint_checks"] == 2 * counts["frames"],
                  "all original native sessions, frames and both complete Owner endpoints")
        for name, pin in list(inputs.rows.items()):
            raw = inputs.bind(name, pin["sha256"])
            base.need(len(raw) == pin["bytes"], "complete final historical input recheck")
        base.need(census() == original_files, "all complete native files and modes unchanged after pure replay")
        with (output / "native-files.json").open("xb") as stream:
            stream.write(image.json_bytes(original_files))
        report.update(status="PASS_ORIGINAL_HISTORICAL_FINAL_AND_ALL_COMPLETE_OWNER_FRAMES_ON_EXACT2350",
            suite=worker["suite"], source_sha256=image.SOURCE, native_sha256=image.IMAGE,
            original_final_qualification=qualified, complete_owner_counts=counts,
            complete_owner_replay=owners, whole_owner_reader_inverse=inverse,
            whole_original_reader_identity_proof=identity_proof,
            complete_native_files=len(original_files), complete_native_bytes=sum(x["bytes"] for x in original_files.values()),
            original_native_report_status=inner["status"], original_dtype_failures_retained=True,
            all_inputs_unchanged=True, every_frame_complete_two_endpoint_check=True)
    except BaseException as error:
        report.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    report["inputs"] = inputs.rows
    with (output / "report.json").open("xb") as stream:
        stream.write(image.json_bytes(report))
    print(json.dumps({key: value for key, value in report.items() if key in
        ("status", "suite", "original_final_qualification", "complete_owner_counts", "error")}))
    return 0 if report["status"] == "PASS_ORIGINAL_HISTORICAL_FINAL_AND_ALL_COMPLETE_OWNER_FRAMES_ON_EXACT2350" else 1


if __name__ == "__main__":
    raise SystemExit(main())
