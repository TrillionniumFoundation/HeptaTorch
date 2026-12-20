#!/usr/bin/env python3
"""Read all actual native autograd frames against immutable public fixtures."""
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


def expected_binary(expected):
    numeric = struct.pack("<" + "f" * len(expected["values"]), *expected["values"])
    if "values_binary32_hex" not in expected:
        return numeric
    encoded = expected["values_binary32_hex"]
    if type(encoded) is not str:
        raise ValueError("expected binary32 hex must be a string")
    explicit = bytes.fromhex(encoded)
    if explicit.hex() != encoded or len(explicit) != len(numeric):
        raise ValueError("expected binary32 hex must be canonical and complete")
    for offset in range(0, len(numeric), 4):
        numeric_word, = struct.unpack_from("<I", numeric, offset)
        explicit_word, = struct.unpack_from("<I", explicit, offset)
        if numeric_word != explicit_word and (
                numeric_word & 0x7fffffff or explicit_word & 0x7fffffff):
            raise ValueError("explicit expected bits may only specify the sign of zero")
    return explicit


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


def load_session(row, c, contract, build_proof):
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
           "actual original persistent session and complete native closure boundary")
    for fact in runtime["complete_source_and_image_inputs"]:
        c.need(c.whole(fact["path"], fact["identity"])[1] == fact, "every whole runtime source/image/physical input")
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
           and len(transport["rows"]) == len(requests), "every complete real frame and native EOF receipt")
    active, history, released, refusals, log, decoded = {}, {}, [], [], [], []
    acquire_balances = []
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
               "full source journal agrees with actual original byte streams")
        item = dict(frame=ordinal, opcode=None if words is None else words[0], status=status,
                    words=None if words is None else list(words), request=c.identity(req), response=c.identity(res))
        log.append(item)
        decoded.append(dict(frame=ordinal, words=words, status=status, request=req, records=records, proof=item))
        if words is None:
            c.need(ordinal == 1 and status == 0 and records == [], "one original empty initialization")
            continue
        opcode = words[0]
        c.need(opcode in (1, 2, 3, 4, 13, 32, 39, 41, 53, 54, 57, 91, 92, 93), "closed source-owned autograd ABI")
        if opcode != 1:
            c.need(len(req) == 96, "complete fixed command without a hidden payload")
        if opcode == 1:
            rank, requires = words[1:3]
            c.need(rank <= 4 and requires in (0, 1) and words[3 + rank:7] == (0,) * (4 - rank)
                   and words[7] == 96 and len(req) == 96 + 4 * number(words[3:3 + rank]),
                   "whole original F32 constructor rank/flag/shape/payload")
        elif opcode == 2:
            c.need(words[1] in (1, 2, 3, 4) and words[2] in active and words[3] in active
                   and words[4:] == (0,) * 4, "actual source-bound add or mul operands")
        elif opcode == 3:
            c.need(words[1] in (5, 6, 11, 12, 16, 26) and words[2] in active and words[3:] == (0,) * 5,
                   "the exact native F32 ReLU, neg or abs command")
        elif opcode == 4:
            c.need(words[1] == 7 and words[2] in active and words[3:] == (0,) * 5,
                   "original all-element sum command")
        elif opcode == 13:
            c.need(words[1] in active and words[2:] == (0,) * 6, "entire original low-rank query command")
        elif opcode == 32:
            c.need(words[1] in active and words[2] in active and words[3:] == (0,) * 5,
                   "complete original native32 operands and reserved words")
        elif opcode == 39:
            c.need(words[1] in active and words[4:] == (0,) * 4 and words[3] <= 131072,
                   "entire native logical read command")
        elif opcode in (41, 91):
            c.need(words[1] in active and words[2:] == (0,) * 6, "original release or gradient-publication target")
        elif opcode in (53, 54):
            c.need(words[1:] == (0,) * 7, "original complete audit/statistics command")
        elif opcode == 57:
            c.need(words[1] in active and (words[2] == 0 or words[2] in active)
                   and words[3] in (0, 1) and words[4:] == (0,) * 4, "original root/seed/retain command")
        elif opcode in (92, 93):
            c.need(words[1] in active and words[2:] == (0,) * 6, "original binding-clear or retain-hook command")
        if status:
            c.need((opcode == 57 and status in (2, 5, 10))
                   or (opcode == 2 and words[1] in (2, 3, 4) and status == 2),
                   "only the original backward refusals or the fixed mul shape refusal")
            refusals.append(item)
            continue
        c.need(len(records) == 1 and records[0]["opcode"] == opcode, "one full original native result")
        record = records[0]
        item["result"] = dict(value=record["value"], payload=c.identity(record["payload"]))
        if opcode in (1, 2, 3, 4, 32, 91):
            handle = record["value"]
            c.need(record["payload"] == b"", "native handle result has no payload")
            if opcode == 91 and handle == 0:
                item["gradient_is_none"] = True
                continue
            c.need(0 < handle < 1 << 64 and handle >> 32
                   and (handle >> 24) & 255 == 1 and handle & 0xffffff, "actual public Tensor token format")
            if handle in active:
                c.need(opcode == 91, "only gradient publication may reuse a live token")
                if active[words[1]]["origin"] == 32:
                    c.need(active[words[1]]["latest_query"][0] <= 4
                           and active[words[1]]["latest_query"][2] == 1,
                           "source-bound low-rank legacy matmul and original requires-grad query")
                item["canonical_live_handle"] = handle
            else:
                c.need(handle not in history, "a republished slot has a fresh generation")
                value = dict(handle=handle, created_frame=ordinal, origin=opcode)
                history[handle] = value
                active[handle] = value
                item["new_handle"] = handle
        elif opcode == 13:
            c.need(record["value"] == words[1] and len(record["payload"]) == 128, "complete native16-word metadata")
            fields = struct.unpack("<16Q", record["payload"])
            rank = fields[0]
            c.need(rank <= 4 and fields[2] in (0, 1) and number(fields[3:3 + rank]) == fields[1]
                   and fields[11] >> 32 and fields[12] >> 32
                   and (fields[11] >> 24) & 255 == 2 and (fields[12] >> 24) & 255 == 3
                   and fields[14] % 4 == fields[15] % 4 == 0, "all current metadata type and byte-unit invariants")
            item["complete_query_words"] = list(fields)
            active[words[1]]["latest_query"] = list(fields)
        elif opcode == 39:
            c.need(record["value"] == words[3] and len(record["payload"]) == 4 * words[3]
                   and "latest_query" in active[words[1]]
                   and words[2] + words[3] <= active[words[1]]["latest_query"][1],
                   "complete logical read range and F32 payload")
        elif opcode == 41:
            c.need(record["value"] == 1 and record["payload"] == b"", "one successful public release")
            active.pop(words[1])
            released.append(words[1])
            item["released_handle"] = words[1]
        elif opcode in (53, 57, 92, 93):
            c.need(record["value"] == 1 and record["payload"] == b"", "complete original success code")
        elif opcode == 54:
            c.need(record["value"] == 1 and len(record["payload"]) == 96, "entire twelve-word native statistics")
            item["whole_statistics_words"] = list(struct.unpack("<12Q", record["payload"]))
    c.need(not active and len(released) == len(history) and set(released) == set(history),
           "every actual public token is released exactly once including gradient republication")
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
    proof = dict(pid=row["pid"], label=row["label"], side=row["side"], frames=len(log),
        complete_frames=log, complete_public_tokens=[value for value in history.values()],
        complete_native_refusals=refusals, complete_released_handles=released,
        complete_gradient_acquire_balances=acquire_balances,
        complete_input_files=facts, complete_request_journal=journal_proof,
        native_exit_code=0, public_handles_remaining=0,
        explicit_Owner_close_probe_executed=False)
    return proof, decoded


