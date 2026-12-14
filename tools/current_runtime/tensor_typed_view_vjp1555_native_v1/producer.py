#!/usr/bin/env python3
"""Live-capture library for exact own1555 fixed24 wire166 qualification.

The module has no enabled command-line entry. An independently reviewed
SOURCE/cold/reference admission module must supply the complete binding.
This draft does not create or infer any missing actual authority.
"""
import hashlib
import json
import os
import stat
import time
import traceback
from pathlib import Path

import adview_observer
import native
import vjp_cases as cases
import vjp_gate as gate

need = native.need
sha = native.sha
PRINCIPAL = frozenset(("observations.json", "events.json", "owner-objects.json",
    "transport/requests.frames.bin", "transport/responses.frames.bin", "transport/transport.json"))
PROCESS_FIELDS = frozenset(("name", "path", "geometry_index", "frames", "owner_observations",
    "owner_objects", "exit_code", "native_sha256", "rollback_bytes", "readonly_bytes", "files", "final"))
SOURCE_IDENTITY = dict(bytes=5095294,
    sha256="44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82")
CAPTURE_SOURCE_SHA256 = "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"
EVIDENCE_ROLES = frozenset(("candidate_SOURCE", "candidate_cold", "reference_SOURCE",
    "reference_H", "reference_custody", "producer_SOURCE"))

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def put(path, value):
    raw = encoded(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    return dict(bytes=len(raw), sha256=sha(raw))

def metadata(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mode,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)

def file_record(path):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "every retained record is an ordinary single-link file")
        digest = hashlib.sha256()
        count = 0
        while True:
            block = os.read(fd, 1 << 20)
            if not block:
                break
            digest.update(block)
            count += len(block)
        after = os.fstat(fd)
        need(metadata(before) == metadata(after) == metadata(path.lstat())
             and count == before.st_size, "complete stable physical record")
    finally:
        os.close(fd)
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode),
                physical_metadata=list(metadata(before)))

def census(root):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "ordinary original record directory")
    rows = {}
    for path in sorted(root.rglob("*")):
        info = path.lstat()
        need(not stat.S_ISLNK(info.st_mode), "no symlink in complete native record census")
        if stat.S_ISDIR(info.st_mode):
            continue
        need(stat.S_ISREG(info.st_mode), "no ignored non-file native artifact")
        rows[path.relative_to(root).as_posix()] = file_record(path)
    return rows

def verify_transport(raw, final, binary_sha256):
    value = json.loads(raw)
    need(type(value) is dict and set(value) == {"pid", "frames", "executable_sha256",
         "rows", "exit_code", "responses_before_stdin_eof"}, "complete original transport schema")
    need(type(value["pid"]) is int and value["pid"] > 0 and type(value["frames"]) is int
         and value["frames"] == final["frames"] and type(value["exit_code"]) is int
         and value["exit_code"] == 0 and value["executable_sha256"] == binary_sha256
         and value["responses_before_stdin_eof"] is True, "original complete native process and EOF")
    need(type(value["rows"]) is list and len(value["rows"]) == value["frames"],
         "every original transport response row")
    for index, row in enumerate(value["rows"], 1):
        need(type(row) is dict and set(row) == {"frame", "pid", "response_bytes", "stdin_open"}
             and type(row["frame"]) is type(row["pid"]) is type(row["response_bytes"]) is int
             and row["frame"] == index and row["pid"] == value["pid"]
             and 32 <= row["response_bytes"] <= 1 << 20 and row["stdin_open"] is True,
             "complete ordered original response-before-EOF row")
    return value

def case_row(final, transport_raw, owner_objects, ordered_events, binding):
    transport = verify_transport(transport_raw, final, binding["binary_identity"]["sha256"])
    need(type(owner_objects) is int and owner_objects > 0
         and ordered_events == final["ordered_events"], "complete original capture counts")
    return dict(index=final["geometry_index"], schema="heptatorch.typed-vjp1555.case-actual.v1",
        status="PASS", result=final, native_pid=transport["pid"],
        binary_sha256=binding["binary_identity"]["sha256"], candidate=SOURCE_IDENTITY,
        transport_file="transport/transport.json", transport_bytes=len(transport_raw),
        transport_sha256=sha(transport_raw),
        capture=dict(owner_objects=owner_objects, ordered_events=ordered_events,
                     exact_native_captured_run_sha256=CAPTURE_SOURCE_SHA256),
        raw_gradient_native_handle=False)

