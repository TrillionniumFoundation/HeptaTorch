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
    },
    "comparison_controls": {
        "path": "continuation/i64_rankn_comparison_client_v1/source_controls.py",
        "blob_sha": "e8319bc6702ff0af1169ec44be0eea127e92ec84",
        "bytes": 22905,
        "sha256": "4ddafb27aabd54f2ed93690ab89dc59a029394af15537b612d04906f5504944c"
    },
    "comparison_cases": {
        "path": "continuation/i64_rankn_comparison_client_v1/native-successor-v1/cases.py",
        "blob_sha": "943a79bbd76340148e421419da50714c1bbc2871",
        "bytes": 8822,
        "sha256": "0ec12c6d689e70ca2cb40357a26f9a054dd6abece66e667bf93d36d2ff6815d0"
    },
    "legacy_comparison": {
        "path": "tests/rankn_i64_compare/cases.py",
        "blob_sha": "dbac74b6dc9974ae98a36fad5a86ea79ff62b4e6",
        "bytes": 1835,
        "sha256": "ce62a16ebae1922b4720b80d69deb8d6fdf73fe37d1da82b6d6ec1cd9fac161a"
    },
    "legacy_default_cases": {
        "path": "tests/rankn_i64_compare/default_cases.py",
        "blob_sha": "17a251cf4482970ef774b31edd77b35bb576b038",
        "bytes": 4741,
        "sha256": "9b819b28d283a6bea7ca878922f4a5ca3ddfbdf1f07849feba51a6f6812a5143"
    },
    "legacy_base_cases": {
        "path": "tests/rankn_i64_compare/base_cases.py",
        "blob_sha": "f6f8ece49320d3e7b76316fd336a2f6fc9084813",
        "bytes": 5371,
        "sha256": "4d933ef5319aeacf7882353987542a99892f08cb2a108de8ce2552e72e0c14ca"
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
REFERENCE_PROGRAM = {
    "path": "continuation/private_reference_cache_v1/comparison/reference_comparison.py",
    "blob_sha": "b45a3c5f03b3ca189923d851e3091ae2400e84b8",
    "bytes": 43857,
    "sha256": "206262fc294a8214a80a703f40970ed2ef6cef5e2e7cbd80092ef99d025d9d70"
}
REFERENCE_INPUT = {
    "path": "continuation/private_reference_cache_v1/comparison/comparison-reference-input.json",
    "blob_sha": "0ef56643bcb32668030bc0c82c338ff17d8c6ab4",
    "bytes": 7406,
    "sha256": "36174663b2cd42bdf8a28c4592bfee1db318f8421bb4ef7655682e289cd3e6ea"
}
OPERATOR_NAMES = {"eq": "eq", "ne": "ne", "lt": "lt", "le": "le", "gt": "gt", "ge": "ge",
                  "bitwise_and": "and"}
OPERATOR_CALLS = {"eq": operator.eq, "ne": operator.ne, "lt": operator.lt, "le": operator.le,
                  "gt": operator.gt, "ge": operator.ge, "and": operator.and_}
SCHEMA = "heptatorch.i64-comparison-client.actual-native.v1"
STATUS = "PASS_COMPLETE_PUBLIC_I64_COMPARISON_FIXED_REFERENCE"



REPORT_LIMIT_BYTES = 64 << 20


def put_report(A, path, raw, mode=0o600):
    A.need(type(raw) is bytes and len(raw) <= REPORT_LIMIT_BYTES,
           "complete report exceeds fixed 64MiB write bound")
    path = Path(path)
    A.no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        A.need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = A.Custody()
    A.need(check.read(path, A.identity(raw), REPORT_LIMIT_BYTES) == raw,
           "whole output write/readback")
    return dict(path=str(path), **A.identity(raw))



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
    for coordinates in (itertools.product(*(range(size) for size in desc["shape"]))
                        if math.prod(desc["shape"]) else ()):
        offset = desc["offset"] + sum(i * stride for i, stride in zip(coordinates, desc["strides"]))
        A.need(0 <= offset * 8 <= len(raw) - 8, "original logical address in retained Storage")
        logical.extend(raw[offset * 8:offset * 8 + 8])
    result = dict(dtype=2, width=8, shape=desc["shape"], strides=desc["strides"],
                  offset=desc["offset"], storage_bytes=len(raw), numel=math.prod(desc["shape"]),
                  logical_hex=logical.hex(), physical_hex=raw.hex())
    metadata_contract(A, result)
    return result



def bind_reference(A, modules, value):
    C, originals = modules["comparison_cases"], modules["comparison_rows"]
    A.need(value["schema"] == "heptatorch.i64-rankn-comparison.actual-torch-reference.v1"
           and value["status"] == "PASS_FIXED_TORCH_I64_COMPARISON504_REFERENCE"
           and value["upstream_commit"] == value["source_semantics_commit"] == SOURCE_COMMIT
           and value["actual_oracle_build_commit"] == ORACLE_COMMIT
           and value["oracle_version"] == "2.15.0+cpu"
           and value["Torch_executed"] is True and value["native_HIA_executed"] is False
           and value["target_source_version_equivalence_independently_reproved"] is False
           and value["old_raw2566_qualification_granted"] is False
           and value["target_source_qualification"] is False and value["full_PyTorch_qualification"] is False
           and A.same(value["cases_source"], FIXED["comparison_cases"])
           and A.same(value["reference_program"], REFERENCE_PROGRAM)
           and A.same(value["reference_input"], REFERENCE_INPUT)
           and value["case_digest"] == C.digest(originals)
           and type(value["selected_cases"]) is int and value["selected_cases"] == 84
           and type(value["observed_actions"]) is int and value["observed_actions"] == 504
           and A.same(value["selected_actions"], C.COMPARISON_ACTIONS),
           "entire fixed actual comparison reference identity and limited qualification scope")
    observations = value["cases"]
    A.need(type(observations) is list and len(originals) == len(observations) == 84,
           "all84 complete fixed comparison rows")
    successes = errors = 0
    for original, observed in zip(originals, observations):
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], original), "whole ordered original comparison operands")
        for side in ("left", "right"):
            metadata_contract(A, observed[side])
            A.need(A.same(observed[side], input_metadata(A, original[side])),
                   "all reference input physical/logical bytes and geometry")
        A.need(type(observed["results"]) is list and len(observed["results"]) == 6,
               "all six original actual comparison outcomes")
        for action, result in zip(C.COMPARISON_ACTIONS, observed["results"]):
            C.check_result(A, original, result, action)
            successes += result["status"] == "success"
            errors += result["status"] == "error"
    A.need(type(value["successful_results"]) is int and value["successful_results"] == successes
           and type(value["actual_RuntimeError_results"]) is int and value["actual_RuntimeError_results"] == errors
           and successes + errors == 504, "all actual504 results and errors, with no invented empty-layout outcome")
    return {row["input"]["id"]: row for row in observations}


