"""Actual public I64 unary operations and complete stopped-process Owner/transport replay."""
import ast
import builtins
import hashlib
import operator
import os
from pathlib import Path
import struct
import sys
import traceback
import types
import zlib
from collections import OrderedDict

PREFIX = "continuation/client14_source_repository_v1/native/unary/"
PARENT_WORKER = {
    "path": "continuation/client14_canonical_import_v1/native_public_worker.py",
    "blob_sha": "6c2d4f24b60ec1f19cfdf22ee2f6a9cd33466284",
    "bytes": 60975,
    "sha256": "2548d5bc8ea7dd83b7b9df464a35cf4c045ae29d78d7dec01c7eada3b3ab421c"
}
UNARY_INPUT = {
    "path": "continuation/i64_unary_import_v1/input.json",
    "blob_sha": "36fbbb2dbbf2b7a304922abc655348fcba411f31",
    "bytes": 11852,
    "sha256": "6492b500d1992dad2bdb30385f098a90c37b622c0ad0e73f8ddec0e4d1291e08"
}
CASES = {
    "path": "continuation/i64_unary_public_v1/native-v1/cases.py",
    "blob_sha": "bef56a2034c75b78a13869e9e8505e715a005af0",
    "bytes": 5572,
    "sha256": "491b741c057c497393cdb1841c9541806864d336d285c15ef0de3ffd6276e387"
}
REFERENCE_PROGRAM = {
    "path": "continuation/i64_unary_public_v1/native-v1/reference_unary.py",
    "blob_sha": "02f2033b8394aecc3ef0ff4f77680f8ec5f2f2f2",
    "bytes": 41034,
    "sha256": "832396b68943ea686eff75ec47c0583277048e472deccc8a8f7876e1de37b267"
}
REFERENCE_INPUT = {
    "path": "continuation/i64_unary_public_v1/native-v1/unary-reference-input.json",
    "blob_sha": "ea512733a18f8d4cc039dd3ce4c51f62f2a5f3db",
    "bytes": 6579,
    "sha256": "be56bd0fec42392479a0fd04c0dd0c23edcaf894f16306597e648367d2ddad81"
}
PARENT_REFERENCE = {
    "path": "continuation/i64_incremental_native_v1/reference.py",
    "blob_sha": "f38788e16069e69142d6086589b51e72f4d55ae2",
    "bytes": 50386,
    "sha256": "190d9d65ea35ccdbafe2cd479d2af3b58d2706e9259799dacfb25c9173707903"
}
METADATA_INPUT = {
    "path": "continuation/client14_family_identity_v1/metadata/input.json",
    "blob_sha": "a249494ef74698b18fb341ab86633a6d3430aab4",
    "bytes": 7500,
    "sha256": "4ab105c3aff8021b32f9986cf5524ac098ad18aa99bc683f33cd59d4a7e5806e"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SCHEMA = "heptatorch.i64-unary-public.actual-native.v1"
STATUS = "PASS_COMPLETE_PUBLIC_I64_UNARY76_NATIVE_FIXED_REFERENCE"
PLAN = (
    ("rank-00-dense", "function", False),
    ("rank-01-dense", "method", False),
    ("rank-02-dense", "operator", False),
    ("rank-04-dense", "alias-function", False),
    ("rank-05-dense", "alias-method", True),
    ("rank-16-dense", "function", True),
    ("rank-32-dense", "method", True),
    ("rank-64-dense", "operator", True),
    ("rank-02-permuted", "alias-function", False),
    ("rank-05-permuted", "alias-method", True),
    ("rank-02-gapped", "function", False),
    ("rank-05-zero", "method", True),
    ("rank-05-overlap", "operator", True),
    ("rank-01-max-stride", "alias-function", False),
    ("rank-05-max-stride", "alias-method", True),
    ("rank-64-max-stride", "function", True),
    ("rank-01-empty-at-extent", "method", False),
    ("rank-05-empty-at-extent", "operator", True),
    ("rank-64-empty-at-extent", "alias-function", True),
)
ACTIONS = {1: "neg", 2: "abs", 3: "sign", 4: "bitwise_not"}


def load_parent(A, custody, root):
    path = A.relative(root, PARENT_WORKER["path"])
    return A.load_module(custody.read(path, PARENT_WORKER, 1 << 20), path,
                         "fixed_unary_public_native_parent")


def whole_client(A, custody, directory, pins):
    A.need(A.inventory(directory) == sorted(pins), "exact complete actual candidate fourteen-file inventory")
    raw = {}
    for name, pin in pins.items():
        path = A.relative(directory, name)
        A.need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
               and pin["path"] == str(path), "whole admission file names the exact physical client file")
        raw[name] = custody.read(path, pin, 1 << 20)
    A.need(A.inventory(directory) == sorted(raw), "complete client tree stable after all fourteen reads")
    return raw


