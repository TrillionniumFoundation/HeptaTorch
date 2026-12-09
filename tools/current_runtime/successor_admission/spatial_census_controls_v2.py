#!/usr/bin/env python3
"""Recheck the complete original spatial archive and exercise census/raw negative controls."""
import argparse
import copy
import hashlib
import importlib.abc
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
CENSUS = "3e44d3119ceb49ffa6447cd34264849ae7ed7e6007f633aff46afa93cf53c3f4"
RUNNER = "ab1fe3a834e7e241f0c859fa1dcc126b4f8444e37b14619cd5076008edf98591"


def need(value, message):
    if not value:
        raise ValueError("spatial census controls: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


class NoTorch(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "torch" or fullname.startswith("torch."):
            raise ValueError("pure physical controls must not import Torch")
        return None


def no_execution(event, args):
    if event == "subprocess.Popen" or event == "os.system" or event.startswith(("os.exec", "os.spawn", "os.posix_spawn")):
        raise ValueError("pure physical controls must not execute a native or reference process")


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def run(repository, capture, expected_report, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized bytecode-free physical reader")
    repository, capture, output = Path(repository).resolve(strict=True), Path(capture).resolve(strict=True), Path(output).absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(capture),
         "new control output outside the unchanged original capture")
    output.mkdir(parents=True)
    sys.meta_path.insert(0, NoTorch())
    sys.addaudithook(no_execution)
    lib_path = HERE / "spatial_census.py"
    lib_raw = lib_path.read_bytes()
    need(sha(lib_raw) == CENSUS, "entire production census reader")
    lib = module(lib_path, lib_raw, "spatial_census_production_controls")
    sys.path.insert(0, str(repository / "tests"))
    path = repository / "tests/spatial_forward/run.py"
    raw = path.read_bytes()
    need(sha(raw) == RUNNER, "entire unchanged original physical spatial reader")
    q = module(path, raw, "spatial_census_original_complete_reader")
    inputs = q.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(lib_path, CENSUS)
    inputs.bind(path, RUNNER)
    report = json.loads(inputs.bind(capture / "report.json", expected_report))
    reference = json.loads(inputs.bind(capture / "reference/report.json", report["reference_sha256"]))
    cases, case_sha = lib.fixed_cases(repository, inputs.bind)
    positive = lib.model(report, reference, cases, case_sha)
    rows = []

    def reject(name, action, extra=()):
        allowed = (ValueError, AssertionError, struct.error) + extra
        try:
            action()
        except allowed as error:
            rows.append(dict(name=name, rejected=True, type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("mutant accepted: " + name)

    def report_mutant(name, change):
        value = copy.deepcopy(report)
        change(value)
        reject(name, lambda: lib.model(value, reference, cases, case_sha))

    for allocation, index in ((False, 1), (True, 344)):
        for key in ("frames", "owner_reads", "mapping_reads", "checks"):
            for delta in (-1, 1):
                def change(value, key=key, delta=delta, index=index):
                    row = value["results"][index]
                    if key == "checks":
                        row["checks"] += delta
                    else:
                        row["finish"][key] += delta
                    value["totals"][key] += delta
                    value[key] += delta
                report_mutant(("resource" if allocation else "numerical") + "-" + key + ("-minus-one" if delta < 0 else "-plus-one"), change)
    for delta in (-1, 1):
        report_mutant("resource-attempts-" + str(delta),
            lambda value, delta=delta: value["results"][344]["result"].update(attempts=value["results"][344]["result"]["attempts"] + delta))
    for attempts in (0, 257, True):
        report_mutant("resource-attempt-bound-or-type-" + repr(attempts),
            lambda value, attempts=attempts: value["results"][344]["result"].update(attempts=attempts))
    report_mutant("omit-real-resource-refusal", lambda value: value["results"][344]["result"].update(actual_allocation_failures=0))
    report_mutant("omit-identical-recovery", lambda value: value["results"][344]["result"].update(identical_request_recovered=False))
    report_mutant("omit-numerical-session", lambda value: value["results"].pop(1))
    def reorder(value):
        value["results"][1], value["results"][2] = value["results"][2], value["results"][1]
    report_mutant("reorder-numerical-session", reorder)
    report_mutant("boolean-frame-counter", lambda value: value["results"][1]["finish"].update(frames=True))
    changed = copy.deepcopy(reference)
    changed["rows"][0]["spec"]["name"] += "-changed"
    reject("alter-fixed-reference-case", lambda: lib.model(report, changed, cases, case_sha))
    changed = copy.deepcopy(reference)
    changed["rows"][0]["result"]["logical"]["bytes"] += 4
    reject("alter-reference-logical-extent", lambda: lib.model(report, changed, cases, case_sha))

    build = Path(json.loads(inputs.bind(repository / "tools/current_runtime/successor_admission/actual-profile.json"))["build_directory"])
    print(json.dumps(dict(stage="complete-original347-physical-reader", state="starting")), flush=True)
    counts = q.qualify(report, repository, build, report["actual_build_sha256"], capture, inputs)
    need(counts == json.loads(inputs.bind(capture / "physical-qualification.json")),
         "fresh complete original physical reader equals the retained physical result")
    expected, admitted = lib.admit(report, reference, counts, repository, capture, inputs.bind)
    need(admitted == positive and all(counts[key] == value for key,value in expected.items()),
         "production census call after the complete original physical replay")
    print(json.dumps(dict(stage="complete-original347-physical-reader", state="completed", frames=counts["frames"])), flush=True)
    fixed = q.reference(repository, Path(report["reference_directory"]),
                        Path(report["reference_process_directory"]), inputs)
    wire = q.load_wire(repository, inputs.bind)
    native = sys.modules["spatial_forward.native"]
    transport = sys.modules["half_logical.native"]

    def replay(saved, bind):
        directory = capture / saved["name"]
        session = native.Replay(build / "heptatorch", wire, directory, bind)
        observer = native.Observer(session, wire, fixed)
        result = native.allocation(observer, fixed["report"]["rows"][saved["result"]["index"]])
        finish = session.finish()
        need(result == saved["result"] and finish == saved["finish"] and observer.checks == saved["checks"],
             "every unchanged resource predicate, request, Owner and counter")
        return dict(name=saved["name"], result=result, finish=finish, checks=observer.checks)

    resource_positive = [replay(saved, inputs.bind) for saved in report["results"][344:]]
    selected = report["results"][344]
    directory = capture / selected["name"]
    requests_path = directory / "raw/requests.frames.bin"
    responses_path = directory / "raw/responses.frames.bin"
    response_raw = inputs.bind(responses_path)
    responses = transport.split_frames(response_raw, b"HTOWNS01")
    failure_indices = [i for i, value in enumerate(responses) if wire.parse(value)[0] == 3]
    need(len(failure_indices) == 1, "one actual framed native allocation refusal")
    failure = failure_indices[0]
    need(failure + 2 < len(responses) and wire.parse(responses[failure+2])[0] == 0,
         "original generator check then actual successful identical retry")

    def pack_frames(frames, magic):
        return b"".join(struct.pack("<8sQ", magic, len(frame)) + frame for frame in frames)

    def trace_mutant(name, path, mutate, extra=()):
        state = {"hits": 0}
        def bind(requested, expected=None):
            data = inputs.bind(requested, expected)
            if Path(requested) == path:
                state["hits"] += 1
                changed = mutate(data)
                need(changed != data, "negative control changes the actual requested raw bytes")
                state["before_sha256"] = sha(data)
                state["after_sha256"] = sha(changed)
                return changed
            return data
        before = len(rows)
        reject(name, lambda: replay(selected, bind), extra=extra)
        need(state["hits"] > 0 and len(rows) == before + 1, "actual mutant reached the frozen physical reader")
        rows[-1]["mutated_input"] = str(path)
        rows[-1]["mutation"] = state

    def frame_change(raw, magic, mode):
        frames = transport.split_frames(raw, magic)
        if mode == "remove":
            frames.pop()
        else:
            frames.append(frames[-1])
        return pack_frames(frames, magic)

    for label, path, magic in (("request", requests_path, b"HTOWNR01"), ("response", responses_path, b"HTOWNS01")):
        for mode in ("remove", "append"):
            trace_mutant(label + "-frame-" + mode, path, lambda raw,magic=magic,mode=mode: frame_change(raw, magic, mode))
    trace_mutant("request-byte-change", requests_path, lambda raw: raw[:-1] + bytes([raw[-1] ^ 1]))
    trace_mutant("truncated-response-header", responses_path, lambda raw: raw[:-1])

    def json_change(raw, change):
        value = json.loads(raw)
        change(value)
        return encoded(value)

    owners = directory / "owners.json"
    trace_mutant("omit-complete-owner-snapshot", owners, lambda raw: json_change(raw, lambda value: value.pop()))
    trace_mutant("append-complete-owner-snapshot", owners, lambda raw: json_change(raw, lambda value: value.append(copy.deepcopy(value[-1]))))
    for delta in (-1, 1):
        trace_mutant("owner-frame-boundary-" + str(delta), owners,
            lambda raw,delta=delta: json_change(raw, lambda value: value[0].update(frame=value[0]["frame"] + delta)))
    def rollback_pointer(value):
        matches = [row for row in value if row["frame"] == failure + 1]
        need(len(matches) == 1, "one actual complete Owner snapshot after the real refusal")
        matches[0]["pointer"] += 1
    trace_mutant("failed-request-owner-pointer-rollback", owners, lambda raw: json_change(raw, rollback_pointer))
    resource = directory / "resource.json"
    trace_mutant("false-actual-resource-limit", resource,
        lambda raw: json_change(raw, lambda value: value["applied_limit"].__setitem__(0, value["applied_limit"][0] + 4096)))
    trace_mutant("false-restored-resource-limit", resource,
        lambda raw: json_change(raw, lambda value: value["restored_limit"].__setitem__(0, value["restored_limit"][0] + 1)))
    trace_mutant("false-resource-process-identity", resource,
        lambda raw: json_change(raw, lambda value: value.update(pid=value["pid"] + 1)))
    trace_mutant("missing-normal-stdout-eof", directory / "finish.json",
        lambda raw: json_change(raw, lambda value: value.update(stdout_EOF=False)))

    status_offsets = []
    for offset in (8, 16, 24):
        if struct.unpack_from("<Q", responses[failure], offset)[0] == 3:
            trial = bytearray(responses[failure])
            struct.pack_into("<Q", trial, offset, 0)
            try:
                if wire.parse(bytes(trial))[0] == 0:
                    status_offsets.append(offset)
            except (ValueError, AssertionError, struct.error):
                pass
    need(len(status_offsets) == 1, "actual framed protocol status word independently located")
    status_offset = status_offsets[0]
    def change_status(raw, index, status):
        values = transport.split_frames(raw, b"HTOWNS01")
        changed = bytearray(values[index])
        struct.pack_into("<Q", changed, status_offset, status)
        values[index] = bytes(changed)
        return pack_frames(values, b"HTOWNS01")
    # A forged success with zero records must also fail closed when the frozen
    # allocation observer tries to consume its required successful result.
    trace_mutant("erase-actual-status3-refusal", responses_path,
        lambda raw: change_status(raw, failure, 0), extra=(IndexError,))
    trace_mutant("erase-successful-recovery", responses_path, lambda raw: change_status(raw, failure+2, 3))
    inputs.finish()
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no numerical reference execution in pure physical controls")
    result = dict(schema="heptatorch.successor.spatial-census-physical-controls.v1",
        status="PASS_COMPLETE_SPATIAL_CENSUS_AND_RAW_CONTROLS", controls=len(rows), rejected=len(rows),
        native_report_sha256=expected_report, cases=344, native_sessions=347,
        full_original_raw_physical_replay=True, original_reference_custody_replayed=True,
        original_physical_counts=counts, complete_protocol_census=admitted,
        original_resource_replays=resource_positive, rows=rows, inputs=inputs.records,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original_numerical_values_or_tolerances_changed=False, resource_attempt_count_fixed=False,
        original35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
    with (output / "report.json").open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps(dict(status=result["status"], controls=len(rows), rejected=len(rows),
                         report_sha256=sha((output / "report.json").read_bytes()))), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.repository, args.capture, args.expected_report_sha256, args.output)


if __name__ == "__main__":
    main()
