"""Actual signed-I64 scalar public calls with full atomic-frame and stopped-Owner replay."""
import ast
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

PREFIX = "continuation/i64_native_source_json_boundary_v1/scalar/"
ORIGINAL_NATIVE_WORKER = {
    "path": "continuation/private_reference_cache_v1/scalar/native_scalar_worker.py",
    "blob_sha": "8deb14ab706a98271baa824ee9d2e46855d4ae84",
    "bytes": 74563,
    "sha256": "c378ea17740da7ac92cc2daafce8c0a208d27775111fa2426f672386cbc5cf6d"
}
PARENT_WORKER = {
    "path": "continuation/client14_canonical_import_v1/native_public_worker.py",
    "blob_sha": "6c2d4f24b60ec1f19cfdf22ee2f6a9cd33466284",
    "bytes": 60975,
    "sha256": "2548d5bc8ea7dd83b7b9df464a35cf4c045ae29d78d7dec01c7eada3b3ab421c"
}
SCALAR_INPUT = {
    "path": "continuation/i64_rankn_scalar_import_v1/input.json",
    "blob_sha": "693484bdefdb58ce9a63a3a41b7781a9553702fb",
    "bytes": 7623,
    "sha256": "56ef62d35499a4452be65dcbeccadb4521390f5f625361d3eaee585f431fdb45"
}
SCALAR_CASES = {
    "path": "continuation/i64_rankn_scalar_client_v1/native_cases.py",
    "blob_sha": "f1c88590dbfcdc0233e44fa4458e4ca8be68a5cc",
    "bytes": 4895,
    "sha256": "aac455d8052f789e91ee6ffb2fa731c10fc497b714b797d1a1995aa2212ca226"
}
REFERENCE_INPUT = {
    "path": "continuation/private_reference_cache_v1/scalar/scalar-reference-input.json",
    "blob_sha": "b8530fc426465376e3aa466cb11abb2a5653a6de",
    "bytes": 6397,
    "sha256": "4344439f7107584b6f669c3967adb90ce9fad5f1cf1c61565e4a1393fae0dcfc"
}
METADATA_SUCCESSOR = {
    "path": "continuation/rankn_empty_metadata_v1/after/heptatorch/_rankn.py",
    "blob_sha": "d43de76314d811e90ee8cd112bb307d76c476314",
    "bytes": 6836,
    "sha256": "a898c511701c600de05c141974bc6386c42543faf6866fd1b2e3b557b7ead1df"
}
METADATA_DELTA = {
    "path": "continuation/client14_family_identity_v1/metadata/literal-delta.json",
    "blob_sha": "70e114c4f338b62be0619b0419cbc25dd554f5c7",
    "bytes": 8315,
    "sha256": "722fd6f281ab569719e8b0c199dd049e29784e6826330e0351fedb334bf3595f"
}
METADATA_INPUT = {
    "path": "continuation/client14_family_identity_v1/metadata/input.json",
    "blob_sha": "a249494ef74698b18fb341ab86633a6d3430aab4",
    "bytes": 7500,
    "sha256": "4ab105c3aff8021b32f9986cf5524ac098ad18aa99bc683f33cd59d4a7e5806e"
}
METADATA_PROGRAM = {
    "path": "continuation/client14_family_identity_v1/metadata/apply_client.py",
    "blob_sha": "96756daddd04f7ca63495aca373f06ef8ef112fb",
    "bytes": 13635,
    "sha256": "a94f07b6f6f91bc0463b651da929378e921af4a6176c66757ed5a6a520ddb4cd"
}
METADATA_CONTROLS = {
    "path": "continuation/rankn_empty_metadata_v1/source_controls.py",
    "blob_sha": "c6b8d7103ec72d3ff9a194b3676c15a5b2a624a0",
    "bytes": 14652,
    "sha256": "b88fba8a7d487886cc9d1859ff28b2981e2c1c9070b3ed6df796695287d188fd"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SCHEMA = "heptatorch.i64-rankn-scalar-client.actual-native.v1"
STATUS = "PASS_COMPLETE_RANKN_I64_SCALAR_NATIVE_FIXED_REFERENCE"
OPERATOR_CALLS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}


def load_parent(A, custody, root):
    path = A.relative(root, PARENT_WORKER["path"])
    return A.load_module(custody.read(path, PARENT_WORKER, 1 << 20), path, "fixed_scalar_public_parent")


def whole_client(A, custody, directory, pins):
    A.need(A.inventory(directory) == sorted(pins), "complete exact fourteen-file candidate inventory")
    raw = {name: custody.read(A.relative(directory, name), pin, 1 << 20) for name, pin in pins.items()}
    A.need(A.inventory(directory) == sorted(raw), "complete candidate inventory stable after whole read")
    return raw


def serialized_source_derivation(A, source):
    """Only the original empty decorator tuple changes at the existing JSON boundary."""
    A.need(type(source) is dict and "changed_callable" in source,
           "complete original SOURCE derivation object")
    row = source["changed_callable"]
    A.need(type(row) is list and len(row) == 4
           and A.same(row[:3], ["heptatorch/_tensor.py", "Tensor", "_binary"])
           and type(row[3]) is tuple and row[3] == (),
           "exact original undecorated Tensor._binary SOURCE key")
    raw = A.encode(source)
    saved = A.decode(raw)
    expected = dict(source)
    expected["changed_callable"] = [row[0], row[1], row[2], []]
    A.need(A.same(saved, expected) and A.encode(saved) == raw,
           "only the exact empty decorator tuple crosses the complete JSON boundary")
    return saved


def derive_client(A, custody, repository):
    root = Path(repository).absolute()
    path = A.relative(root, SCALAR_INPUT["path"])
    I = A.decode(custody.read(path, SCALAR_INPUT, 1 << 20))
    A.need(I["schema"] == "heptatorch.i64-rankn-scalar-client.input.v1"
           and type(I["source_files"]) is dict and len(I["source_files"]) == 14,
           "fixed entire independent scalar derivation input")
    paths = [path]
    for role in ("common", "program", "parent_controls", "original_rankn_controls", "tensor_controls",
                 "controls", "tensor_control_derivation", "delta", "candidate_tensor"):
        pin = I[role]
        path = A.relative(root, pin["path"])
        custody.read(path, pin, 1 << 20)
        paths.append(path)
    before14 = {}
    for name, pin in I["source_files"].items():
        path = A.relative(root, pin["path"])
        before14[name] = custody.read(path, pin, 1 << 20)
        paths.append(path)
    pin = I["program"]
    path = A.relative(root, pin["path"])
    module = A.load_module(custody.read(path, pin, 1 << 20), path, "fixed_independent_scalar_derivation")
    final14, source = module.derive_scalar_client(A, custody, root, I, before14)
    A.need(source["actual_HIA"] is False and source["actual_Torch"] is False
           and source["native_numeric_qualification"] is False,
           "independent scalar SOURCE derivation grants no numerical authority")
    return I, final14, serialized_source_derivation(A, source), paths


def prepare_client14(A, custody, repository, destination):
    root, destination = Path(repository).absolute(), Path(destination).absolute()
    A.no_links(destination.parent)
    A.need(destination.parent.is_dir() and not destination.exists() and not destination.is_symlink()
           and root != destination and root not in destination.parents and destination not in root.parents,
           "fresh independent scalar-only client directory")
    I, raw14, source, paths = derive_client(A, custody, root)
    destination.mkdir(mode=0o700)
    for name, raw in raw14.items():
        A.put(A.relative(destination, name), raw)
    pins = {name: A.identity(raw) for name, raw in raw14.items()}
    A.need(whole_client(A, custody, destination, pins) == raw14,
           "all14 independent scalar candidate files completely written and reread")
    custody.stable()
    return dict(status="PASS_COMPLETE_SEPARATE_SCALAR_CLIENT_SOURCE_ONLY",
                directory=str(destination), input=SCALAR_INPUT, complete_client14=pins,
                complete_independent_SOURCE_derivation=source, actual_HIA=False, actual_Torch=False,
                numeric_qualification=False)


