#!/usr/bin/env python3
"""Current wrong raw-store and restored canonical185 observations with complete stopped replay.

The fixed caller supplies one explicit whole executable. This worker does not
claim to prove a cold compiler/linker derivation; the surrounding build runner
must do that independently. No public Tensor.clone routing is changed here.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types
import zlib

PREFIX = "continuation/dtype_metadata_readonly_owner_v1/direct/"
FIXED = {
    "utilities": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/apply_repair.py",
        "blob_sha": "76045fb963d3a133a2174e4708dc5fe2e53624f8",
        "bytes": 39144,
        "sha256": "eb48cb372fdd15328de6d7eb66c46a49feb90e13d7e6b9f6981ac43bd47627f7"
    },
    "core_input": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/input.json",
        "blob_sha": "459524f14b1990f97de1dcc1428c41c322a345f5",
        "bytes": 50250,
        "sha256": "62ee605117d35361338b75d1820f5f593c7dd7a36af0114e2338c0bccaccc53d"
    },
    "source_controls": {
        "path": "continuation/bool_clone_canonical_successor_v1/source_controls.py",
        "blob_sha": "a2232f5eff92fbde1cce153406a4f619b7b47a3b",
        "bytes": 13846,
        "sha256": "13df1b9c17ec1d34d16e988d7f66357c1056102b73ffd6a9e5862337a88c9a3d"
    },
    "cases": {
        "path": "continuation/bool_clone_raw_preservation_v1/cases.py",
        "blob_sha": "faef0b90c4e8ea4200e7d1af35dadb29f02ed330",
        "bytes": 8373,
        "sha256": "8d1fc673e10915bca905af453047c8b6d96163ceeff306b965601c09e55bbd04"
    },
    "reference": {
        "path": "continuation/bool_clone_canonical_successor_v1/reference_clone.py",
        "blob_sha": "868c8c0c027327f93abbbcdfaace8eb106e1d883",
        "bytes": 51711,
        "sha256": "835eefd4f8ca502d15eb8e8a1609bce91b4b1fabe4c025ae984d8c0f59f0ef76"
    },
    "reference_input": {
        "path": "continuation/bool_clone_canonical_successor_v1/clone-reference-input.json",
        "blob_sha": "4b7e93dddb2522981ef6a3aa5ab4afc8cebdc410",
        "bytes": 7484,
        "sha256": "a01e3d193491f66f2cd0e686ad716fbc9ed8d51a48c6814b29d98657d9a747c2"
    },
    "public_support": {
        "path": "continuation/i64_public_client_v1/native_public_worker.py",
        "blob_sha": "2b375441f22c3449ac2974d8ca4d0eddd7bed6a8",
        "bytes": 60959,
        "sha256": "00c85fa39d2822730ccfd2830b21437820e375177fa72281d84d2917dbcb85a3"
    },
    "client_import": {
        "path": "continuation/client14_canonical_import_v1/source_controls.py",
        "blob_sha": "23b4d3f74af733b532ef3af165b53b3fb39f3a9d",
        "bytes": 23993,
        "sha256": "5b72f8db46bc8dd4f3c6c58e0021bb0b83f27e894023f1b3aac5ac58427f442c"
    },
    "owner_client": {
        "path": "tests/differentiable_view_native_review/owner_client.py",
        "blob_sha": "be3c2f608bea3971be3e0bd72a1322f5f64f2106",
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "observer": {
        "path": "tests/rankn_tensor/observer.py",
        "blob_sha": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e",
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "wire": {
        "path": "tests/differentiable_view_native_review/protocol.py",
        "blob_sha": "89bae4e52991554e40824eb4abdafe2f6f9a29b7",
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "encoder": {
        "path": "continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/client14/heptatorch/_native.py",
        "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
        "bytes": 18703,
        "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
    }
}
SCHEMA = "heptatorch.canonical-bool-clone.native-input.v1"
REPORT_SCHEMA = "heptatorch.canonical-bool-clone.actual-direct185.v1"
STATUS = {"baseline": "PASS_OBSERVED_CURRENT_RAW_CLONE185_WITH14_CANONICAL_MISMATCHES",
          "candidate": "PASS_OBSERVED_RESTORED_CANONICAL_CLONE185_ALL24_FIXED_REFERENCE"}
COUNTS = {"cases": 24, "boolean_cases": 19, "other_dtype_cases": 5,
          "primary_clones": 24, "malformed_refusals": 3, "continuation_clones": 3,
          "declared_calls": 181, "actual_frames": 182, "owner_observations": 363}
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / FIXED["utilities"]["path"]
    raw = path.read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if got != {key: FIXED["utilities"][key] for key in got}:
        raise ValueError("complete fixed source/physical utility")
    A = types.ModuleType("clone185_fixed_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__, "actual CPython3.12 -I -S -B")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "native-input.json", "exact checkout/cwd/input")
    custody = A.Custody()
    custody.read(path, FIXED["utilities"], 1 << 20)
    input_raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(input_raw)["sha256"] == input_sha256, "caller-bound complete native input")
    I = A.decode(input_raw)
    A.need(I["schema"] == SCHEMA and A.same(I["fixed"], FIXED)
           and A.same(I["counts"], COUNTS) and set(I["programs"]) == {"worker"}
           and I["public_clone_route_qualified"] is False
           and I["cold_binary_derivation_proved_by_this_worker"] is False
           and I["full_PyTorch_qualification"] is False
           and I["historical_raw_candidate_qualification_transferred"] is False,
           "entire finite native contract and unqualified historical raw candidate")
    own = I["programs"]["worker"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed whole native worker")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    modules = {}
    for role, pin in FIXED.items():
        body = custody.read(root / pin["path"], pin, 1 << 20)
        if pin["path"].endswith(".py"):
            modules[role] = A.load_module(body, root / pin["path"], "clone185_fixed_" + role)
    A.need(len(modules["cases"].cases()) == 24, "all fixed clone byte/layout inputs")
    return A, custody, I, root, modules


def read_source(A, custody, modules, root, admission):
    A.need(type(admission) is dict and set(admission) == {"path", "pin"},
           "explicit whole source report admission")
    path = Path(admission["path"]).absolute()
    A.need(str(path) == admission["path"], "absolute source report")
    saved = A.decode(custody.read(path, admission["pin"], 64 << 20))
    A.need(saved["schema"] == A.SOURCE_SCHEMA and saved["status"] == A.SOURCE_STATUS
           and path == Path(saved["candidate"]).parent / "REPORT.json",
           "actual exact standalone clone SOURCE producer")
    check = A.Custody()
    core_pin = FIXED["core_input"]
    _, core = A.bind_input(root, root / core_pin["path"], core_pin["sha256"], "apply", check,
                          root / FIXED["utilities"]["path"])
    rebuilt = A.verify_candidate(root, core, Path(saved["parent_source"]),
                                 Path(saved["parent_client14"]), Path(saved["candidate"]),
                                 Path(saved["client14"]), check)
    expected = {key: value for key, value in saved.items()
                if key not in ("complete_input_custody", "all_input_bytes_and_nine_fields_unchanged")}
    A.need(A.same(rebuilt, expected) and saved["all_input_bytes_and_nine_fields_unchanged"] is True,
           "entire source70/14 and304 synthetic-import SOURCE observations reconstructed")
    for name, fact in saved["complete_input_custody"].items():
        A.need(name in check.files and A.same(check.files[name], fact),
               "every original source producer whole file and physical identity")
    original_client = A.whole_tree(custody, Path(saved["client14"]), saved["after_client14"])
    A.need(len(original_client) == 14 and saved["unchanged_current_client14"] is True
           and saved["public_clone_route_changed"] is False
           and saved["original_canonical_store_restored"] is True
           and saved["historical_raw_candidate_was_incorrect"] is True,
           "all14 current client bytes; canonical clone and exact metadata Owner successor")
    check.stable()
    return dict(report=dict(path=str(path), pin=admission["pin"], value=saved),
                complete_source_reconstruction=rebuilt,
                complete_source_input_custody=check.files), original_client


def read_reference(A, custody, modules, root, reference_directory):
    pin = FIXED["reference_input"]
    R = modules["reference"]
    result = R.read_complete_reference(root, root / pin["path"], pin["sha256"],
                                       Path(reference_directory).absolute())
    A.need(result["status"] == "PASS_COMPLETE_STOPPED_CANONICAL_BOOL_CLONE24_TORCH_REFERENCE_ONLY",
           "entire one-child fixed actual reference reconstructed")
    family = result["complete_family_file"]["value"]
    A.need(family["status"] == "PASS_FIXED_TORCH_CANONICAL_BOOL_CLONE24_REFERENCE"
           and family["declared_cases"] == family["observed_actions"] == 24
           and family["cases_source"] == FIXED["cases"]
           and family["Torch_executed"] is True and family["native_HIA_executed"] is False,
           "all24 actual copy observations with complete fixed reference provenance")
    # Re-read all selected original artifacts under this caller's custody, too.
    for name, fact in result["complete_input_custody"].items():
        custody.read(Path(name), fact["identity"], max(64 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[name], fact), "complete reference physical inputs unchanged")
    custody.stable()
    return result


def tensor_snapshot(A, modules, memory, handle):
    actual = memory.tensor(handle)
    meta = {key: actual[key] for key in META_KEYS}
    modules["cases"].validate_metadata(meta)
    A.need(actual["version"] == 0 and actual["requires_grad"] is False
           and actual["is_view"] is False, "actual independent noAD copy Tensor")
    return dict(metadata=meta, identities=actual,
                witness=modules["public_support"].input_witness(memory, handle))


def unchanged(A, modules, memory, *snapshots):
    for snapshot in snapshots:
        handle = snapshot["identities"]["token"]
        A.need(A.same(modules["public_support"].input_witness(memory, handle), snapshot["witness"]),
               "every complete input-owned descriptor/Storage/Version/geometry byte unchanged")


def all_released(A, memory):
    A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
           "all actual Tensor and private rank-N geometry owners released")


def one(A, rows, opcode, *, value=None, payload=None):
    A.need(type(rows) is list and len(rows) == 1 and rows[0].opcode == opcode,
           "one complete successful protocol result")
    result = rows[0]
    if value is not None:
        A.need(type(result.value) is int and result.value == value, "exact native acknowledgement/handle")
    if payload is not None:
        A.need(result.payload == payload, "complete actual payload bytes")
    return result


def copy_result(A, modules, memory, input_snapshot, handle, expected):
    output = tensor_snapshot(A, modules, memory, handle)
    source, result = input_snapshot["identities"], output["identities"]
    A.need(result["token"] != source["token"] and result["storage"] != source["storage"]
           and result["version_handle"] != source["version_handle"],
           "clone owns distinct real Tensor/Storage/Version")
    unchanged(A, modules, memory, input_snapshot)
    A.need(A.same(output["metadata"], expected), "all nine actual copy fields")
    return output



def prior_raw_copy(A, module, observed):
    """Expected retained wrong-store witness on the exact reference output layout."""
    source, reference = observed["source"], observed["result"]["default"]
    module.validate_metadata(source)
    module.validate_metadata(reference)
    value = dict(reference)
    if reference["dtype"] == 1:
        logical = bytes.fromhex(source["logical_hex"])
        physical = bytearray(reference["storage_bytes"])
        used = set()
        for index, coordinates in enumerate(module.itertools.product(
                *(range(size) for size in reference["shape"]))):
            position = sum(i * stride for i, stride in zip(coordinates, reference["strides"]))
            A.need(0 <= position < len(physical) and position not in used,
                   "fixed clone output layout covers each physical Bool byte exactly once")
            physical[position] = logical[index]
            used.add(position)
        A.need(len(used) == len(logical) == len(physical),
               "all fixed wrong-store output bytes reconstructed without gaps")
        value["logical_hex"], value["physical_hex"] = logical.hex(), physical.hex()
    module.validate_metadata(value)
    return value


def exercise(A, modules, run, family, mode):
    M, N = modules["cases"], run.native_module
    A.need(mode in STATUS, "explicit current wrong-raw/corrected-canonical role")
    case_records, controls, mismatch_ids = [], [], []
    for observed in family["cases"]:
        row, reference = observed["input"], observed["result"]["default"]
        expected = prior_raw_copy(A, M, observed) if mode == "baseline" else reference
        name, first = row["id"], len(run.records)
        rows, before, memory, owner_before, owner_after = run.call(
            name + "-create", [M.wire_create(row, N.Payload)])
        all_released(A, before)
        handle = one(A, rows, 147, payload=b"").value
        source = tensor_snapshot(A, modules, memory, handle)
        A.need(A.same(source["metadata"], observed["source"]), "actual accepted complete raw input")
        rows, _, memory, _, _ = run.call(name + "-input-values", [(147, 1, 3, handle)])
        one(A, rows, 147, value=handle, payload=bytes.fromhex(observed["source"]["logical_hex"]))
        unchanged(A, modules, memory, source)
        rows, _, memory, _, _ = run.call(name + "-clone", [M.canonical_command(handle)])
        copied_handle = one(A, rows, 185, payload=b"").value
        copied = copy_result(A, modules, memory, source, copied_handle, expected)
        rows, _, memory, _, _ = run.call(name + "-output-values", [(147, 1, 3, copied_handle)])
        one(A, rows, 147, value=copied_handle, payload=bytes.fromhex(expected["logical_hex"]))
        unchanged(A, modules, memory, source, copied)
        if not A.same(copied["metadata"], reference):
            mismatch_ids.append(name)
        if name == "bool-all256-rank1":
            for label, option in (("version2", {"version": 2}),
                                  ("action2", {"action": 2}),
                                  ("reserved32", {"reserved": 1})):
                start = len(run.records)
                rows, before, memory, old_owner, new_owner = run.call(
                    name + "-refusal-" + label, [M.canonical_command(handle, **option)], expect=7)
                A.need(rows == [] and before.raw == memory.raw
                       and all(old_owner[key] == new_owner[key] for key in ("pointer", "length", "live")),
                       "actual whole failed frame Owner pointer/length/live/raw rollback")
                unchanged(A, modules, memory, source, copied)
                rows, _, memory, _, _ = run.call(
                    name + "-recovery-" + label, [M.canonical_command(handle)])
                recovered_handle = one(A, rows, 185, payload=b"").value
                recovered = copy_result(A, modules, memory, source, recovered_handle, expected)
                A.need(recovered["identities"]["storage"] != copied["identities"]["storage"]
                       and recovered_handle != copied_handle, "independent successful continuation")
                unchanged(A, modules, memory, copied)
                rows, _, memory, _, _ = run.call(
                    name + "-recovery-values-" + label, [(147, 1, 3, recovered_handle)])
                one(A, rows, 147, value=recovered_handle, payload=bytes.fromhex(expected["logical_hex"]))
                unchanged(A, modules, memory, source, copied, recovered)
                rows, _, memory, _, _ = run.call(
                    name + "-recovery-release-" + label, [(147, 1, 5, recovered_handle)])
                one(A, rows, 147, value=1, payload=b"")
                unchanged(A, modules, memory, source, copied)
                A.need(memory.live_tensor_count() == 2, "only source and primary copy remain")
                controls.append(dict(name=label, record_first=start, record_end=len(run.records),
                                     refusal_owner_before=old_owner, refusal_owner_after=new_owner,
                                     actual_refusal_status=7, immediate_recovery=recovered,
                                     complete_owner_rollback=True))
        rows, _, memory, _, _ = run.call(name + "-release-input", [(147, 1, 5, handle)])
        one(A, rows, 147, value=1, payload=b"")
        unchanged(A, modules, memory, copied)
        A.need(memory.live_tensor_count() == 1, "independent copy survives releasing original input")
        rows, _, memory, _, _ = run.call(name + "-survivor-values", [(147, 1, 3, copied_handle)])
        one(A, rows, 147, value=copied_handle, payload=bytes.fromhex(expected["logical_hex"]))
        survivor = tensor_snapshot(A, modules, memory, copied_handle)
        A.need(A.same(survivor, copied), "entire surviving copy and independent version/storage")
        rows, _, memory, _, last_owner = run.call(name + "-release-output", [(147, 1, 5, copied_handle)])
        one(A, rows, 147, value=1, payload=b"")
        all_released(A, memory)
        case_records.append(dict(input=row, actual_input=source, actual_copy=copied,
                                 expected_reference=reference, expected_mode_output=expected,
                                 exact_reference_match=A.same(copied["metadata"], reference),
                                 surviving_copy=survivor, record_first=first, record_end=len(run.records),
                                 final_owner=last_owner, all_tensor_and_geometry_owners_released=True))
    rows, _, memory, _, last_owner = run.call("final-audit", [(53,)])
    one(A, rows, 53, value=1, payload=b"")
    all_released(A, memory)
    A.need(len(case_records) == 24 and len(controls) == 3 and len(run.records) == 181,
           "complete fixed native plan")
    expected_mismatches = ["bool-scalar-02","bool-scalar-7f","bool-scalar-80","bool-scalar-ff","bool-all256-rank1","bool-all256-rank5","bool-all256-rank64","bool-permuted","bool-gapped","bool-broadcast","bool-overlap","bool-singleton-large-strides","bool-channels-last","bool-channels-last-3d"] if mode == "baseline" else []
    A.need(A.same(mismatch_ids, expected_mismatches),
           "all14 exact current raw-store regression witnesses or all24 corrected canonical matches")
    return dict(mode=mode, cases=case_records, malformed_controls=controls,
                actual_reference_mismatch_ids=mismatch_ids, counts=COUNTS, final_owner=last_owner,
                native_protocol=185, public_clone_route_qualified=False,
                complete_native_values_observed=True, all_actual_inputs_match_fixed_reference=True,
                original_source_clone_defect_not_claimed=True,
                baseline_is_current_wrong_raw_candidate=(mode == "baseline"))

class Live:
    def __init__(self, A, custody, modules, package, binary, binary_pin, output):
        self.A, self.modules = A, modules
        self.native_module = sys.modules[package.__name__ + "._native"]
        A.need(package.is_grad_enabled() is True, "unchanged default transport gradient mode")
        self.actual = modules["public_support"].PublicRun(
            A, custody, modules, package, binary, binary_pin, output)
        self.records = []
        try:
            self.initial_memory, self.initial_owner = self.actual.owner("initial-after-settings")
            A.need(self.actual.session.native._attempted == self.actual.session.native._completed == 1,
                   "one actual original TensorSession settings frame")
            all_released(A, self.initial_memory)
        except BaseException as error:
            try:
                self.actual.session.close()
            except BaseException as closing:
                error.add_note("original native close failure: " + type(closing).__name__ + ": " + str(closing))
            raise

    def call(self, label, commands, *, expect=0):
        A, N = self.A, self.native_module
        body = N.encode_packet(commands)
        memory_before, owner_before = self.actual.owner(label + "-before")
        start = self.actual.session.native._attempted
        rows, status, error_value = [], 0, None
        try:
            rows = list(self.actual.session.native.request(commands))
        except N.NativeError as error:
            A.need(type(error) is N.NativeError, "original NativeError class")
            status = error.status
            error_value = dict(type=type(error).__name__, message=str(error), status=status)
        memory_after, owner_after = self.actual.owner(label + "-after")
        end = self.actual.session.native._completed
        record = dict(label=label, frame_start=start, frame_end=end, status=status,
                      application_body_hex=body.hex(),
                      rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
                      error=error_value, owner_before=owner_before, owner_after=owner_after)
        self.records.append(record)
        A.need(type(status) is int and status == expect and end == start + 1
               and self.actual.session.native._attempted == end,
               "one complete actual frame with declared native status and no retries")
        if status:
            A.need(rows == [], "actual atomic refusal exposes no output row")
        return rows, memory_before, memory_after, owner_before, owner_after

    def close(self):
        self.actual.session.close()

    @property
    def owners(self):
        return self.actual.owner_records


def verify_transport(A, modules, raw_files, binary_pin, records, native_module):
    P, wire = modules["public_support"], modules["wire"]
    requests = P.parse_envelopes(A, raw_files["transport/requests.frames.bin"], b"HTOWNR01")
    responses = P.parse_envelopes(A, raw_files["transport/responses.frames.bin"], b"HTOWNS01")
    journal = raw_files["transport/frames.jsonl"]
    A.need(journal.endswith(b"\n"), "complete terminal journal newline")
    events = [A.decode(line) for line in journal.splitlines()]
    A.need(len(requests) == len(responses) == len(events) == COUNTS["actual_frames"]
           and len(records) + 1 == len(events), "all182 frames with one original initialization")
    summary = A.decode(raw_files["transport/transport.json"])
    A.need(summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events)
           and type(summary["pid"]) is int and summary["pid"] > 0,
           "complete actual process stop, clean EOF, exit0 and no request retry")
    for key in ("binary_before", "binary_after"):
        A.need(A.same(summary[key], {name: binary_pin[name] for name in ("bytes", "sha256")}),
               "entire caller-pinned executable before and after actual process")
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
        identity = A.identity(raw_files["transport/" + name])
        A.need(A.same(summary[name], {key: identity[key] for key in ("bytes", "sha256")}),
               "all complete retained transport identities")
    for key, name in (("stderr", "stderr.bin"), ("stdout_after_responses", "stdout-after-responses.bin")):
        A.need(raw_files["transport/" + name] == b"" and A.same(summary[key], {
            "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()}), "both complete terminal streams empty")
    decoded = []
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        expected_body = (native_module.encode_packet([(60082, 0, 1)]) if number == 1
                         else bytes.fromhex(records[number - 2]["application_body_hex"]))
        A.need(body == expected_body, "whole literal application request exactly retained")
        magic, count, length, reserved = struct.unpack_from("<8s3Q", body)
        A.need(magic == b"HTORCH03" and count == 1 and length == len(body) and reserved == 0
               and 96 <= len(body) <= 1 << 20, "exact ordinary single-command framing")
        command = list(struct.unpack_from("<8Q", body, 32))
        A.need(command[0] in (60082, 147, 185, 53), "only declared real clone development commands")
        status, values = wire.parse(response["body"])
        rows = [dict(opcode=value["opcode"], value=value["value"], payload_hex=value["payload"].hex())
                for value in values]
        A.need(type(event) is dict and set(event) == {"frame", "request", "response", "status"}
               and type(event["frame"]) is int and event["frame"] == number
               and type(event["status"]) is int and event["status"] == status,
               "whole actual transport journal event")
        for key, envelope in (("request", request["raw"]), ("response", response["raw"])):
            identity = A.identity(envelope)
            A.need(A.same(event[key], {name: identity[name] for name in ("bytes", "sha256")}),
                   "entire actual request/response envelope equals recorded journal")
        if number == 1:
            A.need(status == 0 and rows == [dict(opcode=60082, value=2, payload_hex="")],
                   "original settings acknowledgement")
        else:
            record = records[number - 2]
            A.need(type(record["frame_start"]) is int and record["frame_start"] == number - 1
                   and type(record["frame_end"]) is int and record["frame_end"] == number
                   and type(record["status"]) is int and record["status"] == status
                   and A.same(rows, record["rows"]), "all actual call records exactly cover every subsequent frame")
        if status == 0:
            A.need(len(rows) == 1 and rows[0]["opcode"] == command[0],
                   "one actual successful response belongs to its complete command")
        else:
            A.need(rows == [] and status == 7 and command[0] == 185,
                   "only three planned format refusals with no trial result")
        decoded.append(dict(frame=number, command=command, status=status, rows=rows,
                            request=A.identity(request["raw"]), response=A.identity(response["raw"])))
    A.need(sum(row["status"] == 7 for row in decoded) == 3
           and sum(row["command"][0] == 185 for row in decoded) == 30
           and sum(row["command"][0] == 147 for row in decoded) == 150
           and sum(row["command"][0] == 53 for row in decoded) == 1,
           "all24 primary plus3 recovery clones,3 refusals,150 constructor/value/release frames and one audit")
    return dict(transport=summary, full_frames=decoded, counts=COUNTS,
                complete_transport_replayed=True, automatic_request_retry=False)


def owner_reader(A, custody, modules, output, owners, artifacts):
    A.need(type(owners) is list and len(owners) == COUNTS["owner_observations"], "all363 original Owner observations")
    by_path = {row["path"]: row for row in artifacts}
    A.need(len(by_path) == len(artifacts), "distinct complete artifact names")
    expected_paths = set()
    shared_carriers = {}
    for item in owners:
        A.need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
               and type(item["label"]) is str and item["label"]
               and type(item["pointer"]) is str and str(int(item["pointer"])) == item["pointer"]
               and 0 < int(item["pointer"]) < 1 << 64 and type(item["live"]) is int and item["live"] == 1
               and type(item["length"]) is int and 0 < item["length"] == item["raw"]["bytes"] <= 64 << 20,
               "every complete original Owner pointer/length/live identity")
        name = item["compressed"]["path"]
        A.need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
               and name in by_path and A.same(item["compressed"], by_path[name]),
               "every entire Owner has exactly its retained compressed carrier")
        descriptor = dict(raw=item["raw"], compressed=item["compressed"], length=item["length"])
        if name in shared_carriers:
            A.need(A.same(shared_carriers[name], descriptor),
                   "one retained carrier always has the same complete raw/compressed identity and length")
        else:
            shared_carriers[name] = descriptor
        expected_paths.add(name)
    A.need(expected_paths == {name for name in by_path if name.startswith("owners/")},
           "all original Owner carriers are in the full observation roster")
    cache = {}
    def read(item):
        name = item["compressed"]["path"]
        if name not in cache:
            compressed = custody.read(A.relative(output, name), item["compressed"], 64 << 20)
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, (64 << 20) + 1)
            A.need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                   and len(raw) == item["length"] and A.same(A.identity(raw), item["raw"]),
                   "one complete gzip/CRC and exact entire original Owner bytes")
            cache.clear()
            cache[name] = modules["observer"].Memory(raw)
        return cache[name]
    return read



class Replay:
    def __init__(self, A, modules, native_module, records, owners, read_owner):
        self.A, self.modules, self.native_module = A, modules, native_module
        self.saved_records, self.saved_owners, self.read_owner = records, owners, read_owner
        self.records, self.owner_index = [], 0
        self.initial_memory, self.initial_owner = self.owner("initial-after-settings")
        all_released(A, self.initial_memory)

    def owner(self, label):
        self.A.need(self.owner_index < len(self.saved_owners), "every planned owner observation retained")
        item = self.saved_owners[self.owner_index]
        self.owner_index += 1
        self.A.need(item["label"] == label, "exact actual Owner observation order")
        return self.read_owner(item), item

    def call(self, label, commands, *, expect=0):
        A, N, number = self.A, self.native_module, len(self.records)
        A.need(number < len(self.saved_records), "every original call retained")
        old = self.saved_records[number]
        before, owner_before = self.owner(label + "-before")
        after, owner_after = self.owner(label + "-after")
        A.need(type(old) is dict and set(old) == {"label", "frame_start", "frame_end", "status",
                   "application_body_hex", "rows", "error", "owner_before", "owner_after"},
               "exact whole actual call schema")
        rows = [N.Response(value["opcode"], value["value"], bytes.fromhex(value["payload_hex"]))
                for value in old["rows"]]
        error = N.NativeError(expect) if expect else None
        wanted = dict(label=label, frame_start=number + 1, frame_end=number + 2, status=expect,
                      application_body_hex=N.encode_packet(commands).hex(),
                      rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
                      error=None if error is None else dict(type=type(error).__name__, message=str(error), status=expect),
                      owner_before=owner_before, owner_after=owner_after)
        A.need(A.same(old, wanted), "complete planned call regenerated from original cases and actual handles")
        if expect:
            A.need(rows == [], "whole actual atomic refusal response")
        self.records.append(wanted)
        return rows, before, after, owner_before, owner_after

    def finish(self):
        self.A.need(len(self.records) == len(self.saved_records) == COUNTS["declared_calls"]
                    and self.owner_index == len(self.saved_owners) == COUNTS["owner_observations"],
                    "all original call and Owner observations consumed exactly once")

def prepare(A, custody, I, root, modules, invocation):
    A.need(type(invocation) is dict
           and set(invocation) == {"schema", "mode", "binary", "source_admission", "reference_directory"}
           and invocation["schema"] == "heptatorch.canonical-bool-clone.native-invocation.v1"
           and invocation["mode"] in STATUS, "entire caller-fixed actual invocation")
    binary_pin = invocation["binary"]
    A.need(type(binary_pin) is dict and set(binary_pin) == {"path", "blob_sha", "bytes", "sha256"}
           and type(binary_pin["bytes"]) is int and 0 < binary_pin["bytes"] <= 64 << 20,
           "explicit entire executable identity")
    binary = Path(binary_pin["path"]).absolute()
    A.need(str(binary) == binary_pin["path"], "absolute whole executable path")
    custody.read(binary, binary_pin, 64 << 20)
    source, raw14 = read_source(A, custody, modules, root, invocation["source_admission"])
    reference = read_reference(A, custody, modules, root, invocation["reference_directory"])
    binding = dict(native_program=I["programs"]["worker"], fixed=FIXED, counts=COUNTS,
                   complete_source_report=source["report"]["pin"],
                   complete_source_reconstruction=A.identity(A.encode(source["complete_source_reconstruction"])),
                   complete_reference_readback=A.identity(A.encode(reference)),
                   actual_reference_report=reference["report"]["fact"],
                   actual_reference_family=reference["complete_family_file"]["pin"],
                   complete_client14={name: A.identity(body) for name, body in raw14.items()},
                   cold_binary_derivation_proved_by_this_worker=False,
                   public_clone_route_qualified=False, full_PyTorch_qualification=False)
    own_input = root / PREFIX / "native-input.json"
    input_body = custody.read(own_input, limit=1 << 20)
    A.need(A.same(A.decode(input_body), I), "entire active native contract reread")
    own_program = root / I["programs"]["worker"]["path"]
    A.need(own_program == Path(__file__).absolute(), "exact active worker path")
    custody.read(own_program, I["programs"]["worker"], 1 << 20)
    for pin in FIXED.values():
        custody.read(root / pin["path"], pin, 1 << 20)
    selected = {str(root / pin["path"]) for pin in FIXED.values()}
    selected.update((str(own_input), str(own_program), str(binary),
                     source["report"]["path"]))
    selected.update(str(Path(source["report"]["value"]["client14"]) / name) for name in raw14)
    selected.update(reference["complete_input_custody"])
    A.need(all(name in custody.files for name in selected), "all exact selected complete source/reference files")
    facts = {name: custody.files[name] for name in sorted(selected)}
    for name, fact in source["complete_source_input_custody"].items():
        A.need(name not in facts or A.same(facts[name], fact), "same shared complete input custody")
        facts[name] = fact
    custody.stable()
    return binary, binary_pin, source, raw14, reference["complete_family_file"]["value"], binding, facts


def collect_artifacts(A, custody, modules, output):
    pins = modules["public_support"].artifact_manifest(A, custody, output)
    raw_files = {}
    for pin in pins:
        raw = custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = raw
    return pins, raw_files


def run_native_clone(A, custody, I, root, modules, invocation, output):
    binary, binary_pin, source, raw14, family, binding, facts = prepare(
        A, custody, I, root, modules, invocation)
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh external native output")
    for area in (root, Path(invocation["reference_directory"]).absolute(),
                 Path(source["report"]["value"]["candidate"]), Path(source["report"]["value"]["client14"])):
        A.need(output != area and not output.is_relative_to(area) and not area.is_relative_to(output),
               "native evidence cannot overlap any fixed input tree")
    output.mkdir(mode=0o700)
    mode = invocation["mode"]
    report = dict(schema=REPORT_SCHEMA, status="ENTERED_ONCE", invocation=invocation,
                  binding=binding, selected_input_custody=facts, observations=None,
                  transport_replay=None, artifacts=[], primary_failure=None, retention_failures=[],
                  actual_HIA_execution=None, actual_Torch_executed_by_this_worker=False,
                  actual_reference_Torch_observations_read=True, stopped_readback_completed=False,
                  finite_repaired_byte_match_observed=False,
                  cold_binary_derivation_proved_by_this_worker=False,
                  public_clone_route_qualified=False, full_PyTorch_qualification=False)
    run = primary = execution = None
    C = modules["client_import"]
    with C.import_client(raw14, Path(source["report"]["value"]["client14"]), "clone185_actual_original_client") as package:
        try:
            run = Live(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            execution = exercise(A, modules, run, family, mode)
        except BaseException as error:
            primary = error
            report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
        finally:
            if run is not None:
                try:
                    run.close()
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                             traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
            try:
                observations = dict(schema="heptatorch.canonical-bool-clone.original-native-observations.v1",
                                    mode=mode, initial_owner=None if run is None else run.initial_owner,
                                    owners=[] if run is None else run.owners,
                                    records=[] if run is None else run.records, complete_execution=execution)
                raw = A.encode(observations)
                A.put(output / "observations.json", raw)
                report["observations"] = dict(path="observations.json", **A.identity(raw))
                pins, raw_files = collect_artifacts(A, custody, modules, output)
                report["artifacts"] = pins
                if primary is None:
                    N = sys.modules[package.__name__ + "._native"]
                    report["transport_replay"] = verify_transport(
                        A, modules, raw_files, binary_pin, observations["records"], N)
                    read_owner = owner_reader(A, custody, modules, output, observations["owners"], pins)
                    replay = Replay(A, modules, N, observations["records"], observations["owners"], read_owner)
                    rebuilt = exercise(A, modules, replay, family, mode)
                    replay.finish()
                    A.need(A.same(rebuilt, execution)
                           and A.same(observations["initial_owner"], replay.initial_owner),
                           "entire original native plan and Owner observations replay identically after stop")
                    report["stopped_readback_completed"] = True
                    report["finite_repaired_byte_match_observed"] = mode == "candidate"
                custody.stable()
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
            report["status"] = STATUS[mode] if primary is None else "FAIL_ACTUAL_DIRECT185_CLONE"
            A.put_complete_report(output / "REPORT.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_native_clone(A, custody, I, root, modules, invocation, output)


def read_native_clone(A, custody, I, root, modules, invocation, output):
    """Pure stopped read: full source/reference/original frames/Owner; no process or network."""
    binary, binary_pin, source, raw14, family, binding, current_facts = prepare(
        A, custody, I, root, modules, invocation)
    output, mode = Path(output).absolute(), invocation["mode"]
    raw_report = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw_report)
    A.need(report["schema"] == REPORT_SCHEMA and report["status"] == STATUS[mode]
           and A.same(report["invocation"], invocation) and A.same(report["binding"], binding)
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["actual_HIA_execution"] is True
           and report["actual_Torch_executed_by_this_worker"] is False
           and report["actual_reference_Torch_observations_read"] is True
           and report["stopped_readback_completed"] is True
           and report["finite_repaired_byte_match_observed"] is (mode == "candidate")
           and report["cold_binary_derivation_proved_by_this_worker"] is False
           and report["public_clone_route_qualified"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete successful finite direct185 actual observation with explicit build/public boundaries")
    A.need(A.same(report["selected_input_custody"], current_facts),
           "entire exact selected source/reference read set, bytes and physical identities unchanged")
    artifacts = report["artifacts"]
    A.need(type(artifacts) is list and len({row["path"] for row in artifacts}) == len(artifacts)
           and A.inventory(output) == sorted(["REPORT.json"] + [row["path"] for row in artifacts]),
           "exact complete stopped native artifact inventory")
    raw_files = {}
    for pin in artifacts:
        raw = custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = raw
    op = report["observations"]
    A.need(op["path"] == "observations.json" and A.same(
        {key: op[key] for key in ("blob_sha", "bytes", "sha256")}, A.identity(raw_files["observations.json"])),
        "entire original native observation file identity")
    observations = A.decode(raw_files["observations.json"])
    A.need(observations["schema"] == "heptatorch.canonical-bool-clone.original-native-observations.v1"
           and observations["mode"] == mode
           and type(observations["records"]) is list and len(observations["records"]) == COUNTS["declared_calls"],
           "all original actual native operation observations")
    read_owner = owner_reader(A, custody, modules, output, observations["owners"], artifacts)
    with modules["client_import"].import_client(
            raw14, Path(source["report"]["value"]["client14"]), "clone185_stopped_original_client") as package:
        N = sys.modules[package.__name__ + "._native"]
        transport = verify_transport(A, modules, raw_files, binary_pin, observations["records"], N)
        A.need(A.same(transport, report["transport_replay"]), "all original stopped transport facts rebuilt")
        replay = Replay(A, modules, N, observations["records"], observations["owners"], read_owner)
        execution = exercise(A, modules, replay, family, mode)
        replay.finish()
        A.need(A.same(execution, observations["complete_execution"])
               and A.same(replay.initial_owner, observations["initial_owner"]),
               "all24 actual copied values/layouts,3 rollbacks/recoveries and363 Owners rederived")
    custody.stable()
    return dict(schema="heptatorch.canonical-bool-clone.complete-stopped-readback.v1",
                status="PASS_COMPLETE_STOPPED_DIRECT185_CLONE_READBACK",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report), value=report),
                complete_execution=execution, complete_transport=transport, complete_artifacts=artifacts,
                selected_original_inputs=report["selected_input_custody"],
                actual_HIA_rerun=False, actual_Torch_rerun=False,
                public_clone_route_qualified=False, full_PyTorch_qualification=False)


def source_controls(A, modules):
    """Actual CPython syntax/packet controls only; no numerical substitute or HIA result."""
    M, N, wire = modules["cases"], modules["encoder"], modules["wire"]
    checks = []
    for row in M.cases():
        M.validate_case(row)
        first = N.encode_packet([M.wire_create(row, N.Payload)])
        second = wire.packet([M.wire_create(row, wire.Payload)])
        A.need(first == second, "complete constructor bytes agree with independent original protocol helper")
        header = struct.unpack_from("<8s3Q", first)
        command = list(struct.unpack_from("<8Q", first, 32))
        geometry = struct.pack("<" + "Q" * (4 + 2 * len(row["shape"])),
                               row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
                               *row["shape"], *row["strides"])
        A.need(header == (b"HTORCH03", 1, len(first), 0)
               and command[:3] == [147, 1, 1] and command[7] == 0
               and first[command[3]:command[3] + command[4]] == geometry
               and first[command[5]:command[5] + command[6]] == bytes.fromhex(row["physical_hex"]),
               "complete actual raw geometry and Storage bytes, including noncanonical Bool")
        checks.append(dict(name=row["id"], kind="constructor-source", application=A.identity(first)))
    handle = (1 << 32) | (1 << 24) | 1
    for label, option in (("canonical", {}), ("version2", {"version": 2}),
                          ("action2", {"action": 2}), ("reserved32", {"reserved": 1})):
        command = M.canonical_command(handle, **option)
        raw = N.encode_packet([command])
        A.need(raw == wire.packet([command]) and len(raw) == 96
               and list(struct.unpack_from("<8Q", raw, 32)) == command, "complete literal clone command")
        checks.append(dict(name=label, kind="literal-source", application=A.identity(raw)))
    A.need(len(checks) == 28, "all finite source packet controls")
    return dict(schema="heptatorch.canonical-bool-clone.native-source-controls.v1",
                status="PASS_COMPLETE_CLONE185_PACKET_SOURCE_ONLY",
                total=28, constructor_packets=24, literal_clone_packets=4, controls=checks,
                actual_CPython_source_execution=True, actual_HIA=False, actual_Torch=False,
                fake_native_reply_used=False, qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    for name in ("invocation", "invocation-sha256", "output"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    A, custody, I, root, modules = bootstrap(args.repository, args.input, args.input_sha256)
    if args.mode == "source":
        report = source_controls(A, modules)
        custody.stable()
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    if args.invocation is None or args.invocation_sha256 is None or args.output is None:
        parser.error("run/read requires complete invocation, SHA256 and output")
    invocation_path = Path(args.invocation).absolute()
    raw = custody.read(invocation_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == args.invocation_sha256, "entire caller-bound actual invocation")
    invocation = A.decode(raw)
    function = run_native_clone if args.mode == "run" else read_native_clone
    result = function(A, custody, I, root, modules, invocation, args.output)
    print(json.dumps(dict(status=result["status"], report={
        key: result["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=args.mode == "run", actual_Torch_rerun=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
