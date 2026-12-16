#!/usr/bin/env python3
"""Read every recorded current35 Owner snapshot, transition and original wire frame.

This reader executes no target and imports no Torch. It reuses the exact original
Owner predicates, wire serializers, handle bookkeeping and response parser.
Snapshots contain complete recorded 84-word structures and original whole-Owner
digests. The journal did not save every heap payload byte: this reader does not
claim to reconstruct those bytes or repeat the original Torch arithmetic.
"""
import argparse
import ast
import copy
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(not path.is_symlink(), "ordinary input, not a symlink: " + str(path))
        a = path.stat()
        need(stat.S_ISREG(a.st_mode), "ordinary complete file: " + str(path))
        raw = path.read_bytes()
        b = path.stat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(fields(a) == fields(b) and len(raw) == b.st_size, "input stable during full read")
        pin = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(b.st_mode))
        need(expected is None or pin["sha256"] == expected, "whole expected input SHA: " + str(path))
        need(self.records.setdefault(str(path), pin) == pin, "complete input remains unchanged: " + str(path))
        return raw

    def recheck(self):
        for path, pin in list(self.records.items()):
            self.bind(path, pin["sha256"])


def census(root, inputs):
    rows = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no symlink in complete original evidence tree")
        if path.is_file():
            inputs.bind(path)
            rows[str(path.relative_to(root))] = inputs.records[str(path.absolute())]
        else:
            need(path.is_dir(), "ordinary file or directory in evidence tree")
    return rows


def original_node(raw, name, namespace, filename, proofs):
    tree = ast.parse(raw, filename=str(filename))
    nodes = [x for x in ast.walk(tree) if isinstance(x, (ast.ClassDef, ast.FunctionDef)) and x.name == name]
    need(len(nodes) == 1, "unique complete original definition: " + name)
    node = nodes[0]
    body = ast.get_source_segment(raw.decode(), node)
    need(ast.dump(ast.parse(body).body[0], include_attributes=False) == ast.dump(node, include_attributes=False),
         "entire extracted original definition remains identical")
    exec(compile(ast.Module(body=[copy.deepcopy(node)], type_ignores=[]), str(filename), "exec"), namespace)
    proofs[name] = dict(original_file_sha256=sha(raw), entire_original_AST_sha256=sha(ast.dump(node, include_attributes=False).encode()),
                        source_edits=0, complete_definition_executed_unchanged=True)
    return namespace[name]


def wire_tools(repository, inputs):
    """Load original serializer/identity definitions, with no real native Session.

Only the original ObjectSession transport superclass is a local row holder.
The complete original identity, metadata, relocation, wire hashing and commit
methods execute unchanged. No target can start through that row holder.
"""
    proofs = {}
    bridge_path = repository / "tests/tensor_object_oracle/bridge.py"
    bridge_raw = inputs.bind(bridge_path)
    spec = importlib.util.spec_from_file_location("current35_pure_original_bridge", bridge_path)
    bridge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bridge)
    support_path = repository / "tests/pytorch_oracle.py"
    owned_path = repository / "tests/owned_tensor_oracle/pytorch_owned_tensor_oracle.py"
    support_raw, owned_raw = inputs.bind(support_path, bridge.SUPPORT_SHA), inputs.bind(owned_path, bridge.OWNED_SHA)
    scope = dict(struct=struct, MIB=1 << 20)
    original_node(support_raw, "Program", scope, support_path, proofs)
    scope["original_program"] = scope["Program"]
    original_node(owned_raw, "OwnedProgram", scope, owned_path, proofs)
    scope.update({name: getattr(bridge, name) for name in ("TENSOR_FIELDS", "TENSOR_RESULTS", "RESULT_REF", "typed")})
    scope.update(Path=Path, hashlib=hashlib, sha=sha, trace_directory=None)
    Program = original_node(bridge_raw, "ObjectProgram", scope, bridge_path, proofs)

    class RowOnlySession:
        def __init__(self, row):
            self.row = row

    scope["OriginalSession"] = RowOnlySession
    Session = original_node(bridge_raw, "ObjectSession", scope, bridge_path, proofs)
    history_path = repository / "tests/current_runtime_historical/run.py"
    history_raw = inputs.bind(history_path)
    parse_scope = dict(require=need, struct=struct)
    parse = original_node(history_raw, "parse_response", parse_scope, history_path, proofs)
    frames = original_node(history_raw, "frames", parse_scope, history_path, proofs)
    return Program, Session, parse, frames, proofs