def body_source(A, raw, class_name, function_name):
    text = raw.decode("utf-8", "strict")
    tree = ast.parse(text)
    scopes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name] \
             if class_name is not None else [tree]
    A.need(len(scopes) == 1, "one complete existing class or module")
    nodes = [node for node in scopes[0].body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
             and node.name == function_name]
    A.need(len(nodes) == 1, "one complete existing scalar protocol helper")
    source = ast.get_source_segment(text, nodes[0])
    A.need(type(source) is str and source, "entire actual source helper span")
    return source.encode()


def admit_client14(A, custody, repository, client14, client_admission, standalone):
    A.need(type(client_admission) is dict and set(client_admission) == {"path", "pin"},
           "explicit caller-fixed complete merged-client SOURCE admission")
    path = Path(client_admission["path"]).absolute()
    raw = custody.read(path, client_admission["pin"], 32 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.i64-expanded-public-client.actual-source.v1"
           and report["status"] == "PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and report["actual_CPython"] is True and report["actual_HIA"] is False
           and report["actual_Torch"] is False and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False,
           "actual current merged SOURCE has no native or reference authority")
    controls = report["complete_controls"]
    A.need(controls["schema"] == "heptatorch.i64-expanded-public-client.source-controls.v1"
           and controls["status"] == "PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and type(controls["merged_control_total"]) is int and controls["merged_control_total"] == 1623
           and type(controls["merged_controls"]) is dict
           and set(controls["merged_controls"]) == {"legacy_binary", "tensor_pairs", "scalar", "unary", "comparison"}
           and all(type(value) is dict and value for value in controls["merged_controls"].values())
           and type(controls["standalone_families"]) is dict
           and set(controls["standalone_families"]) == {"scalar", "unary", "comparison"},
           "complete actual1623 merged controls and all standalone family evidence")
    merged = controls["merged_controls"]
    population = dict(legacy_binary=merged["legacy_binary"]["all_controls"],
                      tensor_pairs=merged["tensor_pairs"]["controls"],
                      scalar=merged["scalar"]["controls"], unary=merged["unary"]["controls"],
                      comparison=merged["comparison"]["all_controls"])
    A.need(A.same(population, dict(legacy_binary=396, tensor_pairs=95, scalar=302, unary=361, comparison=469))
           and A.same(population, controls["merged_population"]),
           "all five actual complete interface populations remain exact")
    pins = report["complete_client14"]
    A.need(type(pins) is dict and set(pins) == set(standalone) and len(pins) == 14
           and all(pin["path"] == str(A.relative(client14, name)) for name, pin in pins.items()),
           "caller SOURCE report binds these exact14 emitted file paths")
    raw14 = whole_client(A, custody, client14, pins)
    for name in ("heptatorch/_native.py", "heptatorch/_grad_mode.py"):
        A.need(raw14[name] == standalone[name], "whole unchanged original transport/grad-mode helper " + name)
    metadata_pins = (METADATA_SUCCESSOR, METADATA_DELTA, METADATA_INPUT, METADATA_PROGRAM, METADATA_CONTROLS)
    metadata_paths = [A.relative(repository, pin["path"]) for pin in metadata_pins]
    for file, pin in zip(metadata_paths[2:], metadata_pins[2:]):
        custody.read(file, pin, 1 << 20)
    successor = custody.read(metadata_paths[0], METADATA_SUCCESSOR, 1 << 20)
    delta = A.decode(custody.read(metadata_paths[1], METADATA_DELTA, 1 << 20))
    metadata_name = "heptatorch/_rankn.py"
    old = standalone[metadata_name]
    edit = delta["edit"]
    before, after = edit["before"].encode(), edit["after"].encode()
    A.need(delta["schema"] == "heptatorch.rankn-empty-metadata.complete-literal-delta.v1"
           and delta["target"] == metadata_name and type(edit["count"]) is int and edit["count"] == 1
           and A.same(delta["candidate"], METADATA_SUCCESSOR)
           and A.same(A.identity(old), delta["before"][metadata_name])
           and A.same(A.identity(successor), delta["after"][metadata_name])
           and old.count(before) == successor.count(after) == 1
           and old.replace(before, after) == successor and successor.replace(after, before) == old
           and raw14[metadata_name] == successor
           and type(controls.get("metadata_repair")) is dict and controls["metadata_repair"],
           "one fixed metadata successor, whole original literal forward/inverse and complete actual SOURCE evidence")
    metadata = controls["metadata_repair"]
    A.need(metadata["schema"] == "heptatorch.rankn-empty-metadata.source-controls.v1"
           and metadata["status"] == "PASS_COMPLETE_EMPTY_METADATA_SOURCE_ONLY"
           and A.same([metadata["original_and_candidate_controls_each"],
                       metadata["original"]["controls"], metadata["candidate"]["controls"],
                       metadata["exact_changed_observations"]], [214, 214, 214, 52])
           and type(metadata["original"]["cases"]) is list and len(metadata["original"]["cases"]) == 214
           and type(metadata["candidate"]["cases"]) is list and len(metadata["candidate"]["cases"]) == 214
           and type(metadata["changed_observations"]) is list and len(metadata["changed_observations"]) == 52
           and metadata["all5_mutations_rejected"] is True and len(metadata["rejected_mutations"]) == 5
           and metadata["actual_HIA"] is False and metadata["actual_Torch"] is False
           and metadata["native_numeric_qualification"] is False and metadata["full_PyTorch_qualification"] is False
           and A.same(metadata["complete_delta"], METADATA_DELTA)
           and A.same(metadata["complete_before14"], delta["before"])
           and A.same(metadata["complete_after14"], delta["after"])
           and A.same({name: A.identity(raw) for name, raw in raw14.items()}, delta["after"])
           and A.same(controls["complete_after14"], delta["after"])
           and A.same(metadata["complete_program"], METADATA_PROGRAM)
           and A.same(metadata["complete_controls_program"], METADATA_CONTROLS)
           and A.same(report["source_producer"], METADATA_PROGRAM)
           and A.same(report["source_input"], METADATA_INPUT)
           and metadata["original_hia_geometry"]["status"] == "PASS_COMPLETE_ORIGINAL_GEOMETRY_SOURCE_ONLY"
           and A.same(metadata["original_hia_geometry"]["contract"], delta["original_HIA_contract"])
           and metadata["original_hia_geometry"]["HIA_changed"] is False
           and metadata["original_hia_geometry"]["actual_HIA"] is False
           and controls["all1623_interface_observations_reexecuted_after_metadata_repair"] is True
           and type(controls["final_source_observation_total"]) is int
           and controls["final_source_observation_total"] == 1837,
           "entire fixed metadata214/52/5 evidence and all1837 actual final SOURCE observations")
    helpers = {
        "heptatorch/_tensor.py": [
            (None, "_literal"), (None, "_pack"),
            ("Tensor", "_binary"), ("Tensor", "_i64_binary"), ("Tensor", "metadata"),
            ("Tensor", "_metadata_native"), ("Tensor", "as_strided"), ("Tensor", "to_bytes"),
            ("Tensor", "release"), ("Tensor", "__add__"), ("Tensor", "__radd__"),
            ("Tensor", "__sub__"), ("Tensor", "__rsub__"), ("Tensor", "__mul__"), ("Tensor", "__rmul__"),
            ("Tensor", "add"), ("Tensor", "sub"), ("Tensor", "mul"),
            ("TensorSession", "_wrap"), ("TensorSession", "_handle"), ("TensorSession", "from_bytes"),
            ("TensorSession", "audit"), ("TensorSession", "close")],
        "heptatorch/_functional_binary.py": [
            (None, "_operands"), (None, "_alpha_binary"), (None, "_alpha_options"),
            (None, "_alpha_method"), (None, "add"), (None, "sub"), (None, "mul")],
    }
    checked = []
    for name, methods in helpers.items():
        for owner, method in methods:
            before = body_source(A, standalone[name], owner, method)
            after = body_source(A, raw14[name], owner, method)
            A.need(before == after, "entire scalar-used callable preserved in merged client")
            checked.append(dict(path=name, class_name=owner, name=method, whole_body=A.identity(after)))
    checked.append(dict(path=metadata_name, class_name=None, name="metadata",
                        whole_body=A.identity(body_source(A, successor, None, "metadata")),
                        complete_original_file=A.identity(old), complete_successor_file=A.identity(successor),
                        literal_delta=METADATA_DELTA, whole_literal_forward_and_inverse=True))
    return raw14, dict(path=str(path), **A.identity(raw)), report, checked, path, metadata_paths