def derive_unary(A, custody, root):
    path = A.relative(root, UNARY_INPUT["path"])
    I = A.decode(custody.read(path, UNARY_INPUT, 1 << 20))
    A.need(I["schema"] == "heptatorch.i64-unary-public.input.v1"
           and type(I["source_files"]) is dict and len(I["source_files"]) == 14,
           "whole fixed independent unary source input")
    paths = [path]
    for role in ("program", "common", "parent_controls", "arithmetic_controls", "controls",
                 "parent_delta", "delta", "original_unary_routes"):
        pin = I[role]
        file = A.relative(root, pin["path"])
        custody.read(file, pin, 1 << 20)
        paths.append(file)
    for pin in list(I["candidate_files"].values()) + list(I["hia_contract"]["units"].values()):
        file = A.relative(root, pin["path"])
        custody.read(file, pin, 1 << 20)
        paths.append(file)
    before = {}
    for name, pin in I["source_files"].items():
        file = A.relative(root, pin["path"])
        before[name] = custody.read(file, pin, 1 << 20)
        paths.append(file)
    pin = I["program"]
    path = A.relative(root, pin["path"])
    module = A.load_module(custody.read(path, pin, 1 << 20), path, "fixed_unary_independent_derivation")
    after, source, hia = module.derive_unary_client(A, custody, root, I, before)
    A.need(source["status"] == "PASS_COMPLETE_I64_UNARY_PUBLIC_SOURCE_ONLY"
           and source["actual_HIA_execution"] is False and source["actual_Torch"] is False
           and source["numeric_qualification"] is False, "independent derivation remains SOURCE only")
    paths.append(path)
    return I, after, source, hia, paths