def client_source_admission(A, custody, repository, client14, modules, item):
    A.need(type(item) is dict and set(item) == {"path", "pin"}, "explicit whole same-job client SOURCE report")
    path = Path(item["path"]).absolute()
    A.no_links(path)
    raw = custody.read(path, item["pin"], 32 << 20)
    value = A.decode(raw)
    A.need(value["schema"] == "heptatorch.i64-expanded-public-client.actual-source.v1"
           and value["status"] == "PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and value["actual_CPython"] is True and value["actual_HIA"] is False
           and value["actual_Torch"] is False and value["native_numeric_qualification"] is False
           and value["full_PyTorch_qualification"] is False,
           "whole actual SOURCE admission has no inherited native qualification")
    source = value["complete_controls"]
    A.need(source["schema"] == "heptatorch.i64-expanded-public-client.source-controls.v1"
           and source["status"] == "PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and type(source["merged_control_total"]) is int and source["merged_control_total"] == 1623
           and A.same(source["merged_population"],
                      dict(legacy_binary=396, tensor_pairs=95, scalar=302, unary=361, comparison=469))
           and source["complete_forward_inverse"] is True and source["all14_combined_modules_compiled"] is True
           and source["complete_callable_union_verified"] is True
           and source["actual_HIA"] is False and source["actual_Torch"] is False
           and source["numeric_qualification"] is False and source["full_PyTorch_qualification"] is False,
           "complete original five-domain1623 SOURCE result")
    reports = source["merged_controls"]
    A.need(type(reports) is dict and set(reports) == {"legacy_binary", "tensor_pairs", "scalar", "unary", "comparison"}
           and A.same([reports["legacy_binary"]["all_controls"], reports["tensor_pairs"]["controls"],
                       reports["scalar"]["controls"], reports["unary"]["controls"],
                       reports["comparison"]["all_controls"]], [396, 95, 302, 361, 469]),
           "all complete fixed SOURCE family populations")
    manifest = value["complete_client14"]
    A.need(type(manifest) is dict and len(manifest) == 14
           and set(manifest) == set(modules["source_controls"].AFTER)
           and A.inventory(client14) == sorted(manifest), "caller-bound complete actual fourteen-file client")
    raw14 = {}
    for name, pin in manifest.items():
        file = A.relative(client14, name)
        A.need(pin["path"] == str(file) and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
               "every emitted SOURCE file uses the exact current client14 path")
        raw14[name] = custody.read(file, pin, 1 << 20)
        compile(raw14[name], str(file), "exec", dont_inherit=True, optimize=0)
    A.need(A.same({name: A.identity(raw) for name, raw in raw14.items()}, source["complete_after14"]),
           "all final SOURCE module bytes equal the admitted current client")
    exercise = modules["comparison_controls"].exercise(
        modules["source_controls"], raw14, "actual_comparison_bound_source469")
    A.need(A.same(exercise, reports["comparison"])
           and A.same([exercise["all_controls"], exercise["successful_routes"], exercise["refusals"],
                       exercise["Python_fallbacks"], exercise["Bool_readbacks"], exercise["identity_hash_controls"]],
                      [469, 138, 258, 66, 6, 1]),
           "actual current client reruns the complete comparison469 SOURCE interface")
    return raw14, dict(path=str(path), pin=A.identity(raw), fact=custody.files[str(path)],
                      whole_source_report=value, complete_current_comparison_SOURCE=exercise)