def bind_reference(A, P, C, D, contract, value):
    originals = C.cases(D)
    A.need(value["schema"] == "heptatorch.i64-rankn-scalar.actual-torch-reference.v1"
           and value["status"] == "PASS_FIXED_TORCH_I64_SCALAR462_REFERENCE"
           and value["upstream_commit"] == value["source_semantics_commit"] == SOURCE_COMMIT
           and value["actual_oracle_build_commit"] == ORACLE_COMMIT and value["oracle_version"] == "2.15.0+cpu"
           and value["Torch_executed"] is True and value["native_HIA_executed"] is False
           and value["target_source_qualification"] is False and value["full_PyTorch_qualification"] is False
           and value["target_source_version_equivalence_independently_reproved"] is False
           and A.same(value["original_cases_source"], P.FIXED["divrem_cases"])
           and A.same(value["scalar_cases_source"], SCALAR_CASES)
           and A.same(value["reference_input"], REFERENCE_INPUT)
           and A.same(value["reference_program"], contract["programs"]["reference"])
           and A.same([value["original_cases"], value["original_actions"], value["selected_layouts"],
                       value["scalar_values"], value["selected_cases"], value["observed_actions"]],
                      [50, 183, 11, 7, 77, 462])
           and A.same(value["selected_actions"], [1, 2, 3])
           and A.same(value["directions"], list(C.DIRECTIONS)),
           "complete independent actual scalar reference identity and finite domain")
    rows = value["cases"]
    A.need(type(rows) is list and len(rows) == len(originals) == 77
           and type(value["complete_actual_child_evidence"]) is list
           and len(value["complete_actual_child_evidence"]) == 1,
           "all77 rows and one complete independently observed private child")
    for original, observed in zip(originals, rows):
        A.need(type(observed) is dict and set(observed) == {"input", "tensor", "scalar_hex", "results"}
               and A.same(observed["input"], original) and observed["scalar_hex"] == original["scalar_hex"],
               "entire original Tensor layout and exact signed scalar")
        P.metadata_contract(A, observed["tensor"])
        A.need(A.same(observed["tensor"], P.input_metadata(A, original["tensor"]))
               and type(observed["results"]) is list and len(observed["results"]) == 6,
               "complete actual Tensor operand and all six scalar observations")
        for result, route in zip(observed["results"], C.routes(original)):
            A.need(type(result) is dict and set(result) == {"action", "name", "direction", "status", "default"}
                   and type(result["action"]) is int and result["action"] == route["action"]
                   and result["name"] == route["name"] and result["direction"] == route["direction"]
                   and result["status"] == "success", "complete actual ordered scalar success")
            P.metadata_contract(A, result["default"])
    return {row["input"]["id"]: row for row in rows}


def load_inputs(A, custody, repository, client14, client_admission, reference_path, reference_pin):
    root, client14 = Path(repository).absolute(), Path(client14).absolute()
    own = Path(__file__).absolute()
    A.need(own == A.relative(root, PREFIX + "native_scalar_worker.py") and str(own) in custody.files,
           "caller whole-bound fixed scalar worker before import")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    P = load_parent(A, custody, root)
    modules, paths = {}, [own, A.relative(root, PARENT_WORKER["path"])]
    for role in ("source_controls", "owner_client", "observer", "divrem_cases", "wire"):
        pin = P.FIXED[role]
        path = A.relative(root, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path, "fixed_scalar_" + role)
        paths.append(path)
    path = A.relative(root, SCALAR_CASES["path"])
    C = A.load_module(custody.read(path, SCALAR_CASES, 1 << 20), path, "fixed_scalar_native_cases")
    A.need(A.same(C.ORIGINAL_CASES, P.FIXED["divrem_cases"]), "full original case source equality")
    modules["scalar_cases"] = C
    paths.append(path)
    I, standalone, source, source_paths = derive_client(A, custody, root)
    paths.extend(source_paths)
    raw14, admission_pin, admission, helpers, admission_path, metadata_paths = admit_client14(
        A, custody, root, client14, client_admission, standalone)
    paths.append(admission_path)
    paths.extend(metadata_paths)
    paths.extend(A.relative(client14, name) for name in raw14)
    contract_path = A.relative(root, REFERENCE_INPUT["path"])
    contract = A.decode(custody.read(contract_path, REFERENCE_INPUT, 1 << 20))
    A.need(contract["schema"] == "heptatorch.i64-rankn-scalar-client.reference-input.v1"
           and A.same(contract["scalar_cases"], SCALAR_CASES), "whole independent scalar reference contract")
    paths.append(contract_path)
    rp = Path(reference_path).absolute()
    raw = custody.read(rp, reference_pin, 32 << 20)
    references = bind_reference(A, P, C, modules["divrem_cases"], contract, A.decode(raw))
    paths.append(rp)
    return P, modules, raw14, references, dict(path=str(rp), **A.identity(raw)), source, paths, \
           dict(pin=admission_pin, report=admission, complete_scalar_helpers=helpers)


def complete_plan(A, C, D):
    rows = C.cases(D)
    routes = [route for row in rows for route in C.routes(row)]
    A.need(len(routes) == 462 and sum(row["opcode"] == 103 for row in routes) == 210
           and sum(row["opcode"] == 150 for row in routes) == 252
           and sum(row["direction"] == "scalar-tensor" for row in routes) == 231,
           "exact462 public scalar routes with both operand orientations")
    return rows, routes


def tensor_handle(value):
    return type(value) is int and 0 < value < (1 << 64) and value >> 32 > 0 \
           and (value >> 24 & 255) == 1 and value & 0xffffff > 0