def whole_unary_callables(raw14):
    result = {}
    for path, raw in raw14.items():
        lines = raw.splitlines(keepends=True)
        tree = ast.parse(raw, filename=path)
        for node in tree.body:
            population = [(node, (path, node.name))] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else []
            if isinstance(node, ast.ClassDef):
                population = [(child, (path, node.name, child.name,
                    tuple(ast.dump(item, include_attributes=False) for item in child.decorator_list)))
                    for child in node.body if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for child, key in population:
                if key in result:
                    raise ValueError("duplicate complete decorated callable")
                first = min([child.lineno] + [item.lineno for item in child.decorator_list])
                result[key] = b"".join(lines[first - 1:child.end_lineno])
    return result


def bind_metadata(A, custody, root, actual, report, parent_controls):
    """Require the exact final producer and repeat all214 current metadata SOURCE observations."""
    path = A.relative(root, METADATA_INPUT["path"])
    I = A.decode(custody.read(path, METADATA_INPUT, 1 << 20))
    A.need(I["schema"] == "heptatorch.rankn-empty-metadata.input.v1"
           and A.same(report["source_producer"], I["program"])
           and A.same(report["source_input"], METADATA_INPUT),
           "whole fixed final SOURCE producer and input")
    paths = [path]
    for role in ("program", "common", "parent_input", "parent_program", "controls",
                 "delta", "candidate", "original_HIA_contract"):
        pin = I[role]
        file = A.relative(root, pin["path"])
        custody.read(file, pin, 1 << 20)
        paths.append(file)
    delta = A.decode(custody.read(A.relative(root, I["delta"]["path"]), I["delta"], 1 << 20))
    geometry = A.decode(custody.read(A.relative(root, I["original_HIA_contract"]["path"]),
                                   I["original_HIA_contract"], 1 << 20))
    for pin in geometry["source_units"]:
        file = A.relative(root, pin["path"])
        custody.read(file, pin, 1 << 20)
        paths.append(file)
    identities = {name: A.identity(raw) for name, raw in actual.items()}
    controls, metadata = report["complete_controls"], report["complete_controls"]["metadata_repair"]
    A.need(A.same(identities, delta["after"])
           and A.same(identities, controls["complete_after14"])
           and A.same(identities, metadata["complete_after14"])
           and A.same(metadata["complete_before14"], delta["before"])
           and A.same(metadata["complete_delta"], I["delta"])
           and A.same(metadata["complete_program"], I["program"])
           and A.same(metadata["complete_controls_program"], I["controls"])
           and A.same(metadata["original_hia_geometry"]["contract"], I["original_HIA_contract"]),
           "all14 actual files and complete metadata provenance equal the fixed final derivation")
    A.need(type(controls["final_source_observation_total"]) is int
           and controls["final_source_observation_total"] == 1837
           and type(controls["metadata_source_controls"]) is int
           and controls["metadata_source_controls"] == 214
           and controls["all1623_interface_observations_reexecuted_after_metadata_repair"] is True
           and controls["complete_metadata_forward_inverse"] is True
           and metadata["schema"] == "heptatorch.rankn-empty-metadata.source-controls.v1"
           and metadata["status"] == "PASS_COMPLETE_EMPTY_METADATA_SOURCE_ONLY"
           and type(metadata["original_and_candidate_controls_each"]) is int
           and metadata["original_and_candidate_controls_each"] == 214
           and type(metadata["exact_changed_observations"]) is int
           and metadata["exact_changed_observations"] == 52
           and metadata["all_other_observations_identical"] is True
           and metadata["all13_other_files_identical"] is True
           and metadata["complete_original_metadata_body_inverse"] is True
           and metadata["all5_mutations_rejected"] is True
           and all(metadata[key] is False for key in
                   ("actual_HIA", "actual_Torch", "native_numeric_qualification", "full_PyTorch_qualification")),
           "complete214 metadata and1623 interface SOURCE scope without native authority")
    for role, repaired in (("original", False), ("candidate", True)):
        result = metadata[role]
        A.need(result["status"] == "PASS_COMPLETE_EMPTY_METADATA_SOURCE_OBSERVATIONS"
               and result["repaired"] is repaired
               and type(result["controls"]) is int and result["controls"] == 214
               and type(result["cases"]) is list and len(result["cases"]) == 214
               and result["synthetic_transport_only_for_SOURCE"] is True
               and all(result[key] is False for key in
                       ("actual_HIA", "actual_Torch", "native_numeric_qualification")),
               "complete original and current metadata SOURCE records " + role)
    original, candidate = metadata["original"]["cases"], metadata["candidate"]["cases"]
    A.need([row["case"] for row in original] == [row["case"] for row in candidate],
           "complete original/current metadata order")
    changed = [left["case"] for left, right in zip(original, candidate) if not A.same(left, right)]
    A.need(len(changed) == 52 and A.same(changed, metadata["changed_observations"]),
           "all52 exact typed original/current metadata differences")
    mutations = metadata["rejected_mutations"]
    A.need(type(mutations) is list and [row["case"] for row in mutations] == [
        "unconditional-empty-offset", "offset-signed-bound-removed", "storage-signed-bound-removed",
        "prefix-overflow-bound-removed", "nonempty-address-bound-removed"]
        and all(row["error_type"] == "ValueError" and type(row["message"]) is str and row["message"]
                for row in mutations), "all5 complete targeted SOURCE mutation refusals")
    pin = I["controls"]
    file = A.relative(root, pin["path"])
    module = A.load_module(custody.read(file, pin, 1 << 20), file, "fixed_unary_current_metadata_SOURCE")
    current = module.exercise(parent_controls, actual, "unary_current_metadata214", repaired=True)
    A.need(A.same(current, metadata["candidate"]),
           "all214 actual current-client metadata SOURCE observations equal the complete admission")
    return dict(status="PASS_CURRENT_METADATA214_SOURCE_ONLY", fixed_input=METADATA_INPUT,
                complete_metadata_admission=metadata, complete_current_observations=current,
                final_source_observation_total=1837,
                actual_HIA=False, actual_Torch=False, native_qualification=False), paths


def bind_client(A, custody, repository, client14, client_admission, parent_controls):
    """Admit a caller-pinned whole expanded client while preserving the exact unary implementation."""
    root, directory = Path(repository).absolute(), Path(client14).absolute()
    A.need(type(client_admission) is dict and set(client_admission) == {"path", "pin"},
           "caller-bound complete stopped SOURCE admission")
    path = Path(client_admission["path"]).absolute()
    pin = client_admission["pin"]
    A.need(type(pin) is dict and set(pin) == {"blob_sha", "bytes", "sha256"}
           and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 32 << 20,
           "strict complete expanded-client SOURCE three-identity pin")
    raw = custody.read(path, pin, 32 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.i64-expanded-public-client.actual-source.v1"
           and report["status"] == "PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and report["actual_CPython"] is True and report["actual_HIA"] is False
           and report["actual_Torch"] is False and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False,
           "the whole current SOURCE report grants no native or Torch authority")
    controls = report["complete_controls"]
    A.need(controls["schema"] == "heptatorch.i64-expanded-public-client.source-controls.v1"
           and controls["status"] == "PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and type(controls["merged_control_total"]) is int and controls["merged_control_total"] == 1623
           and set(controls["merged_controls"]) ==
               {"legacy_binary", "tensor_pairs", "scalar", "unary", "comparison"}
           and set(controls["standalone_families"]) == {"scalar", "unary", "comparison"},
           "all five complete current SOURCE domains and three standalone origins")
    I, independent, original_source, original_hia, paths = derive_unary(A, custody, root)
    A.need(type(report["complete_client14"]) is dict
           and set(report["complete_client14"]) == set(independent), "all fourteen caller-admitted source names")
    actual = whole_client(A, custody, directory, report["complete_client14"])
    metadata_source, metadata_paths = bind_metadata(A, custody, root, actual, report, parent_controls)
    paths.extend(metadata_paths)
    wanted_bodies, actual_bodies = (whole_unary_callables(value)
                                    for value in (independent, actual))
    tensor = "heptatorch/_tensor.py"
    targets = [(tensor, "Tensor", name, ()) for name in
               ("_unary", "_i64_unary", "__neg__", "neg", "abs", "absolute",
                "__abs__", "sign", "bitwise_not", "__invert__")]
    targets.extend(("heptatorch/_functional_ops.py", name)
                   for name in ("sign", "bitwise_not"))
    regions = []
    for key in targets:
        A.need(key in wanted_bodies and key in actual_bodies
               and wanted_bodies[key] == actual_bodies[key],
               "complete original or candidate unary function preserved in combined client: " + repr(key))
        body = wanted_bodies[key]
        if isinstance(body, str):
            body = body.encode("utf-8")
        regions.append(dict(qualified_name=A.decode(A.encode(list(key))), identity=A.identity(body), whole_equal=True))
    pin = I["controls"]
    file = A.relative(root, pin["path"])
    U = A.load_module(custody.read(file, pin, 1 << 20), file, "fixed_unary_actual_client_SOURCE")
    current = U.exercise(parent_controls, actual, "hia_unary_merged_actual_SOURCE", candidate=True)
    A.need(current["status"] == "PASS_CURRENT_UNARY_ROUTING_SOURCE_ONLY"
           and type(current["controls"]) is int and current["controls"] == 361
           and A.same(current, controls["merged_controls"]["unary"]),
           "all361 real CPython SOURCE calls on actual combined client equal the admitted complete domain")
    paths.extend([file, path])
    paths.extend(A.relative(directory, name) for name in actual)
    proof = dict(schema="heptatorch.i64-unary-public.complete-client-binding.v1",
                 status="PASS_COMPLETE_CURRENT_CLIENT_UNARY_SOURCE_ONLY",
                 admission=dict(fact=custody.files[str(path)], value=report),
                 standalone_input=UNARY_INPUT, complete_standalone_SOURCE=original_source,
                 complete_original_HIA_source=original_hia,
                 complete_current_unary_SOURCE=current, complete_current_metadata_SOURCE=metadata_source,
                 preserved_complete_regions=regions,
                 actual_HIA=False, actual_Torch=False, native_qualification=False)
    return actual, proof, paths


def load_inputs(A, custody, repository, client14, client_admission, reference_path, reference_pin):
    root, client14 = Path(repository).absolute(), Path(client14).absolute()
    own = Path(__file__).absolute()
    A.need(own == A.relative(root, PREFIX + "native_unary_worker.py")
           and str(own) in custody.files, "caller whole-bound actual unary worker before import")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    P = load_parent(A, custody, root)
    modules, paths = {}, [own, A.relative(root, PARENT_WORKER["path"])]
    for role in ("source_controls", "owner_client", "observer", "wire"):
        pin = P.FIXED[role]
        path = A.relative(root, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path,
                                     "fixed_unary_native_" + role)
        paths.append(path)
    for role, pin in (("unary_cases", CASES), ("reference", REFERENCE_PROGRAM),
                      ("reference_parent", PARENT_REFERENCE)):
        path = A.relative(root, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path,
                                     "fixed_unary_" + role)
        paths.append(path)
    reference_input_path = A.relative(root, REFERENCE_INPUT["path"])
    reference_input = A.decode(custody.read(reference_input_path, REFERENCE_INPUT, 1 << 20))
    A.need(A.same(reference_input["programs"]["reference"], REFERENCE_PROGRAM)
           and A.same(reference_input["cases_source"], CASES),
           "whole independent unary reference entry and input")
    paths.append(reference_input_path)
    selection_pin = reference_input["selection"]
    selection_path = A.relative(root, selection_pin["path"])
    custody.read(selection_path, selection_pin, 1 << 20)
    paths.append(selection_path)
    C, R, reference = modules["unary_cases"], modules["reference_parent"], modules["reference"]
    A.need(A.same(A.decode(A.encode(C.plan())), [list(row) for row in PLAN]),
           "every actual route fixed by the independently whole-bound case program")
    raw14, source, source_paths = bind_client(
        A, custody, root, client14, client_admission, modules["source_controls"])
    paths.extend(source_paths)
    rp = Path(reference_path).absolute()
    raw_reference = custody.read(rp, reference_pin, 32 << 20)
    references = reference.bind_family(A, R, C, A.decode(raw_reference), REFERENCE_PROGRAM, REFERENCE_INPUT)
    paths.append(rp)
    return P, modules, raw14, references, dict(path=str(rp), **A.identity(raw_reference)), source, paths


def selected_routes(A, row, mode, input_rankn):
    A.need(type(input_rankn) is bool and input_rankn is (len(row["left"]["shape"]) > 4)
           and A.same(row["actions"], [1, 2, 3, 4]) and row["expected_error"] is None
           and row["relation"] == "same-handle" and A.same(row["left"], row["right"])
           and mode in ("function", "method", "operator", "alias-function", "alias-method"),
           "exact one-operand I64 unary public domain and invocation form")
    return [dict(family="unary", case_id=row["id"], action=action, name=name,
                 opcode=157 if input_rankn or action in (3, 4) else 3,
                 method=mode, input_rankn=input_rankn) for action, name in ACTIONS.items()]


def complete_plan(A, references):
    result = []
    A.need(len(PLAN) == len(references) == 19
           and [name for name, mode, rankn in PLAN] == list(references),
           "nineteen whole fixed current unary reference cases in exact order")
    for name, mode, rankn in PLAN:
        result.extend(selected_routes(A, references[name]["input"], mode, rankn))
    A.need(len(result) == 76 and sum(row["opcode"] == 3 for row in result) == 16
           and sum(row["opcode"] == 157 for row in result) == 60,
           "all76 actual calls retain16 original opcode3 and60 existing opcode157 routes")
    return result


def expected_command(route, left, right=None):
    if route["opcode"] == 3:
        return [3, 6 if route["action"] == 1 else 26, left, 0, 0, 0, 0, 0]
    return [157, 1, route["action"], left, 0, 0, 0, 0]


def make_run(P):
    class UnaryRun(P.PublicRun):
        def invoke(self, route, left, right):
            name, mode = route["name"], route["method"]
            if mode == "function":
                return getattr(self.package, name)(left)
            if mode == "method":
                return getattr(left, name)()
            if mode == "alias-function":
                name = {"abs": "absolute"}.get(name, name)
                return getattr(self.package, name)(left)
            if mode == "alias-method":
                name = {"abs": "absolute"}.get(name, name)
                return getattr(left, name)()
            self.A.need(mode == "operator", "fixed unary operator invocation")
            if name == "neg":
                return operator.neg(left)
            if name == "abs":
                return builtins.abs(left)
            if name == "bitwise_not":
                return operator.invert(left)
            return left.sign()

        def success(self, route, expected, left, right, before):
            self.A.need(left is right and type(left._rankn) is bool
                        and left._rankn is route["input_rankn"],
                        "actual one-operand unary source domain")
            started = self.session.native._attempted
            result = self.invoke(route, left, right)
            ended = self.session.native._completed
            self.A.need(isinstance(result, self.package.Tensor) and result._session is self.session
                        and type(result._rankn) is bool and result._rankn is (route["opcode"] == 157),
                        "actual unary output has the selected original protocol domain")
            try:
                observed, memory = self.snapshot(result, route["case_id"] + "-" + route["name"]
                                                  + "-" + route["method"], output=True)
                self.unchanged(memory, before)
                self.A.need(observed["handle"] != left._handle
                            and observed["storage"] != before["left"]["storage"]
                            and observed["version_handle"] != before["left"]["version_handle"],
                            "independent result Tensor,Storage and Version")
                self.A.need(expected["status"] == "success"
                            and self.A.same(observed["metadata"], expected["default"]),
                            "all nine output layout and complete byte fields equal actual fixed Torch")
                self.records.append(dict(route=route, kind="reference-success", status=0,
                    frame_start=started, frame_end=ended, left_handle=left._handle, right_handle=right._handle,
                    left_rankn=left._rankn, right_rankn=right._rankn, result_rankn=result._rankn,
                    expected_command=expected_command(route, left._handle), result=observed,
                    expected_reference=expected, full_input_owned_regions_unchanged=True))
            finally:
                result.release()

        def case(self, reference, mode, input_rankn):
            row = reference["input"]
            left, right, held, before = self.operands(row)
            first = len(self.records)
            outcomes = {item["action"]: item for item in reference["results"]}
            for route in selected_routes(self.A, row, mode, input_rankn):
                self.success(route, outcomes[route["action"]], left, right, before)
            memory, before_release = self.owner(row["id"] + "-unary-before-release")
            self.unchanged(memory, before)
            released = []
            for tensor in reversed(held):
                if tensor._handle not in released:
                    released.append(tensor._handle)
                    tensor.release()
            memory, after_release = self.owner(row["id"] + "-unary-released")
            self.A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                        "all actual unary base,alias and geometry owners released")
            evidence = dict(family="unary", input=row, mode=mode, input_rankn=input_rankn,
                            actual_inputs=before, record_first=first, record_end=len(self.records),
                            before_release=before_release, after_release=after_release,
                            released_handles=released, all_public_and_geometry_owners_released=True)
            path = "cases/unary-" + row["id"] + ".json"
            raw = self.A.encode(evidence)
            self.A.put(self.A.relative(self.output, path), raw)
            self.case_records.append(dict(path=path, **self.A.identity(raw)))
    return UnaryRun


