"""Real public TensorSession I64 routes; complete fixed reference and stopped-process readback."""
import gzip
import hashlib
import itertools
import json
import math
import operator
import os
from pathlib import Path
import struct
import sys
import traceback
import types
import zlib
from collections import OrderedDict

FIXED = {
    "source_controls": {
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
    "shift_cases": {
        "path": "continuation/i64_bitwise_shift_v1/cases.py",
        "blob_sha": "77064343ae255ca8fe0604e070d25962f0a77586",
        "bytes": 7418,
        "sha256": "3613e1520a26382c7cb462be14d398571b40b32e2871f9edf88496f75837d053"
    },
    "divrem_cases": {
        "path": "continuation/i64_signed_divrem_v1/cases.py",
        "blob_sha": "55e9856d9141e62dc149687e7022645538f0ccda",
        "bytes": 7563,
        "sha256": "0d1d5512f1272d47b076dcf521da01d77a1193a651b1860bbe2b650796be0e3a"
    },
    "wire": {
        "path": "tests/differentiable_view_native_review/protocol.py",
        "blob_sha": "89bae4e52991554e40824eb4abdafe2f6f9a29b7",
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    }
}
ORIGINAL_ENCODER = {
    "path": "continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/client14/heptatorch/_native.py",
    "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
    "bytes": 18703,
    "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}
PLAN = {
    "shift": [
        ("scalar-02", "all"), ("scalar-00", "method"), ("scalar-04", "function"),
        ("scalar-05", "function"), ("all-valid-counts", "function"),
        ("permuted-rank3", "method"), ("channels-last-both", "operator"),
        ("rank-64", "function"), ("same-handle", "method"),
        ("shared-transposed-storage", "method"), ("incompatible-broadcast", "all"),
    ],
    "divrem": [
        ("boundary-mixed-sign", "all"), ("boundary-min-negative-one", "all"),
        ("rank-02-permuted", "method"), ("rank-64-gapped", "function"),
        ("zero-stride-and-overlap", "method"), ("shared-storage-broadcast", "function"),
        ("same-handle-rank-64", "method"), ("boundary-zero-divisor", "all"),
        ("late-zero-divisor", "method"), ("shape-rejection-before-zero", "all"),
    ],
}
OPERATOR_NAMES = {"bitwise_and": "and", "bitwise_or": "or", "bitwise_xor": "xor",
                  "bitwise_left_shift": "lshift", "bitwise_right_shift": "rshift",
                  "floor_divide": "floordiv", "remainder": "mod"}
OPERATOR_CALLS = {"and": operator.and_, "or": operator.or_, "xor": operator.xor,
                  "lshift": operator.lshift, "rshift": operator.rshift,
                  "floordiv": operator.floordiv, "mod": operator.mod}
SCHEMA = "heptatorch.i64-public-client.actual-native.v1"
STATUS = "PASS_COMPLETE_PUBLIC_I64_NATIVE_FIXED_REFERENCE"


def metadata_contract(A, value):
    A.need(type(value) is dict and set(value) == META_KEYS, "complete exact nine-field I64 metadata")
    A.need(type(value["dtype"]) is int and value["dtype"] == 2
           and type(value["width"]) is int and value["width"] == 8, "exact I64 type identity")
    A.need(type(value["shape"]) is list and type(value["strides"]) is list
           and len(value["shape"]) == len(value["strides"]) <= 64
           and all(type(x) is int and 0 <= x < (1 << 63) for x in value["shape"] + value["strides"]),
           "exact bounded metadata geometry")
    A.need(type(value["offset"]) is int and value["offset"] >= 0
           and type(value["storage_bytes"]) is int and value["storage_bytes"] >= 0
           and type(value["numel"]) is int and value["numel"] == math.prod(value["shape"]),
           "exact metadata byte/count bounds")
    for name in ("physical_hex", "logical_hex"):
        A.need(type(value[name]) is str and bytes.fromhex(value[name]).hex() == value[name],
               "canonical complete bytes")
    A.need(len(bytes.fromhex(value["logical_hex"])) == 8 * value["numel"]
           and len(bytes.fromhex(value["physical_hex"])) == value["storage_bytes"],
           "complete logical and physical byte extents")


def input_metadata(A, desc):
    raw = bytes.fromhex(desc["physical_hex"])
    A.need(desc["dtype"] == 2 and desc["width"] == 8
           and len(raw) == desc["storage_elements"] * 8, "complete original operand bytes")
    logical = bytearray()
    for coordinates in itertools.product(*(range(size) for size in desc["shape"])):
        offset = desc["offset"] + sum(i * stride for i, stride in zip(coordinates, desc["strides"]))
        A.need(0 <= offset * 8 <= len(raw) - 8, "original logical address in retained Storage")
        logical.extend(raw[offset * 8:offset * 8 + 8])
    result = dict(dtype=2, width=8, shape=desc["shape"], strides=desc["strides"],
                  offset=desc["offset"], storage_bytes=len(raw), numel=math.prod(desc["shape"]),
                  logical_hex=logical.hex(), physical_hex=raw.hex())
    metadata_contract(A, result)
    return result


def bind_reference(A, module, family, value):
    A.need(value["schema"] == "heptatorch.i64-" + family + ".actual-torch-reference.v1"
           and value["status"] == "PASS_FIXED_TORCH_I64_" + family.upper() + "_REFERENCE"
           and value["upstream_commit"] == value["source_semantics_commit"] == SOURCE_COMMIT
           and value["actual_oracle_build_commit"] == ORACLE_COMMIT
           and value["Torch_executed"] is True and value["native_HIA_executed"] is False
           and A.same(value["cases_source"], FIXED[family + "_cases"]), "whole fixed actual reference identity")
    originals = module.cases()
    observations = value["cases"]
    population = (27, 135) if family == "shift" else (50, 183)
    A.need(type(observations) is list and len(originals) == len(observations) == population[0]
           and sum(len(row["actions"]) for row in originals) == population[1],
           "complete original family case/operation population")
    for original, observed in zip(originals, observations):
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], original), "complete ordered original reference case")
        for side in ("left", "right"):
            metadata_contract(A, observed[side])
            A.need(A.same(observed[side], input_metadata(A, original[side])),
                   "all original reference operand bytes and metadata")
        A.need(type(observed["results"]) is list
               and len(observed["results"]) == len(original["actions"]), "all original reference outcomes")
        for action, result in zip(original["actions"], observed["results"]):
            A.need(type(result) is dict and type(result["action"]) is int and result["action"] == action
                   and result["name"] == module.ACTIONS[action], "ordered exact reference operation")
            if original["expected_error"] is None:
                A.need(set(result) == {"action", "name", "status", "default"}
                       and result["status"] == "success", "complete actual successful reference")
                metadata_contract(A, result["default"])
            else:
                A.need(set(result) == {"action", "name", "status", "error_type", "error_message"}
                       and result["status"] == "error" and result["error_type"] == "RuntimeError"
                       and type(result["error_message"]) is str
                       and result["error_message"], "complete actual reference refusal")
    return {row["input"]["id"]: row for row in observations}