def load_inputs(A, custody, repository, client14, client_admission, reference_file):
    repository, client14 = Path(repository).absolute(), Path(client14).absolute()
    own = Path(__file__).absolute()
    A.need(own == A.relative(repository, "continuation/private_reference_cache_v1/comparison/native_comparison.py")
           and str(own) in custody.files, "parent bound the complete comparison worker before import")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    bodies = {}
    for role, pin in FIXED.items():
        path = A.relative(repository, pin["path"])
        bodies[role] = custody.read(path, pin, 1 << 20)
        compile(bodies[role], str(path), "exec", dont_inherit=True, optimize=0)
    modules = {}
    for role, pin in FIXED.items():
        if role not in ("legacy_default_cases", "legacy_base_cases"):
            path = A.relative(repository, pin["path"])
            modules[role] = A.load_module(bodies[role], path, "fixed_actual_comparison_" + role)
    modules["comparison_rows"] = modules["comparison_cases"].cases(
        modules["shift_cases"], modules["divrem_cases"], modules["legacy_comparison"])
    raw14, admission = client_source_admission(A, custody, repository, client14, modules, client_admission)
    custody.read(A.relative(repository, REFERENCE_PROGRAM["path"]), REFERENCE_PROGRAM, 1 << 20)
    custody.read(A.relative(repository, REFERENCE_INPUT["path"]), REFERENCE_INPUT, 1 << 20)
    A.need(type(reference_file) is dict and set(reference_file) == {"path", "pin"},
           "one complete caller-bound actual comparison reference")
    path = Path(reference_file["path"]).absolute()
    raw = custody.read(path, reference_file["pin"], 32 << 20)
    references = {"comparison": bind_reference(A, modules, A.decode(raw))}
    identity = dict(path=str(path), **A.identity(raw))
    return modules, raw14, references, identity, admission