def make_run(P):
    class ScalarRun(P.PublicRun):
        def operands(self, row):
            desc = row["tensor"]
            base = self.session.from_bytes(bytes.fromhex(desc["physical_hex"]),
                                            [desc["storage_elements"]], dtype=self.package.int64)
            tensor = base.as_strided(desc["shape"], desc["strides"], desc["offset"])
            self.A.need(tensor is not base and tensor._handle != base._handle,
                        "actual scalar input alias has an independent public handle")
            observed, memory = self.snapshot(tensor, row["id"] + "-input-tensor")
            base_observed, memory = self.snapshot(base, row["id"] + "-input-base")
            self.A.need(self.A.same(observed["metadata"], P.input_metadata(self.A, desc)),
                        "entire actual scalar input equals the fixed original Tensor layout")
            memory, whole = self.owner(row["id"] + "-input-complete")
            held = [base, tensor]
            witnesses = {str(value._handle): P.input_witness(memory, value._handle) for value in held}
            return tensor, held, dict(tensor=observed, base=base_observed,
                                      complete_owner=whole, input_witnesses=witnesses)

        def invoke(self, route, tensor, scalar):
            if route["direction"] == "scalar-tensor":
                self.A.need(route["method"] == "reflected", "fixed true reflected scalar operator")
                return OPERATOR_CALLS[route["name"]](scalar, tensor)
            mode, name = route["method"], route["name"]
            if mode == "function":
                return getattr(self.package, name)(tensor, scalar)
            if mode == "method":
                return getattr(tensor, name)(scalar)
            self.A.need(mode == "operator", "fixed scalar public operator")
            return OPERATOR_CALLS[name](tensor, scalar)

        def success(self, row, route, expected, tensor, before, *, recovery=False):
            C = self.modules["scalar_cases"]
            self.A.need(type(tensor._rankn) is bool and tensor._rankn == (route["opcode"] == 150),
                        "actual input uses the declared scalar protocol")
            scalar = C.scalar(row["scalar_hex"])
            started = self.session.native._attempted
            result = self.invoke(route, tensor, scalar)
            ended = self.session.native._completed
            self.A.need(isinstance(result, self.package.Tensor) and result._session is self.session
                        and type(result._rankn) is bool and result._rankn == tensor._rankn,
                        "actual public scalar result from the selected native protocol")
            try:
                label = row["id"] + "-" + route["name"] + "-" + route["direction"] + "-" + route["method"]
                if recovery:
                    label += "-recovery-" + route["after_control"]
                observed, memory = self.snapshot(result, label, output=True)
                self.unchanged(memory, before)
                self.A.need(memory.live_tensor_count() == len(before["input_witnesses"]) + 1,
                            "only complete held inputs and one output remain live after the atomic scalar frame")
                self.A.need(observed["handle"] not in {value["handle"] for key, value in before.items()
                                                       if key in ("tensor", "base")}
                            and observed["storage"] != before["tensor"]["storage"]
                            and observed["version_handle"] != before["tensor"]["version_handle"],
                            "actual scalar result has independent Tensor,Storage,Version")
                self.A.need(expected["status"] == "success"
                            and self.A.same(observed["metadata"], expected["default"]),
                            "all nine actual scalar result fields equal the independent fixed Torch observation")
                packet = C.packet(route["action"], row["scalar_hex"],
                                  route["direction"] == "scalar-tensor", tensor._rankn, tensor._handle)
                self.records.append(dict(route=route, kind="recovery" if recovery else "reference-success",
                                         status=0, frame_start=started, frame_end=ended,
                                         tensor_handle=tensor._handle, tensor_rankn=tensor._rankn,
                                         result_rankn=result._rankn, scalar_hex=row["scalar_hex"],
                                         expected_body_hex=packet.hex(), result=observed,
                                         expected_reference=expected,
                                         full_input_owned_regions_unchanged=True))
            finally:
                result.release()

        def malformed(self, row, kind, reference, tensor, before):
            C = self.modules["scalar_cases"]
            self.A.need(row["id"] == C.CONTROL_CASE and tensor._rankn is True,
                        "one fixed actual rank64 scalar rollback control domain")
            status = 7 if kind == "bad-arithmetic-version" else 1
            body = C.packet(1, row["scalar_hex"], False, True, tensor._handle, control=kind)
            old, owner_before = self.owner(row["id"] + "-" + kind + "-before")
            self.unchanged(old, before)
            started = self.session.native._attempted
            try:
                self.session.native.exchange(body)
            except self.package.NativeError as error:
                self.A.need(type(error) is self.package.NativeError and type(error.status) is int
                            and error.status == status, "actual original NativeError and exact malformed-frame status")
                error_record = dict(error_type=type(error).__name__, error_message=str(error), status=error.status)
            else:
                raise ValueError("actual malformed atomic scalar frame unexpectedly succeeded")
            ended = self.session.native._completed
            new, owner_after = self.owner(row["id"] + "-" + kind + "-after")
            self.A.need(old.raw == new.raw
                        and all(owner_before[key] == owner_after[key] for key in ("pointer", "length", "live")),
                        "whole actual malformed atomic frame Owner pointer/length/live/bytes rollback")
            self.unchanged(new, before)
            self.records.append(dict(kind="malformed-frame", control=kind, case_id=row["id"],
                                     status=status, frame_start=started, frame_end=ended,
                                     tensor_handle=tensor._handle, tensor_rankn=True, scalar_hex=row["scalar_hex"],
                                     expected_body_hex=body.hex(), error=error_record,
                                     owner_before=owner_before, owner_after=owner_after,
                                     whole_owner_rollback=True, expected_reference=None,
                                     public_scalar_numeric_error_claimed=False,
                                     full_input_owned_regions_unchanged=True))
            recovery = dict(C.routes(row)[0], method="operator", after_control=kind)
            self.success(row, recovery, reference["results"][0], tensor, before, recovery=True)
            self.A.need(self.records[-1]["frame_start"] == ended,
                        "same actual process immediately resumes through public scalar arithmetic")

        def case(self, reference):
            C = self.modules["scalar_cases"]
            row = reference["input"]
            tensor, held, before = self.operands(row)
            first = len(self.records)
            for route, expected in zip(C.routes(row), reference["results"]):
                self.success(row, route, expected, tensor, before)
            if row["id"] == C.CONTROL_CASE:
                for kind in C.CONTROL_KINDS:
                    self.malformed(row, kind, reference, tensor, before)
            memory, before_release = self.owner(row["id"] + "-before-release")
            self.unchanged(memory, before)
            released = []
            for value in reversed(held):
                released.append(value._handle)
                value.release()
            memory, after_release = self.owner(row["id"] + "-released")
            self.A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                        "all real scalar input/result/geometry owners released after the case")
            value = dict(input=row, actual_inputs=before, record_first=first, record_end=len(self.records),
                         before_release=before_release, after_release=after_release,
                         released_handles=released, all_public_and_geometry_owners_released=True)
            path = "cases/" + row["id"] + ".json"
            raw = self.A.encode(value)
            self.A.put(self.A.relative(self.output, path), raw)
            self.case_records.append(dict(path=path, **self.A.identity(raw)))
    return ScalarRun



def parse_application_request(A, P, C, body):
    A.need(type(body) is bytes and 32 <= len(body) <= 1 << 20, "complete bounded scalar application body")
    magic, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(length == len(body) and 0 < count <= 16383 and 32 + 64 * count <= len(body),
           "entire scalar application frame extent")
    commands = [list(struct.unpack_from("<8Q", body, 32 + 64 * n)) for n in range(count)]
    if any(command[0] in (103, 150) for command in commands):
        A.need(magic == b"HTORCH03" and reserved == 0 and count == 3 and len(body) == 296
               and [command[0] for command in commands] in ([97, 103, 41], [97, 150, 41]),
               "one complete literal/arithmetic/release atomic scalar frame")
        binary = commands[1]
        rankn = binary[0] == 150
        action = binary[2] if rankn else binary[1]
        left, right = (binary[3], binary[4]) if rankn else (binary[2], binary[3])
        if left == C.REFERENCE:
            handle, reverse = right, True
        else:
            A.need(right == C.REFERENCE, "one exact in-frame literal reference")
            handle, reverse = left, False
        A.need(tensor_handle(handle), "one actual Tensor handle paired with the scalar literal")
        scalar_hex = body[288:].hex()
        A.need(scalar_hex in C.SCALAR_WORDS, "one explicitly selected signed-I64 scalar word")
        control = None
        if rankn and binary[1] == 2:
            control = "bad-arithmetic-version"
        elif commands[2][1] == 0:
            control = "bad-final-release"
        expected = C.packet(action, scalar_hex, reverse, rankn, handle, control=control)
        A.need(expected == body, "all296 original packet bytes,descriptor,padding,payload and reference ordinals")
        return dict(commands=commands, profile="scalar-atomic" if control is None else control,
                    opcode=binary[0], action=action, tensor_handle=handle, reverse=reverse,
                    scalar_hex=scalar_hex, expected_status=0 if control is None else
                        (7 if control == "bad-arithmetic-version" else 1))
    A.need(not any(command[0] == 158 for command in commands), "no unrelated bitwise operation")
    A.need(P.parse_application_request(A, body) == commands, "original exact metadata/construction transport profile")
    return dict(commands=commands, profile="ordinary-or-physical", expected_status=0)



