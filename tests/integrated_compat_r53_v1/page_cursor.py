#!/usr/bin/env python3
"""Run unchanged page-cursor cases and exact replay with an explicit new ELF pin."""
import argparse
import json
from pathlib import Path
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--expected-client-files-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    frozen, plans = C.frozen_inputs()
    page = C.page_module(frozen)
    client, binary = args.client.resolve(strict=True), args.binary.resolve(strict=True)
    output = args.output.resolve()
    C.need(not output.exists(), "fresh page-cursor output required")
    native = C.file_pin(binary)
    C.need(native["sha256"] == args.expected_sha256, "explicit integrated native pin")
    client_files = {p.relative_to(client).as_posix(): C.file_pin(p)
                    for p in sorted((client / "heptatorch").rglob("*.py"))}
    C.need(len(client_files) == 14 and C.pin(C.json_bytes(client_files))["sha256"]
           == args.expected_client_files_sha256, "exact selected fourteen-file client pin")
    originals = {str(binary): native, **{str(client / p): v for p, v in client_files.items()}}
    for path in (Path(__file__), C.HERE / "common.py", C.HERE / "FROZEN_INPUTS.json",
                 C.HERE / "FIXED_PLANS.json", C.REPOSITORY / C.PAGE_RUNNER):
        originals[str(path)] = C.file_pin(path)
    C.need([page.case_id(case) for case in page.CASES] == plans["page12"]["cases"]
           and list(page.BOUNDARIES) == plans["page12"]["boundaries"], "unchanged finite plan")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    from heptatorch._native import NativeSession
    C.need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "exact client import")
    output.mkdir(parents=True, exist_ok=False)
    frozen_raw = (C.REPOSITORY / C.PAGE_RUNNER).read_bytes()
    (output / "CONTROLLER.py").write_bytes(frozen_raw)
    (output / "ADAPTER.py").write_bytes(Path(__file__).read_bytes())
    C.write(output / "CONTROLLER.json", {
        "runner": C.pin(frozen_raw), "adapter": C.file_pin(__file__),
        "client_files": client_files, "native": native,
        "frozen_module_globals_changed": False,
        "entrypoint": "capture_case and frames; explicit independent complete replay",
    })
    C.write(output / "plan.json", plans["page12"])
    report = {
        "schema": "heptatorch.integrated-compat.page-cursor.r53.v1", "status": "RUNNING",
        "native": native, "runner": C.pin(frozen_raw), "adapter": C.file_pin(__file__),
        "client_files": client_files, "cases": [], "boundaries": list(page.BOUNDARIES),
        "scope": dict(C.SCOPE), "frozen_module_globals_changed": False,
    }
    C.write(output / "REPORT.json", report)
    observations = []
    for case in page.CASES:
        name, started = page.case_id(case), time.monotonic()
        record = {"case": name, "status": "RUNNING"}
        directory = output / name
        directory.mkdir()
        try:
            observed = page.capture_case(ht, binary, native["sha256"], directory / "capture", *case)
            streams = page.frames(directory / "capture", native)
            with NativeSession(binary, expected_sha256=native["sha256"],
                               trace_directory=directory / "replay") as repeated:
                for body, expected_response in zip(streams["request"]["bodies"],
                                                   streams["response"]["bodies"]):
                    expected_status, = struct.unpack_from("<Q", expected_response, 24)
                    try:
                        repeated.exchange(body)
                    except ht.NativeError as error:
                        C.need(expected_status != 0 and error.status == expected_status,
                               "replay must retain exactly the captured native refusal status")
                    else:
                        C.need(expected_status == 0, "replay accepted a captured native refusal")
            replay = page.frames(directory / "replay", native)
            C.need(streams["frame_count"] == replay["frame_count"], "all frames independently replayed")
            for direction in ("request", "response"):
                C.need(streams[direction]["bodies"] == replay[direction]["bodies"]
                       and streams[direction]["pin"] == replay[direction]["pin"],
                       "every original " + direction + " byte matches independent replay")
            observations.append({"case": name, **observed})
            C.write(directory / "observations.json", observed)
            record.update(status="PASS", frame_count=streams["frame_count"],
                          request=streams["request"]["pin"], response=streams["response"]["pin"],
                          all_original_request_response_frames_equal=True,
                          observations=C.file_pin(directory / "observations.json"))
        except Exception as error:
            record.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
        record["elapsed_seconds"] = time.monotonic() - started
        C.write(directory / "REPORT.json", record)
        report["cases"].append(record)
        C.write(output / "REPORT.json", report)
        print(json.dumps(record, sort_keys=True), flush=True)
    changed = C.unchanged(originals)
    C.write(output / "observations.json", observations)
    passed = sum(case["status"] == "PASS" for case in report["cases"])
    report.update(status="PASS" if passed == 12 and not changed else "FAIL",
                  passed=passed, total=12, inputs_unchanged=not changed, changed_inputs=changed,
                  observations=C.file_pin(output / "observations.json"),
                  plan=C.file_pin(output / "plan.json"))
    C.write(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": 12,
                      "report": str(output / "REPORT.json")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