def tensor_handle(value):
    return type(value) is int and 0 < value < (1 << 64) and value >> 32 > 0 \
           and (value >> 24 & 255) == 1 and value & 0xffffff > 0


def parse_application_request(A, P, body):
    A.need(type(body) is bytes and 32 <= len(body) <= 1 << 20,
           "complete bounded unary application frame")
    marker, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(length == len(body) and 0 < count <= 16383 and 32 + 64 * count <= len(body),
           "exact complete unary request extent")
    commands = [list(struct.unpack_from("<8Q", body, 32 + 64 * index)) for index in range(count)]
    if any(command[0] in (3, 157) for command in commands):
        A.need(marker == b"HTORCH03" and count == 1 and reserved == 0 and len(body) == 96,
               "one exact original unary operation frame")
        command = commands[0]
        if command[0] == 3:
            A.need(command[1] in (6, 26) and tensor_handle(command[2])
                   and command[3:] == [0, 0, 0, 0, 0],
                   "original unary opcode3 neg/abs operation,Tensor and padding")
        else:
            A.need(command[0] == 157 and command[1] == 1 and command[2] in (1, 2, 3, 4)
                   and tensor_handle(command[3]) and command[4:] == [0, 0, 0, 0],
                   "original opcode157 version1,action,Tensor and all reserved words")
    else:
        A.need(P.parse_application_request(A, body) == commands,
               "unchanged ordinary and physical-inspection parent protocol")
        A.need(not any(command[0] in (150, 158) for command in commands),
               "no unrelated binary operation in the unary gate")
    return commands