def verify_transport(A, P, C, raw_files, binary_pin, records, wire):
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
        parsed = parse_application_request(A, P, C, body)
        commands = parsed["commands"]
        count = len(commands)
        status, result = wire.parse(response["body"])
        A.need(status == parsed["expected_status"], "actual response agrees with the exact retained request profile")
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
        record = dict(frame=number, commands=commands, profile=parsed, status=status,
                      request=A.identity(request["raw"]), response=A.identity(response["raw"]),
                      rows=[dict(opcode=item["opcode"], value=item["value"],
                                 payload_hex=item["payload"].hex()) for item in result])
        decoded.append(record)
        if any(command[0] in (103, 150) for command in commands):
            A.need(count == 3 and len(body) == 296, "one complete three-record atomic scalar operation")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == 466, "all462 primary,2 malformed and2 recovery scalar frames")
    A.need([record["frame_end"] for record in records] == target_frames,
           "all actual operation frames exactly match the complete public call record order")
    previous_end = 0
    for record in records:
        start, end = record["frame_start"], record["frame_end"]
        A.need(type(start) is int and type(end) is int and previous_end <= start < end <= len(decoded),
               "each public call owns its actual completed frame interval")
        actual = decoded[end - 1]
        A.need(requests[end - 1]["body"].hex() == record["expected_body_hex"]
               and actual["status"] == record["status"], "entire actual scalar packet and exact native status")
        if record["status"] == 0:
            rows = actual["rows"]
            A.need(len(rows) == 3 and [row["opcode"] for row in rows] ==
                       [97, record["route"]["opcode"], 41]
                   and all(row["payload_hex"] == "" for row in rows)
                   and tensor_handle(rows[0]["value"]) and tensor_handle(rows[1]["value"])
                   and rows[0]["value"] != rows[1]["value"]
                   and rows[1]["value"] == record["result"]["handle"] and rows[2]["value"] == 1,
                   "all three actual responses bind literal,arithmetic output and successful in-frame release")
        else:
            A.need(record["kind"] == "malformed-frame" and actual["rows"] == []
                   and actual["profile"]["profile"] == record["control"],
                   "only declared real malformed atomic requests have no success rows")
        previous_end = end
    errors = [row for row in decoded if row["status"]]
    A.need(len(errors) == 2 and sum(row["status"] == 7 for row in errors) == 1
           and sum(row["status"] == 1 for row in errors) == 1
           and all(row["frame"] in target_frames for row in errors),
           "exact two actual malformed refusals and no hidden input/metadata errors")
    A.need(sum(decoded[n - 1]["commands"][1][0] == 103 for n in target_frames) == 210
           and sum(decoded[n - 1]["commands"][1][0] == 150 for n in target_frames) == 256,
           "exact210 old and256 successor scalar atomic frames including two controls and two recoveries")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), primary_public_operations=462,
                malformed_frame_controls=2, public_recoveries=2, total_atomic_frames=466,
                requested_atomic_records=1398, successful_actual_arithmetic_results=464,
                complete_transport_replayed=True, no_native_request_retries=True)



def source_facts(A, custody, paths, binary):
    names = sorted({str(Path(path).absolute()) for path in list(paths) + [binary]})
    A.need(all(name in custody.files for name in names), "all complete scalar worker inputs have custody")
    return {name: custody.files[name] for name in names}