def load_inputs(A, custody, repository, client14, reference_files):
    repository, client14 = Path(repository).absolute(), Path(client14).absolute()
    own = Path(__file__).absolute()
    A.need(own == A.relative(repository, "continuation/client14_canonical_import_v1/native_public_worker.py")
           and str(own) in custody.files, "parent bound fixed public worker before import")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    modules = {}
    for role, pin in FIXED.items():
        path = A.relative(repository, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path, "fixed_public_i64_" + role)
    controls = modules["source_controls"]
    A.need(A.inventory(client14) == sorted(controls.AFTER), "complete exact final client14 inventory")
    raw14 = {path: custody.read(A.relative(client14, path), pin, 1 << 20)
             for path, pin in controls.AFTER.items()}
    A.need(A.inventory(client14) == sorted(raw14), "client inventory stable after full read")
    A.need(type(reference_files) is dict and set(reference_files) == {"shift", "divrem"},
           "two complete fixed actual reference family files")
    references, reference_identity = {}, {}
    for family in ("shift", "divrem"):
        item = reference_files[family]
        A.need(type(item) is dict and set(item) == {"path", "pin"}, "explicit reference path and identity")
        raw = custody.read(Path(item["path"]).absolute(), item["pin"], 32 << 20)
        references[family] = bind_reference(A, modules[family + "_cases"], family, A.decode(raw))
        reference_identity[family] = dict(path=str(Path(item["path"]).absolute()), **A.identity(raw))
    return modules, raw14, references, reference_identity


def selected_routes(A, family, row, mode):
    actions = row["actions"] if family == "shift" else [a for a in row["actions"] if a >= 4]
    result = []
    for action in actions:
        name = ({1: "bitwise_and", 2: "bitwise_or", 3: "bitwise_xor",
                 4: "bitwise_left_shift", 5: "bitwise_right_shift"} if family == "shift"
                else {4: "floor_divide", 5: "remainder", 6: "fmod"})[action]
        methods = ["function", "method"] + (["operator", "reflected"] if name in OPERATOR_NAMES else [])
        A.need(mode == "all" or mode in methods, "finite public method domain")
        for method in methods if mode == "all" else [mode]:
            result.append(dict(family=family, case_id=row["id"], action=action, name=name,
                               opcode=158 if family == "shift" else 150, method=method))
    return result


def complete_plan(A, references):
    result = []
    for family, selections in PLAN.items():
        for name, mode in selections:
            A.need(name in references[family], "fixed selected public input exists")
            row = references[family][name]["input"]
            A.need(all(math.prod(row[side]["shape"]) > 0 for side in ("left", "right")),
                   "public subset binds the current nonempty input metadata domain")
            result.extend(selected_routes(A, family, row, mode))
    A.need(len(result) == 143 and sum(x["family"] == "shift" for x in result) == 85,
           "exact143 finite primary public routes")
    return result

def input_witness(memory, handle):
    public = memory.row(1, handle)
    node = memory.node(public[6])
    data_row, data = memory.storage(node[27])
    result = dict(public=list(public), descriptor=list(node), data_row=list(data_row),
                  data_hex=data.hex(), version_row=list(memory.row(3, node[28])))
    if node[0] > 4:
        hold = memory.row(6, node[13])
        row, geometry = memory.storage(hold[2])
        result.update(geometry_hold=list(hold), geometry_storage=list(row), geometry_hex=geometry.hex())
    return result