def verify_transport(A, P, raw_files, binary_pin, records, wire):
    request_raw, response_raw = raw_files["transport/requests.frames.bin"], raw_files["transport/responses.frames.bin"]
    requests = P.parse_envelopes(A, request_raw, b"HTOWNR01")
    responses = P.parse_envelopes(A, response_raw, b"HTOWNS01")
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
        commands = parse_application_request(A, P, body)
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
        if any(command[0] in (3, 157) for command in commands):
            A.need(count == 1 and len(body) == 96, "one complete operation command without hidden payload")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == 76, "all76 independent unary public operations")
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
    A.need(all(row["status"] == 0 for row in decoded), "no operation or metadata refusal in this fixed success gate")
    A.need(sum(row["commands"][0][0] == 3 for row in decoded if row["frame"] in target_frames) == 16
           and sum(row["commands"][0][0] == 157 for row in decoded if row["frame"] in target_frames) == 60,
           "exact16 legacy and60 existing rank-N unary frames")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), native_operations=76, legacy_opcode3_operations=16,
                opcode157_operations=60, native_refusals=0,
                complete_transport_replayed=True, no_native_request_retries=True)


def source_facts(A, custody, paths, binary):
    names = sorted({str(Path(path).absolute()) for path in list(paths) + [binary]})
    A.need(all(name in custody.files for name in names), "complete selected successor input custody")
    return {name: custody.files[name] for name in names}


