#!/usr/bin/env python3
"""Eight real high-rank public Bool clone calls; whole stopped wire and Owner replay."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types
import zlib

PREFIX = "continuation/bool_clone_canonical_successor_v1/public/"
FIXED = {
    "utilities": {
        "path": "continuation/bool_clone_canonical_successor_v1/apply_repair.py",
        "blob_sha": "bfc6717fbf8d7d5d58fae2ad991390df8a4948b3",
        "bytes": 31466,
        "sha256": "7cf717c9400f8be03dd5449cc52039cf709cf12722c82b84cb4bf406f04c44cf"
    },
    "core_input": {
        "path": "continuation/bool_clone_canonical_successor_v1/input.json",
        "blob_sha": "b27ff749873004521132d5ed77da5faffb752e23",
        "bytes": 39180,
        "sha256": "9153da2fa125f9ed11d69509e7be24a485ed25650267048f0c18940b66bf13e7"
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
    },
    "direct_worker": {
        "path": "continuation/bool_clone_canonical_successor_v1/direct/native_clone.py",
        "blob_sha": "a2bc8369892711967e907604de8cfbd836d0f020",
        "bytes": 50415,
        "sha256": "43409a6de075b60883c9201cd9ecedbcd0ed28c6407e2e392982e15943ccc469"
    },
    "direct_input": {
        "path": "continuation/bool_clone_canonical_successor_v1/direct/native-input.json",
        "blob_sha": "f8dde11f9e09d59e1b2b96e414575ee79baf6661",
        "bytes": 4383,
        "sha256": "ac5adf5f04725bc3a34fa0355a0340277b4cebf3f494bcc3f62a64251e2fe840"
    },
    "public_apply": {
        "path": "continuation/bool_clone_rankn_public_v1/apply_client.py",
        "blob_sha": "4d27731682976fe472d8b5783d17c5dabfab3134",
        "bytes": 9541,
        "sha256": "1f2ff2498200f7e698840586e1273b4c9a92375cee80db34822c994d7395575a"
    },
    "public_input": {
        "path": "continuation/bool_clone_rankn_public_v1/input.json",
        "blob_sha": "238ddd2e0457d8c270bdd85664ff458ccad58e24",
        "bytes": 7133,
        "sha256": "b070e2fd3a3342c480430ee1d570c8468d7e14af3b414bef708e5f4e16763928"
    }
}
SELECTED_IDS = ["bool-all256-rank5","bool-all256-rank64","bool-singleton-large-strides","bool-channels-last-3d"]
ROUTES = ("method", "function")
COUNTS = {"cases":4,"public_clones":8,"declared_calls":41,"actual_frames":42,"owner_observations":83}
SCHEMA = "heptatorch.rankn-canonical-bool-public-clone.native-input.v1"
REPORT_SCHEMA = "heptatorch.rankn-canonical-bool-public-clone.actual-native.v1"
STATUS = "PASS_ACTUAL_EIGHT_HIGH_RANK_CANONICAL_BOOL_PUBLIC_CLONES"
READ_STATUS = "PASS_COMPLETE_STOPPED_EIGHT_CANONICAL_PUBLIC_BOOL_CLONES"


def bootstrap(repository, input_path, input_sha256):
    root, ip = Path(repository).absolute(), Path(input_path).absolute()
    path = root / FIXED["utilities"]["path"]
    raw = path.read_bytes()
    found = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                 bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if found != {key: FIXED["utilities"][key] for key in found}:
        raise ValueError("complete original utility identity")
    A = types.ModuleType("public_clone_fixed_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0, "actual original CPython3.12 -I -S -B")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and ip == root / PREFIX / "native-input.json", "exact checkout cwd and input")
    custody = A.Custody()
    custody.read(path, FIXED["utilities"], 1 << 20)
    raw = custody.read(ip, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound input")
    I = A.decode(raw)
    A.need(set(I) == {"schema", "programs", "fixed", "selected_ids", "routes", "counts",
                      "cold_binary_derivation_proved_here", "full_PyTorch_qualification"}
           and I["schema"] == SCHEMA and A.same(I["fixed"], FIXED)
           and A.same(I["selected_ids"], SELECTED_IDS) and I["routes"] == list(ROUTES)
           and A.same(I["counts"], COUNTS) and set(I["programs"]) == {"worker"}
           and I["cold_binary_derivation_proved_here"] is False
           and I["full_PyTorch_qualification"] is False, "complete finite public native input")
    own = I["programs"]["worker"]
    A.need(Path(__file__).absolute() == root / own["path"], "executing fixed complete worker")
    custody.read(root / own["path"], own, 1 << 20)
    modules = {}
    for role, pin in FIXED.items():
        body = custody.read(root / pin["path"], pin, 1 << 20)
        if pin["path"].endswith(".py"):
            modules[role] = A.load_module(body, root / pin["path"], "public_clone_fixed_" + role)
    D = modules["direct_worker"]
    direct_input = A.decode(custody.read(root / FIXED["direct_input"]["path"], FIXED["direct_input"]))
    A.need(A.same(D.FIXED, {key: FIXED[key] for key in D.FIXED})
           and A.same(direct_input["fixed"], D.FIXED)
           and A.same(direct_input["programs"]["worker"], FIXED["direct_worker"])
           and A.same(direct_input["counts"], D.COUNTS)
           and D.COUNTS["cases"] == 24 and D.COUNTS["actual_frames"] == 182,
           "complete frozen direct185 worker and all24 reference contracts retained")
    return A, custody, I, root, modules


def selected_cases(A, modules, family=None):
    complete = modules["cases"].cases()
    A.need(len(complete) == 24 and len({row["id"] for row in complete}) == 24,
           "all fixed original24 byte/layout cases")
    selected = [row for row in complete if row["id"] in SELECTED_IDS]
    A.need([row["id"] for row in selected] == SELECTED_IDS
           and all(row["dtype"] == 1 and len(row["shape"]) in (5, 64) for row in selected),
           "exact four original high-rank Bool fixtures")
    if family is None:
        return selected
    A.need(type(family["cases"]) is list and len(family["cases"]) == 24
           and [row["input"] for row in family["cases"]] == complete,
           "whole original24 actual reference inputs in original order")
    rows = [row for row in family["cases"] if row["input"]["id"] in SELECTED_IDS]
    A.need([row["input"] for row in rows] == selected, "exact four observations from full actual24")
    return rows


def read_client(A, custody, modules, root, admission):
    A.need(type(admission) is dict and set(admission) == {"path", "pin"},
           "explicit whole actual public SOURCE admission")
    path = Path(admission["path"]).absolute()
    A.need(str(path) == admission["path"] and path.name == "REPORT.json",
           "absolute actual public SOURCE report")
    raw = custody.read(path, admission["pin"], 64 << 20)
    report = A.decode(raw)
    input_pin = FIXED["public_input"]
    body = custody.read(root / input_pin["path"], input_pin, 1 << 20)
    public_input = A.decode(body)
    final14, rebuilt = modules["public_apply"].derive_client14(root, public_input)
    A.need(A.same({key: value for key, value in report.items()
                   if key not in {"complete_client14", "input", "execution"}}, rebuilt)
           and report["status"] == "PASS_ACTUAL_HIGH_RANK_BOOL_PUBLIC_CLONE_SOURCE_ONLY"
           and report["actual_CPython_SOURCE"] is True
           and report["complete_controls"]["whole_observation_total"] == 502
           and report["complete_controls"]["all_seven_mutations_rejected"] is True,
           "complete original502/7 SOURCE observations actually reconstructed")
    A.need(A.same(report["input"], dict(path=str(root / input_pin["path"]), **A.identity(body))),
           "complete fixed public SOURCE input")
    execution = report["execution"]
    expected_argv = [str(root / FIXED["public_apply"]["path"]), "--repository", str(root),
                     "--input", str(root / input_pin["path"]), "--input-sha256", input_pin["sha256"],
                     "--output", str(path.parent)]
    A.need(set(execution) == {"python", "argv", "pid"} and execution["argv"] == expected_argv
           and type(execution["pid"]) is int and execution["pid"] > 0
           and type(execution["python"]) is str and execution["python"].startswith("3.12."),
           "original actual public SOURCE producer argv and process")
    files = report["complete_input_files"]
    A.need(type(files) is dict and len(files) == 21 and len(final14) == 14,
           "all original21 complete client source inputs")
    selected = {str(path), str(root / input_pin["path"])}
    for name, pin in files.items():
        A.need(name == pin["path"], "exact source input path")
        custody.read(root / name, pin, 1 << 20)
        selected.add(str(root / name))
    client_root = path.parent / "client14"
    complete14 = report["complete_client14"]
    A.need(set(complete14) == set(final14)
           and A.inventory(path.parent) == sorted(["REPORT.json"] + ["client14/" + name for name in final14]),
           "exact complete15 SOURCE output inventory")
    for name, raw14 in final14.items():
        pin = complete14[name]
        expected = client_root / name
        A.need(pin["path"] == str(expected)
               and custody.read(expected, pin, 1 << 20) == raw14
               and A.same(A.identity(raw14), report["complete_after14"][name]),
               "complete actual emitted final14 bound to exact clone candidate")
        selected.add(str(expected))
    custody.stable()
    return dict(report=dict(path=str(path), pin=admission["pin"], value=report),
                complete_source_reconstruction=rebuilt,
                selected_input_custody={name: custody.files[name] for name in sorted(selected)},
                client_root=str(client_root)), final14


def prepare(A, custody, I, root, modules, invocation):
    A.need(type(invocation) is dict and set(invocation) == {
        "schema", "binary", "source_admission", "client_admission", "reference_directory"}
        and invocation["schema"] == "heptatorch.rankn-canonical-bool-public-clone.native-invocation.v1",
        "complete explicit public clone invocation")
    pin = invocation["binary"]
    A.need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
           and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 64 << 20,
           "entire explicit fixed native executable")
    binary = Path(pin["path"]).absolute()
    A.need(str(binary) == pin["path"], "absolute native executable")
    custody.read(binary, pin, 64 << 20)
    D = modules["direct_worker"]
    source, original14 = D.read_source(A, custody, modules, root, invocation["source_admission"])
    client, final14 = read_client(A, custody, modules, root, invocation["client_admission"])
    reference = D.read_reference(A, custody, modules, root, invocation["reference_directory"])
    family = reference["complete_family_file"]["value"]
    selected_cases(A, modules, family)
    own_input = root / PREFIX / "native-input.json"
    raw_input = custody.read(own_input, limit=1 << 20)
    A.need(A.same(A.decode(raw_input), I), "complete active native input reread")
    own_program = root / I["programs"]["worker"]["path"]
    A.need(own_program == Path(__file__).absolute(), "active whole public native worker")
    custody.read(own_program, I["programs"]["worker"], 1 << 20)
    selected = {str(own_input), str(own_program), str(binary), source["report"]["path"]}
    for fixed in FIXED.values():
        custody.read(root / fixed["path"], fixed, 1 << 20)
        selected.add(str(root / fixed["path"]))
    selected.update(str(Path(source["report"]["value"]["client14"]) / name) for name in original14)
    selected.update(reference["complete_input_custody"])
    selected.update(client["selected_input_custody"])
    A.need(all(name in custody.files for name in selected), "all exact public gate input files")
    facts = {name: custody.files[name] for name in sorted(selected)}
    for name, fact in source["complete_source_input_custody"].items():
        A.need(name not in facts or A.same(facts[name], fact), "identical shared core input physical custody")
        facts[name] = fact
    binding = dict(native_program=I["programs"]["worker"], fixed=FIXED, selected_ids=SELECTED_IDS,
        routes=list(ROUTES), counts=COUNTS, complete_core_SOURCE=source["report"]["pin"],
        complete_core_reconstruction=A.identity(A.encode(source["complete_source_reconstruction"])),
        complete_public_SOURCE=client["report"]["pin"],
        complete_public_reconstruction=A.identity(A.encode(client["complete_source_reconstruction"])),
        complete_client14={name: A.identity(raw) for name, raw in final14.items()},
        complete_reference_readback=A.identity(A.encode(reference)),
        complete_original24_reference=reference["complete_family_file"]["pin"],
        cold_binary_derivation_proved_here=False, public_input_creation_qualified=False,
        full_PyTorch_qualification=False)
    custody.stable()
    return binary, pin, source, client, final14, family, binding, facts

def exercise(A, modules, run, family):
    D, M = modules["direct_worker"], modules["cases"]
    rows = selected_cases(A, modules, family)
    completed = []
    for observed in rows:
        row, expected = observed["input"], observed["result"]["default"]
        name, first = row["id"], len(run.records)
        D.all_released(A, run.last_memory)
        replies = run.perform(name + "-fixture-create",
            lambda: run.session.native.request([M.wire_create(row, run.native_module.Payload)]), 1)
        response = D.one(A, list(replies), 147, payload=b"")
        source = run.session._wrap(response, rankn=True)
        A.need(type(source) is run.package.Tensor and source._session is run.session
               and source._rankn is True and source._released is False,
               "original147 fixture wrapped without claiming public creation")
        original = D.tensor_snapshot(A, modules, run.last_memory, source._handle)
        A.need(A.same(original["metadata"], observed["source"]), "entire actual original fixture equals reference input")
        calls = []
        for route in ROUTES:
            start = len(run.records)
            operation = source.clone if route == "method" else lambda: run.package.clone(source)
            result = run.perform(name + "-" + route + "-public-clone", operation, 3)
            A.need(type(result) is run.package.Tensor and result is not source
                   and result._session is run.session and result._rankn is True
                   and result._released is False and result._handle != source._handle,
                   "real independent public high-rank clone result")
            copied = D.copy_result(A, modules, run.last_memory, original, result._handle, expected)
            clone_records = run.records[start:]
            A.need(len(clone_records) == 3, "exact three actual frames within public clone")
            expected_commands = [(147, 1, 2, source._handle), (96, source._handle, 6),
                                 (185, 1, 1, source._handle)]
            A.need(all(record["application_body_hex"] == run.native_module.encode_packet([command]).hex()
                       for record, command in zip(clone_records, expected_commands)),
                   "whole147 metadata then physical96/query6 then185 public route")
            released = run.perform(name + "-" + route + "-release-copy", result.release, 1)
            A.need(released is None and result._released is True, "original public result release completed")
            D.unchanged(A, modules, run.last_memory, original)
            A.need(run.last_memory.live_tensor_count() == 1, "only original fixture remains after each public copy")
            calls.append(dict(route=route, record_first=start, record_clone_end=start + 3,
                record_end=len(run.records), actual_copy=copied, complete_reference=expected,
                source_handle=source._handle, result_handle=result._handle,
                full_input_owned_regions_unchanged=True, independent_tensor_storage_version=True,
                public_result_released=True))
        released = run.perform(name + "-release-fixture", source.release, 1)
        A.need(released is None and source._released is True, "fixture original release completed")
        D.all_released(A, run.last_memory)
        completed.append(dict(input=row, actual_input=original, expected_reference=expected,
            calls=calls, record_first=first, record_end=len(run.records),
            final_owner=run.last_owner, original147_fixture_creation_is_not_public_qualification=True,
            all_tensor_and_geometry_owners_released=True))
    final = run.perform("final-audit", lambda: run.session.native.request([(53,)]), 1)
    D.one(A, list(final), 53, value=1, payload=b"")
    D.all_released(A, run.last_memory)
    A.need(len(completed) == 4 and sum(len(row["calls"]) for row in completed) == 8
           and len(run.records) == COUNTS["declared_calls"], "complete four fixtures and eight actual public calls")
    return dict(selected_ids=SELECTED_IDS, routes=list(ROUTES), cases=completed, counts=COUNTS,
        final_owner=run.last_owner, actual_reference_source_case_count=24,
        actual_public_clone_calls=8, original147_fixture_creation_is_not_public_qualification=True,
        complete_native_values_observed=True, all_actual_inputs_match_full_reference=True,
        finite_public_clone_numeric_qualification=True, full_PyTorch_qualification=False)


class Live:
    def __init__(self, A, custody, modules, package, binary, binary_pin, output):
        self.A, self.modules, self.package = A, modules, package
        self.native_module = sys.modules[package.__name__ + "._native"]
        A.need(package.is_grad_enabled() is True, "original default transport gradient mode")
        self.actual = modules["public_support"].PublicRun(A, custody, modules, package, binary, binary_pin, output)
        self.session, self.records = self.actual.session, []
        self.label, self.within = None, 0
        try:
            self.initial_memory, self.initial_owner = self.actual.owner("initial-after-settings")
            self.last_memory, self.last_owner = self.initial_memory, self.initial_owner
            A.need(self.session.native._attempted == self.session.native._completed == 1,
                   "one original real TensorSession settings frame")
            modules["direct_worker"].all_released(A, self.initial_memory)
            self.original_request = self.session.native.request
            self.session.native.request = self.recording_request
        except BaseException as error:
            try:
                self.session.close()
            except BaseException as closing:
                error.add_note("original native close failure: " + type(closing).__name__ + ": " + str(closing))
            raise

    def recording_request(self, commands):
        A, N = self.A, self.native_module
        A.need(self.label is not None and type(commands) in (list, tuple),
               "every actual request belongs to one declared public operation")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        body = N.encode_packet(commands)
        unused, before = self.actual.owner(label + "-before")
        started = self.session.native._attempted
        rows, status, error_value, failure = [], 0, None, None
        try:
            rows = list(self.original_request(commands))
        except BaseException as error:
            failure = error
            if type(error) is N.NativeError:
                status = error.status
                error_value = dict(type=type(error).__name__, message=str(error), status=status)
            else:
                status = None
                error_value = dict(type=type(error).__name__, message=str(error))
        self.last_memory, self.last_owner = self.actual.owner(label + "-after")
        ended = self.session.native._completed
        self.records.append(dict(label=label, frame_start=started, frame_end=ended,
            status=status, application_body_hex=body.hex(),
            rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
            error=error_value, owner_before=before, owner_after=self.last_owner))
        if failure is not None:
            raise failure
        A.need(status == 0 and ended == started + 1 and self.session.native._attempted == ended,
               "one real successful frame with no retry or unobserved mode frames")
        return rows

    def perform(self, label, operation, expected_frames):
        self.A.need(self.label is None and type(label) is str and label,
                    "one nonrecursive public operation")
        start = len(self.records)
        self.label, self.within = label, 0
        try:
            result = operation()
        finally:
            self.label = None
        self.A.need(self.within == expected_frames and len(self.records) == start + expected_frames,
                    "exact real frame extent of original public callable")
        return result

    def close(self):
        self.session.close()

    @property
    def owners(self):
        return self.actual.owner_records


class Replay:
    """Consume complete retained original replies and Owners; start no process."""
    def __init__(self, A, modules, package, binary, binary_pin, output, records, owners, read_owner):
        self.A, self.modules, self.package = A, modules, package
        self.native_module = sys.modules[package.__name__ + "._native"]
        self.saved_records, self.saved_owners, self.read_owner = records, owners, read_owner
        self.records, self.owner_index, self.label, self.within = [], 0, None, 0
        A.need(package.is_grad_enabled() is True, "original default mode in stopped replay")
        outer = self

        class ReplayNative:
            def __init__(self, selected_binary, **options):
                A.need(selected_binary == binary and options == dict(timeout=120,
                    expected_sha256=binary_pin["sha256"], trace_directory=output / "transport"),
                    "original TensorSession arguments retained in stopped replay")
                self._attempted, self._completed, self.closed = 0, 0, False

            def request(self, commands):
                if self._completed == 0:
                    A.need(self._attempted == 0 and outer.native_module.encode_packet(commands)
                           == outer.native_module.encode_packet([(60082, 0, 1)]),
                           "original initialization already bound to first retained frame")
                    self._attempted = self._completed = 1
                    return [outer.native_module.Response(60082, 2, b"")]
                return outer.recording_request(commands)

            def command(self, opcode, *fields):
                return self.request([(opcode, *fields)])[0]

            def close(self):
                self.closed = True

        tensor_module = sys.modules[package.__name__ + "._tensor"]
        original_constructor = tensor_module.NativeSession
        tensor_module.NativeSession = ReplayNative
        try:
            self.session = package.TensorSession(binary, timeout=120,
                expected_sha256=binary_pin["sha256"], trace_directory=output / "transport")
        finally:
            tensor_module.NativeSession = original_constructor
        self.initial_memory, self.initial_owner = self.owner("initial-after-settings")
        self.last_memory, self.last_owner = self.initial_memory, self.initial_owner
        modules["direct_worker"].all_released(A, self.initial_memory)

    def owner(self, label):
        self.A.need(self.owner_index < len(self.saved_owners), "complete actual Owner observation retained")
        item = self.saved_owners[self.owner_index]
        self.owner_index += 1
        self.A.need(item["label"] == label, "exact retained Owner observation order")
        return self.read_owner(item), item

    def recording_request(self, commands):
        A, N = self.A, self.native_module
        A.need(self.label is not None and type(commands) in (list, tuple)
               and len(self.records) < len(self.saved_records), "one planned stopped request")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        old = self.saved_records[len(self.records)]
        A.need(type(old) is dict and set(old) == {"label", "frame_start", "frame_end",
            "status", "application_body_hex", "rows", "error", "owner_before", "owner_after"},
            "exact complete original frame observation schema")
        unused, before = self.owner(label + "-before")
        self.last_memory, self.last_owner = self.owner(label + "-after")
        rows = [N.Response(row["opcode"], row["value"], bytes.fromhex(row["payload_hex"]))
                for row in old["rows"]]
        started = self.session.native._attempted
        self.session.native._attempted = self.session.native._completed = started + 1
        wanted = dict(label=label, frame_start=started, frame_end=started + 1, status=0,
            application_body_hex=N.encode_packet(commands).hex(),
            rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
            error=None, owner_before=before, owner_after=self.last_owner)
        A.need(A.same(old, wanted), "every whole original frame regenerated through the real public client")
        self.records.append(wanted)
        return rows

    def perform(self, label, operation, expected_frames):
        self.A.need(self.label is None and type(label) is str and label,
                    "one nonrecursive stopped public operation")
        start = len(self.records)
        self.label, self.within = label, 0
        try:
            result = operation()
        finally:
            self.label = None
        self.A.need(self.within == expected_frames and len(self.records) == start + expected_frames,
                    "exact stopped frame extent of original public callable")
        return result

    def close(self):
        self.session.close()

    def finish(self):
        self.A.need(len(self.records) == len(self.saved_records) == COUNTS["declared_calls"]
                    and self.owner_index == len(self.saved_owners) == COUNTS["owner_observations"]
                    and self.session.native._attempted == self.session.native._completed == COUNTS["actual_frames"]
                    and self.session.closed is True,
                    "all41 original calls,83 Owners and original42 complete frames consumed after stop")


def parse_application_request(A, body):
    A.need(type(body) is bytes and 96 <= len(body) <= 1 << 20, "one complete bounded application body")
    marker, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(count == 1 and length == len(body), "exact single-command whole body")
    command = list(struct.unpack_from("<8Q", body, 32))
    if marker == b"HTORCH03":
        A.need(reserved == 0 and command[0] in (60082, 147, 185, 53),
               "only the declared ordinary fixture clone release and audit profile")
    else:
        A.need(marker == b"HTINSP01" and reserved == 1 and len(body) == 96
               and command[0] == 96 and command[2:] == [6, 0, 0, 0, 0, 0]
               and command[1] >> 32 and (command[1] >> 24 & 255) == 1
               and command[1] & 0xffffff, "one exact complete physical96/query6 inspection")
    return command

def verify_transport(A, modules, raw_files, binary_pin, records, native_module):
    P, wire = modules["public_support"], modules["wire"]
    requests = P.parse_envelopes(A, raw_files["transport/requests.frames.bin"], b"HTOWNR01")
    responses = P.parse_envelopes(A, raw_files["transport/responses.frames.bin"], b"HTOWNS01")
    journal = raw_files["transport/frames.jsonl"]
    A.need(journal.endswith(b"\n"), "complete terminal journal newline")
    events = [A.decode(line) for line in journal.splitlines()]
    A.need(len(requests) == len(responses) == len(events) == COUNTS["actual_frames"]
           and len(records) + 1 == len(events), "all42 frames with one original initialization")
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
        command = parse_application_request(A, body)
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
        A.need(type(status) is int and status == 0 and len(rows) == 1
               and rows[0]["opcode"] == command[0],
               "every actual successful response belongs to its complete declared command")
        decoded.append(dict(frame=number, command=command, status=status, rows=rows,
                            request=A.identity(request["raw"]), response=A.identity(response["raw"])))
    A.need(sum(row["command"][0] == 60082 for row in decoded) == 1
           and sum(row["command"][0] == 185 for row in decoded) == 8
           and sum(row["command"][0] == 147 for row in decoded) == 24
           and sum(row["command"][0] == 96 for row in decoded) == 8
           and sum(row["command"][0] == 53 for row in decoded) == 1,
           "one settings,24 fixture/metadata/release,8 inspections,8 public clones and one audit")
    return dict(transport=summary, full_frames=decoded, counts=COUNTS,
                complete_transport_replayed=True, automatic_request_retry=False)


def owner_reader(A, custody, modules, output, owners, artifacts):
    A.need(type(owners) is list and len(owners) == COUNTS["owner_observations"], "all83 original Owner observations")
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



def run_public_clone(A, custody, I, root, modules, invocation, output):
    binary, binary_pin, source, client, raw14, family, binding, facts = prepare(
        A, custody, I, root, modules, invocation)
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh external native output")
    for area in (root, Path(invocation["reference_directory"]).absolute(),
                 Path(source["report"]["value"]["candidate"]),
                 Path(source["report"]["value"]["client14"]), Path(client["report"]["path"]).parent):
        A.need(output != area and not output.is_relative_to(area) and not area.is_relative_to(output),
               "native evidence cannot overlap complete fixed source or reference inputs")
    output.mkdir(mode=0o700)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED_ONCE", invocation=invocation,
        binding=binding, selected_input_custody=facts, observations=None, artifacts=[],
        transport_replay=None, primary_failure=None, retention_failures=[],
        actual_HIA_execution=None, actual_Torch_executed_by_this_worker=False,
        complete_original24_Torch_observations_read=True, stopped_readback_completed=False,
        finite_eight_public_clone_numeric_qualification=False,
        public_input_creation_qualified=False, cold_binary_derivation_proved_here=False,
        full_PyTorch_qualification=False)
    run = primary = execution = None
    with modules["client_import"].import_client(
            raw14, Path(client["client_root"]), "bool_clone_public_actual_client") as package:
        try:
            run = Live(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            execution = exercise(A, modules, run, family)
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
                observations = dict(schema="heptatorch.rankn-canonical-bool-public-clone.native-observations.v1",
                    initial_owner=None if run is None else run.initial_owner,
                    owners=[] if run is None else run.owners, records=[] if run is None else run.records,
                    complete_execution=execution)
                raw = A.encode(observations)
                A.put(output / "observations.json", raw)
                report["observations"] = dict(path="observations.json", **A.identity(raw))
                pins, raw_files = modules["direct_worker"].collect_artifacts(A, custody, modules, output)
                report["artifacts"] = pins
                if primary is None:
                    N = sys.modules[package.__name__ + "._native"]
                    report["transport_replay"] = verify_transport(
                        A, modules, raw_files, binary_pin, observations["records"], N)
                    read_owner = owner_reader(A, custody, modules, output, observations["owners"], pins)
                    replay = Replay(A, modules, package, binary, binary_pin, output,
                                    observations["records"], observations["owners"], read_owner)
                    rebuilt = exercise(A, modules, replay, family)
                    replay.close()
                    replay.finish()
                    A.need(A.same(rebuilt, execution)
                           and A.same(replay.initial_owner, observations["initial_owner"]),
                           "all eight real public calls and whole Owners replay through unchanged client after stop")
                    report["stopped_readback_completed"] = True
                    report["finite_eight_public_clone_numeric_qualification"] = True
                custody.stable()
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
            report["status"] = STATUS if primary is None else "FAIL_ACTUAL_HIGH_RANK_PUBLIC_CLONE_PRESERVED"
            A.put_complete_report(output / "REPORT.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_public_clone(A, custody, I, root, modules, invocation, output)


def read_public_clone(A, custody, I, root, modules, invocation, output):
    """Read all retained originals after stop; replay client code without starting a process."""
    binary, binary_pin, source, client, raw14, family, binding, facts = prepare(
        A, custody, I, root, modules, invocation)
    output = Path(output).absolute()
    report_raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == REPORT_SCHEMA and report["status"] == STATUS
           and A.same(report["invocation"], invocation) and A.same(report["binding"], binding)
           and A.same(report["selected_input_custody"], facts)
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["actual_HIA_execution"] is True
           and report["actual_Torch_executed_by_this_worker"] is False
           and report["complete_original24_Torch_observations_read"] is True
           and report["stopped_readback_completed"] is True
           and report["finite_eight_public_clone_numeric_qualification"] is True
           and report["public_input_creation_qualified"] is False
           and report["cold_binary_derivation_proved_here"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete successful finite real public report and unchanged original input facts")
    artifacts = report["artifacts"]
    A.need(type(artifacts) is list and len({row["path"] for row in artifacts}) == len(artifacts)
           and A.inventory(output) == sorted(["REPORT.json"] + [row["path"] for row in artifacts]),
           "complete exact stopped public artifact inventory")
    raw_files = {}
    for pin in artifacts:
        raw = custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = raw
    op = report["observations"]
    A.need(op["path"] == "observations.json"
           and A.same({key: op[key] for key in ("blob_sha", "bytes", "sha256")},
                      A.identity(raw_files["observations.json"])), "complete actual observation file")
    observations = A.decode(raw_files["observations.json"])
    A.need(set(observations) == {"schema", "initial_owner", "owners", "records", "complete_execution"}
           and observations["schema"] == "heptatorch.rankn-canonical-bool-public-clone.native-observations.v1"
           and type(observations["records"]) is list
           and len(observations["records"]) == COUNTS["declared_calls"],
           "complete original real public observation schema")
    read_owner = owner_reader(A, custody, modules, output, observations["owners"], artifacts)
    with modules["client_import"].import_client(
            raw14, Path(client["client_root"]), "bool_clone_public_stopped_client") as package:
        N = sys.modules[package.__name__ + "._native"]
        transport = verify_transport(A, modules, raw_files, binary_pin, observations["records"], N)
        A.need(A.same(transport, report["transport_replay"]), "all stopped complete transport facts rebuilt")
        replay = Replay(A, modules, package, binary, binary_pin, output,
                        observations["records"], observations["owners"], read_owner)
        execution = exercise(A, modules, replay, family)
        replay.close()
        replay.finish()
        A.need(A.same(execution, observations["complete_execution"])
               and A.same(replay.initial_owner, observations["initial_owner"]),
               "all four inputs,eight public copies,42 whole frames and83 Owners rederived from actual originals")
    custody.stable()
    return dict(schema="heptatorch.rankn-canonical-bool-public-clone.complete-stopped-readback.v1",
        status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **A.identity(report_raw), value=report),
        complete_execution=execution, complete_transport=transport, complete_artifacts=artifacts,
        selected_original_inputs=report["selected_input_custody"],
        full_original_reference_case_count=24, finite_eight_public_clone_numeric_qualification=True,
        actual_HIA_rerun=False, actual_Torch_rerun=False,
        public_input_creation_qualified=False, cold_binary_derivation_proved_here=False,
        full_PyTorch_qualification=False)


def owner_roster_source_controls(A, custody, modules, root):
    """Exercise complete carrier-alias metadata checks without reading any native bytes."""
    raw_identity = dict(blob_sha="0" * 40, bytes=1, sha256="0" * 64)
    compressed = dict(path="owners/" + raw_identity["sha256"] + ".bin.gz",
                      blob_sha="1" * 40, bytes=1, sha256="1" * 64)
    owners = [dict(label="source-roster-" + str(number), pointer=str(number + 1), length=1, live=1,
                   raw=dict(raw_identity), compressed=dict(compressed))
              for number in range(COUNTS["owner_observations"])]
    reader = owner_reader(A, custody, modules, root / PREFIX / "UNUSED_SOURCE_OWNER", owners, [compressed])
    A.need(callable(reader), "same carrier with different observation labels and pointers is admitted")
    controls = [dict(control="same-carrier-identical-complete-description",
                     kind="positive", expected_rejection=False)]
    for label in ("same-carrier-different-raw-blob", "same-carrier-different-length-and-bytes"):
        bad = A.decode(A.encode(owners))
        if label == "same-carrier-different-raw-blob":
            bad[1]["raw"]["blob_sha"] = "2" * 40
        else:
            bad[1]["length"] = bad[1]["raw"]["bytes"] = 2
        try:
            owner_reader(A, custody, modules, root / PREFIX / "UNUSED_SOURCE_OWNER", bad, [compressed])
        except ValueError as error:
            A.need(str(error), "actual production roster check rejects inconsistent carrier metadata")
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("inconsistent reused Owner carrier escaped: " + label)
    return dict(schema="heptatorch.rankn-canonical-bool-public-clone.owner-carrier-source.v1",
        status="PASS_COMPLETE_OWNER_CARRIER_ROSTER_SOURCE_ONLY", controls=controls,
        total=3, positive=1, negative=2, actual_Owner_observed=False,
        original_Owner_bytes_decoded=False, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False)


def source_controls(A, custody, modules, root):
    """Execute existing public502/7 SOURCE and finite real-encoder profile controls only."""
    public_pin = FIXED["public_input"]
    public_input = A.decode(custody.read(root / public_pin["path"], public_pin, 1 << 20))
    final14, complete_public = modules["public_apply"].derive_client14(root, public_input)
    rows = selected_cases(A, modules)
    N = modules["encoder"]
    handle = (1 << 32) | (1 << 24) | 1
    positives = [(row["id"] + "-fixture", modules["cases"].wire_create(row, N.Payload)) for row in rows]
    positives += [("settings", (60082, 0, 1)), ("rankn-metadata", (147, 1, 2, handle)),
                  ("physical-inspection", (96, handle, 6)), ("public-clone185", (185, 1, 1, handle)),
                  ("public-release", (147, 1, 5, handle)), ("final-audit", (53,))]
    controls = []
    for label, command in positives:
        body = N.encode_packet([command])
        decoded = parse_application_request(A, body)
        A.need(decoded[0] == command[0], "actual original encoder positive profile")
        controls.append(dict(control=label, kind="positive", expected_rejection=False,
                             complete_packet_hex=body.hex(), decoded_command=decoded))
    ordinary = N.encode_packet([(185, 1, 1, handle)])
    inspection = N.encode_packet([(96, handle, 6)])
    def word(body, offset, value):
        return body[:offset] + struct.pack("<Q", value) + body[offset + 8:]
    double = word(word(inspection + inspection[32:], 8, 2), 16, 160)
    negatives = [
        ("ordinary-reserved-one", word(ordinary, 24, 1)),
        ("inspection-reserved-zero", word(inspection, 24, 0)),
        ("inspection-as-ordinary", b"HTORCH03" + word(inspection, 24, 0)[8:]),
        ("wrong-versioned-magic", b"HTSTOR01" + inspection[8:]),
        ("inspection-two-commands", double),
        ("other-inspection-query2", N.encode_packet([(96, handle, 2)])),
        ("other-inspection-query5", N.encode_packet([(96, handle, 5)])),
        ("inspection-wrong-opcode", word(inspection, 32, 13)),
        ("inspection-nonzero-padding", word(inspection, 88, 1)),
        ("inspection-storage-handle", word(inspection, 40, (1 << 32) | (2 << 24) | 1)),
        ("inspection-missing-generation", word(inspection, 40, (1 << 24) | 1)),
        ("incorrect-complete-length", word(inspection, 16, 97)),
        ("truncated-inspection", inspection[:-1]),
        ("outside-ordinary-domain", word(ordinary, 32, 186)),
    ]
    for label, body in negatives:
        try:
            parse_application_request(A, body)
        except ValueError as error:
            A.need(str(error), "actual source profile refusal")
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                complete_packet_hex=body.hex(), error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("finite public clone profile mutant escaped: " + label)
    A.need(len(controls) == 24 and len({row["control"] for row in controls}) == 24
           and len(positives) == 10 and len(negatives) == 14,
           "all24 finite profile controls")
    custody.stable()
    return dict(schema="heptatorch.rankn-canonical-bool-public-clone.native-source-controls.v1",
        status="PASS_PUBLIC_CLONE_NATIVE_ENTRY_SOURCE_ONLY",
        complete_public_SOURCE=complete_public,
        complete_final14={name: A.identity(raw) for name, raw in final14.items()},
        original_case_source=FIXED["cases"], original_complete24_identity=modules["cases"].case_identity(),
        selected_original_inputs=rows, selected_ids=SELECTED_IDS, planned_routes=list(ROUTES),
        planned_counts=COUNTS, format_controls=controls, total=24, positive=10, negative=14,
        complete_owner_carrier_roster_SOURCE=owner_roster_source_controls(A, custody, modules, root),
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        actual_Owner_observed=False, real_frame_counts_observed=False,
        native_numeric_qualification=False, finite_public_clone_numeric_qualification=False,
        full_PyTorch_qualification=False)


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
        report = source_controls(A, custody, modules, root)
        custody.stable()
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    if args.invocation is None or args.invocation_sha256 is None or args.output is None:
        parser.error("run/read requires complete invocation, SHA256 and output")
    invocation_path = Path(args.invocation).absolute()
    raw = custody.read(invocation_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == args.invocation_sha256, "entire caller-bound actual invocation")
    invocation = A.decode(raw)
    function = run_public_clone if args.mode == "run" else read_public_clone
    result = function(A, custody, I, root, modules, invocation, args.output)
    print(json.dumps(dict(status=result["status"], report={
        key: result["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=args.mode == "run", actual_Torch_rerun=False,
        finite_eight_public_clone_numeric_qualification=True,
        public_input_creation_qualified=False, full_PyTorch_qualification=False),
        sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