class PublicRun:
    def __init__(self, A, custody, modules, package, binary, binary_pin, output):
        self.A, self.custody, self.modules, self.package = A, custody, modules, package
        self.output = output
        self.records, self.case_records, self.owner_records = [], [], []
        self.saved_owners = {}
        self.session = package.TensorSession(
            binary, timeout=120, expected_sha256=binary_pin["sha256"],
            trace_directory=output / "transport")
        original = modules["owner_client"]
        class BorrowedOwner(original.OwnerSession):
            def __init__(borrowed, native):
                borrowed.native, borrowed.pid, borrowed.base = native, native.pid, None
            def poll(borrowed):
                return borrowed.native._process.poll()
        self.owner_view = BorrowedOwner(self.session.native)

    def owner(self, label):
        value = self.owner_view.owner()
        raw = value["bytes"]
        self.A.need(0 < len(raw) == value["length"] <= 64 << 20
                    and value["live"] == 1, "entire bounded actual public child Owner")
        pin = self.A.identity(raw)
        if pin["sha256"] not in self.saved_owners:
            zipped = gzip.compress(raw, compresslevel=1, mtime=0)
            path = "owners/" + pin["sha256"] + ".bin.gz"
            self.A.put(self.A.relative(self.output, path), zipped)
            zipped_pin = dict(path=path, **self.A.identity(zipped))
            self.custody.read(self.A.relative(self.output, path), zipped_pin, 64 << 20)
            self.saved_owners[pin["sha256"]] = dict(raw=pin, compressed=zipped_pin)
        evidence = dict(label=label, pointer=str(value["pointer"]), length=len(raw),
                        live=1, **self.saved_owners[pin["sha256"]])
        self.owner_records.append(evidence)
        return self.modules["observer"].Memory(raw), evidence

    def snapshot(self, tensor, label, *, output=False):
        meta = tensor.metadata()
        logical = tensor.to_bytes()
        self.A.need(meta.dtype is self.package.int64 and meta.requires_grad is False,
                    "actual public I64 noAD metadata")
        memory, owner_pin = self.owner(label)
        public = memory.row(1, tensor._handle)
        node = memory.node(public[6])
        storage, physical = memory.storage(meta.storage_id)
        version = memory.row(3, meta.version_id)
        self.A.need(node[24] == tensor._handle and node[27] == meta.storage_id
                    and node[28] == meta.version_id and node[29] == meta.storage_offset_bytes
                    and node[40] == meta.incarnation and node[72] == 2
                    and node[0] == len(meta.shape) and node[1] == meta.numel
                    and version[2] == meta.version and len(physical) == meta.storage_bytes,
                    "complete public metadata bound to independently read Owner identities")
        result = dict(dtype=2, width=8, shape=list(meta.shape), strides=list(meta.strides),
                      offset=meta.storage_offset_bytes // 8, storage_bytes=len(physical),
                      numel=meta.numel, logical_hex=logical.hex(), physical_hex=physical.hex())
        metadata_contract(self.A, result)
        if output:
            actual = memory.tensor(tensor._handle)
            self.A.need(self.A.same({name: actual[name] for name in META_KEYS}, result),
                        "public values/layout equal independent complete output Owner decode")
        return dict(metadata=result, handle=tensor._handle, storage=meta.storage_id,
                    version_handle=meta.version_id, incarnation=meta.incarnation,
                    owner=owner_pin, witness=input_witness(memory, tensor._handle)), memory

    def operands(self, row):
        held = []
        def base(desc):
            value = self.session.from_bytes(bytes.fromhex(desc["physical_hex"]),
                                            [desc["storage_elements"]], dtype=self.package.int64)
            held.append(value)
            return value
        def alias(source, desc):
            value = source.as_strided(desc["shape"], desc["strides"], desc["offset"])
            self.A.need(value is not source and value._handle != source._handle,
                        "actual public as_strided owns a distinct alias handle")
            held.append(value)
            return value
        left_base = base(row["left"])
        left = alias(left_base, row["left"])
        if row["relation"] == "same-handle":
            self.A.need(self.A.same(row["left"], row["right"]), "entire same-handle operand equality")
            right = left
        else:
            if row["relation"] == "shared-storage":
                self.A.need(row["left"]["physical_hex"] == row["right"]["physical_hex"],
                            "complete shared-storage bytes")
                right_base = left_base
            else:
                self.A.need(row["relation"] == "independent", "fixed public operand relation")
                right_base = base(row["right"])
            right = alias(right_base, row["right"])
        left_observed, left_memory = self.snapshot(left, row["id"] + "-input-left")
        right_observed, right_memory = self.snapshot(right, row["id"] + "-input-right")
        for side, observed in (("left", left_observed), ("right", right_observed)):
            self.A.need(self.A.same(observed["metadata"], input_metadata(self.A, row[side])),
                        "complete actual public input matches fixed reference operand")
        same_storage = left_observed["storage"] == right_observed["storage"]
        self.A.need(same_storage == (row["relation"] != "independent")
                    and (left is right) == (row["relation"] == "same-handle"),
                    "actual public handle and Storage relationships")
        memory, owner_pin = self.owner(row["id"] + "-input-complete")
        witnesses = {str(t._handle): input_witness(memory, t._handle) for t in held}
        return left, right, held, dict(left=left_observed, right=right_observed,
                                      complete_owner=owner_pin, input_witnesses=witnesses)

    def unchanged(self, memory, before):
        for handle, original in before["input_witnesses"].items():
            self.A.need(self.A.same(input_witness(memory, int(handle)), original),
                        "all complete public input-owned regions unchanged")

    def invoke(self, route, left, right):
        method, name = route["method"], route["name"]
        if method == "function":
            return getattr(self.package, name)(left, right)
        if method == "method":
            return getattr(left, name)(right)
        symbol = OPERATOR_NAMES[name]
        if method == "operator":
            return OPERATOR_CALLS[symbol](left, right)
        self.A.need(method == "reflected", "fixed public call form")
        return getattr(right, "__r" + symbol + "__")(left)

    def success(self, route, expected, left, right, before, *, recovery=False):
        started = self.session.native._attempted
        result = self.invoke(route, left, right)
        ended = self.session.native._completed
        self.A.need(isinstance(result, self.package.Tensor)
                    and result._session is self.session and result._rankn,
                    "real public native output object")
        try:
            observed, memory = self.snapshot(result, route["case_id"] + "-" + route["name"]
                                             + "-" + route["method"] + ("-recovery" if recovery else ""), output=True)
            self.unchanged(memory, before)
            self.A.need(observed["handle"] not in (left._handle, right._handle)
                        and observed["storage"] not in {before[side]["storage"] for side in ("left", "right")}
                        and observed["version_handle"] not in {
                            before[side]["version_handle"] for side in ("left", "right")},
                        "output Tensor/Storage/Version is independent of both input operands")
            if recovery:
                self.A.need(observed["metadata"]["shape"] == before["left"]["metadata"]["shape"]
                            and observed["metadata"]["logical_hex"] == before["left"]["metadata"]["logical_hex"],
                            "actual post-error bitwise-and identity continuation")
            else:
                self.A.need(self.A.same(observed["metadata"], expected["default"]),
                            "all nine actual public output fields equal fixed Torch reference")
            self.records.append(dict(route=route, kind="recovery" if recovery else "reference-success",
                                     status=0, frame_start=started, frame_end=ended,
                                     left_handle=left._handle, right_handle=right._handle,
                                     expected_command=[route["opcode"], 1, route["action"],
                                                       left._handle, right._handle, 0, 0, 0],
                                     result=observed, expected_reference=expected,
                                     full_input_owned_regions_unchanged=True))
        finally:
            result.release()

    def refusal(self, route, expected, status, left, right, before):
        memory_before, owner_before = self.owner(route["case_id"] + "-refusal-before-" + route["name"] + "-" + route["method"])
        self.unchanged(memory_before, before)
        started = self.session.native._attempted
        try:
            self.invoke(route, left, right)
        except self.package.NativeError as error:
            self.A.need(type(error) is self.package.NativeError and error.status == status,
                        "exact original NativeError class and native status")
            error_record = dict(error_type=type(error).__name__, error_message=str(error), status=error.status)
        else:
            raise ValueError("expected real public native refusal did not occur")
        ended = self.session.native._completed
        memory_after, owner_after = self.owner(route["case_id"] + "-refusal-after-" + route["name"] + "-" + route["method"])
        self.A.need(memory_before.raw == memory_after.raw
                    and all(owner_before[key] == owner_after[key] for key in ("pointer", "length", "live")),
                    "whole public native failed frame Owner pointer/length/live/bytes rollback")
        self.unchanged(memory_after, before)
        self.records.append(dict(route=route, kind="reference-refusal", status=status,
                                 frame_start=started, frame_end=ended,
                                 left_handle=left._handle, right_handle=right._handle,
                                 expected_command=[route["opcode"], 1, route["action"], left._handle, right._handle, 0, 0, 0],
                                 error=error_record, expected_reference=expected,
                                 owner_before=owner_before, owner_after=owner_after,
                                 full_input_owned_regions_unchanged=True, whole_owner_rollback=True,
                                 exact_Torch_error_text_qualified=False))
        recovery = dict(family=route["family"], case_id=route["case_id"], action=1,
                        name="bitwise_and", opcode=158, method="method",
                        after_refusal_name=route["name"], after_refusal_method=route["method"])
        self.success(recovery, None, left, left, before, recovery=True)

    def case(self, family, observed_reference, mode):
        row = observed_reference["input"]
        left, right, held, before = self.operands(row)
        first_record = len(self.records)
        outcomes = {value["action"]: value for value in observed_reference["results"]}
        for route in selected_routes(self.A, family, row, mode):
            expected = outcomes[route["action"]]
            if expected["status"] == "success":
                self.success(route, expected, left, right, before)
            else:
                error = row["expected_error"]
                status = 2 if error in (2, "shape") else 7
                self.A.need(error in (2, "shape", "zero_division"), "fixed native failure domain")
                self.refusal(route, expected, status, left, right, before)
        memory, owner_pin = self.owner(family + "-" + row["id"] + "-before-release")
        self.unchanged(memory, before)
        released = []
        for tensor in reversed(held):
            if tensor._handle not in released:
                released.append(tensor._handle)
                tensor.release()
        memory, after_release = self.owner(family + "-" + row["id"] + "-released")
        self.A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                    "every case releases every actual public Tensor and geometry owner")
        evidence = dict(family=family, input=row, mode=mode, actual_inputs=before,
                        record_first=first_record, record_end=len(self.records),
                        before_release=owner_pin, after_release=after_release,
                        released_handles=released, all_public_and_geometry_owners_released=True)
        path = "cases/" + family + "-" + row["id"] + ".json"
        self.A.put(self.A.relative(self.output, path), self.A.encode(evidence))
        self.case_records.append(dict(path=path, **self.A.identity(self.A.encode(evidence))))