def run_unary_native(A, custody, repository, binary, expected_binary_pin,
                     client14, client_admission, reference_path, reference_pin, output):
    """Real finite native gate; caller first admits the same-job two-cold binary/reference."""
    A.need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
           and sys.flags.no_site and sys.dont_write_bytecode
           and sys.platform == "linux" and os.uname().machine == "x86_64",
           "actual isolated Linux x86_64 CPython3.12")
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh separate unary native output")
    for root in (repository, client14):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "successor output separated from every source root")
    P, modules, raw14, references, ref_identity, source, paths = load_inputs(
        A, custody, repository, client14, client_admission, reference_path, reference_pin)
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01" and os.access(binary, os.X_OK),
           "whole actual selected executable ELF64")
    binary_pin = A.identity(binary_raw)
    plan = complete_plan(A, references)
    output.mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", actual_HIA_execution=False,
                  Torch_executed=False, reference_Torch_executed=True,
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  target_source_version_equivalence_qualified=False, full_PyTorch_qualification=False,
                  binary=dict(path=str(binary), **binary_pin), source_input=UNARY_INPUT,
                  parent_worker=PARENT_WORKER,
                  final_client14={name: A.identity(raw) for name, raw in raw14.items()},
                  complete_SOURCE_derivation=source, reference_file=ref_identity,
                  public_plan=plan, numeric_qualification=False, complete=False,
                  only_fixed_unary_noAD_I64_domain=True,
                  scalar_inplace_out_other_dtype_qualified=False)
    active, failure = None, None
    try:
        with modules["source_controls"].import_client(raw14, client14, "hia_i64_unary_actual") as package:
            active = make_run(P)(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            for name, mode, input_rankn in PLAN:
                active.case(references[name], mode, input_rankn)
            A.need(len(active.records) == 76 and len(active.case_records) == 19,
                   "all76 actual routes in all19 original cases")
            A.need(active.session.audit() is True, "actual native final object obligation audit")
            memory, final_owner = active.owner("final-unary-owner-before-close")
            A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                   "all actual public and geometry owners released before process stop")
            A.need(len(active.owner_records) == 172, "all172 complete original Owner captures")
            report["final_owner_before_close"] = final_owner
            active.session.close()
            A.need(active.session.closed, "actual unary native process closed")
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records,
                          all19_cases_complete=True, public_reference_successes=76,
                          legacy_opcode3_successes=16, opcode157_successes=60,
                          all_input_owned_regions_unchanged=True, all_public_handles_released=True,
                          all_geometry_holds_released=True)
        custody.stable()
        report["selected_input_custody"] = source_facts(A, custody, paths, binary)
        report["artifacts"] = P.artifact_manifest(A, custody, output)
        raw_files = {pin["path"]: custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
                     for pin in report["artifacts"] if pin["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(A, P, raw_files, binary_pin, active.records, modules["wire"])
        report.update(status=STATUS, numeric_qualification=True, complete=True)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_PUBLIC_I64_UNARY76_NATIVE", error_type=type(error).__name__,
                      error_message=str(error), traceback=traceback.format_exc(),
                      numeric_qualification=False, complete=False)
        if active is not None:
            try:
                active.session.close()
            except BaseException as cleanup:
                report["close_error"] = dict(type=type(cleanup).__name__, message=str(cleanup))
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records)
        try:
            report["artifacts"] = P.artifact_manifest(A, custody, output)
        except BaseException as retention:
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
    A.put(output / "REPORT.json", A.encode(report))
    if failure is not None:
        raise failure
    return read_unary_report(A, custody, repository, binary, expected_binary_pin,
                             client14, client_admission, reference_path, reference_pin, output)