class TraceCursor:
    def __init__(self, trace, c):
        self.trace, self.c, self.at, self.labels = trace, c, 1, ["initialization"]
        c.need(trace and trace[0]["words"] is None and trace[0]["status"] == 0, "complete initial frame")

    def take(self, words, label, status=0, payload=b""):
        c = self.c
        c.need(self.at < len(self.trace), "required real frame is present: " + label)
        item = self.trace[self.at]
        words = tuple(words) + (0,) * (8 - len(words))
        expected = struct.pack("<8s3Q", b"HTORCH03", 1, 96 + len(payload), 0)
        expected += struct.pack("<8Q", *words) + payload
        c.need(item["words"] == words and item["request"] == expected and item["status"] == status,
               "whole exact source-owned request/result: " + label)
        self.at += 1
        self.labels.append(label)
        return item["records"][0] if not status else None

    def query(self, handle, expected, label):
        record = self.take((13, handle, 0), label)
        fields = list(struct.unpack("<16Q", record["payload"]))
        shape = expected["shape"]
        c, rank, count = self.c, len(shape), number(shape)
        c.need(record["value"] == handle and fields[0] == rank and fields[1] == count
               and fields[2] == int(expected["requires_grad"])
               and fields[3:3 + rank] == shape, "complete native shape/count/track flag: " + label)
        strides = fields[7:7 + rank]
        if expected["strides"] is not None:
            c.need(strides == expected["strides"], "all original nonempty strides: " + label)
        span = 0 if count == 0 else 1 + sum((size - 1) * stride for size, stride in zip(shape, strides))
        c.need(fields[14] + 4 * span <= fields[15],
               "entire logical F32 view lies in the actual physical Storage: " + label)
        return fields

    def capture(self, row, handle, expected, label, pid):
        c = self.c
        c.need(row["label"] == label and row["handle"] == handle and row["pid"] == pid
               and row["first_frame"] == self.at + 1 and row["shape"] == expected["shape"]
               and row["numel"] == number(expected["shape"])
               and row["requires_grad"] is expected["requires_grad"]
               and row["dtype_is_original_native_float32"] is True, "whole ordinary capture identity")
        queries = [self.query(handle, expected, label + "/metadata-" + str(i)) for i in range(6)]
        c.need(all(value == queries[0] for value in queries), "all six complete repeated native metadata records")
        c.need(row["strides"] == queries[0][7:7 + len(expected["shape"])], "actual returned stride tuple")
        wanted, actual = expected_binary(expected), bytearray()
        count = number(expected["shape"])
        for start in range(0, count, 131072) if count else (0,):
            amount = min(131072, count - start)
            record = self.take((39, handle, start, amount), label + "/logical-read")
            c.need(record["value"] == amount, "original logical read count")
            actual.extend(record["payload"])
        c.need(bytes(actual) == wanted, "every native value equals the immutable finite fixture")
        if count == 1:
            scalar = self.query(handle, expected, label + "/item-metadata")
            item = self.take((39, handle, 0, 1), label + "/item")
            c.need(scalar == queries[0] and item["value"] == 1 and item["payload"] == wanted,
                   "whole ordinary scalar item result")
        raw, fact = c.whole(row["complete_values"]["path"], c.identity(wanted))
        c.need(raw == wanted and fact == row["complete_values"] and row["last_frame"] == self.at,
               "complete stored observation is exactly the native read payload")
        return dict(label=label, handle=handle, pid=pid, shape=row["shape"], strides=row["strides"],
                    requires_grad=row["requires_grad"], dtype_is_original_native_float32=True,
                    complete_values=fact, complete_query_words=queries[0],
                    first_frame=row["first_frame"], last_frame=row["last_frame"])

    def audit(self, actual, label, zero_indices):
        c = self.c
        c.need(actual["label"] == label and actual["first_frame"] == self.at + 1,
               "complete original final audit frame interval")
        record = self.take((53,), label + "/audit")
        c.need(record["value"] == 1 and record["payload"] == b"", "original so_audit success")
        record = self.take((54,), label + "/statistics")
        words = list(struct.unpack("<12Q", record["payload"]))
        c.need(record["value"] == 1 and words == actual["whole_statistics_words"]
               and all(words[index] == 0 for index in zero_indices)
               and actual["last_frame"] == self.at and actual["original_audit_passed"] is True
               and actual["internal_Storage_and_Hold_not_assumed_zero"] is True,
               "entire native statistics and scoped live-kind emptiness")
        return dict(label=label, whole_statistics_words=words,
                    first_frame=actual["first_frame"], last_frame=actual["last_frame"])

    def done(self):
        self.c.need(self.at == len(self.trace) and len(self.labels) == len(self.trace),
                    "every actual frame has one complete fixture or lifetime interpretation")
        return list(self.labels)