def selected_routes(A, family, row, mode):
    A.need(family == "comparison" and mode == "all" and A.same(row["actions"], [1, 2, 3, 4, 5, 6]),
           "all six comparison actions and all three public call forms")
    return [dict(family=family, case_id=row["id"], action=action,
                 name={1: "eq", 2: "ne", 3: "lt", 4: "le", 5: "gt", 6: "ge"}[action],
                 opcode=153, method=method)
            for action in [1, 2, 3, 4, 5, 6] for method in ("function", "method", "operator")]


def complete_plan(A, references):
    A.need(set(references) == {"comparison"} and len(references["comparison"]) == 84,
           "one complete84-case comparison family")
    plan = [route for row in references["comparison"].values()
            for route in selected_routes(A, "comparison", row["input"], "all")]
    A.need(len(plan) == 1512, "all504 actual reference operations through three public forms")
    return plan


def population(A, references):
    complete_plan(A, references)
    successes = sum(result["status"] == "success" for row in references["comparison"].values()
                    for result in row["results"]) * 3
    refusals = sum(result["status"] == "error" for row in references["comparison"].values()
                  for result in row["results"]) * 3
    A.need(successes + refusals == 1512, "exact actual reference success/refusal population")
    return dict(cases=84, primary=1512, successes=successes, refusals=refusals,
                recoveries=refusals, native_operations=1512 + refusals)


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
        self.A.need(meta.requires_grad is False
                    and (meta.dtype in (self.package.int64, self.package.bool) if output
                         else meta.dtype is self.package.int64), "actual public I64 input/Bool output noAD metadata")
        dtype, width = meta.dtype.value, meta.dtype.itemsize
        self.A.need((dtype, width) in ((2, 8), (1, 1)) and meta.storage_offset_bytes % width == 0,
                    "exact actual output element width and byte offset")
        memory, owner_pin = self.owner(label)
        public = memory.row(1, tensor._handle)
        node = memory.node(public[6])
        storage, physical = memory.storage(meta.storage_id)
        version = memory.row(3, meta.version_id)
        self.A.need(node[24] == tensor._handle and node[27] == meta.storage_id
                    and node[28] == meta.version_id and node[29] == meta.storage_offset_bytes
                    and node[40] == meta.incarnation and node[72] == dtype
                    and node[0] == len(meta.shape) and node[1] == meta.numel
                    and version[2] == meta.version and len(physical) == meta.storage_bytes,
                    "complete public metadata bound to independently read Owner identities")
        result = dict(dtype=dtype, width=width, shape=list(meta.shape), strides=list(meta.strides),
                      offset=meta.storage_offset_bytes // width, storage_bytes=len(physical),
                      numel=meta.numel, logical_hex=logical.hex(), physical_hex=physical.hex())
        if dtype == 1:
            self.modules["comparison_cases"].bool_metadata(self.A, result)
        else:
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
        self.recovery_tensor = self.session.from_bytes(struct.pack("<q", 7), [], dtype=self.package.int64)
        held.append(self.recovery_tensor)
        recovery_observed, _ = self.snapshot(self.recovery_tensor, row["id"] + "-recovery-input")
        self.A.need(recovery_observed["metadata"]["shape"] == []
                    and recovery_observed["metadata"]["logical_hex"] == "0700000000000000",
                    "separate actual scalar7 for continuation even after huge empty-layout refusal")
        memory, owner_pin = self.owner(row["id"] + "-input-complete")
        witnesses = {str(t._handle): input_witness(memory, t._handle) for t in held}
        return left, right, held, dict(left=left_observed, right=right_observed,
                                      complete_owner=owner_pin, input_witnesses=witnesses,
                                      recovery=recovery_observed)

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
                self.A.need(self.A.same(observed["metadata"], before["recovery"]["metadata"])
                            and observed["storage"] != before["recovery"]["storage"]
                            and observed["version_handle"] != before["recovery"]["version_handle"],
                            "actual post-error scalar7 bitwise-and complete continuation")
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
        self.success(recovery, None, self.recovery_tensor, self.recovery_tensor, before, recovery=True)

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
                status = 2
                self.A.need(error in ("shape", "Bool_empty_layout"), "fixed native comparison shape/layout failure domain")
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
    allowed = {60082, 97, 111, 147, 13, 96, 98, 41, 53, 153, 158}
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