def process_row(name, final, files, owner_objects, binary_sha256):
    need(set(files) == PRINCIPAL, "exact six original principal artifacts")
    result = dict(name=name, path=name, geometry_index=final["geometry_index"],
        frames=final["frames"], owner_observations=final["owners"], owner_objects=owner_objects,
        exit_code=0, native_sha256=binary_sha256, rollback_bytes=final["rollback_bytes"],
        readonly_bytes=final["readonly_bytes"], files=files, final=final)
    need(set(result) == PROCESS_FIELDS, "whole original process schema directly produced")
    return result

def one_case(row, directory, binding):
    need(row["index"] in cases.INDICES and not directory.exists(),
         "one declared original recipe in a fresh native child directory")
    wire, original_observer = native.framework()
    need(adview_observer.Memory.tensor.__code__.co_code == original_observer.Memory.tensor.__code__.co_code,
         "the original noAD decoder is inherited unchanged; whole source bytes are separately pinned")
    run = native.CapturedRun(wire, adview_observer, binding["binary"], directory)
    try:
        final = gate.execute_case(run, row)
        run.finish()
        transport_raw = (directory / "transport/transport.json").read_bytes()
        actual = case_row(final, transport_raw, len(run.owner_objects), len(run.events), binding)
        files = census(directory)
        expected_names = PRINCIPAL | {record["file"] for record in run.owner_objects.values()}
        need(set(files) == expected_names, "only six principal artifacts and every complete Owner CAS object")
        for record in run.owner_objects.values():
            observed = files[record["file"]]
            need(observed["bytes"] == record["compressed_bytes"]
                 and observed["sha256"] == record["compressed_sha256"],
                 "whole Owner CAS bytes agree with complete native census")
        process = process_row(directory.name, final, {name: files[name] for name in sorted(PRINCIPAL)},
            len(run.owner_objects), binding["binary_identity"]["sha256"])
        objects = [dict(record, path=directory.name + "/" + record["file"])
                   for record in run.owner_objects.values()]
        print(json.dumps(dict(stage="typed-vjp1555", index=row["index"], status="PASS",
            implementation_domain=row["spec"]["implementation_domain"],
            snapshots=final["actual_counts"]["snapshots"]), sort_keys=True, allow_nan=False), flush=True)
        return dict(row=actual, process=process, objects=objects, files=files)
    except BaseException:
        original_error = traceback.format_exc()
        cleanup_error = None
        try:
            returncode = run.failure()
        except BaseException:
            returncode = None
            cleanup_error = traceback.format_exc()
        put(directory / "failure.json", dict(status="FAIL", index=row["index"], error=original_error,
            cleanup_error=cleanup_error, child_returncode=returncode, observed_frames=len(run.frames),
            completed_counters=getattr(run, "vjp_counts", None), automatic_retry=False))
        raise

def report(binding, rows, processes, records, recheck_identity):
    need(len(rows) == len(processes) == 24 and [row["index"] for row in rows] == list(cases.INDICES),
         "complete fixed24 order and no missing child")
    totals = {key: sum(row["result"]["actual_counts"][key] for row in rows)
              for key in rows[0]["result"]["actual_counts"]}
    plan = binding["plan"]["totals"]
    for actual, planned in (("snapshots", "snapshot_positions"), ("exported_gradients", "planned_exported_gradients"),
            ("domain_refusals", "planned_domain_refusals"), ("late_vjp_rollbacks", "planned_late_vjp_rollbacks"),
            ("tensors_created", "tensors_created"), ("tensors_released", "tensors_released")):
        need(totals[actual] == plan[planned], ("all original fixed denominators", actual))
    frames = sum(row["frames"] for row in processes)
    owners = sum(row["owner_observations"] for row in processes)
    events = sum(row["capture"]["ordered_events"] for row in rows)
    need(frames == plan["planned_exchange_frames"] and owners == plan["planned_owner_observations"]
         and events == plan["planned_ordered_events"], "every fixed native frame and Owner event")
    return dict(schema="heptatorch.typed-vjp1555.fixed24-native-actual.v1", status="PASS",
        candidate=SOURCE_IDENTITY, binary=binding["binary_identity"],
        indices=list(cases.INDICES), native_children=24,
        planned_implementation_supported=12, planned_implementation_refusals=12,
        actual_Torch_successes=binding["reference_report"]["observed_successes"],
        actual_Torch_errors=binding["reference_report"]["observed_errors"],
        actual_counts=totals, frames=frames, owner_observations=owners, ordered_events=events,
        owner_objects=sum(row["owner_objects"] for row in processes),
        readonly_bytes=sum(row["readonly_bytes"] for row in processes),
        rollback_bytes=sum(row["rollback_bytes"] for row in processes),
        record_files=len(records), record_bytes=sum(row["bytes"] for row in records.values()),
        census_excludes_only=["records.json", "report.json"], final_recheck=recheck_identity,
        original_reference_report=binding["reference_report_identity"],
        original_reference_observations=binding["reference_observations_identity"],
        actual_evidence=binding["actual_evidence"],
        scope="Original fixed24 only:12 exact exported VJPs and12 explicit implementation-domain refusals; full native Owner/frame/release evidence.",
        raw_gradient_scope="Complete original Torch raw_gradient17 remains reference-only; no corresponding native handle.",
        independent_pure_replay=False, old_qualification_transferred=False,
        numerical_overlap_accumulation=False, F32_F64_extension=False)