def read_unary_report(A, custody, repository, binary, expected_binary_pin,
                      client14, client_admission, reference_path, reference_pin, output):
    """Complete pure stopped-process readback; no subprocess, network, Torch or native rerun."""
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    P, modules, raw14, references, ref_identity, source, paths = load_inputs(
        A, custody, repository, client14, client_admission, reference_path, reference_pin)
    raw_report = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["target_source_version_equivalence_qualified"] is False
           and report["full_PyTorch_qualification"] is False
           and report["only_fixed_unary_noAD_I64_domain"] is True
           and report["scalar_inplace_out_other_dtype_qualified"] is False,
           "complete successful unary native report with exact qualification boundary")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["source_input"], UNARY_INPUT)
           and A.same(report["parent_worker"], PARENT_WORKER)
           and A.same(report["reference_file"], ref_identity)
           and A.same(report["complete_SOURCE_derivation"], source)
           and A.same(report["final_client14"], {name: A.identity(raw) for name, raw in raw14.items()}),
           "all complete fixed successor source,derivation and reference identities")
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    binary_pin = A.identity(binary_raw)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01"
           and A.same(report["binary"], dict(path=str(binary), **binary_pin)),
           "entire actual native binary equals parent's same-job two-cold selection")
    selected = source_facts(A, custody, paths, binary)
    A.need(A.same(report["selected_input_custody"], selected),
           "all selected complete original inputs and nine stat fields unchanged")
    plan = complete_plan(A, references)
    A.need(A.same(report["public_plan"], plan), "entire fixed76 public unary call plan")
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
    A.need(type(report["owners"]) is list and len(report["owners"]) == 172
           and len({item["label"] for item in report["owners"]}) == 172,
           "exact172 unique complete original Owner observations")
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
    used_evidence = set()
    def owner(item, *, consume=True):
        A.need(A.encode(item) in evidence_set, "case/operation Owner was actually captured and indexed")
        if consume:
            used_evidence.add(A.encode(item))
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
        owner(item, consume=False)
    A.need(type(report["records"]) is list and len(report["records"]) == 76
           and type(report["cases"]) is list and len(report["cases"]) == 19
           and report["all19_cases_complete"] is True
           and A.same([report["public_reference_successes"], report["legacy_opcode3_successes"],
                       report["opcode157_successes"]], [76, 16, 60]),
           "all actual finite native case and protocol populations")
    transport = verify_transport(A, P, raw_files, binary_pin, report["records"], modules["wire"])
    A.need(A.same(transport, report["transport_replay"]), "entire original transport replay reproduced")
    expected_paths = {"transport/requests.frames.bin", "transport/responses.frames.bin",
                      "transport/frames.jsonl", "transport/transport.json", "transport/stderr.bin",
                      "transport/stdout-after-responses.bin"}
    expected_paths.update("cases/unary-" + name + ".json" for name, mode, input_rankn in PLAN)
    A.need(set(raw_files) == expected_paths, "exact complete nineteen cases and six native transport artifacts")

    def snapshot(value, *, output_value=False):
        A.need(type(value) is dict and set(value) == {"metadata", "handle", "storage", "version_handle",
                                                     "incarnation", "owner", "witness"}
               and tensor_handle(value["handle"]), "complete typed retained native Tensor snapshot")
        memory = owner(value["owner"])
        decoded = (memory.tensor(value["handle"]) if output_value
                   else P.input_from_owner(A, memory, value["handle"]))
        metadata = {key: decoded[key] for key in P.META_KEYS}
        A.need(A.same(metadata, value["metadata"])
               and A.same(P.input_witness(memory, value["handle"]), value["witness"]),
               "all nine stopped-process Tensor fields and complete owned-region witness")
        node = memory.node(memory.row(1, value["handle"])[6])
        A.need(A.same([value["storage"], value["version_handle"], value["incarnation"]],
                      [node[27], node[28], node[40]]), "exact original Tensor/Storage/Version identities")
        return memory

    def unchanged(memory, before):
        for handle, witness in before["input_witnesses"].items():
            A.need(type(handle) is str and str(int(handle)) == handle and tensor_handle(int(handle))
                   and A.same(P.input_witness(memory, int(handle)), witness),
                   "every original held base and alias input region unchanged")

    case_results, operation_index = [], 0
    for (name, mode, input_rankn), pin in zip(PLAN, report["cases"]):
        A.need(pin["path"] == "cases/unary-" + name + ".json"
               and pin["path"] in artifact_pins and A.same(pin, artifact_pins[pin["path"]]),
               "complete original ordered unary case artifact")
        case = A.decode(raw_files[pin["path"]])
        reference = references[name]
        row = reference["input"]
        A.need(case["family"] == "unary" and case["mode"] == mode
               and type(case["input_rankn"]) is bool and case["input_rankn"] is input_rankn
               and A.same(case["input"], row)
               and type(case["record_first"]) is int and case["record_first"] == operation_index,
               "complete actual case identity and exact record start")
        before = case["actual_inputs"]
        for side in ("left", "right"):
            A.need(before[side]["owner"]["label"] == name + "-input-" + side,
                   "original ordered input Owner observation")
            snapshot(before[side])
            A.need(A.same(before[side]["metadata"], reference[side]), "complete actual input/reference equality")
        A.need(before["complete_owner"]["label"] == name + "-input-complete",
               "original complete held-input Owner label")
        baseline = owner(before["complete_owner"])
        unchanged(baseline, before)
        released_handles = case["released_handles"]
        A.need(type(released_handles) is list and all(tensor_handle(h) for h in released_handles)
               and len(released_handles) == len(set(released_handles))
               and set(before["input_witnesses"]) == {str(h) for h in released_handles},
               "every actual held input base and alias completely witnessed and released")
        A.need((before["left"]["handle"] == before["right"]["handle"]) == (row["relation"] == "same-handle")
               and (before["left"]["storage"] == before["right"]["storage"]) == (row["relation"] != "independent"),
               "complete original independent or same-handle operand relationships")
        outcomes = {item["action"]: item for item in reference["results"]}
        for route in selected_routes(A, row, mode, input_rankn):
            record = report["records"][operation_index]
            expected = outcomes[route["action"]]
            operation_index += 1
            A.need(A.same(record["route"], route) and record["kind"] == "reference-success"
                   and type(record["status"]) is int and record["status"] == 0
                   and A.same([record["left_handle"], record["right_handle"]],
                              [before["left"]["handle"], before["right"]["handle"]])
                   and A.same(record["expected_command"], expected_command(route, before["left"]["handle"],
                                                                            before["right"]["handle"]))
                   and A.same([record["left_rankn"], record["right_rankn"], record["result_rankn"]],
                              [input_rankn, input_rankn, route["opcode"] == 157])
                   and record["full_input_owned_regions_unchanged"] is True,
                   "exact original route,protocol flags,operand orientation and complete command")
            value = record["result"]
            A.need(value["owner"]["label"] == name + "-" + route["name"] + "-" + mode,
                   "actual operation-specific complete Owner label")
            memory = snapshot(value, output_value=True)
            unchanged(memory, before)
            A.need(value["handle"] not in (before["left"]["handle"], before["right"]["handle"])
                   and value["storage"] not in {before[side]["storage"] for side in ("left", "right")}
                   and value["version_handle"] not in {
                       before[side]["version_handle"] for side in ("left", "right")},
                   "entire original result Tensor/Storage/Version independent of both inputs")
            A.need(expected["status"] == "success" and A.same(record["expected_reference"], expected)
                   and A.same(value["metadata"], expected["default"]),
                   "all complete output bytes/layout equal the fixed actual Torch observation")
        A.need(type(case["record_end"]) is int and case["record_end"] == operation_index
               and case["all_public_and_geometry_owners_released"] is True
               and case["before_release"]["label"] == name + "-unary-before-release"
               and case["after_release"]["label"] == name + "-unary-released",
               "complete actual case interval and original release observations")
        unchanged(owner(case["before_release"]), before)
        released = owner(case["after_release"])
        A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
               "entire original Owner after every case releases all public and geometry owners")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == 76, "all76 original actual operations consumed")
    final = report["final_owner_before_close"]
    A.need(final["label"] == "final-unary-owner-before-close",
           "original complete final native Owner observation")
    final_owner = owner(final)
    A.need(final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {}
           and used_evidence == evidence_set,
           "all172 complete original Owner captures consumed and final Owner released")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True, "all declared native ownership predicates replayed")
    custody.stable()
    return dict(schema="heptatorch.i64-unary-public.complete-native-readback.v1",
                status="PASS_COMPLETE_I64_UNARY76_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                all76_public_commands_replayed=True, all76_fixed_reference_successes_replayed=True,
                all16_legacy_and60_rankn_routes_replayed=True, all172_original_Owner_bytes_read=True,
                stopped_process_only=True, new_native_execution=False, Torch_executed=False,
                full_PyTorch_qualification=False, target_source_version_equivalence_qualified=False)