def verify_transport(A, raw_files, binary_pin, records, wire, counts):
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
        if any(command[0] in (153, 158) for command in commands):
            A.need(count == 1 and len(body) == 96, "one complete operation command without hidden payload")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == counts["native_operations"],
           "all1512 comparison calls and each exact post-refusal continuation")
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
    A.need(len(errors) == counts["refusals"] and all(row["frame"] in target_frames for row in errors)
           and all(row["status"] == 2 for row in errors),
           "exact actual comparison/layout refusals, no hidden metadata errors")
    A.need(sum(row["commands"][0][0] == 153 for row in decoded if row["frame"] in target_frames) == 1512
           and sum(row["commands"][0][0] == 158 for row in decoded if row["frame"] in target_frames) == counts["recoveries"],
           "all comparison and separate scalar continuation native commands")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), primary_operations=1512,
                continuation_operations=counts["recoveries"],
                native_operations=counts["native_operations"], comparison_refusals=counts["refusals"],
                complete_transport_replayed=True, no_native_request_retries=True)



def source_facts(A, custody, repository, binary, client14, client_admission, reference_file):
    paths = [Path(__file__).absolute(), Path(binary).absolute(),
             Path(client_admission["path"]).absolute(), Path(reference_file["path"]).absolute()]
    paths += [A.relative(repository, pin["path"]) for pin in FIXED.values()]
    paths += [A.relative(repository, pin["path"]) for pin in (REFERENCE_PROGRAM, REFERENCE_INPUT)]
    controls_path = A.relative(repository, FIXED["source_controls"]["path"])
    controls = A.load_module(custody.read(controls_path, FIXED["source_controls"], 1 << 20),
                             controls_path, "fixed_comparison_input_fact_controls")
    paths += [A.relative(client14, path) for path in controls.AFTER]
    names = sorted({str(path) for path in paths})
    A.need(all(name in custody.files for name in names), "all selected actual inputs have whole custody")
    return {name: custody.files[name] for name in names}


