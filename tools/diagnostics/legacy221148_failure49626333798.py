#!/usr/bin/env python3
"""Read the exact failed2345 legacy148 artifact, its actual refusal frame, complete Owner CAS and source."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49626333798
ARTIFACT = 16927911605
HEAD = "37e44d1a56647d7e8ec47cfaa954d789dcb18a49"
ZIP_BYTES = 2217922973
ZIP_SHA = "ac6528ecd25812d936c3689b813446da2c0dc7ee78fe6b9edbfd6868965f4bb0"
TAR_BYTES = 4942305280
TAR_SHA = "aa44352182597ffd2056da92750a0e456b7a8e8104e85f20153e492bedf7466e"
MEMBERS = 111968
ELF_BYTES = 8888320
ELF_SHA = "5a8da3841523a23e05d8b93ff69320146ff3d2c3d49c459316461cd89a165c12"
SOURCE_SHA = "f68cb81800bde1054ef55720ff374e2f8def42c2c3ec6873570325fb924a1923"
PREFIX = "runner-temp/hia-combined-legacy221/"
NATIVE = PREFIX + "evidence/same-image/native/legacy221148/gate/native/"
PRODUCER = PREFIX + "evidence/same-image/native/legacy221148/gate/producer/"
MAX_SELECTED_BYTES = 256 << 20
SOURCE_PINS = {
    "tests/typed_backward_chain_v1/README.md": "cba0706743ccb789ee4c69f34dbe49f04f42b147196d0220ece6c33031834742",
    "tests/typed_backward_chain_v1/build_binding.py": "3a32b6fcb04d81a3a3d581aaf98de598eef143207da1daa0e27a28252b46b36d",
    "tests/typed_backward_chain_v1/cases.py": "8e04dd64ee65569eca3c961ede57933a3b25ca75092169cfaa415fc654c95511",
    "tests/typed_backward_chain_v1/collect.py": "5fccf47996c83bc9c2dfbe5fb30ba3960f3c417078009494b521e05fcd6dc60a",
    "tests/typed_backward_chain_v1/execution_support.py": "83a86e52ab28928ddec37a25da838fb6e5d193311dcd3f0eeb61f3552587b5df",
    "tests/typed_backward_chain_v1/gate.py": "6dcf557df0225bf24b45bfab1b2981d1b0d7bc212ebfc47f983b13dea639bb73",
    "tests/typed_backward_chain_v1/gradient_observer.py": "657529c786f0d3c776fada749c69174ed2a6877c89581885556b8fde343d5c77",
    "tests/typed_backward_chain_v1/model.py": "b2f4fd370a2b9916535be493b9708cf20d3573e9dfe9eaf55d7cd7bf912db87c",
    "tests/typed_backward_chain_v1/observer221.py": "f2315daaa3018aae680ca1150893c6e5b71aa09526adeffb561d4d4006bd1ec1",
    "tests/typed_backward_chain_v1/qualify.py": "262c1a4078a34237f193d73ac3d59ea2d2ad16a3e76b6dcc0d582dabb6db6609",
    "tests/typed_backward_chain_v1/read_record.py": "928c52c7ed650c464b24f651242233259a20728cc180b18f418088010c0fb62f",
    "tests/typed_backward_chain_v1/recipes.jsonl": "e6c9e191e1438a80f05467418c12ff0ac973f61ac8c2d229d2b5adb8af4c5f87",
    "tests/typed_backward_chain_v1/reference.py": "de2e335c89f93f804f2112e7d00e43707e59ada8b27ff334d50c7a587d74a51c",
    "tests/typed_backward_chain_v1/reference_binding.py": "18a0d64939cfb171ee30b979d105fc2995384b66dd5fe7ce1a1cd2171ba05eda",
    "tests/typed_backward_chain_v1/run.py": "5056c4206bd8cfa1209b6dca5235a3a66bc9ca87b42f91485204943720979cd9",
    "tests/typed_backward_chain_v1/run_original136.py": "a6c14455c2982946b46a48a364e1664e9859a5aa461a54fa9990795a024e6ccf",
    "tests/typed_backward_chain_v1/snapshot.py": "7862eaecf6b9a3cb404c7aeb04785d95b1941347627686a71efdb710ec4800e7",
    "tests/typed_backward_chain_v1/support.py": "7950e938fc797263b96524828357f22808967f191aa7f5736e6a917138eb52c8",
    "tests/typed_backward_chain_v1/validate_reference.py": "d5de51b25bd4153bf4be2fe6d9870444b551479b77bba3ea6db92e9519f39822",
    "tests/typed_view_vjp_common_v1/original/native.py": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "tests/typed_view_vjp_common_v1/original/replay.py": "c505636e26328c1adcfe24b5932560101ab82b7fe00a7cf5bd295ce8f8fbe1b2",
    "tests/typed_view_vjp_common_v1/original/evidence.py": "3d9e0048dc0c5416efa9882a83d5c6a8e2898d43b43391ce807d02307af3087a",
    "tests/typed_view_vjp_common_v1/original/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/typed_view_vjp_common_v1/original/wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tools/current_runtime/typed_backward_ieee_v1/compose.py": "acbd8734dd94f24806721513ea13dcca28860f46bf895f59d46e6326d909f1e2",
    "tests/combined_legacy221_v1/source-lock.json": "4b5410f80bef57c8328b8202105fda6348742fb0b40daf5f71be2fc5685a387c",
    "tests/typed_view_vjp_common_v1/original/wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/typed_backward_ieee_v1/scenarios.py": "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df",
    "tests/typed_backward_ieee_v1/run.py": "2b9ad6a761e8382353036daaa309af6fb7eb7476a2309bb9c60061b2270d59c3",
    "tests/typed_backward_ieee_v1/reference.py": "2d587a7e3558579de4e983c16ff5b42ddda670bd9990f66490ee5dc46ab06ffa"
}

SELECTED = {
    PREFIX + "application/candidate.json": "application-candidate.json",
    PREFIX + "application/native/build.json": "application-build.json",
    PREFIX + "application/native/heptatorch": "exact-image/heptatorch",
    PREFIX + "application/composed/aggregate.hepta": "exact-image/aggregate.hepta",
    PREFIX + "application/composed/source-admission.json": "source-admission.json",
    PREFIX + "evidence/same-image/report.json": "coordinator-report.json",
    PREFIX + "evidence/same-image/native/legacy221148/report.json": "legacy-entry-report.json",
    NATIVE + "report.json": "original-native-report.json",
    NATIVE + "reference-observations.jsonl": "original-reference-observations.jsonl",
    NATIVE + "reference-report.json": "original-reference-report.json",
    NATIVE + "reference-recipes.jsonl": "original-reference-recipes.jsonl",
    PREFIX + "evidence/same-image/native/legacy221148/gate/processes/native148/runner.json": "original-native-process.json",
    PREFIX + "evidence/same-image/native/legacy221148/gate/processes/native148/runner.stdout": "original-native-process.stdout",
    PREFIX + "evidence/same-image/native/legacy221148/gate/processes/native148/runner.stderr": "original-native-process.stderr",
}
SELECTED.update({"workspace/" + path: "original-source/" + path for path in SOURCE_PINS})

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def emit(value):
    print(json.dumps(value, sort_keys=True, allow_nan=False), flush=True)


class StripRedirectAuthorization(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        need(urllib.parse.urlsplit(target).scheme == "https", "HTTPS artifact redirect")
        redirected = super().redirect_request(request, response, code, message, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        data = self.stream.read(count)
        self.hash.update(data)
        self.size += len(data)
        return data



def load_fixed(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    need(spec is not None and spec.loader is not None, "complete Python source loader")
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def diagnose(root, failed_name):
    original = root / "original-source"
    identities = {}
    for name, expected in SOURCE_PINS.items():
        raw = (original / name).read_bytes()
        need(digest(raw) == expected, "whole pinned original source: " + name)
        identities[name] = dict(bytes=len(raw), sha256=expected)
    entry = json.loads((root / "legacy-entry-report.json").read_bytes())
    native = json.loads((root / "original-native-report.json").read_bytes())
    coordinator = json.loads((root / "coordinator-report.json").read_bytes())
    need(entry["status"] == "FAIL_CURRENT2345_ORIGINAL_LEGACY221_ALL148"
         and coordinator["status"] == "FAIL_CURRENT2345_WITH_ORIGINAL_LEGACY221_POPULATIONS"
         and native["status"] == "FAIL" and native["native_sha256"] == ELF_SHA,
         "original coordinator, entry and child retain their actual failed statuses")
    children = native["children"]
    need([row["geometry_index"] for row in children] == list(range(len(children)))
         and 0 <= len(children) < 148
         and failed_name == "case-" + str(len(children)).zfill(6),
         "failed directory follows the complete recorded case prefix")
    chain = original / "tests/typed_backward_chain_v1"
    for name in ("gate.py", "cases.py", "model.py", "reference.py", "qualify.py"):
        need((root / "executed-producer" / name).read_bytes() == (chain / name).read_bytes(),
             "original complete actually executed numerical producer: " + name)
    old_path = list(sys.path)
    old_modules = {name: sys.modules.get(name) for name in ("support", "cases", "model")}
    try:
        sys.path.insert(0, str(chain))
        for name in old_modules:
            sys.modules.pop(name, None)
        model = load_fixed(chain / "model.py", "model")
        cases = sys.modules["cases"]
        raw = (root / "original-reference-observations.jsonl").read_bytes()
        reference_report = json.loads((root / "original-reference-report.json").read_bytes())
        recipes = (root / "original-reference-recipes.jsonl").read_bytes()
        need(recipes == (chain / "recipes.jsonl").read_bytes(), "complete original frozen148 recipes")
        validation = model.validate(raw, reference_report, recipes)
        rows = [json.loads(line) for line in raw.splitlines()]
        failed_row = rows[len(children)]
        plan = cases.plan(failed_row["spec"])
    finally:
        sys.path[:] = old_path
        for name, value in old_modules.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value
    dump(root / "failed-original-reference-row.json", failed_row)
    common = original / "tests/typed_view_vjp_common_v1/original"
    evidence = load_fixed(common / "evidence.py", "failure148_original_evidence")
    observe = load_fixed(common / "observer.py", "failure148_original_observer")
    wire = load_fixed(common / "wire/protocol.py", "failure148_original_wire")
    case = root / "failed-case"
    observations = evidence.jsonfile(case / "observations.json")
    events = evidence.jsonfile(case / "events.json")
    objects = evidence.jsonfile(case / "owner-objects.json")
    transport_path = case / "transport/transport.json"
    transport = evidence.jsonfile(transport_path) if transport_path.exists() else None
    requests = evidence.frames(evidence.read(case / "transport/requests.frames.bin"), b"HTOWNR01")
    responses = evidence.frames(evidence.read(case / "transport/responses.frames.bin"), b"HTOWNS01")
    frames = observations["frames"]
    need(0 < len(requests) == len(responses) == len(frames),
         "complete retained failed-child request, response and observation populations")
    # The original Run.failure saves captures and closes stdin, but never calls
    # OwnerSession.finish, the only writer of transport.json. Its absent receipt
    # cannot be reconstructed into an actual PID or EOF assertion.
    if transport is not None:
        need(set(transport) == {"pid", "frames", "executable_sha256", "rows", "exit_code",
                                "responses_before_stdin_eof"}
             and type(transport["pid"]) is int and transport["pid"] > 0
             and transport["frames"] == len(frames) and transport["executable_sha256"] == ELF_SHA
             and type(transport["exit_code"]) is int
             and transport["responses_before_stdin_eof"] is True,
             "any retained original transport receipt has its complete exact schema and image identity")
        need(len(transport["rows"]) == len(requests), "every retained transport receipt row")
        for i, (row, response) in enumerate(zip(transport["rows"], responses), 1):
            need(row == dict(frame=i, pid=transport["pid"], response_bytes=len(response), stdin_open=True)
                 and row["stdin_open"] is True, "actual retained response-before-stdin-close receipt")
    principal = {"observations.json", "events.json", "owner-objects.json",
                 "transport/requests.frames.bin", "transport/responses.frames.bin"}
    if transport is not None:
        principal.add("transport/transport.json")
    need(evidence.file_census(case) == principal | {row["file"] for row in objects.values()},
         "every failed-case physical file is a complete principal or declared Owner CAS object")
    owner_bytes = {}
    for key, row in objects.items():
        need(re.fullmatch(r"[0-9a-f]{64}", key) is not None
             and set(row) == {"file", "bytes", "sha256", "compressed_bytes", "compressed_sha256"}
             and row["sha256"] == key and row["file"] == "owners/" + key + ".bin.gz",
             "complete original Owner CAS schema and path")
        body = evidence.decode_gzip(case / row["file"], row["bytes"], key,
                                   row["compressed_bytes"], row["compressed_sha256"], 64 << 20)
        if body:
            observe.Memory(body)
        owner_bytes[key] = body
    need(len(owner_bytes) == len(objects), "all complete Owner bytes decoded with CRC and SHA")
    owner_events, exchanges, seen_owners = [], [], set()
    position = 0
    for event in events:
        if event["kind"] == "owner":
            need(set(event) == {"kind", "label", "frame", "pointer", "length", "live", "sha256", "file"}
                 and event["frame"] == position and event["sha256"] in objects
                 and event["live"] == 1 and event["length"] == len(owner_bytes[event["sha256"]])
                 and event["file"] == objects[event["sha256"]]["file"]
                 and (event["pointer"] == 0) == (event["length"] == 0),
                 "full Owner record at its exact ordered exchange boundary")
            owner_events.append({key: value for key, value in event.items() if key != "kind"})
            seen_owners.add(event["sha256"])
        else:
            need(event["kind"] == "exchange" and position < len(requests), "exact owner/exchange event census")
            need(event == dict(kind="exchange", frame=position+1,
                 request_bytes=len(requests[position]), response_bytes=len(responses[position]),
                 request_sha256=digest(requests[position]), response_sha256=digest(responses[position])),
                 "every complete exchange has its exact raw request and response")
            position += 1
            exchanges.append(event)
    need(position == len(requests) and owner_events == observations["owners"] and seen_owners == set(objects),
         "all frames, all recorded Owners and every complete CAS object consumed")
    decoded, mismatches = [], []
    for ordinal, (request, response, recorded) in enumerate(zip(requests, responses, frames), 1):
        need(len(request) >= 32, "complete object packet header")
        magic, count, size, reserved = struct.unpack_from("<8s3Q", request)
        need(magic == b"HTORCH03" and size == len(request) and reserved == 0
             and 32 + 64 * count <= len(request), "complete literal request packet and command table")
        commands = [list(struct.unpack_from("<8Q", request, 32+64*i)) for i in range(count)]
        status, result = wire.parse(response)
        need(recorded["frame"] == ordinal and recorded["commands"] == count
             and recorded["observed_status"] == status
             and recorded["request_sha256"] == digest(request)
             and recorded["response_sha256"] == digest(response),
             "full original frame metadata matches raw bytes")
        row = dict(frame=ordinal, label=recorded["label"], expected_status=recorded["expected_status"],
            observed_status=status, commands=commands, request_bytes=len(request),
            request_sha256=digest(request), request_payload_hex=request[32+64*count:].hex(),
            response_bytes=len(response), response_sha256=digest(response),
            records=[dict(opcode=item["opcode"], value=item["value"], payload_hex=item["payload"].hex())
                     for item in result])
        decoded.append(row)
        if status != recorded["expected_status"]:
            mismatches.append(row)
    need(len(mismatches) == 1 and mismatches[0] == decoded[-1]
         and mismatches[0]["label"] == "declared-native-domain-refusal"
         and mismatches[0]["expected_status"] == 7 and mismatches[0]["observed_status"] == 0,
         "one exact final original status0-versus7 failure, no invented successful remainder")
    failure = mismatches[0]
    need(len(failure["commands"]) == len(failure["records"]) == 1, "one complete failed assertion command")
    command = failure["commands"][0]
    need(command[:3] == [221, 1, 1] and command[6:] == [0, 0]
         and failure["records"][0]["opcode"] == 221, "actual221 retained-backward request and successful response")
    before_rows = [row for row in owner_events
                   if row["label"] == failure["label"] + "-before" and row["frame"] == failure["frame"]-1]
    after_rows = [row for row in owner_events
                  if row["label"] == failure["label"] + "-after" and row["frame"] == failure["frame"]]
    need(len(before_rows) == 1 and len(after_rows) <= 1, "exact retained Owner bounds of failed assertion")
    before = before_rows[0]
    memory = observe.Memory(owner_bytes[before["sha256"]])
    def tensor_physical(handle):
        public = memory.row(1, handle)
        node = memory.node(public[6])
        storage, raw_storage = memory.storage(node[27])
        return dict(handle=handle, public_row=list(public), descriptor=list(node),
                    storage_row=list(storage), storage_hex=raw_storage.hex(),
                    version_row=list(memory.row(3, node[28])))
    target = tensor_physical(command[3])
    seed = tensor_physical(command[4])
    seed_snapshot = None
    if not seed["descriptor"][4] and not seed["descriptor"][3]:
        seed_snapshot = observe.Memory(owner_bytes[before["sha256"]]).tensor(command[4])
        need(seed_snapshot["physical_hex"] == failed_row["spec"]["seed"]["physical_hex"],
             "actual complete seed Storage equals original recipe")
    dump(root / "failed-frame-physical-before.json",
         dict(owner=before, target=target, seed=seed, seed_snapshot=seed_snapshot,
              after_owner_retained=bool(after_rows), after_owner_rows=after_rows,
              absent_after_owner_is_not_synthetic_gradient_evidence=True))
    source = (root / "exact-image/aggregate.hepta").read_bytes()
    need(digest(source) == SOURCE_SHA, "whole original actual2345 HIA source")
    parsed = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    functions = {match[1].decode(): match[0] for match in parsed}
    need(len(parsed) == len(functions) == 2345, "complete original2345 unique function census")
    names = ("tb221_command", "tb221_backward", "tb220_seed_finite", "tb_ieee_seed_readable",
             "tb220_accumulation_pass", "tb_ieee_accumulation_pass")
    bodies = {name: functions[name] for name in names}
    source_root = root / "exact-native-functions"
    source_root.mkdir()
    for name, body in bodies.items():
        (source_root / (name + ".hepta")).write_bytes(body)
    original_reader = bodies["tb220_seed_finite"]
    renamed = original_reader.replace(b"fn tb220_seed_finite(", b"fn tb_ieee_seed_readable(", 1)
    predicate = re.compile(rb'  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"tb220_finite_word"\}\n')
    finite = list(predicate.finditer(renamed))
    need(len(finite) == 1, "one complete original finite-word predicate")
    old_gate = finite[0][0]
    new_gate = b"  " + finite[0][1] + b':u64 = const() {"value":1}\n'
    expected_reader = renamed.replace(old_gate, new_gate, 1)
    need(expected_reader == bodies["tb_ieee_seed_readable"]
         and expected_reader.replace(new_gate, old_gate, 1).replace(
             b"fn tb_ieee_seed_readable(", b"fn tb220_seed_finite(", 1) == original_reader,
         "actual source's IEEE seed reader is the exact original address reader with one explicit value-domain extension")
    calls = re.findall(rb'"function"\s*:\s*"([^"]+)"', bodies["tb221_backward"])
    need(calls.count(b"tb_ieee_seed_readable") == 1
         and calls.count(b"tb_ieee_accumulation_pass") == 2
         and b"tb220_seed_finite" not in calls and b"tb220_accumulation_pass" not in calls,
         "actual current221 caller routes one seed read and both passes through the inherited IEEE functions")
    ieee = load_fixed(original / "tests/typed_backward_ieee_v1/scenarios.py", "failure148_original_ieee_scenarios")
    migrated_rows = [row for row in ieee.rows() if row["opcode"] == 221
                     and row.get("legacy_index") == failed_row["spec"]["index"]]
    migration = None
    if migrated_rows:
        need(len(migrated_rows) == 1, "unique historical IEEE migration entry")
        scenario = migrated_rows[0]
        fixture = ieee.fixture(scenario)
        spec = failed_row["spec"]
        def native_geometry(g):
            return dict(shape=g["shape"], strides=g["strides"], offset=g["storage_offset_elements"])
        need(scenario["dtype"] == spec["base"]["dtype"]
             and all(fixture["base"][key] == value for key, value in native_geometry(spec["base"]).items())
             and ieee.packed(fixture["base"]["words"]).hex() == spec["base"]["physical_hex"]
             and len(fixture["views"]) == len(spec["views"])
             and all(all(current[key] == value for key, value in native_geometry(old).items())
                     for current, old in zip(fixture["views"], spec["views"]))
             and all(fixture["seeds"][0][key] == value for key, value in native_geometry(spec["seed"]).items())
             and ieee.packed(fixture["seeds"][0]["words"]).hex() == spec["seed"]["physical_hex"],
             "existing named IEEE migration uses the exact original base, every view and complete seed recipe")
        migration = dict(name=scenario["name"], opcode=scenario["opcode"], dtype=scenario["dtype"],
            legacy_index=scenario["legacy_index"], exact_original_geometry_and_seed=True,
            fixture=fixture, historical_migrations=ieee.MIGRATIONS,
            migration_is_existing_source_definition_not_new_execution=True)
    report = dict(schema="heptatorch.legacy221148.exact-failure-readback.v1",
        status="PASS_COMPLETE_EXACT_LEGACY148_FAILURE_READBACK",
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        original_native_status=native["status"], original_entry_status=entry["status"],
        original_coordinator_status=coordinator["status"], completed_original_prefix=len(children),
        failed_directory=failed_name, failed_spec=failed_row["spec"],
        original_actual_torch_status=failed_row["status"], original_plan=plan,
        complete_original148_reference_validation=validation, physical_frames=len(frames),
        physical_owner_observations=len(owner_events), physical_owner_objects=len(objects),
        complete_owner_bytes=sum(len(raw) for raw in owner_bytes.values()),
        failed_transport_summary_retained=transport is not None,
        failed_transport_summary=transport, failed_child_pid=None if transport is None else transport["pid"],
        failed_child_exit_code_from_original_native_report=native.get("failed_child_exit_code"),
        failed_child_PID_or_transport_EOF_not_inferred=transport is None,
        all_ordered_events_consumed=True, all_whole_raw_frames_decoded=True,
        all_whole_owner_cas_verified=True, failed_command=failure,
        owner_before=before, after_owner_retained=bool(after_rows),
        after_owner_rows=after_rows, seed_snapshot=seed_snapshot,
        source_sha256=SOURCE_SHA, native_sha256=ELF_SHA, native_bytes=ELF_BYTES,
        complete_original_sources=identities,
        current_functions={name: dict(bytes=len(body), sha256=digest(body)) for name, body in bodies.items()},
        whole_ieee_seed_reader_inverse=True, current221_ieee_calls=[x.decode() for x in calls],
        historical_exact_ieee_successor=migration,
        native_executed_by_diagnostic=False, torch_executed_by_diagnostic=False,
        original_full148_native_replay_completed=False, original_failed_run_requalified=False,
        current_nonfinite_full_owner_lifecycle_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(root / "complete-failed-frame-decode.json", decoded)
    dump(root / "diagnostic-report.json", report)
    emit(dict(stage="exact-original-failed-case-decoded", status=report["status"],
              completed_original_prefix=len(children), failed_index=failed_row["spec"]["index"],
              failed_name=failed_row["spec"]["name"], refusal=failed_row["spec"]["refusal"],
              actual_torch_status=failed_row["status"], failure=failure,
              after_owner_retained=bool(after_rows), failed_transport_summary_retained=transport is not None,
              failed_child_PID_or_transport_EOF_not_inferred=transport is None,
              historical_exact_ieee_successor=migration,
              original_failed_run_requalified=False))
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated Python without site or bytecode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    selected_output = output / "selected"
    selected_output.mkdir()
    token = os.environ["GH_TOKEN"]
    need(bool(token), "read-only GitHub Actions token is present")
    opener = urllib.request.build_opener(StripRedirectAuthorization())

    def request(suffix):
        return urllib.request.Request(
            "https://api.github.com/repos/" + REPOSITORY + suffix,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-exact-failure-evidence-reader"})

    with opener.open(request("/actions/artifacts/" + str(ARTIFACT)), timeout=90) as response:
        raw_metadata = response.read((1 << 20) + 1)
    need(len(raw_metadata) <= 1 << 20, "bounded artifact identity response")
    metadata = json.loads(raw_metadata)
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-combined-legacy221-49626333798-1"
         and metadata["size_in_bytes"] == ZIP_BYTES and not metadata["expired"]
         and metadata["digest"] == "sha256:" + ZIP_SHA
         and metadata["workflow_run"]["id"] == RUN
         and metadata["workflow_run"]["head_sha"] == HEAD
         and metadata["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact original failed run, commit and finalized artifact digest")
    print(json.dumps(dict(stage="download-original-artifact", run=RUN, artifact=ARTIFACT,
                          bytes=ZIP_BYTES, sha256=ZIP_SHA)), flush=True)
    zip_path = output / "original-artifact.zip"
    total, zip_hash = 0, hashlib.sha256()
    with opener.open(request("/actions/artifacts/" + str(ARTIFACT) + "/zip"), timeout=90) as response:
        with zip_path.open("xb") as destination:
            while block := response.read(1 << 20):
                total += len(block)
                need(total <= ZIP_BYTES, "artifact download stays within exact recorded length")
                zip_hash.update(block)
                destination.write(block)
    need(total == ZIP_BYTES and zip_hash.hexdigest() == ZIP_SHA,
         "complete original artifact ZIP bytes match GitHub's retained digest")
    print(json.dumps(dict(stage="zip-digest-verified", bytes=total, sha256=ZIP_SHA)), flush=True)

    saved, seen = {}, set()
    with zipfile.ZipFile(zip_path) as outer:
        infos = outer.infolist()
        need(len(infos) == 4 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"},
             "exact four-file original transport envelope including complete native readback")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096
             and outer.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "bounded manifest, checksums and native readback")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == MEMBERS,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and archive["size"] == outer.getinfo("native-evidence.tar").file_size == TAR_BYTES,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        selected_names = dict(SELECTED)
        directories = set()
        for name, value in members.items():
            match = re.fullmatch(re.escape(NATIVE) + r"(case-\d{6})/(.+)", name)
            if match is not None and value["kind"] == "file":
                directories.add(match[1])
        need(bool(directories), "retained original native case directories")
        numbers = sorted(int(name[5:]) for name in directories)
        need(numbers == list(range(numbers[-1]+1)) and numbers[-1] < 148,
             "complete contiguous actual original case prefix")
        failed_name = "case-" + str(numbers[-1]).zfill(6)
        failed_prefix = NATIVE + failed_name + "/"
        for name, value in members.items():
            if value["kind"] != "file":
                continue
            if name.startswith(failed_prefix):
                selected_names[name] = "failed-case/" + name[len(failed_prefix):]
            if name.startswith(PRODUCER):
                selected_names[name] = "executed-producer/" + name[len(PRODUCER):]
        present = set(selected_names) & set(members)
        required_failed = {"observations.json", "events.json", "owner-objects.json",
                           "transport/requests.frames.bin", "transport/responses.frames.bin"}
        selection = dict(stage="original-failure-manifest-selection",
            failed_directory=failed_name, manifest_case_directories=len(directories),
            missing_fixed=sorted(set(SELECTED)-present),
            missing_failed_principals=sorted({failed_prefix+name for name in required_failed}-present),
            executed_producer_files=sum(name.startswith(PRODUCER) for name in present),
            transport_summary_retained=failed_prefix+"transport/transport.json" in present,
            complete_tar_readback_finished=False)
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
        (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
        dump(selected_output / "original-manifest-selection.json", selection)
        emit(selection)
        need(set(SELECTED) <= present
             and {failed_prefix + name for name in required_failed} <= present
             and sum(name.startswith(PRODUCER) for name in present) == 25,
             "all fixed identities, complete failed-case principals and all25 actually executed producer files retained")
        need(len(present) <= 8192 and sum(members[name]["size"] for name in present) <= 1 << 30,
             "bounded complete failed-case evidence and observer sources")
        for output_name in selected_names.values():
            pure = PurePosixPath(output_name)
            need(not pure.is_absolute() and str(pure) == output_name
                 and ".." not in pure.parts, "normalized selected output path")
        need(len(set(selected_names.values())) == len(selected_names),
             "distinct selected output names")
        readback_raw = outer.read("native-member-readback.json")
        readback = json.loads(readback_raw)
        need(readback["archive"] == dict(bytes=TAR_BYTES, sha256=TAR_SHA)
             and readback["complete_members"] == MEMBERS,
             "original complete native-member readback agrees with retained archive")
        (selected_output / "original-native-member-readback.json").write_bytes(readback_raw)
        for name in present:
            need(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
                 and 0 <= members[name]["size"] <= MAX_SELECTED_BYTES,
                 "selected evidence is a bounded original regular file")
        with outer.open("native-evidence.tar") as nested:
            reader = DigestReader(nested)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for member in tar:
                    need(member.name in members and member.name not in seen,
                         "every original tar member has one exact manifest entry")
                    seen.add(member.name)
                    if member.name not in present:
                        continue
                    expected = members[member.name]
                    need(member.isfile() and not member.islnk() and member.size == expected["size"],
                         "selected member is the original ordinary file")
                    stream = tar.extractfile(member)
                    need(stream is not None, "selected original member has a byte stream")
                    with stream:
                        raw = stream.read(MAX_SELECTED_BYTES + 1)
                    need(len(raw) == expected["size"] and digest(raw) == expected["sha256"],
                         "entire selected member bytes equal original transport manifest")
                    name = selected_names[member.name]
                    target = selected_output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    mode = int(expected["mode"], 8)
                    need(member.mode == mode and not mode & 0o7000, "exact ordinary original file mode")
                    target.chmod(mode)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw), mode=mode)
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        failed_directory_selected_from_complete_archive=failed_name,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=[],
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun_by_artifact_reader=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    binary = selected_output / "exact-image/heptatorch"
    source = selected_output / "exact-image/aggregate.hepta"
    need(digest(binary.read_bytes()) == ELF_SHA and binary.stat().st_size == ELF_BYTES
         and digest(source.read_bytes()) == SOURCE_SHA, "complete exact original native image and HIA source")
    result = diagnose(selected_output, failed_name)
    emit(dict(status="COMPLETE_EXACT2345_LEGACY148_FAILURE_DIAGNOSTIC",
        failed_directory=failed_name, failed_spec=result["failed_spec"],
        original_run_requalified=False, runtime_qualified=False,
        note="The original failed run and full raw capture remain unchanged. This read-only consumer decodes its exact failed command, complete retained Owners and current IEEE caller; it executes neither Torch nor the native image."))


if __name__ == "__main__":
    main()