def execute(output, binding, *, final_recheck):
    need(callable(final_recheck), "a fully admitted final physical-input reread is mandatory")
    need(binding["source"] == SOURCE_IDENTITY and binding["plan"] == cases.plan(binding["recipes_raw"]),
         "one frozen own1555 source and original fixed24 plan")
    need(set(binding["actual_evidence"]) == EVIDENCE_ROLES
         and all(type(row) is dict and row for row in binding["actual_evidence"].values()),
         "no missing SOURCE/cold/reference/custody/producer authority")
    rows, reference_validation = cases.bind_rows(binding["recipes_raw"],
        binding["reference_observations_raw"], binding["reference_report"])
    need(rows == binding["rows"], "complete actual reference binding is reconstructed, never a local model")
    output = Path(output)
    need(not output.exists() and not output.is_symlink(), "one fresh native record root")
    output.mkdir()
    children = []
    start = time.monotonic_ns()
    need(type(binding["timeout_seconds"]) is int and 0 < binding["timeout_seconds"] <= 7200,
         "a separately frozen execution budget cannot exceed the original driver limit")
    try:
        put(output / "source-and-reference-binding.json", dict(source=binding["source"],
            binary=binding["binary_identity"], actual_evidence=binding["actual_evidence"],
            reference_report=binding["reference_report_identity"],
            reference_observations=binding["reference_observations_identity"],
            reference_validation=reference_validation, plan=binding["plan"]))
        for row in rows:
            need(time.monotonic_ns()-start < binding["timeout_seconds"]*1_000_000_000,
                 "original frozen total deadline; no implicit extension")
            children.append(one_case(row, output / ("case-" + str(row["index"]).zfill(6)), binding))
        actual_rows = [child["row"] for child in children]
        processes = [child["process"] for child in children]
        objects = [obj for child in children for obj in child["objects"]]
        with (output / "case-results.jsonl").open("xb") as stream:
            for row in actual_rows:
                stream.write((json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode())
        put(output / "native-processes.json",
            dict(schema="heptatorch.typed-vjp1555.native-processes.v1", processes=processes))
        put(output / "native-owner-objects.json",
            dict(schema="heptatorch.typed-vjp1555.native-owner-objects.v1", objects=objects))
        actual_recheck = final_recheck()
        recheck_identity = put(output / "final-input-recheck.json", actual_recheck)
        put(output / "timing.json", dict(seconds=(time.monotonic_ns()-start)/1_000_000_000))
        records = census(output)
        for child in children:
            for name, record in child["files"].items():
                need(records[child["process"]["path"] + "/" + name] == record,
                     "every child record remains byte/mode/physical-identity identical")
        complete = report(binding, actual_rows, processes, records, recheck_identity)
        put(output / "records.json", dict(schema="heptatorch.typed-vjp1555.complete-record-census.v1",
            files=records, total_files=len(records), total_bytes=sum(x["bytes"] for x in records.values()),
            excludes_only=["records.json", "report.json"]))
        put(output / "report.json", complete)
        final_records = census(output)
        need(set(final_records) == set(records) | {"records.json", "report.json"}
             and {name: row for name, row in final_records.items() if name in records} == records,
             "complete original census remains unchanged after report publication")
        print(json.dumps(complete, sort_keys=True, allow_nan=False), flush=True)
        return complete
    except BaseException:
        put(output / "failure.json", dict(status="FAIL", error=traceback.format_exc(),
            completed_case_rows=[child["row"] for child in children], automatic_retry=False))
        raise

if __name__ == "__main__":
    raise SystemExit("UNBOUND: no native CLI or request is enabled before exact actual-reference/cold admission.")