def run_comparison_native(A, custody, repository, binary, expected_binary_pin,
                          client14, client_admission, reference_file, output):
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.platform == "linux" and os.uname().machine == "x86_64", "actual isolated Linux x86_64 Python")
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh actual comparison-native output")
    for root in (repository, client14):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "actual comparison outputs are separate from source inputs")
    modules, raw14, references, reference_identity, admission = load_inputs(
        A, custody, repository, client14, client_admission, reference_file)
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01" and os.access(binary, os.X_OK), "complete executable ELF64")
    binary_pin = A.identity(binary_raw)
    plan, counts = complete_plan(A, references), population(A, references)
    output.mkdir(parents=True, mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", actual_HIA_execution=False,
                  Torch_executed=False, reference_Torch_executed=True,
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  target_source_version_equivalence_qualified=False, exact_Torch_error_text_qualified=False,
                  old_raw2566_qualification_granted=False, full_PyTorch_qualification=False,
                  binary=dict(path=str(binary), **binary_pin),
                  final_client14={name: A.identity(value) for name, value in raw14.items()},
                  whole_actual_client_admission=admission,
                  reference_file=reference_identity, source_programs=FIXED, public_plan=plan,
                  planned_population=counts, numeric_qualification=False, complete=False)
    active, failure = None, None
    try:
        with modules["source_controls"].import_client(raw14, client14, "hia_comparison_actual_bound_client") as package:
            active = PublicRun(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            for row in references["comparison"].values():
                active.case("comparison", row, "all")
            A.need(len(active.records) == counts["native_operations"] and len(active.case_records) == 84,
                   "complete comparison1512 and every same-process continuation")
            A.need(active.session.audit() is True, "final actual object obligation audit")
            memory, final_owner = active.owner("final-comparison-owner-before-close")
            A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                   "all actual public Tensor and geometry owners released before process stop")
            report["final_owner_before_close"] = final_owner
            active.session.close()
            A.need(active.session.closed, "public comparison process closed")
            report.update(records=active.records, cases=active.case_records,
                          owners=active.owner_records, all84_cases_complete=True,
                          public_reference_successes=counts["successes"], public_refusals=counts["refusals"],
                          public_recoveries=counts["recoveries"],
                          all_input_owned_regions_unchanged=True, all_failures_whole_owner_rollback=True,
                          original_NativeError_retained=True, all_public_handles_released=True,
                          all_geometry_holds_released=True)
        custody.stable()
        report["selected_input_custody"] = source_facts(
            A, custody, repository, binary, client14, client_admission, reference_file)
        report["artifacts"] = artifact_manifest(A, custody, output)
        raw_files = {pin["path"]: custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
                     for pin in report["artifacts"] if pin["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(
            A, raw_files, binary_pin, active.records, modules["wire"], counts)
        report.update(status=STATUS, numeric_qualification=True, complete=True)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_PUBLIC_I64_COMPARISON_NATIVE", error_type=type(error).__name__,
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
    put_report(A, output / "REPORT.json", A.encode(report))
    if failure is not None:
        raise failure
    return read_comparison_report(A, custody, repository, output, expected_binary_pin,
                                  client14, client_admission, reference_file)


def artifact_manifest(A, custody, output):
    result = []
    for name in A.inventory(output):
        A.need(name != "REPORT.json", "report written after all original artifacts")
        raw = custody.read(A.relative(output, name), limit=64 << 20)
        result.append(dict(path=name, **A.identity(raw)))
    return result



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
    for coordinates in (itertools.product(*(range(size) for size in shape)) if count else ()):
        at = node[29] + 8 * sum(i * stride for i, stride in zip(coordinates, strides))
        A.need(0 <= at <= len(physical) - 8, "independent input logical address")
        logical.extend(physical[at:at + 8])
    result = dict(dtype=2, width=8, shape=shape, strides=strides, numel=count,
                  offset=node[29] // 8, storage_bytes=len(physical),
                  logical_hex=logical.hex(), physical_hex=physical.hex())
    metadata_contract(A, result)
    return result



def read_comparison_report(A, custody, repository, output, expected_binary_pin,
                           client14, client_admission, reference_file):
    """Pure complete stopped-process readback; starts no process and accesses no network."""
    repository, output, client14 = (Path(value).absolute() for value in (repository, output, client14))
    modules, raw14, references, reference_identity, admission = load_inputs(
        A, custody, repository, client14, client_admission, reference_file)
    counts = population(A, references)
    raw_report = custody.read(output / "REPORT.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["exact_Torch_error_text_qualified"] is False
           and report["target_source_version_equivalence_qualified"] is False
           and report["old_raw2566_qualification_granted"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete successful public-native report with explicit qualification boundary")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["reference_file"], reference_identity)
           and A.same(report["whole_actual_client_admission"], admission)
           and A.same(report["planned_population"], counts)
           and A.same(report["source_programs"], FIXED)
           and A.same(report["final_client14"], {name: A.identity(raw) for name, raw in raw14.items()}),
           "all complete original report source and reference identities")
    binary_path = Path(report["binary"]["path"]).absolute()
    binary_raw = custody.read(binary_path, expected_binary_pin, 16 << 20)
    binary_pin = A.identity(binary_raw)
    A.need(A.same(report["binary"], dict(path=str(binary_path), **binary_pin)),
           "actual report binary equals exact two-cold parent selection")
    selected = source_facts(A, custody, repository, binary_path, client14, client_admission, reference_file)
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
    A.need(len(report["records"]) == counts["native_operations"] and len(report["cases"]) == 84
           and report["all84_cases_complete"] is True
           and A.same([report["public_reference_successes"], report["public_refusals"], report["public_recoveries"]],
                      [counts["successes"], counts["refusals"], counts["recoveries"]]),
           "complete84 observed public cases with all1512 original comparisons")
    transport = verify_transport(A, raw_files, binary_pin, report["records"], modules["wire"], counts)
    A.need(A.same(transport, report["transport_replay"]), "complete original transport replay reruns identically")
    expected_cases = [("comparison", name, "all") for name in references["comparison"]]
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
                   and value["handle"] != before["recovery"]["handle"]
                   and A.same(value["metadata"], before["recovery"]["metadata"])
                   and value["storage"] != before["recovery"]["storage"]
                   and value["version_handle"] != before["recovery"]["version_handle"],
                   "entire actual scalar7 post-failure bitwise-and continuation")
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
        snapshot(before["recovery"])
        A.need(A.same(before["recovery"]["metadata"], dict(
            dtype=2, width=8, shape=[], strides=[], offset=0, storage_bytes=8, numel=1,
            logical_hex="0700000000000000", physical_hex="0700000000000000")),
            "complete original independent scalar7 continuation operand")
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
                status = 2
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
                       and recovery["left_handle"] == recovery["right_handle"] == before["recovery"]["handle"]
                       and recovery["expected_command"] == [158, 1, 1, before["recovery"]["handle"],
                                                              before["recovery"]["handle"], 0, 0, 0],
                       "same actual process immediately continues after every original rejection")
                successful(recovery, before, None, recovery=True)
        A.need(case["record_end"] == operation_index and case["all_public_and_geometry_owners_released"] is True,
               "complete actual case record end and declared release")
        unchanged(owner(case["before_release"]), before)
        released = owner(case["after_release"])
        A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
               "complete original case Owner has no public or geometry owners")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == counts["native_operations"], "all complete actual public records consumed")
    final_owner = owner(report["final_owner_before_close"])
    A.need(final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {},
           "entire final Owner was empty before clean process stop")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all_failures_whole_owner_rollback"] is True
           and report["original_NativeError_retained"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True, "all claimed public-native conditions actually replayed")
    custody.stable()
    return dict(schema="heptatorch.i64-comparison-client.complete-native-readback.v1",
                status="PASS_COMPLETE_PUBLIC_I64_COMPARISON_STOPPED_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                actual_population=counts, all1512_public_comparisons_replayed=True,
                all_fixed_reference_results_replayed=True,
                all_refusals_and_continuations_replayed=True, all_original_Owner_bytes_read=True,
                old_raw2566_qualification_granted=False,
                stopped_process_only=True, new_native_execution=False, Torch_executed=False,
                full_PyTorch_qualification=False, exact_Torch_error_text_qualified=False)