def build_original_program(Program, session, state, event, request):
    """Copy payload bytes from the real request, then run the original encoder.

No expected tensor values are computed. Alignment, every command word and typed
handle relocation must reproduce the complete original request exactly.
"""
    need(request[:8] == b"HTORCH03" and len(request) >= 32, "complete original request header")
    count, declared, reserved = struct.unpack_from("<3Q", request, 8)
    commands = event["commands"]
    need(count == len(commands) and declared == len(request) and reserved == 0 and 32 + 64 * count <= len(request),
         "actual request and journal command census")
    need(all(isinstance(c, list) and len(c) == 8 and all(type(v) is int and 0 <= v < 1 << 64 for v in c) for c in commands),
         "all original logical command words")
    tickets = {t["record"]: t for t in event["tickets"]}
    need(len(tickets) == len(event["tickets"]), "unique creation ticket ordinals")
    program = Program()
    program.known = session.bindings.copy()
    program.next_id, program.generation, program.keep = state
    for index, command in enumerate(commands):
        if index in tickets:
            t = tickets[index]
            need(t["opcode"] == command[0] and type(t["count"]) is int and t["count"] > 0,
                 "exact original creation ticket kind and positive cost")
            logical = program.make(command[0], *command[1:], count=t["count"])
            need(logical == t["logical"], "original client logical creation identity")
        elif command[0] == 33:
            need(command[2:] == [0] * 6, "original graph-reset command shape")
            program.reset_graph(command[1])
        else:
            program.command(command[0], *command[1:])
    need(program.commands == commands and program.produced == {t["logical"]: t["record"] for t in event["tickets"]},
         "entire original logical ledger is reconstructed")
    raw_commands = [list(struct.unpack_from("<8Q", request, 32 + 64 * index)) for index in range(count)]
    start = 32 + 64 * count

    def region(offset, size):
        need(type(size) is int and size >= 0 and start <= offset <= len(request) and size <= len(request) - offset,
             "complete recorded payload region")
        return request[offset:offset + size]

    def indexed_size(offset):
        rank, = struct.unpack("<Q", region(offset, 8))
        need(rank <= 4, "original indexed payload rank")
        dims = struct.unpack("<" + "Q" * rank, region(offset + 8, rank * 8))
        count = 1
        for dimension in dims:
            count *= dimension
        return 8 * (rank + 1 + count)

    actual_to_logical = {actual: logical for logical, actual in session.bindings.items()}
    need(len(actual_to_logical) == len(session.bindings), "injective actual native bindings")
    local_to_logical = {(0xfe000000 | (ordinal + 1)): logical for logical, ordinal in program.produced.items()}
    for index, (command, encoded) in enumerate(zip(commands, raw_commands)):
        code = command[0]
        need(encoded[0] == code, "same actual request command opcode")
        if code == 1 and encoded[7] != command[7]:
            need(command[7] == 0 and command[1] <= 4, "original tensor serialization placeholder")
            size = 4
            for dimension in command[3:3 + command[1]]:
                size *= dimension
            program.blobs[index] = region(encoded[7], size)
        elif code in (24, 25) and encoded[5] != command[5]:
            need(command[5] == 0, "original optimizer configuration placeholder")
            program.configs[index] = region(encoded[5], 48 if code == 24 else 40)
        elif code in (30, 31, 34, 35, 36, 37):
            field = {30: 4, 31: 3, 34: 2, 35: 2, 36: 4, 37: 4}[code]
            if encoded[field] == command[field]:
                continue
            need(command[field] == 0, "original indexed/join payload placeholder")
            offset = encoded[field]
            if code == 30:
                payload = region(offset, command[3] * 8)
            elif code in (31, 36, 37):
                payload = region(offset, indexed_size(offset))
            else:
                total, = struct.unpack("<Q", region(offset, 8))
                words = list(struct.unpack("<" + "Q" * total, region(offset + 8, total * 8)))
                logicals = [local_to_logical.get(value, actual_to_logical.get(value, value)) for value in words]
                payload = struct.pack("<" + "Q" * (total + 1), total, *logicals)
            program.extra.append((index, field, payload))
    need(program.encode() == request, "every complete wire byte reproduced by the original unchanged encoder")
    return program