def source_controls(A, reader, repository):
    """Real original encoder/parser execution on explicitly synthetic SOURCE-only frames."""
    A.need(reader.parse_application_request is parse_application_request
           and reader.complete_plan is complete_plan, "one fixed complete unary parser module")
    root = Path(repository).absolute()
    A.need(Path(__file__).absolute() == A.relative(root, PREFIX + "native_unary_worker.py"),
           "SOURCE caller supplies the exact repository root and fixed complete worker")
    custody = A.Custody()
    P = load_parent(A, custody, root)
    cp = CASES
    path = A.relative(root, cp["path"])
    C = A.load_module(custody.read(path, cp, 1 << 20), path, "fixed_unary_SOURCE_cases")
    originals = C.cases()
    A.need(len(originals) == 19 and sum(len(row["actions"]) for row in originals) == 76,
           "entire fixed nineteen-input,seventy-six-operation case source")
    plan = complete_plan(A, {row["id"]: {"input": row} for row in originals})
    ep = P.ORIGINAL_ENCODER
    path = A.relative(root, ep["path"])
    raw = custody.read(path, ep, 1 << 20)
    name = "hia_unary_original_encoder_SOURCE"
    A.need(name not in sys.modules, "fresh original encoder SOURCE import")
    encoder = types.ModuleType(name)
    encoder.__file__ = str(path)
    sys.modules[name] = encoder
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), encoder.__dict__)
        handle = (1 << 32) | (1 << 24) | 1
        controls = []
        for route in plan:
            command = expected_command(route, handle)
            body = encoder.encode_packet([command])
            A.need(parse_application_request(A, P, body) == [command],
                   "whole real original encoder and exact selected unary command")
            controls.append(dict(control=route["case_id"] + "-" + route["name"],
                                 kind="positive", expected_rejection=False,
                                 route=route, original_encoder_frame=A.identity(body)))
        inspection = encoder.encode_packet([(96, handle, 6)])
        A.need(parse_application_request(A, P, inspection) == [[96, handle, 6, 0, 0, 0, 0, 0]],
               "unchanged exact physical metadata query6 protocol")
        controls.append(dict(control="original-physical-inspection-query6", kind="positive",
                             expected_rejection=False, original_encoder_frame=A.identity(inspection)))
        old = encoder.encode_packet([(3, 6, handle)])
        new = encoder.encode_packet([(157, 1, 1, handle)])
        def word(body, offset, value):
            return body[:offset] + struct.pack("<Q", value) + body[offset + 8:]
        tests = [
            ("legacy-operation7", word(old, 40, 7)),
            ("legacy-zero-handle", word(old, 48, 0)),
            ("legacy-storage-handle", word(old, 48, (1 << 32) | (2 << 24) | 1)),
            ("legacy-nonzero-padding", word(old, 88, 1)),
            ("legacy-reserved-one", word(old, 24, 1)),
            ("legacy-inspection-magic", b"HTINSP01" + word(old, 24, 1)[8:]),
            ("legacy-truncated", old[:-1]),
            ("legacy-hidden-payload", word(old + b"\0", 16, 97)),
            ("legacy-two-operations", encoder.encode_packet([(3, 6, handle), (3, 26, handle)])),
            ("rankn-version-zero", word(new, 40, 0)),
            ("rankn-action-zero", word(new, 48, 0)),
            ("rankn-action-five", word(new, 48, 5)),
            ("rankn-storage-handle", word(new, 56, (1 << 32) | (2 << 24) | 1)),
            ("rankn-generation-zero", word(new, 56, (1 << 24) | 1)),
            ("rankn-nonzero-padding", word(new, 64, 1)),
            ("rankn-reserved-one", word(new, 24, 1)),
            ("rankn-inspection-magic", b"HTINSP01" + word(new, 24, 1)[8:]),
            ("rankn-two-operations", encoder.encode_packet([(157, 1, 1, handle), (157, 1, 2, handle)])),
            ("unrelated-binary150", encoder.encode_packet([(150, 1, 1, handle, handle)])),
            ("unrelated-binary158", encoder.encode_packet([(158, 1, 1, handle, handle)])),
            ("other-inspection-query2", encoder.encode_packet([(96, handle, 2)])),
        ]
        for label, body in tests:
            try:
                parse_application_request(A, P, body)
            except ValueError as error:
                A.need(str(error), "actual unary SOURCE parser rejection")
                controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                     error_type=type(error).__name__, error_message=str(error)))
            else:
                raise ValueError("unary request-profile SOURCE mutation escaped: " + label)
    finally:
        del sys.modules[name]
    A.need(len(controls) == 98 and len({row["control"] for row in controls}) == 98
           and sum(row["kind"] == "positive" for row in controls) == 77
           and sum(row["kind"] == "negative" for row in controls) == 21,
           "all98 finite original-encoder/strict-parser SOURCE observations")
    custody.stable()
    return dict(schema="heptatorch.i64-unary-public.native-source-controls.v1",
                status="PASS_I64_UNARY_NATIVE_SOURCE_CONTROLS",
                controls=controls, total=98, positive=77, negative=21,
                exact_public_plan=plan, original_encoder_source=ep, original_case_source=cp,
                actual_original_encoder_executed=True, synthetic_SOURCE_only=True,
                actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False,
                qualification=False, full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Import through the separate pinned unary same-job native bridge.")