def parse_envelopes(A, raw, magic):
    rows, at = [], 0
    while at < len(raw):
        A.need(len(raw) - at >= 16, "complete retained envelope header")
        marker, length = struct.unpack_from("<8sQ", raw, at)
        A.need(marker == magic and 32 <= length <= 1 << 20
               and at + 16 + length <= len(raw), "complete bounded retained frame")
        whole = raw[at:at + 16 + length]
        rows.append(dict(raw=whole, body=whole[16:]))
        at += len(whole)
    A.need(at == len(raw), "entire transport consumed without prefix or trailing data")
    return rows


def parse_application_request(A, body):
    A.need(32 <= len(body) <= 1 << 20, "complete bounded actual application body")
    marker, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(length == len(body) and 0 < count <= 16383 and 32 + 64 * count <= len(body),
           "entire actual application request extent")
    commands = [list(struct.unpack_from("<8Q", body, 32 + 64 * n)) for n in range(count)]
    allowed = {60082, 97, 111, 147, 13, 96, 98, 41, 53, 150, 158}
    A.need(all(command[0] in allowed for command in commands), "only declared actual public commands")
    if marker == b"HTORCH03":
        A.need(reserved == 0 and not any(command[0] == 96 and command[2] in (2, 3, 4, 5, 6)
                                        for command in commands),
               "original ordinary command framing excludes versioned metadata queries")
    else:
        A.need(marker == b"HTINSP01" and reserved == 1 and count == 1 and len(body) == 96,
               "exact original physical-metadata inspection frame")
        command = commands[0]
        A.need(command[0] == 96 and command[2:] == [6, 0, 0, 0, 0, 0]
               and command[1] >> 32 and (command[1] >> 24 & 255) == 1 and command[1] & 0xffffff,
               "only actual query6 with one complete Tensor handle and all zero padding")
    return commands