def source_controls(A, reader):
    """Execute the fixed original encoder and this reader's exact profile boundaries."""
    A.need(reader.parse_application_request is parse_application_request,
           "fixed imported public-reader request parser")
    repository = Path(__file__).absolute().parents[3]
    custody = A.Custody()
    path = A.relative(repository, ORIGINAL_ENCODER["path"])
    raw = custody.read(path, ORIGINAL_ENCODER, 1 << 20)
    name = "hia_comparison_fixed_original_encoder_SOURCE"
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
        for action in range(1, 7):
            body = encoder.encode_packet([(153, 1, action, handle, other)])
            A.need(parse_application_request(A, body) == [[153, 1, action, handle, other, 0, 0, 0]],
                   "actual original encoder for each comparison action")
            controls.append(dict(control="original-comparison-encoder-" + str(action),
                                 kind="positive", expected_rejection=False))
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
    A.need(len(controls) == 21 and len({item["control"] for item in controls}) == 21,
           "exact finite public request-profile SOURCE controls")
    custody.stable()
    return dict(schema="heptatorch.i64-comparison-client.transport-source-controls.v1",
                status="PASS_COMPARISON_NATIVE_TRANSPORT_SOURCE_CONTROLS",
                controls=controls, total=21, positive=8, negative=13,
                original_encoder_source=dict(path=str(path), **A.identity(raw)),
                original_encoder_input_fact=custody.files[str(path)],
                actual_original_encoder_executed=True, synthetic_SOURCE_only=True,
                actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False,
                qualification=False, full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Use the fixed original process bridge with complete client SOURCE and reference admission.")