def replay_case(row, observed, suite, owner, Program, Session, parse, frames, inputs):
    case = row["case"]
    key = sha(case.encode())[:16]
    journal, wire = suite / "observer/owners" / key, suite / "wire" / key
    need({p.name for p in journal.iterdir()} == {"events.json", "snapshots.jsonl.gz"}, "whole journal file census")
    need({p.name for p in wire.iterdir()} == {"requests.frames.bin", "responses.frames.bin"}, "whole original wire file census")
    events = json.loads(inputs.bind(journal / "events.json"))
    packed = inputs.bind(journal / "snapshots.jsonl.gz")
    snapshots, expanded, canonical_bytes = {}, 0, 0
    with gzip.GzipFile(fileobj=io.BytesIO(packed), mode="rb") as stream:
        for line in stream:
            expanded += len(line)
            saved = json.loads(line)
            need(set(saved) == {"sha256", "snapshot"} and owner.canonical(saved) + b"\n" == line,
                 "entire exact canonical original snapshot line")
            value = saved["snapshot"]
            raw = owner.canonical(value)
            canonical_bytes += len(raw)
            digest = saved["sha256"]
            need(digest == sha(raw) and digest not in snapshots, "all unique content-addressed complete snapshots")
            need(value["source_sha256"] == SOURCE and value["native_sha256"] == IMAGE and
                 value["profile"] == observed["profile"] and value["schema"] == observed["schema"],
                 "same actual image and complete snapshot profile")
            need(isinstance(value["full_sha256"], str) and len(value["full_sha256"]) == 64 and
                 all(c in "0123456789abcdef" for c in value["full_sha256"]), "original recorded full-Owner digest")
            owner.verify_snapshot(value)
            snapshots[digest] = value
    request_path, response_path = wire / "requests.frames.bin", wire / "responses.frames.bin"
    request_raw, response_raw = inputs.bind(request_path), inputs.bind(response_path)
    requests, responses = frames(request_path, b"HTOWNR01"), frames(response_path, b"HTOWNS01")
    need(len(events) == len(requests) == len(responses) == row["frames"] == observed["frames_checked"] and events,
         "complete case request/response/event/report population")
    need(len(request_raw) == row["request_bytes"] and len(response_raw) == row["response_bytes"], "all original transport bytes")
    session = Session(dict(case=case))
    state = (1, 0, 0)
    used, previous = set(), None
    total_program = total_private = rollbacks = rollback_lengths = endpoint_lengths = 0
    events_result_sha = hashlib.sha256()
    for number, (event, request, response) in enumerate(zip(events, requests, responses), 1):
        need(set(event) == {"before", "after", "tickets", "commands", "expected_status", "result", "error"} and event["error"] is None,
             "every original event is complete and has no observer error")
        need(event["before"] in snapshots and event["after"] in snapshots, "both whole recorded Owner endpoints exist")
        before, after = snapshots[event["before"]], snapshots[event["after"]]
        used.update((event["before"], event["after"]))
        if previous is None:
            need(before["length"] == 0 and before["pointer"] == 0 and before["full_sha256"] == sha(b""),
                 "empty initial native Owner")
        else:
            need(event["before"] == previous, "complete previous after equals next before, including pointer and digest")
        previous = event["after"]
        status, records = parse(response)
        need(type(event["expected_status"]) is int and status == event["expected_status"], "actual native frame status equals journal")
        program = build_original_program(Program, session, state, event, request)
        session._v3_begin(program, request)
        session._v3_trace(b"HTOWNR01" + struct.pack("<Q", len(request)) + request, response)
        if status == 0:
            need(len(records) == len(event["commands"]), "complete successful response record population")
            for index, record in enumerate(records):
                need(record["opcode"] == event["commands"][index][0], "same original command and response opcode")
                session._v3_record(program, index, record["opcode"], record["value"], record["payload"])
            session._v3_commit(program)
            state = (program.next_id, program.generation, program.keep)
        checked = owner.verify_transition(before, after, event["tickets"], event["commands"], status)
        need(checked == event["result"] and checked["status"] == "PASS", "entire original Owner transition result reproduced")
        events_result_sha.update(owner.canonical(checked) + b"\n")
        total_program += checked["created_program_nodes"]
        total_private += checked["created_private_G"]
        rollbacks += int(checked["failed_frame"])
        rollback_lengths += before["length"] if checked["failed_frame"] else 0
        endpoint_lengths += before["length"] + after["length"]
    need(used == set(snapshots), "every saved complete snapshot is used; none missing or extra")
    need(total_program == observed["program_created_nodes"] and total_private == observed["private_G_created_nodes"]
         and rollback_lengths == observed["full_owner_rollback_bytes"], "all per-case original Owner counters reproduced")
    need(state[0] == observed["final_logical_next_id"] and after["header"]["incarnation"] == observed["final_native_incarnation"],
         "final original logical ledger and actual incarnation join")
    need(events[-1]["commands"] == [[54, 0, 0, 0, 0, 0, 0, 0]] and status == 0 and len(records) == 1 and
         records[0]["value"] == 1 and len(records[0]["payload"]) == 96, "original final stats frame")
    stats = list(struct.unpack("<12Q", records[0]["payload"]))
    need(stats == owner.verify_snapshot(after)["stats"] == row["v3_bridge"]["final_native_stats"] and
         stats[11] == observed["final_native_high_water"], "every original final stats word equals the recorded Owner")
    bridge = session.row["v3_bridge"]
    for name, value in bridge.items():
        need(row["v3_bridge"][name] == value, "full original bridge field reproduced: " + name)
    need(row["v3_bridge"]["native_node_sequence_matches_logical_creation_count"] == (stats[11] == state[0] - 1),
         "preserve original logical/high-water diagnostic")
    return dict(case=case, frames=len(events), unique_snapshots=len(snapshots), endpoint_checks=2 * len(events),
        snapshot_jsonl_bytes=expanded, snapshot_canonical_bytes=canonical_bytes,
        snapshot_compressed_bytes=len(packed), recorded_endpoint_Owner_lengths=endpoint_lengths,
        program_created_nodes=total_program, private_G_created_nodes=total_private,
        refusal_frames=rollbacks, recorded_full_rollback_lengths=rollback_lengths,
        request_bytes=len(request_raw), response_bytes=len(response_raw),
        actual_typed_bindings=len(bridge["actual_typed_bindings"]), raw_metadata_records=len(bridge["raw_metadata_records"]),
        ordered_wire_sha256=bridge["ordered_wire_sha256"], original_transition_results_sha256=events_result_sha.hexdigest(),
        all_original_snapshot_and_transition_predicates_executed=True,
        entire_request_serialization_and_original_identity_projection_reproduced=True,
        gzip_EOF_verified=True, whole_heap_bytes_reconstructed=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "records", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated pure reader with all assertions enabled")
    need("torch" not in sys.modules, "pure reader starts without Torch")
    attempts = []

    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp"}:
            attempts.append(event)
            raise RuntimeError("no process launch in independent Owner journal reader")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import in independent Owner journal reader")

    sys.addaudithook(audit)
    repository, records = a.repository.resolve(strict=True), a.records.resolve(strict=True)
    output = a.output.absolute()
    need(not output.is_relative_to(records) and not output.is_relative_to(repository), "fresh separate output outside frozen source and records")
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    result = dict(schema="heptatorch.unified2662.current35.complete-recorded-journal-replay.v1", status="RUNNING",
        native_executed=False, Torch_executed=False, original_records_modified=False,
        numerical_arithmetic_reexecuted=False, whole_unrecorded_heap_bytes_reconstructed=False,
        full_pytorch_rewrite_complete=False, failures=[])
    original_census = None
    try:
        inputs.bind(__file__)
        sys.path.insert(0, str(HERE))
        from derivation import verify as verify_replay_source
        replay_source_proof = verify_replay_source()
        for name, row in replay_source_proof["current_inputs"].items():
            need(len(inputs.bind(HERE / name, row["sha256"])) == row["bytes"], "every whole current replay source")
        lock = json.loads(inputs.bind(HERE / "original-inputs.json"))
        for path, pin in lock["sources"].items():
            raw = inputs.bind(repository / path, pin["sha256"])
            need(len(raw) == pin["bytes"], "every whole frozen producer dependency")
        original_census = census(records, inputs)
        primary_raw = inputs.bind(records / "report.json")
        primary = json.loads(primary_raw)
        original_root = Path(lock["native_records"]).resolve(strict=True)
        need(inputs.bind(original_root / "report.json") == primary_raw,
             "complete copied or original native qualification remains byte identical")
        gate = Path(lock["current_gate"]).resolve(strict=True)
        need(repository == Path(lock["repository"]).resolve(strict=True), "exact unchanged original dependency repository")
        sys.path.insert(0, str(repository / "tests"))
        sys.path.insert(0, str(gate))
        import binding
        import observer
        import admission
        import verify_migration
        import worker
        source_proof = verify_migration.verify()
        build_directory = Path(lock["build_directory"]).resolve(strict=True)
        build_sha = sha(inputs.bind(build_directory / "build.json"))
        need(build_sha == lock["expected_build_sha256"] == primary["actual_build_sha256"],
             "same complete frozen2662 cold build")
        need(primary["source_sha256"] == SOURCE and primary["native_sha256"] == IMAGE,
             "same actual native/source pair, no predecessor runtime result transfer")
        primary_qualification = admission.qualify_current35(primary, build_sha, original_root, inputs)
        for path, row in primary["checked_inputs"].items():
            raw = inputs.bind(path, row["sha256"])
            need(len(raw) == row["bytes"] and inputs.records[str(Path(path).absolute())]["mode"] == row["mode"],
                 "all complete inputs actually bound by the native gate")
        native_stage = json.loads(inputs.bind(records / "native-stage.json"))
        need(native_stage["whole_gate_source_inverses"] == source_proof and
             native_stage["status"] == "PASS" and native_stage["changed_inputs"] == [] and
             native_stage["reference_or_numeric_assertions_changed"] is False,
             "same full16-to-original11 source proof used by the actual native producer")
        built, bodies = binding.bind_build(build_directory, build_sha, inputs)
        owner, adaptation = observer.configure(built, bodies, build_directory, inputs)
        suite = records
        need(json.loads(inputs.bind(suite / "identity-adapter.json")) == adaptation,
             "entire original native Owner adaptation reproduced")
        worker_raw = inputs.bind(gate / "worker.py", lock["gate_sources"]["worker.py"]["sha256"])
        worker_proof = dict(whole_current_worker_sha256=sha(worker_raw),
            original11_gate_inverse=source_proof, complete_original_worker_unchanged=True)
        strict = output / "strict-original-report-check"
        strict.mkdir()
        wrapped = json.loads(inputs.bind(suite / "observer-report.json"))
        original_bound_path = Path(wrapped["original_oracle_report"]["path"]).resolve(strict=True)
        need(original_bound_path == original_root / "original-report.json" and
             inputs.bind(original_bound_path, wrapped["original_oracle_report"]["sha256"]) == inputs.bind(suite / "original-report.json"),
             "private copy is byte-identical to the original strict checker's explicitly bound report path")
        strict_proof = worker.check_original_report(original_bound_path, suite / "observer-report.json",
            dict(native_sha256=IMAGE, source_sha256=SOURCE, name=observer.NAME), strict, inputs)
        strict_proof.update(original_report_absolute_path_predicate_preserved=True,
                            entire_local_report_copy_equals_original_bound_report=True)
        original = json.loads(inputs.bind(suite / "original-report.json"))
        rows, observed = original["rows"], wrapped["observer_cases"]
        need(len(rows) == len(observed) == original["cases"] == 35 and original["frames"] == 6344 and
             [r["case"] for r in rows] == [r["case"] for r in original["case_plan"]] == [r["case"] for r in observed] and
             len({r["case"] for r in rows}) == 35, "complete ordered original35 population and every observer row")
        expected = {sha(r["case"].encode())[:16] for r in rows}
        need({p.name for p in (suite / "observer/owners").iterdir()} == expected and
             {p.name for p in (suite / "wire").iterdir()} == expected, "all35 exact journal and wire directories, no extras")
        Program, Session, parse, frames, definitions_proof = wire_tools(repository, inputs)
        checked_rows = []
        for row, watched in zip(rows, observed):
            own = dict(watched)
            own.pop("case")
            need(row["private_node_observer"] == own and watched["status"] == row["status"] == "PASS" and
                 watched["eof_exit_assertions_executed"] is True and watched["post_close_parameter_version_assertions_executed"] is True,
                 "complete per-case original report and observer equality")
            checked_rows.append(replay_case(row, watched, suite, owner, Program, Session, parse, frames, inputs))
            print(json.dumps(dict(case=row["case"], frames=checked_rows[-1]["frames"], status="PASS_COMPLETE_RECORDED_JOURNAL")), flush=True)
        count_fields = ("frames", "unique_snapshots", "endpoint_checks", "snapshot_jsonl_bytes", "snapshot_canonical_bytes", "snapshot_compressed_bytes",
                        "recorded_endpoint_Owner_lengths", "program_created_nodes", "private_G_created_nodes", "refusal_frames", "recorded_full_rollback_lengths",
                        "request_bytes", "response_bytes", "actual_typed_bindings", "raw_metadata_records")
        counts = {key: sum(row[key] for row in checked_rows) for key in count_fields}
        need(counts["frames"] == 6344 and counts["endpoint_checks"] == 12688, "entire fixed35 frame and endpoint denominator")
        after, after_bodies = binding.bind_build(build_directory, build_sha, inputs)
        need(after == built and after_bodies == bodies and verify_migration.verify() == source_proof and verify_replay_source() == replay_source_proof, "same complete build proof and entire source inverse after pure replay")
        result.update(status="PASS_COMPLETE_UNIFIED2662_CURRENT35_RECORDED_OWNER_AND_WIRE_REPLAY", cases=35,
            counts=counts, rows=checked_rows, source_sha256=SOURCE, native_sha256=IMAGE,
            source_derivation=source_proof, replay_source_derivation=replay_source_proof,
            original_primary_qualification=primary_qualification,
            full_private_installation_before_and_after_claimed=False,
            original_owner_adapter=adaptation,
            unchanged_wire_definition_proofs=definitions_proof, original_worker_derivation=worker_proof,
            original_strict_report_checker=strict_proof, complete_build_before=built, complete_build_after=after,
            original_report=inputs.records[str((suite / "original-report.json").absolute())],
            complete_original_snapshot_and_transition_predicates_executed=True,
            every_original_wire_byte_reserialized_and_hash_joined=True,
            complete_recorded_84_word_structures_replayed=True,
            original_283_absolute_Version_differences_preserved=True,
            original_backward_graph_retention_OPEN_preserved=True,
            original_actual_numeric_qualification_bound_but_not_reexecuted=True)
    except BaseException as error:
        result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            inputs.recheck()
            if original_census is not None:
                need(census(records, inputs) == original_census, "complete original file census unchanged after reader")
            need(not attempts and "torch" not in sys.modules, "no native process or Torch import during complete replay")
            result.update(all_complete_inputs_unchanged=True, all_original_records_unchanged=True, process_launch_attempts=attempts)
        except BaseException as error:
            result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if result["failures"]:
            result["status"] = "FAIL_UNIFIED2662_CURRENT35_RECORDED_JOURNAL_REPLAY"
        result["inputs"] = inputs.records
        result["original_census"] = original_census
        dump(output / "report.json", result)
    print(json.dumps({k: result[k] for k in ("status", "cases", "counts", "failures") if k in result}), flush=True)
    return 0 if result["status"].startswith("PASS_") and not result["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