def verify_transport(A, raw_files, binary_pin, records, wire):
    request_raw, response_raw = raw_files["transport/requests.frames.bin"], raw_files["transport/responses.frames.bin"]
    requests = parse_envelopes(A, request_raw, b"HTOWNR01")
    responses = parse_envelopes(A, response_raw, b"HTOWNS01")
    events_raw = raw_files["transport/frames.jsonl"]
    A.need(events_raw.endswith(b"\n"), "complete newline-terminated transport journal")
    events = [A.decode(line) for line in events_raw.splitlines()]
    A.need(len(requests) == len(responses) == len(events), "all actual requests/responses/journal frames")
    summary = A.decode(raw_files["transport/transport.json"])
    A.need(summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events),
           "actual process clean EOF/exit and no automatic retries")
    for field in ("binary_before", "binary_after"):
        A.need(summary[field] == {key: binary_pin[key] for key in ("bytes", "sha256")},
               "complete actual child executable identity before/after")
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
        actual = A.identity(raw_files["transport/" + name])
        A.need(summary[name] == {key: actual[key] for key in ("bytes", "sha256")},
               "whole original transport file identity")
    for key, path in (("stderr", "transport/stderr.bin"),
                      ("stdout_after_responses", "transport/stdout-after-responses.bin")):
        A.need(raw_files[path] == b"" and summary[key] == {
            "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()}, "both retained native terminal streams empty")
    decoded, target_frames = [], []
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        commands = parse_application_request(A, body)
        count = len(commands)
        status, result = wire.parse(response["body"])
        A.need(type(event) is dict and set(event) == {"frame", "request", "response", "status"}
               and event["frame"] == number and event["status"] == status, "entire actual frame journal entry")
        for key, raw in (("request", request["raw"]), ("response", response["raw"])):
            actual = A.identity(raw)
            A.need(event[key] == {k: actual[k] for k in ("bytes", "sha256")}, "whole journal envelope identity")
        if status == 0:
            A.need(len(result) == len(commands) and [item["opcode"] for item in result] ==
                   [command[0] for command in commands], "every successful row bound to its command")
        else:
            A.need(result == [], "failed actual frame has no success rows")
        record = dict(frame=number, commands=commands, status=status,
                      request=A.identity(request["raw"]), response=A.identity(response["raw"]),
                      rows=[dict(opcode=item["opcode"], value=item["value"],
                                 payload_hex=item["payload"].hex()) for item in result])
        decoded.append(record)
        if any(command[0] in (150, 158) for command in commands):
            A.need(count == 1 and len(body) == 96, "one complete operation command without hidden payload")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == 186, "all186 public primary and continuation operations")
    A.need([record["frame_end"] for record in records] == target_frames,
           "all actual operation frames exactly match the complete public call record order")
    previous_end = 0
    for record in records:
        start, end = record["frame_start"], record["frame_end"]
        A.need(type(start) is int and type(end) is int and previous_end <= start < end <= len(decoded),
               "each public call owns its actual completed frame interval")
        actual = decoded[end - 1]
        A.need(actual["commands"] == [record["expected_command"]] and actual["status"] == record["status"],
               "actual final command and native status match every public call")
        if record["status"] == 0:
            A.need(len(actual["rows"]) == 1 and actual["rows"][0]["payload_hex"] == ""
                   and actual["rows"][0]["value"] == record["result"]["handle"],
                   "actual operation response binds the retained public output handle")
        else:
            A.need(actual["rows"] == [], "actual refusal has no output handle")
        previous_end = end
    errors = [row for row in decoded if row["status"]]
    A.need(len(errors) == 43 and all(row["frame"] in target_frames for row in errors)
           and sum(row["status"] == 2 for row in errors) == 30
           and sum(row["status"] == 7 for row in errors) == 13,
           "exact43 public-native refusals, no hidden metadata errors")
    A.need(sum(row["commands"][0][0] == 158 for row in decoded if row["frame"] in target_frames) == 128
           and sum(row["commands"][0][0] == 150 for row in decoded if row["frame"] in target_frames) == 58,
           "exact native opcode population including continuation")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), primary_operations=143, continuation_operations=43,
                native_operations=186, shape_refusals=30, zero_domain_refusals=13,
                complete_transport_replayed=True, no_native_request_retries=True)


def source_facts(A, custody, repository, binary, client14, reference_files):
    paths = [Path(__file__).absolute(), Path(binary).absolute()]
    paths += [A.relative(repository, pin["path"]) for pin in FIXED.values()]
    controls_path = A.relative(repository, FIXED["source_controls"]["path"])
    controls = A.load_module(custody.read(controls_path, FIXED["source_controls"], 1 << 20),
                             controls_path, "fixed_public_i64_fact_controls")
    paths += [A.relative(client14, path) for path in controls.AFTER]
    paths += [Path(reference_files[family]["path"]).absolute() for family in ("shift", "divrem")]
    names = sorted({str(path) for path in paths})
    A.need(all(name in custody.files for name in names), "all selected actual inputs have whole custody")
    return {name: custody.files[name] for name in names}


def artifact_manifest(A, custody, output):
    result = []
    for name in A.inventory(output):
        A.need(name != "REPORT.json", "report written after all original artifacts")
        raw = custody.read(A.relative(output, name), limit=64 << 20)
        result.append(dict(path=name, **A.identity(raw)))
    return result


