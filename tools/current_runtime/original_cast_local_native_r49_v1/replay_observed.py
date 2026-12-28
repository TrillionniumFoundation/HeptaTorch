#!/usr/bin/env python3
"""Fresh real-native original observers bound to a retained complete wire run.

Creates new evidence. Never fabricates or replaces an interrupted REPORT.
"""
import argparse
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import struct
import sys
import tarfile
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_original_cast_replay_driver", HERE / "run.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
R = D.R
STATUS = "PASS_RECOVERED_CURRENT_HOST_ORIGINAL_CASE_COMPARISON"


def inventory(directory):
    return {p.relative_to(directory).as_posix(): R.identity(R.read_regular(p, 1 << 30))
            for p in sorted(directory.rglob("*")) if p.is_file()}


def complete_native(directory, image):
    terminal = D.terminal_record(directory / "transport.json")
    R.require(terminal["binary_before"] == terminal["binary_after"] == image, "recorded image identity")
    R.require(terminal["attempted_frames"] == terminal["completed_frames"] > 0, "complete recorded native process")
    data = {}
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
        data[name] = R.read_regular(directory / name, 1 << 30)
        R.require(R.identity(data[name]) == terminal[name], "recorded member identity: " + name)
    for name, field in (("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")):
        raw = R.read_regular(directory / name)
        R.require(raw == b"" and R.identity(raw) == terminal[field], "empty recorded native process output")
    offsets = [0, 0]
    wires = (data["requests.frames.bin"], data["responses.frames.bin"])
    lines = data["frames.jsonl"].splitlines(keepends=True)
    R.require(len(lines) == terminal["completed_frames"], "complete frame event population")
    for ordinal, line in enumerate(lines, 1):
        R.require(line.endswith(b"\n"), "complete frame event line")
        event = R.parse_json(line)
        R.require(event["frame"] == ordinal and "transport_error" not in event, "ordered completed frame event")
        for i, (name, magic) in enumerate((("request", b"HTOWNR01"), ("response", b"HTOWNS01"))):
            wire, at = wires[i], offsets[i]
            R.require(at + 16 <= len(wire), "complete retained header")
            actual_magic, size = struct.unpack_from("<8sQ", wire, at)
            end = at + 16 + size
            R.require(actual_magic == magic and end <= len(wire), "complete retained frame")
            R.require(R.identity(wire[at:end]) == event[name], "exact retained frame identity")
            offsets[i] = end
    R.require(offsets == [len(w) for w in wires], "no trailing retained wire bytes")
    return terminal