def run_scalar_native(A, custody, repository, binary, expected_binary_pin,
                      client14, client_admission, reference_path, reference_pin, output):
    A.need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
           and sys.flags.no_site and sys.dont_write_bytecode
           and sys.platform == "linux" and os.uname().machine == "x86_64",
           "actual isolated Linux x86_64 CPython3.12 scalar native worker")
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh separate actual scalar output")
    for root in (repository, client14):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "actual scalar output separated from every source root")
    P, modules, raw14, references, reference_identity, source, paths, admission = load_inputs(
        A, custody, repository, client14, client_admission, reference_path, reference_pin)
    C = modules["scalar_cases"]
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01" and os.access(binary, os.X_OK), "whole selected native ELF64")
    binary_pin = A.identity(binary_raw)
    cases, plan = complete_plan(A, C, modules["divrem_cases"])
    output.mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", actual_HIA_execution=False,
                  Torch_executed=False, reference_Torch_executed=True,
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  target_source_version_equivalence_qualified=False, full_PyTorch_qualification=False,
                  binary=dict(path=str(binary), **binary_pin), source_input=SCALAR_INPUT,
                  parent_worker=PARENT_WORKER, scalar_case_source=SCALAR_CASES,
                  independent_reference_contract=REFERENCE_INPUT,
                  final_client14={name: A.identity(raw) for name, raw in raw14.items()},
                  complete_independent_SOURCE_derivation=source, complete_client_admission=admission,
                  reference_file=reference_identity, public_plan=plan,
                  numeric_qualification=False, complete=False,
                  public_scalar_numeric_refusal_claimed=False, protocol_controls_are_not_Torch_errors=True,
                  only_fixed_signed_I64_noAD_scalar_domain=True,
                  boolean_float_complex_out_inplace_qualified=False)
    active, failure = None, None
    try:
        with modules["source_controls"].import_client(raw14, client14, "hia_i64_scalar_actual_merged_client") as package:
            active = make_run(P)(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            for row in cases:
                active.case(references[row["id"]])
            A.need(len(active.records) == 466 and len(active.case_records) == 77,
                   "all462 primary public routes and2 real failures with2 public recoveries")
            A.need(active.session.audit() is True, "actual native complete object obligation audit")
            memory, final_owner = active.owner("final-scalar-owner-before-close")
            A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                   "all actual public and geometry owners released before process stop")
            A.need(len(active.owner_records) == 854, "all854 whole actual Owner captures")
            report["final_owner_before_close"] = final_owner
            active.session.close()
            A.need(active.session.closed, "actual scalar native process closed")
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records,
                          all77_cases_complete=True, public_reference_successes=462,
                          legacy_opcode103_primary=210, rankn_opcode150_primary=252,
                          malformed_frame_refusals=2, public_recoveries=2,
                          all_input_owned_regions_unchanged=True, all_public_handles_released=True,
                          all_geometry_holds_released=True, all2_failures_whole_owner_rollback=True,
                          original_NativeError_retained=True)
        custody.stable()
        report["selected_input_custody"] = source_facts(A, custody, paths, binary)
        report["artifacts"] = P.artifact_manifest(A, custody, output)
        raw_files = {pin["path"]: custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
                     for pin in report["artifacts"] if pin["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(A, P, C, raw_files, binary_pin, active.records, modules["wire"])
        report.update(status=STATUS, numeric_qualification=True, complete=True)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_RANKN_I64_SCALAR_NATIVE", error_type=type(error).__name__,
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
    return read_scalar_report(A, custody, repository, binary, expected_binary_pin,
                              client14, client_admission, reference_path, reference_pin, output)



def read_scalar_report(A, custody, repository, binary, expected_binary_pin,
                       client14, client_admission, reference_path, reference_pin, output):
    """Complete stopped-process replay; no process/network/Torch/native rerun."""
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    P, modules, raw14, references, reference_identity, source, paths, admission = load_inputs(
        A, custody, repository, client14, client_admission, reference_path, reference_pin)
    C = modules["scalar_cases"]
    raw_report = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["target_source_version_equivalence_qualified"] is False
           and report["full_PyTorch_qualification"] is False
           and report["public_scalar_numeric_refusal_claimed"] is False
           and report["protocol_controls_are_not_Torch_errors"] is True
           and report["only_fixed_signed_I64_noAD_scalar_domain"] is True
           and report["boolean_float_complex_out_inplace_qualified"] is False,
           "complete native scalar success with exact reference and protocol-control boundaries")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["source_input"], SCALAR_INPUT)
           and A.same(report["parent_worker"], PARENT_WORKER)
           and A.same(report["scalar_case_source"], SCALAR_CASES)
           and A.same(report["independent_reference_contract"], REFERENCE_INPUT)
           and A.same(report["reference_file"], reference_identity)
           and A.same(report["complete_independent_SOURCE_derivation"], source)
           and A.same(report["complete_client_admission"], admission)
           and A.same(report["final_client14"], {name: A.identity(raw) for name, raw in raw14.items()}),
           "all complete original standalone/merged client,reference and source identities")
    binary_raw = custody.read(binary, expected_binary_pin, 16 << 20)
    binary_pin = A.identity(binary_raw)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01"
           and A.same(report["binary"], dict(path=str(binary), **binary_pin)),
           "entire actual native executable equals the caller's same-job two-cold selection")
    selected = source_facts(A, custody, paths, binary)
    A.need(A.same(report["selected_input_custody"], selected),
           "complete original selected source inputs and nine physical fields unchanged")
    cases, plan = complete_plan(A, C, modules["divrem_cases"])
    A.need(A.same(report["public_plan"], plan), "all462 original declared public scalar routes")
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
    A.need(type(report["owners"]) is list and len(report["owners"]) == 854
           and len({item["label"] for item in report["owners"]}) == 854,
           "exact854 unique complete original Owner observations")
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
    A.need(type(report["records"]) is list and len(report["records"]) == 466
           and type(report["cases"]) is list and len(report["cases"]) == 77
           and report["all77_cases_complete"] is True
           and A.same([report["public_reference_successes"], report["legacy_opcode103_primary"],
                       report["rankn_opcode150_primary"], report["malformed_frame_refusals"],
                       report["public_recoveries"]], [462, 210, 252, 2, 2]),
           "complete exact primary/control/recovery populations")
    transport = verify_transport(A, P, C, raw_files, binary_pin, report["records"], modules["wire"])
    A.need(A.same(transport, report["transport_replay"]), "entire original scalar transport replay reproduced")
    expected_paths = {"transport/requests.frames.bin", "transport/responses.frames.bin",
                      "transport/frames.jsonl", "transport/transport.json", "transport/stderr.bin",
                      "transport/stdout-after-responses.bin"}
    expected_paths.update("cases/" + row["id"] + ".json" for row in cases)
    A.need(set(raw_files) == expected_paths, "exact complete77 case and6 native transport artifact inventory")

    def snapshot(value, *, output_value=False):
        A.need(type(value) is dict and set(value) == {"metadata", "handle", "storage", "version_handle",
                                                     "incarnation", "owner", "witness"}
               and tensor_handle(value["handle"]), "complete retained typed Tensor snapshot")
        memory = owner(value["owner"])
        decoded = (memory.tensor(value["handle"]) if output_value
                   else P.input_from_owner(A, memory, value["handle"]))
        metadata = {key: decoded[key] for key in P.META_KEYS}
        A.need(A.same(metadata, value["metadata"])
               and A.same(P.input_witness(memory, value["handle"]), value["witness"]),
               "entire original logical/physical Tensor fields and owned-region witness")
        node = memory.node(memory.row(1, value["handle"])[6])
        A.need(A.same([value["storage"], value["version_handle"], value["incarnation"]],
                      [node[27], node[28], node[40]]), "complete retained Tensor/Storage/Version identities")
        return memory

    def unchanged(memory, before):
        for handle, witness in before["input_witnesses"].items():
            A.need(type(handle) is str and str(int(handle)) == handle and tensor_handle(int(handle))
                   and A.same(P.input_witness(memory, int(handle)), witness),
                   "every complete held base/alias input-owned region unchanged")

    temporary_releases = []
    def successful(row, record, route, expected, before, *, recovery=False):
        rankn = route["opcode"] == 150
        A.need(A.same(record["route"], route)
               and record["kind"] == ("recovery" if recovery else "reference-success")
               and type(record["status"]) is int and record["status"] == 0
               and A.same(record["tensor_handle"], before["tensor"]["handle"])
               and A.same([record["tensor_rankn"], record["result_rankn"]], [rankn, rankn])
               and record["scalar_hex"] == row["scalar_hex"]
               and record["expected_body_hex"] == C.packet(route["action"], row["scalar_hex"],
                   route["direction"] == "scalar-tensor", rankn, before["tensor"]["handle"]).hex()
               and record["full_input_owned_regions_unchanged"] is True,
               "complete actual scalar route,word,orientation,protocol flag and296-byte atomic packet")
        label = row["id"] + "-" + route["name"] + "-" + route["direction"] + "-" + route["method"]
        if recovery:
            label += "-recovery-" + route["after_control"]
        value = record["result"]
        A.need(value["owner"]["label"] == label, "actual scalar operation-specific original Owner observation")
        memory = snapshot(value, output_value=True)
        unchanged(memory, before)
        A.need(value["handle"] not in {before["tensor"]["handle"], before["base"]["handle"]}
               and value["storage"] != before["tensor"]["storage"]
               and value["version_handle"] != before["tensor"]["version_handle"]
               and memory.live_tensor_count() == len(before["input_witnesses"]) + 1,
               "only the two held inputs and independent scalar output remain live")
        A.need(A.same(record["expected_reference"], expected)
               and A.same(value["metadata"], expected["default"]), "all complete scalar output fields equal fixed Torch")
        frame = transport["full_frames"][record["frame_end"] - 1]
        temp = frame["rows"][0]["value"]
        A.need(tensor_handle(temp) and temp not in
               {before["tensor"]["handle"], before["base"]["handle"], value["handle"]},
               "actual temporary literal has an independent response handle")
        slot = temp & 0xffffff
        A.need(0 < slot <= memory.slots, "temporary Tensor slot lies in the entire actual Owner")
        at = modules["observer"].BASE + 128 + (slot - 1) * 64
        retired = [memory.q(at + 8 * index) for index in range(8)]
        A.need(retired[0] != temp >> 32 or retired[1] != 1,
               "exact temporary literal handle is no longer live in the same retained post-frame Owner")
        temporary_releases.append(dict(frame=record["frame_end"], temporary_handle=temp,
                                        complete_public_slot=retired, output_handle=value["handle"],
                                        original_owner=value["owner"], exact_temporary_handle_not_live=True))



    case_results, operation_index = [], 0
    for row, pin in zip(cases, report["cases"]):
        name = row["id"]
        A.need(pin["path"] == "cases/" + name + ".json"
               and pin["path"] in artifact_pins and A.same(pin, artifact_pins[pin["path"]]),
               "complete original ordered scalar case artifact")
        case = A.decode(raw_files[pin["path"]])
        reference = references[name]
        A.need(A.same(case["input"], row)
               and type(case["record_first"]) is int and case["record_first"] == operation_index,
               "entire actual scalar input and exact record start")
        before = case["actual_inputs"]
        A.need(type(before) is dict and set(before) ==
               {"tensor", "base", "complete_owner", "input_witnesses"},
               "entire original scalar Tensor/base/whole-Owner evidence")
        for side in ("tensor", "base"):
            A.need(before[side]["owner"]["label"] == name + "-input-" + side,
                   "original ordered scalar input Owner observation")
            snapshot(before[side])
        base_desc = dict(row["tensor"], shape=[row["tensor"]["storage_elements"]],
                         strides=[1], offset=0)
        A.need(A.same(before["tensor"]["metadata"], reference["tensor"])
               and A.same(before["base"]["metadata"], P.input_metadata(A, base_desc)),
               "complete actual original Tensor and contiguous physical base")
        A.need(before["complete_owner"]["label"] == name + "-input-complete",
               "original complete held-input Owner label")
        baseline = owner(before["complete_owner"])
        A.need(type(before["input_witnesses"]) is dict
               and set(before["input_witnesses"]) ==
                   {str(before["tensor"]["handle"]), str(before["base"]["handle"])},
               "exact two complete held-input identities")
        unchanged(baseline, before)
        A.need(before["tensor"]["handle"] != before["base"]["handle"]
               and before["tensor"]["storage"] == before["base"]["storage"]
               and before["tensor"]["version_handle"] == before["base"]["version_handle"]
               and baseline.live_tensor_count() == 2
               and A.same(case["released_handles"],
                          [before["tensor"]["handle"], before["base"]["handle"]]),
               "actual two aliases share Storage/Version and are released in reverse creation order")
        for route, expected in zip(C.routes(row), reference["results"]):
            record = report["records"][operation_index]
            operation_index += 1
            successful(row, record, route, expected, before)
        if name == C.CONTROL_CASE:
            for kind in C.CONTROL_KINDS:
                record = report["records"][operation_index]
                operation_index += 1
                status = 7 if kind == "bad-arithmetic-version" else 1
                A.need(record["kind"] == "malformed-frame" and record["control"] == kind
                       and record["case_id"] == name and type(record["status"]) is int
                       and record["status"] == status
                       and A.same(record["tensor_handle"], before["tensor"]["handle"])
                       and record["tensor_rankn"] is True and record["scalar_hex"] == row["scalar_hex"]
                       and record["expected_body_hex"] ==
                           C.packet(1, row["scalar_hex"], False, True,
                                    before["tensor"]["handle"], control=kind).hex()
                       and record["expected_reference"] is None
                       and record["public_scalar_numeric_error_claimed"] is False
                       and record["whole_owner_rollback"] is True
                       and record["full_input_owned_regions_unchanged"] is True,
                       "exact declared real malformed atomic scalar frame and independent error authority")
                error = record["error"]
                A.need(type(error) is dict and set(error) == {"error_type", "error_message", "status"}
                       and error["error_type"] == "NativeError" and type(error["status"]) is int
                       and error["status"] == status and type(error["error_message"]) is str
                       and error["error_message"], "actual original NativeError and complete original message")
                old_evidence, new_evidence = record["owner_before"], record["owner_after"]
                A.need(old_evidence["label"] == name + "-" + kind + "-before"
                       and new_evidence["label"] == name + "-" + kind + "-after",
                       "actual malformed atomic frame before/after complete Owner observations")
                old, new = owner(old_evidence), owner(new_evidence)
                A.need(old.raw == new.raw
                       and A.same([old_evidence[key] for key in ("pointer", "length", "live")],
                                  [new_evidence[key] for key in ("pointer", "length", "live")]),
                       "whole original Owner pointer/length/live/raw bytes rolled back")
                unchanged(old, before)
                unchanged(new, before)
                recovery = report["records"][operation_index]
                operation_index += 1
                route = dict(C.routes(row)[0], method="operator", after_control=kind)
                A.need(recovery["frame_start"] == record["frame_end"],
                       "same original process immediately recovers after the malformed frame")
                successful(row, recovery, route, reference["results"][0], before, recovery=True)
        A.need(type(case["record_end"]) is int and case["record_end"] == operation_index
               and case["all_public_and_geometry_owners_released"] is True
               and case["before_release"]["label"] == name + "-before-release"
               and case["after_release"]["label"] == name + "-released",
               "complete actual scalar case interval and original release observations")
        unchanged(owner(case["before_release"]), before)
        released = owner(case["after_release"])
        A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
               "all actual public Tensor and geometry owners released after each scalar case")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == 466 and len(temporary_releases) == 464,
           "every original scalar success/refusal/recovery and temporary release consumed")
    final = report["final_owner_before_close"]
    A.need(final["label"] == "final-scalar-owner-before-close",
           "original complete final native scalar Owner observation")
    final_owner = owner(final)
    A.need(final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {}
           and used_evidence == evidence_set,
           "all854 complete original Owner captures consumed and final Owner released")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True
           and report["all2_failures_whole_owner_rollback"] is True
           and report["original_NativeError_retained"] is True,
           "all declared original ownership and refusal predicates fully replayed")
    custody.stable()
    return dict(schema="heptatorch.i64-rankn-scalar-client.complete-native-readback.v1",
                status="PASS_COMPLETE_RANKN_I64_SCALAR_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                temporary_literal_releases=temporary_releases,
                all462_fixed_reference_public_successes_replayed=True,
                all210_legacy_and252_rankn_primary_routes_replayed=True,
                all2_actual_protocol_failures_and2_public_recoveries_replayed=True,
                all464_successful_literal_releases_replayed=True,
                all854_original_Owner_bytes_read=True, stopped_process_only=True,
                new_native_execution=False, Torch_executed=False,
                public_scalar_numeric_refusal_claimed=False, protocol_controls_are_not_Torch_errors=True,
                full_PyTorch_qualification=False, target_source_version_equivalence_qualified=False)