def run_public_native(A, custody, repository, binary, expected_binary_pin, client14, reference_files, output):
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.platform == "linux" and os.uname().machine == "x86_64", "actual isolated Linux x86_64 Python")
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh actual public-native output")
    for root in (repository, client14):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "actual public outputs are separate from source inputs")
    modules, raw14, references, reference_identity = load_inputs(A, custody, repository, client14, reference_files)
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01" and os.access(binary, os.X_OK), "complete executable ELF64")
    binary_pin = A.identity(binary_raw)
    plan = complete_plan(A, references)
    output.mkdir(parents=True, mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", actual_HIA_execution=False,
                  Torch_executed=False, reference_Torch_executed=True,
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  target_source_version_equivalence_qualified=False, exact_Torch_error_text_qualified=False,
                  binary=dict(path=str(binary), **binary_pin),
                  final_client14={name: A.identity(value) for name, value in raw14.items()},
                  reference_files=reference_identity, source_programs=FIXED, public_plan=plan,
                  numeric_qualification=False, complete=False)
    active, failure = None, None
    try:
        with modules["source_controls"].import_client(raw14, client14, "hia_i64_public_actual_candidate") as package:
            active = PublicRun(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            for family, selections in PLAN.items():
                for name, mode in selections:
                    active.case(family, references[family][name], mode)
            A.need(len(active.records) == 186 and len(active.case_records) == 21,
                   "complete finite public actual population")
            A.need(active.session.audit() is True, "final actual object obligation audit")
            memory, final_owner = active.owner("final-public-owner-before-close")
            A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                   "all public Tensor and geometry owners released before process stop")
            report["final_owner_before_close"] = final_owner
            active.session.close()
            A.need(active.session.closed, "public process closed")
            report.update(records=active.records, cases=active.case_records,
                          owners=active.owner_records, all21_cases_complete=True,
                          public_reference_successes=100, public_refusals=43, public_recoveries=43,
                          all_input_owned_regions_unchanged=True, all43_failures_whole_owner_rollback=True,
                          original_NativeError_retained=True, all_public_handles_released=True,
                          all_geometry_holds_released=True)
        custody.stable()
        report["selected_input_custody"] = source_facts(A, custody, repository, binary, client14, reference_files)
        report["artifacts"] = artifact_manifest(A, custody, output)
        raw_files = {pin["path"]: custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
                     for pin in report["artifacts"] if pin["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(A, raw_files, binary_pin, active.records, modules["wire"])
        report.update(status=STATUS, numeric_qualification=True, complete=True)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_PUBLIC_I64_NATIVE", error_type=type(error).__name__,
                      error_message=str(error), traceback=traceback.format_exc(),
                      numeric_qualification=False, complete=False)
        if active is not None:
            try:
                active.session.close()
            except BaseException as cleanup:
                report["close_error"] = dict(type=type(cleanup).__name__, message=str(cleanup))
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records)
        try:
            report["artifacts"] = artifact_manifest(A, custody, output)
        except BaseException as retention:
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
    A.put(output / "REPORT.json", A.encode(report))
    if failure is not None:
        raise failure
    return read_public_report(A, custody, repository, output, expected_binary_pin, client14, reference_files)

