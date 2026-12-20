#!/usr/bin/env python3
"""Independently parse every public Tensor frame, result and lifetime receipt."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import struct
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_tensor_pure_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def frames(raw, magic, c):
    result, at = [], 0
    while at < len(raw):
        c.need(at + 16 <= len(raw), "whole outer native frame header")
        actual, size = struct.unpack_from("<8sQ", raw, at)
        c.need(actual == magic and 32 <= size <= 1048576 and at + 16 + size <= len(raw),
               "original outer frame magic and one MiB bound")
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    c.need(at == len(raw), "complete outer stream EOF")
    return result


def response(raw, c):
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    c.need(magic == b"HTORSP03" and version == 3, "original tensor response")
    if status:
        c.need(count == 0 and len(raw) == 32, "whole refusal publishes no records")
        return status, []
    at, rows = 32, []
    for unused in range(count):
        c.need(at + 32 <= len(raw), "complete inner result header")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        c.need(error == 0 and at + size <= len(raw), "whole successful result")
        rows.append(dict(opcode=opcode, value=value, payload=raw[at:at + size]))
        at += size
    c.need(at == len(raw), "complete inner response EOF")
    return 0, rows


def number(shape):
    value = 1
    for dim in shape:
        value *= dim
    return value


def f32(raw):
    return struct.unpack("<" + "f" * (len(raw) // 4), raw)


def bits(values):
    return struct.pack("<" + "f" * len(values), *values)


def request(raw, c):
    magic, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    c.need(magic == b"HTORCH03" and size == len(raw) and reserved == 0
           and count in (0, 1) and len(raw) >= 32 + count * 64,
           "exact source-owned zero-or-one command frame")
    if not count:
        c.need(len(raw) == 32, "complete initialization frame")
        return None
    return struct.unpack_from("<8Q", raw, 32)


def read_request_journal(root, runtime, c):
    raw, raw_fact = c.whole(root / "request-events.jsonl")
    proof_raw, proof_fact = c.whole(root / "request-events-readback.json")
    state_raw, state_fact = c.whole(root / "runtime-state.json")
    admission_raw, admission_fact = c.whole(root / "admission.json")
    proof, state, admission = c.decode(proof_raw), c.decode(state_raw), c.decode(admission_raw)
    digest = hashlib.sha256()
    events, pending, sequence, starts, finishes = [], None, 0, 0, 0
    for line in raw.splitlines(keepends=True):
        c.need(len(line) <= 1048576 and line.endswith(b"\n"), "whole bounded request-log record")
        value = c.decode(line)
        c.need(set(value) == {"schema", "sequence", "previous_sha256", "phase", "event"}
               and value["schema"] == "heptatorch.public.tensor-request-log.v1"
               and type(value["sequence"]) is int and value["sequence"] == sequence
               and value["previous_sha256"] == digest.hexdigest(),
               "complete independent request-log prefix and record order")
        event = value["event"]
        c.need(type(event) is dict and type(event.get("ordinal")) is int
               and type(event.get("opcodes")) is list
               and all(type(op) is int and 0 <= op <= 65535 for op in event["opcodes"]),
               "complete typed original request-log event")
        if value["phase"] == "start":
            c.need(pending is None and event == dict(
                ordinal=starts, opcodes=event["opcodes"], status="STARTED"),
                "one original request start in exact ordinal order")
            events.append(event)
            pending = event
            starts += 1
        else:
            c.need(value["phase"] == "finish" and pending is not None
                   and event["ordinal"] == pending["ordinal"]
                   and event["opcodes"] == pending["opcodes"]
                   and event["status"] in ("SUCCESS", "NATIVE_REFUSAL", "TRANSPORT_OR_PROTOCOL_FAILURE"),
                   "complete original terminal event for the open request")
            events[-1] = event
            pending = None
            finishes += 1
        digest.update(line)
        sequence += 1
    c.need(pending is None and events == runtime["complete_request_events"]
           and starts == finishes == runtime["native_frames"]
           and sequence == 2 * starts, "every original final request field equals the complete append log")
    expected = dict(schema="heptatorch.public.tensor-request-log.v1",
        identity=c.identity(raw), physical=raw_fact["physical"],
        records=sequence, started=starts, finished=finishes, open_ordinal=None,
        all_complete_records_read=True, expected_identity_checked=True)
    c.need(proof == expected, "complete producer readback equals independent bytes and physical records")
    c.need(state["schema"] == "heptatorch.public.tensor-runtime-live-state.v1"
           and state["status"] == runtime["status"] and state["closed"] is True
           and state["broken_transport"] is False and state["errors"] == []
           and state["terminal_checkpoint_requested"] is True
           and state["child_pid"] == runtime["child_pid"]
           and state["native_frames"] == runtime["native_frames"]
           and state["native_exit_code"] == runtime["native_exit_code"]
           and state["pending_release_count"] == 0 and state["tracked_public_handle_count"] == 0,
           "complete live-state terminal checkpoint agrees with the original final runtime")
    c.need(state["journal"] == dict(schema="heptatorch.public.tensor-request-log.v1",
        path=str(root / "request-events.jsonl"), identity=c.identity(raw), records=sequence,
        started=starts, finished=finishes, open_ordinal=None, failed=False, closed=True),
        "whole committed final writer identity and all counters")
    c.need(state["immutable_admission"] == c.identity(admission_raw)
           and admission == dict(schema="heptatorch.public.tensor-runtime-admission.v1",
                complete_original_build_readback=runtime["complete_original_build_readback"],
                complete_source_and_image_inputs=runtime["complete_source_and_image_inputs"]),
           "one complete immutable admission agrees with the original final full fields")
    files = [raw_fact, proof_fact, state_fact, admission_fact]
    for fact in files:
        c.need(c.whole(fact["path"], fact["identity"])[1] == fact,
               "complete request-journal evidence unchanged after independent replay")
    return expected, files


def read_session(row, c, contract, build_proof):
    root = Path(row["journal"])
    runtime_raw, runtime_file = c.whole(root / "runtime.json")
    runtime = c.decode(runtime_raw)
    journal_proof, journal_files = read_request_journal(root, runtime, c)
    c.need(runtime["schema"] == "heptatorch.public.tensor-autograd-runtime.v1"
           and runtime["status"] == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
           and runtime["child_pid"] == row["pid"] and runtime["side"] == row["side"]
           and runtime["native_exit_code"] == row["native_exit_code"] == 0
           and runtime["source"] == contract["source"] and runtime["native"] == contract["native"]
           and runtime["native_variant"] == contract["native_variant"] == "main3908-exp"
           and runtime["original_HIA_source_unchanged"] is False
           and runtime["original_Owner_source_unchanged"] is True
           and runtime["old_image_qualification_transferred"] is False
           and c.canonical(runtime["complete_original_build_readback"]) == c.canonical(build_proof)
           and runtime["closed"] is True and runtime["broken_transport"] is False
           and runtime["pending_release_count"] == 0 and runtime["tracked_public_handles"] == []
           and runtime["errors"] == [] and runtime["numerical_kernels_in_HIA"] is True
           and runtime["Python_numerical_kernels"] is False
           and runtime["original_session_source_unchanged"] is True
           and runtime["original_input_and_response_body_bytes"] == 1048576
           and runtime["original_read_deadline_seconds"] == 120
           and runtime["original_close_deadline_seconds"] == 5
           and runtime["explicit_Owner_close_probe_executed"] is False
           and runtime["full_frontend_qualified"] is False,
           "actual original persistent session and honest closure boundary")
    for fact in runtime["complete_source_and_image_inputs"]:
        c.need(c.whole(fact["path"], fact["identity"])[1] == fact, "all complete runtime inputs and modes still exact")
    transport_raw, transport_file = c.whole(root / "session/transport.json")
    transport = c.decode(transport_raw)
    request_raw, request_file = c.whole(root / "session/requests.frames.bin")
    response_raw, response_file = c.whole(root / "session/responses.frames.bin")
    requests, responses = frames(request_raw, b"HTOWNR01", c), frames(response_raw, b"HTOWNS01", c)
    c.need(len(requests) == len(responses) == runtime["native_frames"] == row["native_frames"]
           == transport["frames"] == len(runtime["complete_request_events"])
           and transport["pid"] == row["pid"] and transport["exit_code"] == 0
           and transport["executable_sha256"] == contract["native"]["sha256"]
           and transport["responses_before_stdin_eof"] is True
           and len(transport["rows"]) == len(requests), "every real persistent frame and native EOF receipt")
    active, history, log = {}, {}, []
    released, refuses, observations = [], [], []
    for ordinal, (req, res, event, delivered) in enumerate(zip(
            requests, responses, runtime["complete_request_events"], transport["rows"]), 1):
        words = request(req, c)
        status, records = response(res, c)
        opcodes = [] if words is None else [words[0]]
        c.need(event["ordinal"] == ordinal - 1 and event["native_frame"] == ordinal
               and event["opcodes"] == opcodes and event["native_status"] == status
               and event["response"] == c.identity(res) and event["response_records"] == len(records)
               and event["status"] == ("NATIVE_REFUSAL" if status else "SUCCESS")
               and delivered == dict(frame=ordinal, pid=row["pid"], response_bytes=len(res), stdin_open=True),
               "full public event and native transport receipt agree")
        entry = dict(frame=ordinal, opcode=None if words is None else words[0],
                     status=status, request=c.identity(req), response=c.identity(res))
        log.append(entry)
        if words is None:
            c.need(ordinal == 1 and status == 0 and records == [], "one actual empty initialization")
            continue
        opcode = words[0]
        c.need(opcode in (1, 2, 13, 39, 41), "only the finite original public ABI")
        if status:
            c.need(opcode == 2 and status == 2 and words[1] == 1
                   and words[2] in active and words[3] in active
                   and active[words[2]]["shape"] == [2] and active[words[3]]["shape"] == [3]
                   and words[4:] == (0, 0, 0, 0) and len(req) == 96,
                   "exact original incompatible-shape native refusal")
            refuses.append(entry)
            continue
        c.need(len(records) == 1 and records[0]["opcode"] == opcode, "one exact original response record")
        record = records[0]
        if opcode in (1, 2):
            handle = record["value"]
            c.need(record["payload"] == b"" and 0 < handle < 1 << 64 and handle >> 32
                   and (handle >> 24) & 255 == 1 and handle & 0xffffff and handle not in history,
                   "unique actual generated public Tensor token")
            if opcode == 1:
                rank, requires = words[1:3]
                c.need(rank <= 4 and requires == 0 and words[3 + rank:7] == (0,) * (4 - rank)
                       and words[7] == 96, "full unchanged public1 header and payload location")
                shape = list(words[3:3 + rank])
                data = req[96:]
                c.need(len(data) == 4 * number(shape), "entire input binary32 payload")
                value = dict(shape=shape, data=data, created_frame=ordinal, origin="public1")
            else:
                c.need(words[1] == 1 and words[2] in active and words[3] in active
                       and words[4:] == (0, 0, 0, 0) and len(req) == 96, "exact original public2 add")
                left, right = active[words[2]], active[words[3]]
                c.need(left["shape"] == right["shape"], "finite same-shape add oracle")
                # Independent readback oracle only. Every actual result came
                # from HIA; the production API has no arithmetic kernel.
                data = bits([a + b for a, b in zip(f32(left["data"]), f32(right["data"]))])
                value = dict(shape=left["shape"], data=data, created_frame=ordinal,
                             origin="public2", operands=list(words[2:4]))
            active[handle] = value
            history[handle] = value
            entry["new_handle"] = handle
        elif opcode == 13:
            c.need(words[1] in active and words[2:] == (0,) * 6
                   and len(req) == 96 and record["value"] == words[1], "exact native public13 mode0")
            value = active[words[1]]
            payload = record["payload"]
            c.need(len(payload) == 128, "whole public13 16-word response")
            fields = struct.unpack("<16Q", payload)
            rank = len(value["shape"])
            c.need(fields[:3] == (rank, number(value["shape"]), 0)
                   and list(fields[3:3 + rank]) == value["shape"]
                   and fields[11] >> 32 and fields[12] >> 32
                   and (fields[11] >> 24) & 255 == 2 and (fields[12] >> 24) & 255 == 3
                   and fields[14] % 4 == fields[15] % 4 == 0
                   and fields[15] // 4 >= number(value["shape"]),
                   "complete native shape/F32-domain/Storage/Version metadata")
            observations.append(dict(frame=ordinal, handle=words[1], kind="query", words=list(fields)))
        elif opcode == 39:
            c.need(words[1] in active and words[4:] == (0, 0, 0, 0) and len(req) == 96,
                   "exact native logical read request")
            value, start, amount = active[words[1]], words[2], words[3]
            c.need(start + amount <= number(value["shape"]) and amount <= 131072
                   and record["value"] == amount
                   and record["payload"] == value["data"][4 * start:4 * (start + amount)],
                   "every independently recomputed native result bit, with full read range")
            observations.append(dict(frame=ordinal, handle=words[1], kind="read", start=start,
                                     count=amount, data_identity=c.identity(record["payload"])))
        else:
            c.need(words[1] in active and words[2:] == (0,) * 6 and len(req) == 96
                   and record["value"] == 1 and record["payload"] == b"",
                   "exactly one native public41 release for a still-owned token")
            active.pop(words[1])
            released.append(words[1])
            entry["released_handle"] = words[1]
    c.need(not active and len(released) == len(history) and set(released) == set(history),
           "every actual created public handle has one complete native release")
    lifetime_raw, lifetime_file = c.whole(root / "dtype/native-close.json")
    lifetime = c.decode(lifetime_raw)
    object_raw, object_file = c.whole(root / "dtype/object-calls.raw")
    argument_raw, argument_file = c.whole(root / "dtype/native-calls.raw")
    c.need(lifetime["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE"
           and lifetime["actual_dlopen_calls"] == lifetime["actual_dlclose_calls"] == 1
           and lifetime["actual_object_native_calls"] * 56 == len(object_raw)
           and lifetime["actual_native_calls"] == 0 and argument_raw == b"",
           "complete original metadata-only dtype calls and real native handle closure")
    counts = [0, 0]
    for index in range(len(object_raw) // 56):
        case, call, domain, operation, dtype, item, result = struct.unpack_from("<7Q", object_raw, 56 * index)
        c.need(call == index and domain in (0, 1), "complete original native dtype callback sequence")
        counts[domain] += 1
    c.need(lifetime["object_by_export"] == dict(
        heptatorch_dtype_property=counts[0], heptatorch_dtype_object=counts[1]),
        "original per-export native callback counts")
    facts = [runtime_file, transport_file, request_file, response_file, lifetime_file, object_file, argument_file] + journal_files
    return dict(pid=row["pid"], label=row["label"], side=row["side"], frames=len(log),
        complete_frames=log, complete_native_queries_and_reads=observations,
        complete_created_handles=[dict(handle=handle, shape=value["shape"],
            expected_binary32=c.identity(value["data"]), created_frame=value["created_frame"],
            origin=value["origin"]) for handle, value in history.items()],
        complete_native_refusals=refuses, complete_released_handles=released,
        complete_input_files=facts, complete_request_journal=journal_proof,
        native_exit_code=0, public_handles_remaining=0,
        explicit_Owner_close_probe_executed=False), history


def review_observation(contract, installed, directory, side):
    c = helper()
    directory = Path(directory).resolve(strict=True)
    raw, report_file = c.whole(directory / "report.json")
    report = c.decode(raw)
    fixture_raw, fixture_file = c.whole(HERE / "baseline-fixtures.json",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json"])
    fixture = c.decode(fixture_raw)
    c.need(report["schema"] == "heptatorch.public.tensor-actual-observation.v1"
           and report["status"] == "PASS_FINITE_PUBLIC_TENSOR_NATIVE_PROCESS_AND_OWNER_LIFETIME"
           and report["side"] == side and report["output"] == str(directory)
           and report["package_root"] == installed["package_root"]
           and report["fixture"] == fixture_file
           and report["Python_numerical_kernels"] is False and report["Torch_imported"] is False
           and report["source_or_image_modified"] is False and report["full_frontend_qualified"] is False,
           "complete finite actual public API observation")
    cli = c.module(Path(installed["package_root"]) / "heptatorch/_tensor_sources/runtime_cli/current.py",
        "public_tensor_current_cli_pure", contract["installed_package"]["heptatorch/_tensor_sources/runtime_cli/current.py"])
    profile = cli.catalog()["profiles"]["main3908-exp"]
    c.need(profile["source"] == contract["source"] and profile["native"] == contract["native"],
           "the complete unchanged native source-owned catalogue")
    proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"]),
        repository=Path(installed["package_root"]) / "heptatorch/_tensor_sources"))
    c.need([row["label"] for row in report["sessions"]] == ["primary", "secondary", "returned"]
           and len(set(row["pid"] for row in report["sessions"])) == 3
           and [row["side"] for row in report["sessions"]] == [side, "b" if side == "a" else "a", side],
           "exact three real native sessions and opposite-image isolation check")
    sessions, all_history, by_pid = [], {}, {}
    for row in report["sessions"]:
        session, history = read_session(row, c, contract, proof)
        sessions.append(session)
        all_history[row["pid"]] = history
        by_pid[row["pid"]] = session
        c.need(row["complete_native_dtype_close"] == session["complete_input_files"][4],
               "whole original lifetime identity is preserved in producer")
    wanted_cases = fixture["cases"]
    c.need([row["name"] for row in report["cases"]] == [row["name"] for row in wanted_cases],
           "all original finite math fixtures in fixed order")
    capture_expected = {}
    for case, observed in zip(wanted_cases, report["cases"]):
        n = number(case["shape"])
        data = {role: [case["repeat"][role]] * n if "repeat" in case else case[role]
                for role in ("left", "right", "expected")}
        for role, suffix, wanted in (("left", "left", data["left"]), ("right", "right", data["right"]),
                                     ("result", "add", data["expected"])):
            handle = observed[role]
            actual = all_history[observed["native_pid"]][handle]
            c.need(actual["shape"] == case["shape"] and actual["data"] == bits(wanted),
                   "complete fixture/native request/result identity: " + case["name"] + ":" + role)
            c.need(actual["origin"] == ("public2" if role == "result" else "public1"),
                   "public production source of each finite fixture tensor")
            if role == "result":
                c.need(actual["operands"] == [observed["left"], observed["right"]], "the exact native add operands")
            capture_expected[case["name"] + "-" + suffix] = (case["shape"], bits(wanted), case["strides"])
    additional = [
        ("left-after-native-refusal", fixture["refusal"]["left"]["shape"], fixture["refusal"]["left"]["values"]),
        ("right-after-native-refusal", fixture["refusal"]["right"]["shape"], fixture["refusal"]["right"]["values"]),
        ("outer-context-restored", [1], [8]),
        ("returned-leaf", [2], fixture["lifetime"]["returns_across_function"]),
        ("returned-add", [2], fixture["lifetime"]["returns_add_expected"])]
    for name, shape, data in additional:
        capture_expected[name] = (shape, bits(data), [1])
    c.need([row["label"] for row in report["captures"]] == list(capture_expected),
           "every complete user-visible observation is present exactly once")
    for capture in report["captures"]:
        shape, expected, strides = capture_expected[capture["label"]]
        native = all_history[capture["pid"]][capture["handle"]]
        raw, fact = c.whole(capture["complete_values"]["path"], c.identity(expected))
        c.need(fact == capture["complete_values"] and raw == expected == native["data"]
               and capture["shape"] == shape and capture["numel"] == number(shape)
               and capture["dtype_is_original_native_float32"] is True and capture["requires_grad"] is False,
               "whole ordinary Python observation equals the actual native frames and independent finite oracle")
        if strides is not None:
            c.need(capture["strides"] == strides, "complete fixture stride comparison")
        queries = [row for row in by_pid[capture["pid"]]["complete_native_queries_and_reads"]
                   if row["kind"] == "query" and row["handle"] == capture["handle"]
                   and capture["first_frame"] <= row["frame"] <= capture["last_frame"]]
        c.need(queries and all(row["words"][7:7 + len(shape)] == capture["strides"] for row in queries),
               "every returned stride is read from the actual full native query")
    primary = sessions[0]
    c.need(len(primary["complete_native_refusals"]) == 1
           and not sessions[1]["complete_native_refusals"] and not sessions[2]["complete_native_refusals"],
           "one real native refusal; host checks never fabricate native status")
    rollback = report["rollback"]
    before, before_fact = c.whole(rollback["before_file"]["path"])
    after, after_fact = c.whole(rollback["after_file"]["path"])
    c.need(before == after and before_fact == rollback["before_file"] and after_fact == rollback["after_file"]
           and rollback["before"] == rollback["after"] and rollback["before"]["length"] == len(before)
           and rollback["before"]["live"] == 1 and rollback["complete_Owner_equal"] is True
           and rollback["error"]["status"] == 2 and rollback["error"]["opcodes"] == [2]
           and rollback["frame"] == primary["complete_native_refusals"][0]["frame"],
           "whole committed Owner rollback agrees with the actual refused frame")
    queued = report["queued_gc"]
    c.need(queued["frame_after"] == queued["frame_before"] + 1
           and primary["complete_frames"][queued["frame_after"] - 1].get("released_handle") == queued["handle"]
           and queued["finalizer_sent_no_frame"] is True and queued["collect_sent_one_public41"] is True,
           "GC release was queued and then applied once at a normal frame boundary")
    c.need(sorted(row["name"] for row in report["host_rejections"]) == sorted(fixture["host_rejections"])
           and all(row["native_frames_before"] == row["native_frames_after"] for row in report["host_rejections"])
           and report["lifetime"] == dict(Tensor_retained_Runtime_across_return=True,
                other_Tensor_kept_original_Owner=True, last_Tensor_allowed_native_EOF=True,
                native_dtype_survived_Runtime=True, final_native_dtype_context_collected=True),
           "full finite host/lifetime behavior and no replacement numerical runtime")
    return dict(status="PASS_FINITE_PUBLIC_TENSOR_COMPLETE_NATIVE_FRAME_READBACK",
        side=side, original_observation=report_file, fixture=fixture_file, complete_original_build_readback=proof,
        complete_sessions=sessions, complete_public_captures=report["captures"],
        complete_Owner_rollback=rollback, complete_host_rejections=report["host_rejections"],
        complete_lifetime=report["lifetime"], actual_math_cases=len(wanted_cases),
        actual_created_public_handles=sum(len(row["complete_created_handles"]) for row in sessions),
        actual_native_sessions=3, actual_native_refusals=1,
        native_executed=False, Torch_executed=False, Python_production_numerical_kernels=False,
        full_frontend_qualified=False, global_coverage_counts_changed=False)


def process_receipt(record, c, contract):
    process = Path(record["process_directory"])
    raw, fact = c.whole(process / "owner.json")
    native = c.decode(raw)
    c.need(native["schema"] == "hepta.hia.selfhost-process-owner.v1"
           and native["status"] == "OWNED_PROCESS_COMPLETED" and native["returncode"] == 0
           and native["qualification_seconds"] == 180 and native["cleanup_seconds"] == 3
           and native["subreaper_enabled"] is True and native["qualification_started"] is True
           and native["exit_observed_before_deadline"] is True and native["timed_out"] is False
           and native["interrupted_signals"] == [] and native["event_overflow"] is False
           and native["cleanup"]["complete"] is True and native["cleanup"]["observed_echild"] is True
           and native["cleanup"]["leader_reaped"] is True and native["cleanup"]["errors"] == []
           and native["cleanup"]["remaining_direct_children"] == []
           and native["implementation_sha256"] == contract["process_owner"]["sha256"],
           "the unchanged supervisor observed exit and actual final ECHILD")
    request_raw, request_file = c.whole(process / "owner.json.request.json")
    request = c.decode(request_raw)
    c.need(c.identity(request_raw)["sha256"] == native["request_sha256"]
           and request["command"] == record["actual_argv"]
           and request["cwd"] == record["actual_cwd"]
           and request["env"] == contract["environment"]
           and request["qualification_seconds"] == 180 and request["cleanup_seconds"] == 3,
           "complete real command/environment/deadline request")
    expected = dict(native, supervisor_returncode=0, receipt_sha256=c.identity(raw)["sha256"])
    c.need(record["actual"] == expected, "all original supervisor receipt fields unchanged")
    stdout, stdout_file = c.whole(process / "stdout.raw")
    stderr, stderr_file = c.whole(process / "stderr.raw")
    c.need(stderr == b"" and record["stdout"] == stdout_file and record["stderr"] == stderr_file,
           "whole stdout/stderr and EOF proven by the original process owner")
    return dict(complete_original_owner=expected, request=request_file, receipt=fact,
                stdout=stdout_file, stderr=stderr_file)


def read(args):
    c = helper()
    contract, installed, observed = c.installation(args.installation)
    report_raw, report_file = c.whole(args.application / "report.json")
    report = c.decode(report_raw)
    c.need(report["status"] == "PASS_FINITE_PUBLIC_TENSOR_BOTH_COLD_APPLICATIONS"
           and report["expected_owned_processes"] == report["actual_owned_processes_started"] == 2
           and [row["side"] for row in report["records"]] == ["a", "b"]
           and report["installation"] == str(args.installation.resolve())
           and report["source"] == contract["source"] and report["native"] == contract["native"],
           "whole current two-cold application producer")
    complete = []
    for index, record in enumerate(report["records"]):
        expected_output = args.application.resolve() / record["side"] / "actual"
        expected_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "baseline_observe.py"),
            "--installation", str(args.installation.resolve()), "--build", report["build"],
            "--side", record["side"], "--output", str(expected_output)]
        c.need(record["actual_argv"] == expected_argv and record["output"] == str(expected_output)
               and record["actual_cwd"] == installed["package_root"],
               "exact source-owned observer command and all real directories")
        owned = process_receipt(record, c, contract)
        result = review_observation(contract, installed, record["output"], record["side"])
        c.need(c.canonical(result) == c.canonical(report["complete_readback"][index]), "entire independent observation re-read agrees")
        complete.append(dict(process=owned, full_native_readback=result))
    c.recheck(observed)
    result = dict(schema="heptatorch.public.tensor-two-cold-readback.v1",
        status="PASS_FINITE_PUBLIC_TENSOR_MAIN3908_SOURCE_OWNED_API",
        complete_original_producer=report_file, complete_two_cold_readback=complete,
        native_sessions=6, actual_complete_math_cases=16, actual_native_refusals=2,
        actual_owned_observer_processes=2, full_frontend_qualified=False,
        native_executed=False, Torch_executed=False, canonical_default_changed=False,
        global_coverage_counts_changed=False, original_dtype_gate_unchanged=True)
    c.dump(args.output, result)
    print(result["status"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("installation", "application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        return read(args)
    except BaseException:
        helper().dump(args.output, dict(status="FAIL_PUBLIC_TENSOR_COMPLETE_READBACK",
            traceback=traceback.format_exc(), native_executed=False, full_frontend_qualified=False))
        raise


if __name__ == "__main__":
    main()
