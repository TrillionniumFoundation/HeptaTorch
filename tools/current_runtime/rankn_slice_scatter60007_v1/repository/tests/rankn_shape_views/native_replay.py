#!/usr/bin/env python3
"""Pure singleton-axis view replay: frozen inputs, independent wire encoding, whole Owners."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MASK = (1 << 64) - 1
DTYPE = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2,
         "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def json_file(path):
    return json.loads(path.read_text())


def json_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def records(path, magic):
    raw = path.read_bytes()
    cursor, result = 0, []
    while cursor < len(raw):
        need(cursor + 16 <= len(raw), "whole transport header")
        actual, length = struct.unpack_from("<8sQ", raw, cursor)
        cursor += 16
        need(actual == magic and 32 <= length <= 1 << 20 and cursor + length <= len(raw), "complete bounded frame")
        result.append(raw[cursor:cursor + length])
        cursor += length
    return result


class Payload:
    def __init__(self, data):
        self.data = data


def encode(commands):
    floor = 32 + 64 * len(commands)
    words, payload = bytearray(), bytearray()
    for command in commands:
        row = []
        for word in command:
            if isinstance(word, Payload):
                while (floor + len(payload)) % 8:
                    payload.append(0)
                row.append(floor + len(payload))
                payload.extend(word.data)
            else:
                row.append(word & MASK)
        need(len(row) <= 8, "command word count")
        words.extend(struct.pack("<8Q", *row, *([0] * (8 - len(row)))))
    return b"HTORCH03" + struct.pack("<3Q", len(commands), floor + len(payload), 0) + words + payload


def response(raw):
    need(len(raw) >= 32, "response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "response schema")
    if status:
        need(count == 0 and len(raw) == 32, "no failed partial result")
        return status, []
    cursor, result = 32, []
    for _ in range(count):
        need(cursor + 32 <= len(raw), "response record")
        opcode, error, value, length = struct.unpack_from("<4Q", raw, cursor)
        cursor += 32
        need(error == 0 and cursor + length <= len(raw), "complete payload")
        result.append(dict(opcode=opcode, value=value, payload=raw[cursor:cursor + length]))
        cursor += length
    need(cursor == len(raw), "no trailing response bytes")
    return status, result


def ref(ordinal):
    need(1 <= ordinal <= 16383, "backward ordinal bound")
    return 0xFE000000 | ordinal


def creation(recipe):
    geometry = [recipe["dtype"], len(recipe["shape"]), recipe["offset"], recipe["storage_elements"],
                *recipe["shape"], *recipe["strides"]]
    raw = struct.pack("<" + "Q" * len(geometry), *geometry)
    data = bytes.fromhex(recipe["physical_hex"])
    return (147, 1, 1, Payload(raw), len(raw), Payload(data), len(data), 0)


def view(source, operation):
    action, args = operation["action"], operation["dims"]
    if action == 2:
        need(args == [], "squeeze all has no arguments")
        return (161, 1, 2, source, 0, 0, 0, 0)
    if action == 4:
        dimensions = b"".join(struct.pack("<Q", axis & MASK) for axis in args)
        return (161, 1, 4, source, Payload(dimensions), len(args), 0, 0)
    need(action in (1, 3) and len(args) == 1, "exact unsqueeze/squeeze dim vector")
    return (161, 1, action, source, args[0], 0, 0, 0)


def expected_refusal(operation):
    if operation["status"] == "error":
        need(operation["exception_type"] in ("IndexError", "RuntimeError"), "ordinary API exception class")
        return {"IndexError": 2, "RuntimeError": 7}[operation["exception_type"]]
    need(operation["status"] == "success", "frozen observation status")
    shape, strides = operation["result"]["shape"], operation["result"]["strides"]
    need(len(shape) <= 64 and min(shape + strides, default=0) >= 0,
         "all ordinary results have admitted nonnegative geometry")
    return 0


def tensor(memory, handle, reference, query, read, base_handle):
    actual = memory.tensor(handle)
    need(actual["dtype"] == DTYPE[reference["dtype"]] and actual["version"] == 0, "dtype/Version")
    for key in ("shape", "strides", "numel", "offset", "width", "storage_bytes", "physical_hex", "logical_hex"):
        need(actual[key] == reference[key], "literal actual Torch " + key)
    need(actual["is_view"] is bool(base_handle) and actual["base_handle"] == base_handle, "true view/base")
    wanted = [1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"], actual["storage_bytes"] // actual["width"],
              actual["storage"], actual["version_handle"], 0, 0, int(bool(base_handle)), base_handle,
              actual["geometry_hold"], actual["geometry_bytes"], *reference["shape"], *reference["strides"]]
    need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle, "query/read handle")
    need(query["payload"] == struct.pack("<" + "Q" * len(wanted), *wanted), "all metadata binds physical identities")
    need(read["payload"].hex() == reference["logical_hex"], "actual reference logical bytes")
    return actual


class Session:
    def __init__(self, path, bound, cas, observer, expected):
        self.path, self.cas, self.observer = path, cas, observer
        self.requests = records(path / "transport/requests.frames.bin", b"HTOWNR01")
        self.responses = records(path / "transport/responses.frames.bin", b"HTOWNS01")
        self.frames, self.owners = json_lines(path / "frames.jsonl"), json_lines(path / "owners.jsonl")
        self.transport = json_file(path / "transport/transport.json")
        self.terminal = json_file(path / "termination.json")
        self.at = self.owner_at = self.rollback_bytes = 0
        self.pid = self.terminal["pid"]
        need(dict(self.terminal, name=path.name) == expected, "session termination binding")
        need(self.terminal["exit_code"] == self.transport["exit_code"] == 0
             and self.transport["pid"] == self.pid > 0, "child PID and clean exit")
        need(self.terminal["stdin_EOF"] is self.terminal["stdout_EOF"] is self.terminal["stderr_EOF"] is True
             and self.terminal["stderr_bytes"] == self.terminal["extra_stdout_bytes"] == 0
             and self.terminal["owner_session_finish_returned"] is True, "complete clean EOFs")
        need(self.terminal["owner_client_sha256"] == "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b", "executed EOF reader")
        need(self.transport["executable_sha256"] == bound["native_sha256"]
             and self.transport["responses_before_stdin_eof"] is True, "native image and input-open frames")
        need(self.terminal["transport_sha256"] == sha((path / "transport/transport.json").read_bytes()), "transport identity")
        need(len(self.requests) == len(self.responses) == len(self.frames) == len(self.transport["rows"])
             == self.transport["frames"] == self.terminal["frames"], "complete frame population")
        need(len(self.owners) == self.terminal["owner_observations"], "physical observation population")

    def owner(self, label):
        need(self.owner_at < len(self.owners), "missing Owner")
        row = self.owners[self.owner_at]
        self.owner_at += 1
        need(row["label"] == label and row["frame"] == self.at and row["pid"] == self.pid, "Owner step/frame/PID")
        need(row["pointer"] > 0 and 0 < row["length"] <= 64 << 20 and row["live"] == 1, "native pointer/extent")
        return row, self.cas.get(row["sha256"], row["length"])

    def call(self, commands, label, error=0):
        before = self.owner(label + "-before") if error else None
        need(self.at < len(self.frames), "missing transaction")
        request, reply = self.requests[self.at], self.responses[self.at]
        frame, transport = self.frames[self.at], self.transport["rows"][self.at]
        self.at += 1
        need(request == encode(commands), "independently reconstructed raw request")
        need(frame["frame"] == transport["frame"] == self.at and frame["pid"] == transport["pid"] == self.pid
             and transport["stdin_open"] is True and transport["response_bytes"] == len(reply), "frame/child binding")
        status, result = response(reply)
        need(frame["label"] == label and frame["commands"] == len(commands)
             and frame["expected_status"] == frame["observed_status"] == status == error, "independent transaction status")
        need(frame["request_sha256"] == sha(request) and frame["response_sha256"] == sha(reply)
             and frame["request_bytes"] == len(request) and frame["response_bytes"] == len(reply), "exact traffic identity")
        if error:
            after = self.owner(label + "-after")
            b, a = before[0], after[0]
            need(before[1] == after[1] and b["pointer"] == a["pointer"] and b["length"] == a["length"]
                 and b["live"] == a["live"], "complete committed Owner unchanged")
            need(frame["owner_before_sha256"] == b["sha256"] == frame["owner_after_sha256"] == a["sha256"]
                 and frame["owner_length"] == b["length"] and frame["owner_before_pointer"] == b["pointer"]
                 and frame["owner_after_pointer"] == a["pointer"] and frame["rollback"] is True
                 and frame["readonly"] is False and frame["complete_owner_unchanged"] is True, "physical rollback binding")
            self.rollback_bytes += b["length"]
            need(not result, "no partial result")
        else:
            need(len(result) == len(commands) and [r["opcode"] for r in result] == [c[0] for c in commands], "ordered results")
        return result

    def memory(self, label):
        return self.observer.Memory(self.owner(label)[1])

    def finish(self):
        need(self.at == len(self.frames) and self.owner_at == len(self.owners), "all original observations consumed")
        need(self.rollback_bytes == self.terminal["rollback_bytes"] and self.terminal["readonly_bytes"] == 0, "rollback census")


def replay_case(session, sample, number, record):
    recipe, name = sample["input"], sample["input"]["id"]
    first = session.call([creation(recipe), (147, 1, 2, ref(1)), (147, 1, 3, ref(1))], name + "-create")
    source = first[0]["value"]
    need(first[0]["payload"] == b"", "source response schema")
    initial = session.memory(name + "-created")
    root = tensor(initial, source, sample["source"], first[1], first[2], 0)
    initial.population([source], [source])
    before = session.observer.source_witness(initial, source)
    expected_outputs, commands = [], []
    reference_errors = anomaly_refusals = 0
    for operation_index, operation in enumerate(sample["results"]):
        status = expected_refusal(operation)
        if status:
            reference_errors += int(operation["status"] == "error")
            anomaly_refusals += int(operation["status"] == "success")
            session.call([view(source, operation)], name + f"-domain-{operation_index:03d}", status)
        else:
            expected_outputs.append((operation_index, operation))
    for _, operation in expected_outputs:
        ordinal = len(commands) + 1
        commands += [view(source, operation), (147, 1, 2, ref(ordinal)), (147, 1, 3, ref(ordinal))]
    values = session.call(commands, name + "-views")
    live = session.memory(name + "-views-live")
    outputs = []
    for i, (_, operation) in enumerate(expected_outputs):
        result, query, read = values[3 * i:3 * i + 3]
        need(result["opcode"] == 161 and not result["payload"], "view response schema")
        token = result["value"]
        actual = tensor(live, token, operation["result"], query, read, source)
        need(actual["node"] != root["node"] and actual["base_node"] == root["node"]
             and actual["base_incarnation"] == root["incarnation"] and actual["storage"] == root["storage"]
             and actual["version_handle"] == root["version_handle"], "exact root/Storage/Version")
        outputs.append(token)
    need(len(outputs + [source]) == len(set(outputs + [source])), "fresh Tensor identities")
    live.population([source] + outputs, [source] + outputs)
    session.observer.unchanged_source(before, session.observer.source_witness(live, source), len(outputs))
    commands = [(147, 1, 5, source)]
    for token in outputs:
        commands += [(147, 1, 2, token), (147, 1, 3, token)]
    survivors = session.call(commands, name + "-release-source")
    need(survivors[0]["value"] == 1 and not survivors[0]["payload"], "source permission released")
    surviving = session.memory(name + "-root-retained")
    if outputs:
        retained = surviving.population([source] + outputs, outputs)[source]
        need(retained["public_count"] == 0 and retained["view_children"] == len(outputs), "root internal owner census")
        for key in ("node", "incarnation", "shape", "strides", "offset", "physical_hex", "logical_hex", "storage",
                    "version_handle", "version", "geometry_hold", "geometry_bytes", "geometry_storage"):
            need(retained[key] == root[key], "retained root " + key)
    else:
        surviving.population([], [])
    for i, (token, (_, operation)) in enumerate(zip(outputs, expected_outputs)):
        tensor(surviving, token, operation["result"], survivors[1 + 2 * i], survivors[2 + 2 * i], source)
    session.call([(161, 1, 1, source, 0, 0, 0, 0)], name + "-stale-public-source", 1)
    cleanup = session.call([(147, 1, 5, token) for token in outputs], name + "-release-views")
    need(all(row["value"] == 1 and not row["payload"] for row in cleanup), "all views released")
    final = session.memory(name + "-reclaimed")
    final.population([], [])
    for kind, token in ((2, root["storage"]), (3, root["version_handle"])):
        slot = token & 0xffffff
        at = session.observer.base.BASE + 128 + ((kind - 1) * final.slots + slot - 1) * 64
        need(final.q(at) != token >> 32 or final.q(at + 8) != 1, "shared Storage/Version reclaimed")
    expected_record = dict(index=number, id=name, source=source, outputs=outputs,
                           success_operation_indices=[index for index, _ in expected_outputs],
                           reference_calls=len(sample["results"]), reference_successes=len(expected_outputs) + anomaly_refusals,
                           reference_errors=reference_errors, valid_successes=len(expected_outputs),
                           upstream_anomaly_refusals=anomaly_refusals,
                           native_domain_refusals=reference_errors + anomaly_refusals,
                           source_public_released=True, root_retained_after_public_release=bool(outputs),
                           stale_public_source_rejected=True,
                           all_owners_reclaimed=True, end_frame=session.at, status="PASS", session=session.path.name)
    need(record == expected_record, "case reconstructed from actual bytes")
    return len(sample["results"]), len(expected_outputs), reference_errors, anomaly_refusals, int(bool(outputs))


def verify(execution, reference, build_report):
    report, inputs = json_file(execution / "report.json"), json_file(execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-shape-views-native.v1" and report["native_executed"] is True
         and report["torch_executed"] is False and report["model_execution_used"] is False, "native execution provenance")
    expected_sources = {
        "tests/differentiable_view_native_review/protocol.py",
        "tests/differentiable_view_native_review/owner_client.py",
        "tests/rankn_tensor/observer.py", "tests/rankn_tensor/cases.py", "tests/rankn_views/cases.py",
        "tests/rankn_views/observer.py", "tests/rankn_views/owner_cas.py",
    } | {"tests/rankn_shape_views/" + name for name in (
        "native.py", "native_replay.py", "support.py", "build_binding.py", "verify_reference.py",
        "reference.py", "reference_identity.py", "collect_reference.py", "cases.py")}
    need(set(inputs["sources"]) == expected_sources and report["full_pytorch_rewrite_complete"] is False,
         "complete executed source inventory and bounded qualification claim")
    for relative, digest in inputs["sources"].items():
        need(sha((execution / "producer" / relative).read_bytes()) == digest == sha((REPO / relative).read_bytes()),
             "exact executed/replayed source " + relative)
    need("tests/rankn_shape_views/native_replay.py" in inputs["sources"], "retained reader identity")
    binder = module(HERE / "build_binding.py", "views_replay_build_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    for key, value in inputs["build"].items():
        if key != "report_path":
            need(bound[key] == value, "cold build identity " + key)
    need(inputs["build"] == report["build"], "selected cold image")
    reader = module(HERE / "verify_reference.py", "views_replay_reference_reader")
    actual_audit = json.loads(json.dumps(reader.verify(reference, reference.parent / "tests")))
    need(actual_audit == inputs["reference_audit"], "full Torch reference admission, including JSON key normalization")
    observer = module(HERE.parent / "rankn_views/observer.py", "views_replay_physical_owner")
    cas_module = module(HERE.parent / "rankn_views/owner_cas.py", "views_replay_owner_bytes")
    cas = cas_module.Reader(execution / "owner-cas")
    expected_records = json_lines(execution / "cases.jsonl")
    selection = inputs["selected_case_ids"]
    need(inputs["batch_cases"] == 16, "fixed process partition")
    session = None
    done = calls = successes = errors = anomalies = lifetimes = frames = observations = rollback_bytes = session_index = 0
    with gzip.open(reference / "observations.jsonl.gz", "rt") as stream:
        for number, line in enumerate(stream):
            sample = json.loads(line)
            if selection and sample["input"]["id"] not in selection:
                continue
            if session is None:
                name = f"batch-{session_index:04d}"
                session = Session(execution / name, bound, cas, observer, report["sessions"][session_index])
                session.call([], "initialize")
            need(done < len(expected_records), "missing case record")
            count, yes, no, unusual, retained = replay_case(session, sample, number, expected_records[done])
            done += 1
            calls += count
            successes += yes
            errors += no
            anomalies += unusual
            lifetimes += retained
            if done % 16 == 0:
                session.finish()
                frames += session.at
                observations += session.owner_at
                rollback_bytes += session.rollback_bytes
                session = None
                session_index += 1
                if done % 128 == 0:
                    print(json.dumps(dict(stage="pure-shape-view-replay", cases=done, calls=calls)), flush=True)
    if session is not None:
        session.finish()
        frames += session.at
        observations += session.owner_at
        rollback_bytes += session.rollback_bytes
        session_index += 1
    complete = not selection
    if complete:
        need((done, calls, successes, errors, anomalies, lifetimes, session_index, frames, observations) ==
             (1642, 159598, 136966, 22632, 0, 1642, 103, 30945, 55116), "complete finite semantic/physical census")
    else:
        need(done == len(set(selection)), "complete selected smoke population")
    need(len(expected_records) == done and len(report["sessions"]) == session_index, "all cases/processes")
    need(report["cases"] == report["source_release_cases"] == report["stale_public_refusals"] == done
         and report["public_lifetime_cases"] == lifetimes and report["actual_reference_calls"] == calls
         and report["successes"] == successes and report["domain_errors"] == errors
         and report["upstream_anomaly_refusals"] == anomalies
         and report["reference_reported_successes"] == successes + anomalies
         and report["native_domain_refusals"] == errors + anomalies
         and report["complete_frozen_population_semantic_match"] is complete
         and report["logical_output_reads"] == 2 * successes, "exact ordinary finite census")
    need(report["frames"] == frames and report["owner_observations"] == observations
         and report["rollback_bytes"] == rollback_bytes and report["complete_reference_matrix"] is complete, "physical census")
    need(report["status"] == ("PASS_RANKN_SHAPE_VIEWS_ORDINARY_NATIVE_MATRIX" if complete else "PASS_RANKN_SHAPE_VIEWS_NATIVE_SMOKE"), "full/smoke status")
    stored_owners = {path.stem for path in (execution / "owner-cas/owners").iterdir()}
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    need(stored_owners == cas.used_owners and {path.stem for path in block_paths} == cas.used_blocks, "all Owners/blocks consumed")
    store = report["owner_cas"]
    need(store["schema"] == "heptatorch.whole-owner-cas.v1" and store["block_bytes"] == 65536
         and store["unique_owners"] == len(stored_owners) and store["unique_blocks"] == len(block_paths)
         and store["actual_observations"] == observations and store["full_raw_owner_bytes_retained"] is True
         and store["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in block_paths), "evidence store census")
    cumulative_bytes = sum(row["length"] for number in range(session_index)
                           for row in json_lines(execution / f"batch-{number:04d}/owners.jsonl"))
    need(store["cumulative_raw_bytes"] == cumulative_bytes, "observed byte census")
    return dict(status="PASS_RANKN_SHAPE_VIEWS_ORDINARY_PURE_REPLAY" if complete else "PASS_RANKN_SHAPE_VIEWS_NATIVE_SMOKE_REPLAY",
                cases=done, actual_reference_calls=calls, successes=successes, domain_errors=errors,
                reference_reported_successes=successes + anomalies, upstream_anomaly_refusals=anomalies,
                native_domain_refusals=errors + anomalies, complete_frozen_population_semantic_match=complete,
                lifetime_cases=lifetimes, source_release_cases=done,
                stale_public_refusals=done, logical_output_reads=2 * successes,
                native_children=session_index, frames=frames, owner_observations=observations,
                cumulative_owner_bytes=cumulative_bytes, rollback_bytes=rollback_bytes,
                unique_whole_owners=len(stored_owners), unique_raw_blocks=len(block_paths),
                complete_reference_matrix=complete, native_executed=False, torch_executed=False,
                raw_traffic_reconstructed=True, all_physical_owner_bytes_verified=True,
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                execution_report_sha256=sha((execution / "report.json").read_bytes()),
                reader_sha256=sha(Path(__file__).read_bytes()), full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "reference", "build-report", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh replay report")
    report = verify(args.execution.resolve(), args.reference.resolve(), args.build_report.resolve())
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