def retain_attempt(recorded, output, members):
    archive = output / "RECORDED_ATTEMPT.tar.xz"
    with tarfile.open(archive, "x:xz", preset=6) as tar:
        for name in members:
            path = recorded / name
            info = tar.gettarinfo(str(path), arcname=name)
            R.require(info.isfile(), "regular retained member")
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            info.mode = 0o644
            with path.open("rb") as stream:
                tar.addfile(info, stream)
    with tarfile.open(archive, "r:xz") as tar:
        actual = tar.getmembers()
        R.require(len(actual) == len(members) and {m.name for m in actual} == set(members), "whole archive membership")
        for member in actual:
            R.require(member.isfile(), "regular archive member")
            with tar.extractfile(member) as stream:
                digest, size = hashlib.sha256(), 0
                for raw in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(raw)
                    size += len(raw)
            R.require({"bytes": size, "sha256": digest.hexdigest()} == members[member.name], "complete archive readback")
    index = {"schema": "heptatorch.original-cast-recorded-attempt.v1", "source": str(recorded),
             "archive": {"file": archive.name, **R.identity(R.read_regular(archive, 1 << 30))},
             "members": members, "complete_readback_verified": True,
             "original_final_report_present": "REPORT.json" in members,
             "original_attempt_status_not_rewritten": True}
    return R.write_new(output / "RECORDED_ATTEMPT_INDEX.json", index)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--records-package", type=Path, required=True)
    parser.add_argument("--recorded-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wall-seconds", type=int, default=1200)
    args = parser.parse_args()
    R.require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
              and not sys.flags.optimize, "run with python3 -I -S -B")
    R.require(1 <= args.wall_seconds <= 86400, "bounded recovery wall budget")
    package, recorded, output = (p.absolute() for p in (args.records_package, args.recorded_run, args.output))
    R.require(recorded.is_dir() and not output.exists() and recorded not in output.parents
              and output not in recorded.parents and package not in output.parents, "fresh independent replay output")
    members = inventory(recorded)
    start = R.parse_json(R.read_regular(recorded / "START.json"))
    native, client = Path(start["native"]["path"]), Path(start["client_root"])
    image = {key: start["native"][key] for key in ("bytes", "sha256")}
    R.require(R.identity(R.read_regular(native)) == image and os.access(native, os.X_OK), "same actual native image")
    R.require(D.client_inventory(client) == start["client14"], "same complete client14")
    R.require(R.encoded(start["original_reference_pins"]) == R.encoded(R.PINS), "unchanged reference identities")
    R.require(set(start["driver_files"]) == {"run.py", "records.py", "original/COMMON.py", "original/FIXED_REFERENCE_CONTROLLER.py"},
              "complete original driver identity population")
    driver_files = {name: R.identity(R.read_regular(HERE / name)) for name in start["driver_files"]}
    R.require(driver_files == start["driver_files"], "unchanged original driver files")
    self_pin = R.identity(R.read_regular(Path(__file__).resolve()))
    source_pin = start["source_index"]
    if source_pin is not None:
        source_raw = R.read_regular(Path(source_pin["path"]))
        R.require(R.identity(source_raw) == {key: source_pin[key] for key in ("bytes", "sha256")}, "same source index")
        source = R.parse_json(source_raw)
        role = "client14" if start["client_role"] == "matching" else "canonical_client14"
        R.require(start["client14"] == {name: {k: v[k] for k in ("bytes", "sha256")}
                                       for name, v in source[role].items()}, "source/client binding")
    plan, expected = R.load_population(package)
    observer, custody = R.load_observer(package)
    cases = R.select_cases(plan, start["population"], start["selected_case_ids"])
    R.require(0 < len(cases) <= 128 and R.parse_json(R.read_regular(recorded / "SELECTED_CASES.json")) == cases,
              "one complete original bounded batch")
    R.require(R.parse_json(R.read_regular(recorded / "ORIGINAL_FUNCTION_CUSTODY.json")) == custody, "original observer custody")
    lines = R.read_regular(recorded / "CASE_OBSERVATIONS.jsonl").splitlines(keepends=True)
    R.require(len(lines) == len(cases) and all(line.endswith(b"\n") for line in lines), "complete recorded journal")
    journal_rows = [R.parse_json(line) for line in lines]
    for case, row in zip(cases, journal_rows):
        R.require(set(row) == {"case_id", "observation", "strict_difference_count", "released_handles"}
                  and row["case_id"] == row["observation"]["case_id"] == case["id"], "exact original journal identity")
        R.require(row["strict_difference_count"] == len(observer["diff"](expected[case["id"]], row["observation"])),
                  "recorded comparison recomputed independently")
    old_terminal = complete_native(recorded / "batches/0000/native", image)
    output.mkdir(parents=True, exist_ok=False)
    retained = retain_attempt(recorded, output, members)
    R.write_new(output / "ORIGINAL_FUNCTION_CUSTODY.json", custody)
    R.write_new(output / "SELECTED_CASES.json", cases)
    report = {key: start[key] for key in ("native", "client_root", "client_role", "client14", "source_index",
                                        "driver_files", "population", "selected_case_ids", "original_reference_pins", "bounds")}
    report.update(schema="heptatorch.current-host-original-observed-recovery.v1", status="RUNNING",
                  complete_selected_population=False, recorded_attempt_index=retained,
                  recovery_driver={"file": "replay_observed.py", **self_pin},
                  recorded_attempt_status_not_rewritten=True,
                  recorded_attempt_final_report_present="REPORT.json" in members,
                  recovery_bounds={"wall_seconds": args.wall_seconds, "address_space_bytes": 4 << 30,
                                   "fresh_native_request_seconds": 10, "systemd_cgroup": False},
                  bounds_role="recorded original run; recovery_bounds describes the new process",
                  counts={"cases": len(cases), "observed": 0, "matched": 0, "mismatched": 0,
                          "fields": 0, "errors": 0, "values": 0}, batches=[],
                  native_executed=False, Torch_executed=False, Python_numerical_fallback=False,
                  historical_supervisor_replayed=False, full_physical_Owner_gate=False,
                  full_SOURCE_admission=False, full_PyTorch_qualification=False)
    R.write_new(output / "START.json", report)
    children, observations, differences, checkpoints, held = [], [], [], [], []
    journal = (output / "CASE_OBSERVATIONS.jsonl").open("xb")

    def audit(event, arguments):
        if event == "import" and (arguments[0] in ("torch", "numpy") or str(arguments[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("external numerical fallback forbidden")
        if event == "subprocess.Popen":
            R.require(str(arguments[0]) == str(native) and list(arguments[1]) == [str(native)]
                      and arguments[2] is None and arguments[3] == {"PATH": ""}, "one selected direct native process")
            children.append({"executable": str(arguments[0]), "argv": list(arguments[1]),
                             "cwd": arguments[2], "env": arguments[3]})
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("extra process or network execution forbidden")

    def expired(signum, frame):
        raise D.ExecutionDeadline("fresh observed native replay exceeded " + str(args.wall_seconds) + " seconds")

    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(args.wall_seconds)
    began = time.monotonic()
    session = None
    sys.addaudithook(audit)
    sys.path.insert(0, str(client))
    try:
        library = importlib.import_module("heptatorch")
        R.require(Path(library.__file__).resolve() == client / "heptatorch/__init__.py", "selected unchanged client")
        library.set_warn_always(True)
        R.require(library.is_warn_always_enabled() is True, "original warn-always mode")
        native_directory = output / "batches/0000/native"
        session = library.TensorSession(str(native), expected_sha256=image["sha256"],
                                        trace_directory=native_directory, timeout=10)
        report["native_executed"] = True
        wrap = session._wrap

        def traced_wrap(response, *, rankn=False):
            tensor = wrap(response, rankn=rankn)
            held.append(tensor)
            return tensor

        session._wrap = traced_wrap
        session.tensor(1.0, dtype=library.float32)
        api = D.NativeAPI(library, session, checkpoints)
        batch = {"index": 0, "case_ids": [], "releases": [], "status": "RUNNING"}
        report["batches"].append(batch)
        for case, prior in zip(cases, journal_rows):
            mark = len(held)
            got = observer["observe_case"](case, api)
            ds = observer["diff"](expected[case["id"]], got)
            observations.append(got)
            if ds:
                differences.append({"case": case, "fields": ds, "expected": expected[case["id"]], "actual": got})
            released = D.release_since(held, mark)
            row = {"case_id": case["id"], "observation": got, "strict_difference_count": len(ds), "released_handles": released}
            journal.write((json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode())
            journal.flush()
            R.require(R.encoded(row) == R.encoded(prior), "fresh complete observation/release differs from retained journal")
            batch["case_ids"].append(case["id"])
            batch["releases"].append({"case_id": case["id"], "released_handles": released})
            count = report["counts"]
            count["observed"] += 1
            count["matched" if not ds else "mismatched"] += 1
            count["fields"] += len(ds)
            count["errors" if got["kind"] == "error" else "values"] += 1
            if count["observed"] % 32 == 0:
                print(json.dumps({"stage": "fresh_native_observed_replay", "counts": count}, sort_keys=True), flush=True)
        batch["final_released_handles"] = D.release_since(held, 0)
        batch["audit_after_release"] = session.audit()
        R.require(batch["audit_after_release"] is True, "fresh native release/audit")
        session.close()
        session = None
        fresh_terminal = complete_native(native_directory, image)
        for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
            R.require(R.read_regular(native_directory / name, 1 << 30)
                      == R.read_regular(recorded / "batches/0000/native" / name, 1 << 30),
                      "whole original wire reexecution differs: " + name)
        batch["native_terminal"] = old_terminal
        batch["replay"] = {"mode": "original_observers_driving_fresh_native", "frames": fresh_terminal["completed_frames"],
                           "whole_requests_responses_equal": True, "whole_frame_events_equal": True,
                           "original_observations_recomputed": True, "recorded_observations_equal": True,
                           "terminal": fresh_terminal, "physical_Owner_replay": False}
        batch["status"] = "PASS_CURRENT_HOST_RELEASE_AUDIT_AND_WHOLE_WIRE_REPLAY"
        R.require(len(children) == 1, "exactly one new native process plus the retained complete native transcript")
        R.require(inventory(recorded) == members, "all retained original attempt bytes unchanged")
        R.require(D.client_inventory(client) == start["client14"] and R.identity(R.read_regular(native)) == image,
                  "native image and client unchanged")
        R.require(driver_files == {name: R.identity(R.read_regular(HERE / name)) for name in driver_files}
                  and R.identity(R.read_regular(Path(__file__).resolve())) == self_pin, "all original/recovery drivers unchanged")
        if source_pin is not None:
            R.require(R.identity(R.read_regular(Path(source_pin["path"]))) == {k: source_pin[k] for k in ("bytes", "sha256")},
                      "source index unchanged")
        R.require(not any(n in ("torch", "numpy") or n.startswith(("torch.", "numpy.")) for n in sys.modules),
                  "no numerical fallback imported")
        report["status"] = STATUS if not differences else "FAIL_RECOVERED_CURRENT_HOST_ORIGINAL_CASE_DIFFERENCES"
    except BaseException as error:
        report.update(status="FAIL_RECOVERED_CURRENT_HOST_ORIGINAL_CASE_EXECUTION",
                      failure={"type": type(error).__name__, "message": str(error)}, traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
        if session is not None and not session.closed:
            try:
                session.close()
            except BaseException as error:
                report["cleanup_failure"] = {"type": type(error).__name__, "message": str(error)}
        journal.close()
        report["elapsed_seconds"] = time.monotonic() - began
        report["actual_children"] = children
        report["observations"] = R.write_new(output / "OBSERVATIONS.json", observations)
        report["differences"] = R.write_new(output / "DIFFERENCES.json", differences)
        report["checkpoints"] = R.write_new(output / "CHECKPOINTS.json", checkpoints)
        report["artifacts"] = inventory(output)
        receipt = R.write_new(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "counts": report["counts"], "report": receipt,
                          "failure": report.get("failure")}, sort_keys=True), flush=True)
    return 0 if report["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