def source_identity_boundary_controls(A, repository):
    """Run both complete derivations and the strict finite serialization refusals."""
    root = Path(repository).absolute()
    custody = A.Custody()
    path = A.relative(root, ORIGINAL_NATIVE_WORKER["path"])
    original = A.load_module(custody.read(path, ORIGINAL_NATIVE_WORKER, 1 << 20),
                             path, "original_complete_native_source_boundary")
    original_input, original14, original_source, original_paths = original.derive_client(
        A, custody, root)
    current_input, current14, current_source, current_paths = derive_client(A, custody, root)
    original_bytes = A.encode(original_source)
    saved = A.decode(original_bytes)
    A.need(A.same(original_input, current_input) and original14 == current14
           and original_paths == current_paths
           and A.same(saved, current_source)
           and A.same(serialized_source_derivation(A, original_source), current_source)
           and A.encode(current_source) == original_bytes,
           "both complete actual SOURCE derivations retain every field and all serialized bytes")
    controls = [dict(control="whole-original-and-successor-source-serialized-equality",
                     kind="positive", expected_rejection=False)]
    row = original_source["changed_callable"]
    wrong_outer = dict(original_source, changed_callable=tuple(row))
    already_json = dict(original_source, changed_callable=row[:3] + [[]])
    decorated = dict(original_source, changed_callable=row[:3] + [("source-only-decorator",)])
    wrong_name = dict(original_source, changed_callable=[row[0], row[1], "_other", ()])
    other_tuple = dict(original_source, undeclared_tuple_boundary=())
    nonstring_key = dict(original_source, undeclared_key_boundary={1: "not-a-string-key"})
    for label, mutant in (
        ("outer-callable-tuple-refused", wrong_outer),
        ("already-json-decorator-list-refused-at-original-boundary", already_json),
        ("nonempty-decorator-tuple-refused", decorated),
        ("different-complete-callable-name-refused", wrong_name),
        ("tuple-outside-the-one-fixed-slot-refused", other_tuple),
        ("json-key-coercion-outside-the-fixed-slot-refused", nonstring_key),
    ):
        try:
            serialized_source_derivation(A, mutant)
        except ValueError as error:
            A.need(str(error), "actual SOURCE boundary refusal")
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                 error_type=type(error).__name__, error_message=str(error),
                                 rejection_stage="serialized_source_derivation"))
        else:
            raise ValueError("SOURCE JSON boundary mutant escaped: " + label)
    flag = "actual_HIA_execution" if "actual_HIA_execution" in saved else "actual_HIA"
    A.need(saved[flag] is False
           and type(saved["legacy_eight_routes"]["all_controls"]) is int
           and saved["legacy_eight_routes"]["all_controls"] == 396,
           "whole original SOURCE typed authority and population fields")
    dropped = A.decode(A.encode(saved))
    del dropped["status"]
    changed = A.decode(A.encode(saved))
    changed["changed_callable"][2] = "_other"
    wrong_bool = A.decode(A.encode(saved))
    wrong_bool[flag] = 0
    wrong_count = A.decode(A.encode(saved))
    wrong_count["legacy_eight_routes"]["all_controls"] = 396.0
    for label, mutant in (
        ("complete-saved-field-removal-refused", dropped),
        ("complete-saved-callable-value-change-refused", changed),
        ("saved-bool-to-int-coercion-refused", wrong_bool),
        ("saved-int-to-float-coercion-refused", wrong_count),
    ):
        try:
            A.need(A.same(mutant, current_source),
                   "entire saved SOURCE derivation and all exact JSON types")
        except ValueError as error:
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                 error_type=type(error).__name__, error_message=str(error),
                                 rejection_stage="unchanged_strict_complete_source_identity"))
        else:
            raise ValueError("complete SOURCE identity mutant escaped: " + label)
    A.need(A.encode(original_source) == original_bytes
           and A.same(saved, current_source)
           and len(controls) == 11 and len({row["control"] for row in controls}) == 11
           and sum(row["expected_rejection"] for row in controls) == 10,
           "all exact finite boundaries and no mutation of either original complete result")
    custody.stable()
    return dict(schema="heptatorch.i64-native-source-json-boundary.controls.v1",
                status="PASS_COMPLETE_SOURCE_JSON_BOUNDARY_ONLY",
                controls=controls, total=11, positive=1, negative=10,
                original_native_worker=ORIGINAL_NATIVE_WORKER,
                complete_original_source_input=current_input,
                complete_derived_client14={name: A.identity(raw) for name, raw in current14.items()},
                complete_source=current_source, complete_serialized_source=A.identity(original_bytes),
                complete_original_and_successor_source_values_equal_after_declared_serialization=True,
                complete_original_serialized_bytes_unchanged=True,
                original_boundary_types=["str", "str", "str", "tuple"],
                saved_boundary_types=["str", "str", "str", "list"],
                only_fixed_empty_tuple_normalized=True,
                all_input_custody=A.decode(A.encode(custody.files)),
                actual_original_source_controls_executed=True,
                synthetic_boundary_mutations_only=True,
                actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def source_controls(A, reader, repository):
    """Pure original encoder and exact scalar-frame parser; no native execution."""
    A.need(reader.parse_application_request is parse_application_request
           and reader.complete_plan is complete_plan, "fixed scalar parser/plan module")
    root = Path(repository).absolute()
    A.need(Path(__file__).absolute() == A.relative(root, PREFIX + "native_scalar_worker.py"),
           "SOURCE caller supplies the exact repository root and fixed complete worker")
    custody = A.Custody()
    P = load_parent(A, custody, root)
    dp = P.FIXED["divrem_cases"]
    path = A.relative(root, dp["path"])
    D = A.load_module(custody.read(path, dp, 1 << 20), path, "scalar_SOURCE_original_cases")
    path = A.relative(root, SCALAR_CASES["path"])
    C = A.load_module(custody.read(path, SCALAR_CASES, 1 << 20), path, "scalar_SOURCE_selected_cases")
    rows, plan = complete_plan(A, C, D)
    ep = P.ORIGINAL_ENCODER
    path = A.relative(root, ep["path"])
    raw = custody.read(path, ep, 1 << 20)
    name = "hia_i64_scalar_original_encoder_SOURCE"
    A.need(name not in sys.modules, "fresh complete original encoder SOURCE import")
    encoder = types.ModuleType(name)
    encoder.__file__ = str(path)
    sys.modules[name] = encoder
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), encoder.__dict__)
        handle = (1 << 32) | (1 << 24) | 1
        controls = []
        def encoded(action, word, reverse, rankn, control=None):
            left, right = (C.REFERENCE, handle) if reverse else (handle, C.REFERENCE)
            arithmetic = ([150, 1, action, left, right] if rankn else
                          [103, action, left, right])
            release = [41, C.REFERENCE]
            if control == "bad-arithmetic-version":
                arithmetic[1] = 2
            elif control == "bad-final-release":
                release[1] = 0
            descriptor = struct.pack("<8Q", 0, 0, 0, 0, 0, 0, 288, 8)
            literal = (97, 2, encoder.Payload(descriptor + bytes.fromhex(word)))
            return encoder.encode_packet([literal, arithmetic, release])
        for row in rows:
            for route in C.routes(row):
                reverse, rankn = route["direction"] == "scalar-tensor", route["opcode"] == 150
                body = encoded(route["action"], row["scalar_hex"], reverse, rankn)
                A.need(body == C.packet(route["action"], row["scalar_hex"], reverse, rankn, handle),
                       "real original encoder matches all296 prescribed scalar packet bytes")
                parsed = parse_application_request(A, P, C, body)
                A.need(parsed["profile"] == "scalar-atomic" and parsed["expected_status"] == 0
                       and parsed["opcode"] == route["opcode"] and parsed["action"] == route["action"]
                       and parsed["reverse"] is reverse and parsed["scalar_hex"] == row["scalar_hex"],
                       "complete real-encoder scalar request profile")
                controls.append(dict(control=row["id"] + "-" + route["name"] + "-" + route["direction"],
                                     kind="positive", expected_rejection=False, route=route,
                                     original_encoder_frame=A.identity(body), parsed=parsed))
        for kind in C.CONTROL_KINDS:
            body = encoded(1, C.SCALAR_WORDS[-1], False, True, kind)
            A.need(body == C.packet(1, C.SCALAR_WORDS[-1], False, True, handle, control=kind),
                   "entire original encoder malformed scalar control packet")
            parsed = parse_application_request(A, P, C, body)
            A.need(parsed["profile"] == kind and parsed["expected_status"] ==
                   (7 if kind == "bad-arithmetic-version" else 1),
                   "parser recognizes only the declared malformed profile; no native result is claimed")
            controls.append(dict(control="declared-" + kind, kind="positive", expected_rejection=False,
                                 original_encoder_frame=A.identity(body), parsed=parsed,
                                 actual_native_refusal_observed=False))
        inspection = encoder.encode_packet([(96, handle, 6)])
        parsed = parse_application_request(A, P, C, inspection)
        A.need(parsed["commands"] == [[96, handle, 6, 0, 0, 0, 0, 0]]
               and parsed["profile"] == "ordinary-or-physical" and parsed["expected_status"] == 0,
               "exact original HTINSP01 physical metadata query6 remains accepted")
        controls.append(dict(control="original-physical-inspection-query6", kind="positive",
                             expected_rejection=False, original_encoder_frame=A.identity(inspection),
                             parsed=parsed))
        body = encoded(1, C.SCALAR_WORDS[-1], False, True)
        def word(packet, offset, value):
            return packet[:offset] + struct.pack("<Q", value) + packet[offset + 8:]
        mutants = [
            ("wrong-frame-magic", b"HTORCH02" + body[8:]),
            ("wrong-command-count", word(body, 8, 2)),
            ("wrong-declared-length", word(body, 16, 295)),
            ("reserved-field-one", word(body, 24, 1)),
            ("truncated-scalar-payload", body[:-1]),
            ("wrong-literal-dtype", word(body, 40, 1)),
            ("wrong-literal-descriptor-offset", word(body, 48, 225)),
            ("nonzero-scalar-rank", word(body, 224, 1)),
            ("tracked-scalar-literal", word(body, 232, 1)),
            ("wrong-scalar-data-offset", word(body, 272, 287)),
            ("wrong-scalar-payload-length", word(body, 280, 7)),
            ("unknown-arithmetic-action", word(body, 112, 0)),
            ("unknown-arithmetic-version", word(body, 104, 3)),
            ("wrong-literal-reference-ordinal", word(body, 128, C.REFERENCE + 1)),
            ("wrong-release-reference-ordinal", word(body, 168, C.REFERENCE + 1)),
            ("two-undeclared-errors", word(word(body, 104, 2), 168, 0)),
            ("nonzero-arithmetic-padding", word(body, 152, 1)),
            ("storage-instead-of-tensor-handle", word(body, 120, (1 << 32) | (2 << 24) | 1)),
        ]
        for label, mutant in mutants:
            try:
                parse_application_request(A, P, C, mutant)
            except ValueError as error:
                A.need(str(error), "actual exact scalar SOURCE parser rejection")
                controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                     error_type=type(error).__name__, error_message=str(error),
                                     mutated_complete_frame=A.identity(mutant)))
            else:
                raise ValueError("scalar atomic-profile SOURCE mutant escaped: " + label)
    finally:
        del sys.modules[name]
    A.need(len(controls) == 483 and len({row["control"] for row in controls}) == 483
           and sum(row["kind"] == "positive" for row in controls) == 465
           and sum(row["kind"] == "negative" for row in controls) == 18,
           "exact483 pure original encoder/parser SOURCE controls")
    custody.stable()
    boundary = source_identity_boundary_controls(A, root)
    return dict(schema="heptatorch.i64-rankn-scalar-client.native-source-controls.v1",
                source_identity_boundary_total=11, complete_source_identity_boundary=boundary,
                status="PASS_RANKN_SCALAR_NATIVE_SOURCE_CONTROLS", controls=controls,
                total=483, positive=465, negative=18, primary_scalar_profiles=462,
                declared_malformed_profiles_recognized=2, unchanged_physical_inspection_profiles=1,
                exact_public_plan=plan, original_encoder_source=ep, original_case_source=dp,
                scalar_case_source=SCALAR_CASES, actual_original_encoder_executed=True,
                synthetic_SOURCE_only=True, actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False, qualification=False,
                full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Import through the pinned scalar same-job native bridge and explicit client admission.")