def expected_tensor(shape, values, requires_grad, strides=None):
    if strides is None and all(shape):
        stride, built = 1, []
        for size in reversed(shape):
            built.append(stride)
            stride *= size
        strides = list(reversed(built))
    return dict(shape=shape, values=values, requires_grad=requires_grad, strides=strides)


def review_trajectory(case, row, cursor, fixture, captures):
    c = cursor.c
    c.need(row["name"] == case["name"] and len(row["actions"]) == len(case["actions"]),
           "entire ordered finite autograd trajectory")
    roles, tokens, live, pending, proof = {}, {}, set(), [], []
    for ordinal, (action, event) in enumerate(zip(case["actions"], row["actions"])):
        label = case["name"] + "-" + str(ordinal)
        c.need(event["ordinal"] == ordinal and event["operation"] == action["op"]
               and event["complete_fixture_action"] == action
               and event["first_frame"] == cursor.at + 1, "whole fixed action and complete first-frame boundary")
        op, handle = action["op"], None
        if op == "create":
            shape = action["shape"]
            words = (1, len(shape), int(action["requires_grad"]), *shape, *((0,) * (4 - len(shape))), 96)
            record = cursor.take(words, label, payload=bits(action["values"]))
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/created-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "add":
            record = cursor.take((2, 1, roles[action["left"]], roles[action["right"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/add-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "sub":
            c.need(action["method"] in ("operator", "method"), "exact public subtraction interface")
            record = cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/sub-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "div":
            c.need(action["method"] in ("operator", "method"), "exact public division interface")
            record = cursor.take((2, 4, roles[action["left"]], roles[action["right"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/div-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "mul":
            c.need(action["method"] in ("operator", "method"), "exact public multiplication interface")
            record = cursor.take((2, 3, roles[action["left"]], roles[action["right"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/mul-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "neg":
            c.need(action["method"] in ("operator", "method"), "exact public neg interface")
            record = cursor.take((3, 6, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/neg-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "abs":
            c.need(action["method"] in ("operator", "method"), "exact public abs interface")
            record = cursor.take((3, 26, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/abs-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "square":
            record = cursor.take((3, 16, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/square-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "sqrt":
            record = cursor.take((3, 11, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/sqrt-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "exp":
            record = cursor.take((3, 12, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/exp-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "relu":
            record = cursor.take((3, 5, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/relu-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "sub_refusal":
            c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                   "only the fixed complete subtraction refusal")
            cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label, status=2)
            c.need(event["native_refusal"]["status"] == 2
                   and event["native_refusal"]["opcodes"] == [2], "original subtraction error")
            before, first = c.whole(event["Owner_before"]["complete_file"]["path"])
            after, second = c.whole(event["Owner_after"]["complete_file"]["path"])
            descriptor = event["Owner_before"]["descriptor"]
            c.need(before == after and first == event["Owner_before"]["complete_file"]
                   and second == event["Owner_after"]["complete_file"]
                   and descriptor == event["Owner_after"]["descriptor"]
                   and descriptor["length"] == len(before) and descriptor["live"] == 1
                   and event["complete_Owner_equal"] is True,
                   "independent complete shape-refusal Owner rollback")
        elif op == "div_refusal":
            c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                   "only the fixed complete division refusal")
            cursor.take((2, 4, roles[action["left"]], roles[action["right"]]), label, status=2)
            c.need(event["native_refusal"]["status"] == 2
                   and event["native_refusal"]["opcodes"] == [2], "original division error")
            before, first = c.whole(event["Owner_before"]["complete_file"]["path"])
            after, second = c.whole(event["Owner_after"]["complete_file"]["path"])
            descriptor = event["Owner_before"]["descriptor"]
            c.need(before == after and first == event["Owner_before"]["complete_file"]
                   and second == event["Owner_after"]["complete_file"]
                   and descriptor == event["Owner_after"]["descriptor"]
                   and descriptor["length"] == len(before) and descriptor["live"] == 1
                   and event["complete_Owner_equal"] is True,
                   "independent complete shape-refusal Owner rollback")
        elif op == "mul_refusal":
            c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                   "only the fixed complete multiplication refusal")
            cursor.take((2, 3, roles[action["left"]], roles[action["right"]]), label, status=2)
            c.need(event["native_refusal"]["status"] == 2
                   and event["native_refusal"]["opcodes"] == [2], "original multiplication error")
            before, first = c.whole(event["Owner_before"]["complete_file"]["path"])
            after, second = c.whole(event["Owner_after"]["complete_file"]["path"])
            descriptor = event["Owner_before"]["descriptor"]
            c.need(before == after and first == event["Owner_before"]["complete_file"]
                   and second == event["Owner_after"]["complete_file"]
                   and descriptor == event["Owner_after"]["descriptor"]
                   and descriptor["length"] == len(before) and descriptor["live"] == 1
                   and event["complete_Owner_equal"] is True,
                   "independent complete shape-refusal Owner rollback")
        elif op == "matmul":
            record = cursor.take((32, roles[action["left"]], roles[action["right"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/matmul-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "retain_grad":
            record = cursor.take((93, roles[action["target"]]), label)
            c.need(record["value"] == 1 and event["retain_grad_returned_None"] is True,
                   "complete original retain-grad success")
        elif op == "sum":
            record = cursor.take((4, 7, roles[action["input"]]), label)
            handle = record["value"]
            cursor.query(handle, action["expected"], label + "/sum-metadata")
            roles[action["id"]] = tokens[action["id"]] = handle
            live.add(handle)
        elif op == "backward":
            status = action.get("native_status", 0)
            seed = 0 if action["seed"] is None else roles[action["seed"]]
            cursor.take((57, roles[action["root"]], seed, int(action["retain_graph"])), label, status=status)
            if status:
                c.need(event["native_refusal"]["status"] == status
                       and event["native_refusal"]["opcodes"] == [57], "original public57 error is retained")
            else:
                c.need(event["backward_returned_None"] is True and "native_refusal" not in event,
                       "only the real successful backward returns None")
            if action.get("complete_Owner_rollback"):
                before, first = c.whole(event["Owner_before"]["complete_file"]["path"])
                after, second = c.whole(event["Owner_after"]["complete_file"]["path"])
                descriptor = event["Owner_before"]["descriptor"]
                c.need(before == after and first == event["Owner_before"]["complete_file"]
                       and second == event["Owner_after"]["complete_file"]
                       and descriptor == event["Owner_after"]["descriptor"]
                       and descriptor["length"] == len(before) and descriptor["live"] == 1
                       and event["complete_Owner_equal"] is True, "complete actual committed Owner rollback")
        elif op == "grad":
            drain = action.get("drains_pending", [])
            c.need(pending == [tokens[name] for name in drain],
                   "the fixture accounts for every queued release before native91")
            for name in drain:
                token = pending.pop(0)
                cursor.take((41, token), label + "/queued-close-" + name)
                live.remove(token)
            record = cursor.take((91, roles[action["target"]]), label)
            if action["expected"] is None:
                c.need(record["value"] == 0 and event["gradient_is_none"] is True, "actual absent native gradient")
            else:
                handle = record["value"]
                c.need(handle != 0, "actual native gradient publication")
                if handle not in live:
                    cursor.query(handle, action["expected"], label + "/gradient-metadata")
                if "native_new_generation_from" in action:
                    old = tokens[action["native_new_generation_from"]]
                    c.need(handle != old and event["prior_public_token"] == old
                           and event["new_public_token"] == handle, "new publication rejects the old public token")
                if "distinct_gradient_from" in action:
                    old = roles[action["distinct_gradient_from"]]
                    c.need(old in live and old != handle and event["prior_held_public_token"] == old
                           and event["new_binding_public_token"] == handle,
                           "new native retained binding is distinct from the still-live old gradient")
                roles[action["id"]] = tokens[action["id"]] = handle
                live.add(handle)
        elif op == "same_grad":
            record = cursor.take((91, roles[action["target"]]), label)
            c.need(record["value"] == roles[action["existing"]] == event["handle"]
                   and event["same_live_wrapper"] is True, "native publication shares the existing wrapper")
        elif op == "clear":
            record = cursor.take((92, roles[action["target"]], 0), label)
            c.need(record["value"] == 1 and event["binding_clear_returned"] is True,
                   "clear removes only native binding; held public gradients remain")
        elif op == "capture":
            handle = roles[action["target"]]
        elif op == "close":
            c.need(len(event["complete_closes"]) == len(action["targets"]), "every complete close row")
            for name, closed in zip(action["targets"], event["complete_closes"]):
                token = roles.pop(name)
                c.need(closed["role"] == name and closed["handle"] == token
                       and closed["first_frame"] == cursor.at + 1, "whole explicit close identity")
                if token in live:
                    cursor.take((41, token), label + "/close-" + name)
                    live.remove(token)
                c.need(closed["last_frame"] == cursor.at, "idempotent alias close sends no extra public release")
        elif op == "forget":
            token = roles.pop(action["target"])
            pending.append(token)
            c.need(event["handle"] == token and event["finalizer_sent_no_frame"] is True,
                   "dead wrapper enqueues exactly its real public token")
        elif op == "collect":
            c.need(len(pending) == 1 and event["safe_collect_sent_one_frame"] is True, "the one planned queued release")
            token = pending.pop()
            cursor.take((41, token), label)
            live.remove(token)
        else:
            raise ValueError("unknown immutable autograd action")
        c.need(event["operation_last_frame"] == cursor.at, "complete operation frame interval")
        if handle is not None and action.get("expected") is not None:
            c.need(event["handle"] == handle, "actual captured public token")
            captures.append(cursor.capture(event["capture"], handle, action["expected"], label, row["pid"]))
        else:
            c.need("capture" not in event, "no undeclared observation")
        c.need(event["last_frame"] == cursor.at, "all action frames are accounted for")
        proof.append(dict(ordinal=ordinal, operation=op,
                          first_frame=event["first_frame"], last_frame=event["last_frame"]))
    c.need(not roles and not live and not pending and row["complete_role_tokens"] == tokens,
           "all case roles and actual owned tokens close without hidden Python references")
    final = cursor.audit(row["final_audit"], case["name"], fixture["native_final_audit"]["zero_live_kind_indices"])
    return dict(name=case["name"], complete_actions=proof, complete_role_tokens=tokens, final_audit=final)


def review_observation(contract, installed, directory, side):
    c = helper()
    directory = Path(directory).resolve(strict=True)
    report_raw, report_file = c.whole(directory / "report.json")
    report = c.decode(report_raw)
    fixture_raw, fixture_file = c.whole(HERE / "autograd-fixtures.json",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json"])
    fixture = c.decode(fixture_raw)
    c.need(report["schema"] == "heptatorch.public.tensor-autograd-observation.v1"
           and report["status"] == "PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_NATIVE_OBSERVATION"
           and report["side"] == side and report["output"] == str(directory)
           and report["package_root"] == installed["package_root"] and report["fixture"] == fixture_file
           and report["source"] == contract["source"] and report["native"] == contract["native"]
           and report["Owner"] == contract["Owner"] and report["original_HIA_unchanged"] is False
           and report["native_variant"] == contract["native_variant"] == "main3908-exp"
           and report["old_image_qualification_transferred"] is False
           and report["original_Owner_unchanged"] is True
           and report["Python_gradient_math"] is False and report["Torch_imported"] is False
           and report["full_frontend_qualified"] is False and report["global_coverage_counts_changed"] is False,
           "complete finite actual ordinary autograd observation")
    controls = report["non_native_ownership_controls"]
    control_names = ["canonical-existing", "selected-existing", "selected-absent", "selected-first-publication",
        "selected-release-native-error", "selected-release-transport-error",
        "selected-release-wrong-value", "selected-release-wrong-payload",
        "selected-expired-cached-weakref", "selected-expired-cached-weakref-balance-error",
        "canonical-lowrank-matmul-triple-and-repeated-grad",
        "canonical-lowrank-untracked-matmul-boundary"]
    c.need(set(controls) == {"schema", "status", "complete_cases", "actual_Python_execution",
               "actual_Runtime_or_Session_created", "HIA_or_native_executed", "Torch_executed",
               "numerical_qualification"}
           and controls["schema"] == "heptatorch.public.tensor-matmul.non-native-ownership-controls.v1"
           and controls["status"] == "PASS_EXPLICIT_NON_NATIVE_GETTER_OWNERSHIP_FIXTURES"
           and controls["actual_Python_execution"] is True
           and controls["actual_Runtime_or_Session_created"] is False
           and controls["HIA_or_native_executed"] is False
           and controls["Torch_executed"] is False and controls["numerical_qualification"] is False
           and [row["name"] for row in controls["complete_cases"]] == control_names,
           "twelve explicitly non-native getter and route fixtures are separate from all native evidence")
    rh, gh = (1 << 32) + (1 << 24) + 1, (1 << 32) + (1 << 24) + 2
    control_errors = [
        ("NativeError", "HIA tensor request refused with status 2 for opcodes (41,)"),
        ("OSError", "labelled exchange failure"),
        ("RuntimeError", "HeptaTorch Tensor: one complete native release of the extra gradient acquisition"),
        ("RuntimeError", "HeptaTorch Tensor: one complete native release of the extra gradient acquisition")]
    for ordinal, row in enumerate(controls["complete_cases"][:8]):
        selected, existing, failed = ordinal != 0, ordinal in (0, 1, 4, 5, 6, 7), ordinal >= 4
        balance = selected and existing
        errors = [] if not failed else [dict(stage="gradient_acquire_balance",
            type=control_errors[ordinal - 4][0], message=control_errors[ordinal - 4][1], handle=gh)]
        wanted = dict(name=control_names[ordinal], selected_getter=selected,
            complete_commands=[[91, rh]] + ([[41, gh]] if balance else []),
            balance_only=balance, existing_wrapper_preserved=existing,
            first_publication_adopted=ordinal == 3, original_exception_preserved=failed,
            broken_runtime=failed, complete_errors=errors, passed=True)
        c.need(row == wanted, "entire bounded non-native control result including exact exception and command")
    for offset, row in enumerate(controls["complete_cases"][8:10]):
        failed = offset == 1
        notes = ["cached native91 wrapper validation cleanup also failed: "
                 "OSError('labelled expired-wrapper balance failure')"] if failed else []
        errors = [dict(stage="gradient_acquire_balance", type="OSError",
            message="labelled expired-wrapper balance failure", handle=gh)] if failed else []
        wanted = dict(name=control_names[8 + offset], selected_getter=True,
            complete_commands=[[91, rh], [41, gh]], balance_only=True,
            dead_cached_weakref_verified=True, queued_original_release_preserved=True,
            balance_attempt_count=1, original_exception_preserved=True,
            complete_primary_error=dict(type="RuntimeError",
                message="HeptaTorch Tensor: canonical native91 publication has one live wrapper",
                notes=notes), broken_runtime=failed, complete_errors=errors, passed=True)
        c.need(row == wanted, "entire expired-weakref exception, queue and single-balance record")
    wanted_tracked = dict(name=control_names[10], production_methods=["_matmul", "_grad"],
        complete_commands=[[32, rh, rh + 8], [32, rh + 2, rh + 8], [32, rh + 3, rh + 8],
                           [91, rh + 4], [91, rh + 4]],
        complete_output_flags=[dict(handle=rh + 2 + index, grad_acquires=False, matmul_operand=True)
                               for index in range(3)],
        same_existing_gradient_twice=True, balancing_release_count=0,
        actual_Runtime_or_Session_created=False, passed=True)
    wanted_plain = dict(name=control_names[11], production_methods=["_matmul"],
        complete_commands=[[32, rh, rh + 8]],
        complete_output_flags=[dict(handle=rh + 2, grad_acquires=False, matmul_operand=False)],
        complete_refusal=dict(type="NotImplementedError",
            message="matmul currently accepts created leaves and tracked matmul results"),
        refusal_sent_no_frame=True, balancing_release_count=0,
        actual_Runtime_or_Session_created=False, passed=True)
    c.need(controls["complete_cases"][10:] == [wanted_tracked, wanted_plain],
           "both complete production-method non-native route controls, no hidden frame or weakened refusal")
    cli = c.module(Path(installed["package_root"]) / "heptatorch/_tensor_sources/runtime_cli/current.py",
        "public_autograd_current_cli_pure", contract["installed_package"]["heptatorch/_tensor_sources/runtime_cli/current.py"])
    profile = cli.catalog()["profiles"]["main3908-exp"]
    c.need(profile["source"] == contract["source"] and profile["native"] == contract["native"],
           "the unchanged complete source-owned runtime catalogue")
    proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"]),
        repository=Path(installed["package_root"]) / "heptatorch/_tensor_sources"))
    c.need([row["label"] for row in report["sessions"]] == ["primary", "secondary", "returned"]
           and len({row["pid"] for row in report["sessions"]}) == 3
           and [row["side"] for row in report["sessions"]] == [side, "b" if side == "a" else "a", side],
           "exact actual session population and opposite-image seed isolation")
    sessions, cursors = [], []
    for row in report["sessions"]:
        received, trace = load_session(row, c, contract, proof)
        sessions.append(received)
        cursors.append(TraceCursor(trace, c))
        c.need(row["complete_native_dtype_close"] == received["complete_input_files"][4],
               "complete unchanged original dtype close receipt")
    c.need([row["name"] for row in report["cases"]] == [case["name"] for case in fixture["cases"]]
           and all(row["pid"] == sessions[0]["pid"] for row in report["cases"]),
           "entire original and appended finite cases in the primary native Owner")
    captures, cases = [], []
    primary, secondary, returned = cursors
    for case, row in zip(fixture["cases"], report["cases"]):
        cases.append(review_trajectory(case, row, primary, fixture, captures))
    zero_indices = fixture["native_final_audit"]["zero_live_kind_indices"]
    host = report["host_rejections"]
    c.need([row["name"] for row in host] == [row["name"] for row in fixture["host_rejections"]]
           and [row["type"] for row in host] == [row["type"] for row in fixture["host_rejections"]],
           "the six original host boundaries followed by four new operand boundaries")
    tracked = expected_tensor([1], [1], True)
    plain = expected_tensor([1], [1], False)
    x = primary.take((1, 1, 1, 1, 0, 0, 0, 96), "host/tracked", payload=bits([1]))["value"]
    primary.query(x, tracked, "host/tracked-metadata")
    seed = primary.take((1, 1, 0, 1, 0, 0, 0, 96), "host/seed", payload=bits([1]))["value"]
    primary.query(seed, plain, "host/seed-metadata")
    for row in host[:4]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "invalid flag/seed/assignment sent no actual request")
    primary.take((41, seed), "host/close-seed")
    c.need(host[4]["native_frames_before"] == host[4]["native_frames_after"] == [primary.at],
           "closed seed sent no native request")
    foreign = secondary.take((1, 1, 0, 1, 0, 0, 0, 96), "host/foreign-seed", payload=bits([1]))["value"]
    secondary.query(foreign, plain, "host/foreign-metadata")
    c.need(host[5]["native_frames_before"] == host[5]["native_frames_after"] == [primary.at, secondary.at],
           "a foreign Owner seed is rejected without a request to either native process")
    c.need(len(host) == 41, "all original and appended host boundaries")
    for row in host[6:9]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "new local mul/relu boundary sends no native request")
    c.need(host[9]["native_frames_before"] == host[9]["native_frames_after"] == [primary.at, secondary.at],
           "cross-Owner multiplication sends no request to either process")
    for row in host[10:13]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "new local matmul/retain boundary sends no request")
    c.need(host[13]["native_frames_before"] == host[13]["native_frames_after"] == [primary.at, secondary.at],
           "cross-Owner matmul sends no request")
    unselected = primary.take((2, 1, x, x), "host/unselected-add")["value"]
    primary.query(unselected, expected_tensor([1], [2], True), "host/unselected-add-metadata")
    for row in host[14:16]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "unadmitted operation provenance sends no matmul or retain request")
    primary.take((41, unselected), "host/unselected-close")
    for row in host[16:18]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "both closed neg interfaces send no native request")
    for row in host[18:20]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "both closed abs interfaces send no native request")
    for row in host[20:24]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "local subtraction type/closed boundaries send no native request")
    c.need(host[24]["native_frames_before"] == host[24]["native_frames_after"] == [primary.at, secondary.at],
           "cross-Owner subtraction sends no request to either process")
    c.need(host[25]["native_frames_before"] == host[25]["native_frames_after"] == [primary.at],
           "closed subtraction operator sends no native request")
    for row in host[26:30]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "local division type/closed boundaries send no native request")
    c.need(host[30]["native_frames_before"] == host[30]["native_frames_after"] == [primary.at, secondary.at],
           "cross-Owner division sends no request to either process")
    c.need(host[31]["native_frames_before"] == host[31]["native_frames_after"] == [primary.at],
           "closed division operator sends no native request")
    for row in host[32:35]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "closed, extra-argument and out-keyword square boundaries send no native request")
    for row in host[35:38]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "closed, extra-argument and out-keyword sqrt boundaries send no native request")
    for row in host[38:41]:
        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],
               "closed, extra-argument and out-keyword exp boundaries send no native request")
    secondary.take((41, foreign), "host/foreign-close")
    secondary.audit(report["secondary_audit"], "secondary", zero_indices)
    primary.take((41, x), "host/tracked-close")
    primary.audit(report["primary_terminal_audit"], "primary-terminal", zero_indices)
    life = fixture["lifetime"]
    x = returned.take((1, 1, 1, 2, 0, 0, 0, 96), "returned/leaf",
                      payload=bits(life["returned_leaf_values"]))["value"]
    returned.query(x, expected_tensor([2], life["returned_leaf_values"], True), "returned/leaf-metadata")
    middle = returned.take((2, 1, x, x), "returned/add")["value"]
    returned.query(middle, expected_tensor([2], life["middle_expected"], True), "returned/add-metadata")
    loss = returned.take((4, 7, middle), "returned/sum")["value"]
    returned.query(loss, expected_tensor([], life["loss_expected"], True), "returned/sum-metadata")
    returned.take((41, middle), "returned/intermediate-GC")
    returned.take((57, loss, 0, 0), "returned/backward")
    gradient = returned.take((91, x), "returned/gradient")["value"]
    gradient_expected = expected_tensor([2], life["gradient_expected"], False)
    returned.query(gradient, gradient_expected, "returned/gradient-metadata")
    same = returned.take((91, x), "returned/canonical-gradient")
    c.need(same["value"] == gradient, "canonical publication after a function return")
    returned_report = report["returned"]
    c.need(len(returned_report["captures"]) == 2
           and returned_report["intermediate_public_token"] == middle,
           "whole returned lifetime captures and released intermediate token")
    captures.append(returned.capture(returned_report["captures"][0], gradient, gradient_expected,
                                     "returned-gradient", sessions[2]["pid"]))
    returned.query(gradient, gradient_expected, "returned/dtype-access")
    # The source explicitly deletes leaf and loss in this order and drains
    # their actual queued releases while the gradient keeps the Owner alive.
    returned.take((41, x), "returned/leaf-GC")
    returned.take((41, loss), "returned/loss-GC")
    captures.append(returned.capture(returned_report["captures"][1], gradient, gradient_expected,
                                     "gradient-after-parent-GC", sessions[2]["pid"]))
    returned.take((41, gradient), "returned/last-gradient-close")
    for key in ("Tensor_retains_Runtime_across_return", "native_Tape_keeps_released_intermediate",
                "gradient_keeps_Runtime_without_parents", "final_gradient_allows_native_EOF",
                "native_dtype_survives_Runtime", "final_dtype_backend_closed"):
        c.need(returned_report[key] is True, "original actual lifetime assertion: " + key)
    expected_raw_captures = [event["capture"] for row in report["cases"] for event in row["actions"] if "capture" in event]
    expected_raw_captures += returned_report["captures"]
    c.need(report["captures"] == expected_raw_captures and len(captures) == len(expected_raw_captures) == 604,
           "all 604 whole observations, including every original capture")
    for session, cursor in zip(sessions, cursors):
        session["complete_frame_meanings"] = cursor.done()
    c.need(all(row["complete_gradient_acquire_balances"] == [] for row in sessions),
           "all admitted low-rank getters are canonical and have exactly zero acquired-reference balances")
    wanted_refusals = [action["native_status"] for case in fixture["cases"] for action in case["actions"]
                       if "native_status" in action]
    c.need([row["status"] for row in sessions[0]["complete_native_refusals"]] == wanted_refusals == [5, 2, 5, 2, 2, 10, 2, 2]
           and sessions[1]["complete_native_refusals"] == sessions[2]["complete_native_refusals"] == [],
           "every original refusal plus exact wrong-seed and legacy-inline-freed boundaries")
    return dict(status="PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_COMPLETE_NATIVE_READBACK",
        side=side, original_observation=report_file, fixture=fixture_file,
        actual_observer_pid=report["actual_parent_pid"],
        complete_original_build_readback=proof, complete_sessions=sessions,
        complete_cases=cases, complete_public_captures=captures,
        complete_host_rejections=host, complete_returned_lifetime=returned_report,
        complete_non_native_ownership_controls=controls,
        actual_math_cases=len(cases), actual_fixture_actions=sum(len(case["actions"]) for case in fixture["cases"]),
        actual_public_observations=len(captures), actual_native_sessions=3, actual_native_refusals=8,
        native_executed=False, Torch_executed=False, Python_production_gradient_math=False,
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
    c.need(report["status"] == "PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_BOTH_COLD_APPLICATIONS"
           and report["expected_owned_processes"] == report["actual_owned_processes_started"] == 2
           and [row["side"] for row in report["records"]] == ["a", "b"]
           and report["installation"] == str(args.installation.resolve())
           and report["source"] == contract["source"] and report["native"] == contract["native"],
           "whole current two-cold autograd application producer")
    complete = []
    for index, record in enumerate(report["records"]):
        expected_output = args.application.resolve() / record["side"] / "actual"
        expected_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "observe.py"),
            "--installation", str(args.installation.resolve()), "--build", report["build"],
            "--side", record["side"], "--output", str(expected_output)]
        c.need(record["actual_argv"] == expected_argv and record["output"] == str(expected_output)
               and record["actual_cwd"] == installed["package_root"],
               "exact source-owned autograd observer command and all real directories")
        owned = process_receipt(record, c, contract)
        result = review_observation(contract, installed, record["output"], record["side"])
        c.need(c.canonical(result) == c.canonical(report["complete_readback"][index])
               and result["actual_observer_pid"] == record["actual"]["qualification_pid"],
               "entire independent readback and actual supervised observer PID")
        complete.append(dict(process=owned, full_native_readback=result))
    c.recheck(observed)
    result = dict(schema="heptatorch.public.tensor-autograd-two-cold-readback.v1",
        status="PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_MAIN3908_SOURCE_OWNED_API",
        complete_original_producer=report_file, complete_two_cold_readback=complete,
        native_sessions=6, actual_complete_math_cases=176, actual_fixture_actions=2254,
        actual_native_refusals=16, actual_public_observations=1208,
        actual_owned_observer_processes=2, full_frontend_qualified=False,
        native_executed=False, Torch_executed=False, canonical_default_changed=False,
        global_coverage_counts_changed=False, complete_original_dtype_gate_required=True,
        original_baseline_case_gate_required=True)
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
        helper().dump(args.output, dict(status="FAIL_PUBLIC_TENSOR_AUTOGRAD_COMPLETE_READBACK",
            traceback=traceback.format_exc(), native_executed=False, full_frontend_qualified=False))
        raise


if __name__ == "__main__":
    main()