def input_from_owner(A, memory, handle):
    public = memory.row(1, handle)
    node = memory.node(public[6])
    rank, count = node[0], node[1]
    A.need(node[24] == handle and node[25] != 0 and node[30] == node[38] == 1
           and node[72] == 2 and node[4] == 0 and rank <= 64,
           "complete actual noAD I64 public input descriptor")
    if rank <= 4:
        shape, strides = list(node[12:12 + rank]), list(node[16:16 + rank])
    else:
        A.need(node[12] == 5931051888428469041
               and node[15:20] == (public[6], node[40], rank, 0, 0),
               "complete actual input geometry union")
        hold = memory.row(6, node[13])
        geometry_bytes = 64 + 16 * rank
        A.need(node[14] == geometry_bytes and hold[3:] == (1, 4, public[6], node[40], geometry_bytes),
               "complete input geometry ownership record")
        storage, geometry = memory.storage(hold[2])
        A.need(storage[3] == geometry_bytes and storage[5] == storage[6] == 1 and storage[7] == 0,
               "input geometry has one live strong owner")
        words = struct.unpack("<" + "Q" * (geometry_bytes // 8), geometry)
        A.need(words[:8] == (5931051888428470065, 1, rank, public[6], node[40],
                            count, geometry_bytes, 0), "complete input geometry header")
        shape, strides = list(words[8:8 + rank]), list(words[8 + rank:])
    storage, physical = memory.storage(node[27])
    A.need(node[29] % 8 == 0 and math.prod(shape) == count, "complete input geometry byte interpretation")
    logical = bytearray()
    for coordinates in itertools.product(*(range(size) for size in shape)):
        at = node[29] + 8 * sum(i * stride for i, stride in zip(coordinates, strides))
        A.need(0 <= at <= len(physical) - 8, "independent input logical address")
        logical.extend(physical[at:at + 8])
    result = dict(dtype=2, width=8, shape=shape, strides=strides, numel=count,
                  offset=node[29] // 8, storage_bytes=len(physical),
                  logical_hex=logical.hex(), physical_hex=physical.hex())
    metadata_contract(A, result)
    return result


def read_public_report(A, custody, repository, output, expected_binary_pin, client14, reference_files):
    """Pure complete stopped-process readback; starts no process and accesses no network."""
    repository, output, client14 = (Path(value).absolute() for value in (repository, output, client14))
    modules, raw14, references, reference_identity = load_inputs(A, custody, repository, client14, reference_files)
    raw_report = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["exact_Torch_error_text_qualified"] is False
           and report["target_source_version_equivalence_qualified"] is False,
           "complete successful public-native report with explicit qualification boundary")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["reference_files"], reference_identity)
           and A.same(report["source_programs"], FIXED)
           and A.same(report["final_client14"], {name: A.identity(raw) for name, raw in raw14.items()}),
           "all complete original report source and reference identities")
    binary_path = Path(report["binary"]["path"]).absolute()
    binary_raw = custody.read(binary_path, expected_binary_pin, 16 << 20)
    binary_pin = A.identity(binary_raw)
    A.need(A.same(report["binary"], dict(path=str(binary_path), **binary_pin)),
           "actual report binary equals exact two-cold parent selection")
    selected = source_facts(A, custody, repository, binary_path, client14, reference_files)
    A.need(A.same(report["selected_input_custody"], selected), "all selected original source bytes and nine fields")
    A.need(A.same(report["public_plan"], complete_plan(A, references)), "entire fixed public operation plan")
    pins = report["artifacts"]
    A.need(type(pins) is list and len({pin["path"] for pin in pins}) == len(pins)
           and A.inventory(output) == sorted(["REPORT.json"] + [pin["path"] for pin in pins]),
           "exact complete stopped-process artifact inventory")
    raw_files, artifact_pins = {}, {}
    for pin in pins:
        raw = custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
        artifact_pins[pin["path"]] = pin
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = raw
    owner_cache = OrderedDict()
    owner_paths = set()
    evidence_set = set()
    for item in report["owners"]:
        A.need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
               and type(item["label"]) is str and type(item["pointer"]) is str
               and str(int(item["pointer"])) == item["pointer"] and 0 < int(item["pointer"]) < (1 << 64)
               and type(item["live"]) is int and item["live"] == 1 and type(item["length"]) is int
               and 0 < item["length"] == item["raw"]["bytes"] <= 64 << 20,
               "complete actual original Owner evidence identity")
        name = item["compressed"]["path"]
        A.need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
               and name in artifact_pins and A.same(item["compressed"], artifact_pins[name]),
               "every original complete Owner has its retained compressed carrier")
        owner_paths.add(name)
        evidence_set.add(A.encode(item))
    A.need(owner_paths == {name for name in artifact_pins if name.startswith("owners/")},
           "all retained Owner carriers included in complete original index")
    def owner(item):
        A.need(A.encode(item) in evidence_set, "case/operation Owner was actually captured and indexed")
        name = item["compressed"]["path"]
        if name not in owner_cache:
            compressed = custody.read(A.relative(output, name), item["compressed"], 64 << 20)
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, (64 << 20) + 1)
            A.need(decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""
                   and len(raw) <= 64 << 20 and A.same(A.identity(raw), item["raw"]),
                   "complete single gzip stream, CRC and exact entire original Owner identity")
            memory = modules["observer"].Memory(raw)
            owner_cache[name] = memory
            if len(owner_cache) > 2:
                owner_cache.popitem(last=False)
        else:
            owner_cache.move_to_end(name)
        return owner_cache[name]
    for item in report["owners"]:
        owner(item)
    A.need(len(report["records"]) == 186 and len(report["cases"]) == 21
           and report["all21_cases_complete"] is True
           and report["public_reference_successes"] == 100
           and report["public_refusals"] == 43 and report["public_recoveries"] == 43,
           "complete finite observed public population")
    transport = verify_transport(A, raw_files, binary_pin, report["records"], modules["wire"])
    A.need(A.same(transport, report["transport_replay"]), "complete original transport replay reruns identically")
    expected_cases = [(family, name, mode) for family, selections in PLAN.items() for name, mode in selections]
    case_results, operation_index = [], 0

    def snapshot(value, *, output_value=False):
        A.need(type(value["handle"]) is int and 0 < value["handle"] < 1 << 64,
               "complete retained actual handle identity")
        memory = owner(value["owner"])
        decoded = (memory.tensor(value["handle"]) if output_value
                   else input_from_owner(A, memory, value["handle"]))
        metadata = {key: decoded[key] for key in META_KEYS}
        A.need(A.same(metadata, value["metadata"])
               and A.same(input_witness(memory, value["handle"]), value["witness"]),
               "entire stopped-process Tensor layout/Storage/witness replay")
        node = memory.node(memory.row(1, value["handle"])[6])
        A.need(value["storage"] == node[27] and value["version_handle"] == node[28]
               and value["incarnation"] == node[40], "complete actual output identities")
        return memory
    def unchanged(memory, before):
        for handle, witness in before["input_witnesses"].items():
            A.need(A.same(input_witness(memory, int(handle)), witness),
                   "all entire held base/alias input-owned regions unchanged in original Owner")
    def successful(record, before, expected, *, recovery=False):
        A.need(record["kind"] == ("recovery" if recovery else "reference-success")
               and record["status"] == 0 and record["full_input_owned_regions_unchanged"] is True,
               "complete actual successful public operation")
        value = record["result"]
        memory = snapshot(value, output_value=True)
        unchanged(memory, before)
        A.need(value["handle"] not in (before["left"]["handle"], before["right"]["handle"])
               and value["storage"] not in {before[side]["storage"] for side in ("left", "right")}
               and value["version_handle"] not in {
                   before[side]["version_handle"] for side in ("left", "right")},
               "complete original output identity is independent")
        if recovery:
            A.need(record["expected_reference"] is None
                   and value["metadata"]["shape"] == before["left"]["metadata"]["shape"]
                   and value["metadata"]["logical_hex"] == before["left"]["metadata"]["logical_hex"],
                   "entire actual post-failure bitwise-and continuation")
        else:
            A.need(A.same(record["expected_reference"], expected)
                   and A.same(value["metadata"], expected["default"]),
                   "entire public result equals actual fixed Torch result")
    for (family, name, mode), pin in zip(expected_cases, report["cases"]):
        A.need(pin["path"] == "cases/" + family + "-" + name + ".json"
               and pin["path"] in artifact_pins and A.same(pin, artifact_pins[pin["path"]]),
               "entire original ordered public case artifact")
        case = A.decode(raw_files[pin["path"]])
        reference = references[family][name]
        A.need(case["family"] == family and case["mode"] == mode
               and A.same(case["input"], reference["input"])
               and case["record_first"] == operation_index, "complete actual case identity and record start")
        before = case["actual_inputs"]
        for side in ("left", "right"):
            snapshot(before[side])
            A.need(A.same(before[side]["metadata"], reference[side]), "complete actual public input/reference")
        baseline = owner(before["complete_owner"])
        unchanged(baseline, before)
        A.need(set(before["input_witnesses"]) == {str(x) for x in case["released_handles"]}
               and len(case["released_handles"]) == len(set(case["released_handles"])),
               "all held base and alias handles are completely witnessed and released")
        outcomes = {value["action"]: value for value in reference["results"]}
        for route in selected_routes(A, family, reference["input"], mode):
            record = report["records"][operation_index]
            expected = outcomes[route["action"]]
            operation_index += 1
            A.need(A.same(record["route"], route)
                   and record["left_handle"] == before["left"]["handle"]
                   and record["right_handle"] == before["right"]["handle"]
                   and record["expected_command"] == [route["opcode"], 1, route["action"],
                        before["left"]["handle"], before["right"]["handle"], 0, 0, 0],
                   "complete actual route and exact command operand orientation")
            if expected["status"] == "success":
                successful(record, before, expected)
            else:
                status = 2 if reference["input"]["expected_error"] in (2, "shape") else 7
                A.need(record["kind"] == "reference-refusal" and record["status"] == status
                       and record["error"]["error_type"] == "NativeError"
                       and record["error"]["status"] == status and record["error"]["error_message"]
                       and A.same(record["expected_reference"], expected)
                       and record["whole_owner_rollback"] is True
                       and record["full_input_owned_regions_unchanged"] is True
                       and record["exact_Torch_error_text_qualified"] is False,
                       "original native refusal retained without inventing Torch error text")
                old, new = owner(record["owner_before"]), owner(record["owner_after"])
                A.need(old.raw == new.raw and all(record["owner_before"][key] == record["owner_after"][key]
                                                for key in ("pointer", "length", "live")),
                       "entire original failed-call Owner pointer/length/live/bytes compare equal")
                unchanged(old, before)
                unchanged(new, before)
                recovery = report["records"][operation_index]
                operation_index += 1
                expected_recovery = dict(family=family, case_id=name, action=1, name="bitwise_and",
                                         opcode=158, method="method", after_refusal_name=route["name"],
                                         after_refusal_method=route["method"])
                A.need(A.same(recovery["route"], expected_recovery)
                       and recovery["frame_start"] == record["frame_end"]
                       and recovery["left_handle"] == recovery["right_handle"] == before["left"]["handle"]
                       and recovery["expected_command"] == [158, 1, 1, before["left"]["handle"],
                                                              before["left"]["handle"], 0, 0, 0],
                       "same actual process immediately continues after every original rejection")
                successful(recovery, before, None, recovery=True)
        A.need(case["record_end"] == operation_index and case["all_public_and_geometry_owners_released"] is True,
               "complete actual case record end and declared release")
        unchanged(owner(case["before_release"]), before)
        released = owner(case["after_release"])
        A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
               "complete original case Owner has no public or geometry owners")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == 186, "all complete actual public records consumed")
    final_owner = owner(report["final_owner_before_close"])
    A.need(final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {},
           "entire final Owner was empty before clean process stop")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all43_failures_whole_owner_rollback"] is True
           and report["original_NativeError_retained"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True, "all claimed public-native conditions actually replayed")
    custody.stable()
    return dict(schema="heptatorch.i64-public-client.complete-native-readback.v1",
                status="PASS_COMPLETE_PUBLIC_I64_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                all186_public_commands_replayed=True, all100_fixed_reference_successes_replayed=True,
                all43_refusals_and_continuations_replayed=True, all_original_Owner_bytes_read=True,
                stopped_process_only=True, new_native_execution=False, Torch_executed=False,
                full_PyTorch_qualification=False, exact_Torch_error_text_qualified=False)



def source_controls(A, reader):
    """Execute the fixed original encoder and this reader's exact profile boundaries."""
    A.need(reader.parse_application_request is parse_application_request,
           "fixed imported public-reader request parser")
    repository = Path(__file__).absolute().parents[2]
    custody = A.Custody()
    path = A.relative(repository, ORIGINAL_ENCODER["path"])
    raw = custody.read(path, ORIGINAL_ENCODER, 1 << 20)
    name = "hia_public_fixed_original_encoder_SOURCE"
    A.need(name not in sys.modules, "fresh original encoder SOURCE module")
    encoder = types.ModuleType(name)
    encoder.__file__ = str(path)
    sys.modules[name] = encoder
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), encoder.__dict__)
        handle = (1 << 32) | (1 << 24) | 1
        other = (1 << 32) | (1 << 24) | 2
        ordinary = encoder.encode_packet([(158, 1, 4, handle, other)])
        inspect = encoder.encode_packet([(96, handle, 6)])
        query2 = encoder.encode_packet([(96, handle, 2)])
        query5 = encoder.encode_packet([(96, handle, 5)])
        A.need(parse_application_request(A, ordinary) == [[158, 1, 4, handle, other, 0, 0, 0]],
               "actual original ordinary encoder SOURCE positive")
        A.need(inspect[:8] == b"HTINSP01" and len(inspect) == 96
               and parse_application_request(A, inspect) == [[96, handle, 6, 0, 0, 0, 0, 0]],
               "actual original physical metadata encoder SOURCE positive")
        def word(body, offset, value):
            return body[:offset] + struct.pack("<Q", value) + body[offset + 8:]
        double = word(word(inspect + inspect[32:], 8, 2), 16, 160)
        tests = [
            ("ordinary-reserved-one", word(ordinary, 24, 1)),
            ("inspection-reserved-zero", word(inspect, 24, 0)),
            ("inspection-as-ordinary", b"HTORCH03" + word(inspect, 24, 0)[8:]),
            ("wrong-versioned-magic", b"HTSTOR01" + inspect[8:]),
            ("inspection-two-commands", double),
            ("other-inspection-query2", query2),
            ("other-inspection-query5", query5),
            ("inspection-wrong-opcode", word(inspect, 32, 13)),
            ("inspection-nonzero-padding", word(inspect, 88, 1)),
            ("inspection-storage-handle", word(inspect, 40, (1 << 32) | (2 << 24) | 1)),
            ("inspection-missing-generation", word(inspect, 40, (1 << 24) | 1)),
            ("incorrect-complete-length", word(inspect, 16, 97)),
            ("truncated-inspection", inspect[:-1]),
        ]
        controls = [dict(control="original-ordinary-encoder", kind="positive", expected_rejection=False),
                    dict(control="original-physical-inspection-encoder", kind="positive", expected_rejection=False)]
        for label, body in tests:
            try:
                parse_application_request(A, body)
            except ValueError as error:
                A.need(str(error), "actual public parser SOURCE rejection")
                controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                     error_type=type(error).__name__, error_message=str(error)))
            else:
                raise ValueError("public request-profile SOURCE mutant escaped: " + label)
    finally:
        del sys.modules[name]
    A.need(len(controls) == 15 and len({item["control"] for item in controls}) == 15,
           "exact finite public request-profile SOURCE controls")
    custody.stable()
    return dict(schema="heptatorch.i64-public-client.transport-source-controls.v1",
                status="PASS_PUBLIC_NATIVE_TRANSPORT_SOURCE_CONTROLS",
                controls=controls, total=15, positive=2, negative=13,
                original_encoder_source=dict(path=str(path), **A.identity(raw)),
                original_encoder_input_fact=custody.files[str(path)],
                actual_original_encoder_executed=True, synthetic_SOURCE_only=True,
                actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False,
                qualification=False, full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Import only through the fixed joint source/two-cold native bridge.")
