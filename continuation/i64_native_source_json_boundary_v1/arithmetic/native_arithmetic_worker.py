"""Actual arithmetic33 over the complete same-job expanded client14 admission."""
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

PREFIX = "continuation/i64_native_source_json_boundary_v1/arithmetic/"
ORIGINAL_NATIVE_WORKER = {
    "path": "continuation/private_reference_cache_v1/arithmetic/native_arithmetic_worker.py",
    "blob_sha": "361e6dd6dcb11f8f212e89b78275edc574af7a8a",
    "bytes": 54668,
    "sha256": "b7b6fce93a78203cff1b7cb73383ec39a40b67b65bd99fc61fe2b4996510534b"
}
PARENT_WORKER = {
    "path": "continuation/client14_canonical_import_v1/native_public_worker.py",
    "blob_sha": "6c2d4f24b60ec1f19cfdf22ee2f6a9cd33466284",
    "bytes": 60975,
    "sha256": "2548d5bc8ea7dd83b7b9df464a35cf4c045ae29d78d7dec01c7eada3b3ab421c"
}
RANKN_INPUT = {
    "path": "continuation/i64_rankn_arithmetic_import_v1/input.json",
    "blob_sha": "55f5dd533a2a13118a048fe567063216f538725d",
    "bytes": 6840,
    "sha256": "c94b35cf0816a46ef15678b9df748855a5da90f65a372c0d2364c4789188cbac"
}
ARITHMETIC_SELECTION = {
    "path": "continuation/i64_rankn_arithmetic_client_v1/arithmetic-selection.json",
    "blob_sha": "b7a3d13a8e27e7c88ddc44f6388cdae602a1eae0",
    "bytes": 2767,
    "sha256": "16f92e05ea3bcb3368317b94a48cb3093eb71d28135d12ca5a33fb1f8d59dfe8"
}
ARITHMETIC_REFERENCE_INPUT = {
    "path": "continuation/private_reference_cache_v1/arithmetic/arithmetic-reference-input.json",
    "blob_sha": "a7ac30c436bc2ab8ebd540afdb3ec4886ddcc034",
    "bytes": 6357,
    "sha256": "c3e867627165485d85dc2bbbec907a52b0d2bd85548b97f946d7dc8aca6b89b5"
}
SCALAR_ADMISSION_WORKER = {
    "path": "continuation/i64_native_source_json_boundary_v1/scalar/native_scalar_worker.py",
    "blob_sha": "06aec43329a5624786217a1516a492443650d16f",
    "bytes": 81810,
    "sha256": "f13c6491de203f538cd05114075587faa60a2d377a6cbfbd6509a23b7e088378"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
PLAN = (
    ("rank-00-dense", "function", 103),
    ("rank-01-dense", "method", 103),
    ("rank-02-dense", "operator", 103),
    ("rank-04-dense", "reflected", 103),
    ("rank-05-dense", "function", 150),
    ("rank-16-dense", "method", 150),
    ("rank-32-dense", "operator", 150),
    ("rank-64-dense", "reflected", 150),
    ("same-handle-rank-01", "function", 103),
    ("same-handle-rank-05", "method", 150),
    ("same-handle-rank-64", "operator", 150),
)
ACTIONS = {1: "add", 2: "sub", 3: "mul"}
OPERATOR_CALLS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}
SCHEMA = "heptatorch.i64-expanded-arithmetic-client.actual-native.v1"
STATUS = "PASS_COMPLETE_EXPANDED_I64_ARITHMETIC_NATIVE_FIXED_REFERENCE"


def load_parent(A, custody, root):
    path = A.relative(root, PARENT_WORKER["path"])
    return A.load_module(custody.read(path, PARENT_WORKER, 1 << 20), path,
                         "fixed_rankn_arithmetic_public_parent")


def whole_client(A, custody, directory, pins):
    A.need(A.inventory(directory) == sorted(pins), "exact complete candidate fourteen-file inventory")
    raw = {name: custody.read(A.relative(directory, name), pin, 1 << 20) for name, pin in pins.items()}
    A.need(A.inventory(directory) == sorted(raw), "complete candidate inventory stable after read")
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
    path = A.relative(root, RANKN_INPUT["path"])
    I = A.decode(custody.read(path, RANKN_INPUT, 1 << 20))
    A.need(I["schema"] == "heptatorch.i64-rankn-arithmetic-client.input.v1"
           and type(I["source_files"]) is dict and len(I["source_files"]) == 14,
           "fixed entire rank-N arithmetic source input")
    paths = [path]
    for role in ("common", "program", "parent_controls", "controls", "delta", "candidate_tensor"):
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
    module = A.load_module(custody.read(path, pin, 1 << 20), path,
                          "fixed_rankn_arithmetic_current_derivation")
    after14, source = module.derive_rankn_client(A, custody, root, I, before14)
    A.need(source["actual_HIA_execution"] is False and source["actual_Torch"] is False
           and source["native_qualification"] is False,
           "client derivation SOURCE cannot grant numeric authority")
    return I, after14, serialized_source_derivation(A, source), paths


def prepare_client14(A, custody, repository, destination):
    """Derive and materialize only the separately pinned successor client."""
    root, destination = Path(repository).absolute(), Path(destination).absolute()
    A.no_links(destination.parent)
    A.need(destination.parent.is_dir() and not destination.exists()
           and not destination.is_symlink()
           and root != destination and root not in destination.parents and destination not in root.parents,
           "fresh separate successor client directory")
    I, raw14, source, paths = derive_client(A, custody, root)
    destination.mkdir(mode=0o700)
    for name, raw in raw14.items():
        A.put(A.relative(destination, name), raw)
    pins = {name: A.identity(raw) for name, raw in raw14.items()}
    A.need(whole_client(A, custody, destination, pins) == raw14,
           "all fourteen derived successor client files written and wholly reread")
    custody.stable()
    return dict(schema="heptatorch.i64-rankn-arithmetic-client.prepared-native-client.v1",
                status="PASS_COMPLETE_SEPARATE_RANKN_ARITHMETIC_CLIENT",
                directory=str(destination), input=RANKN_INPUT, complete_client14=pins,
                complete_SOURCE_derivation=source, actual_native_executed=False,
                actual_Torch_executed=False, numeric_qualification=False)


def bind_arithmetic_reference(A, P, C, contract, value):
    originals = C.cases()
    A.need(len(originals) == 50 and sum(len(row["actions"]) for row in originals) == 183
           and len({row["id"] for row in originals}) == 50, "complete fixed50-row/183-action source")
    A.need(value["schema"] == "heptatorch.i64-rankn-arithmetic.actual-torch-reference.v1"
           and value["status"] == "PASS_FIXED_TORCH_I64_ARITHMETIC33_REFERENCE"
           and value["upstream_commit"] == value["source_semantics_commit"] == SOURCE_COMMIT
           and value["actual_oracle_build_commit"] == ORACLE_COMMIT
           and value["oracle_version"] == "2.15.0+cpu"
           and value["Torch_executed"] is True and value["native_HIA_executed"] is False
           and value["target_source_version_equivalence_independently_reproved"] is False
           and value["target_source_qualification"] is False and value["full_PyTorch_qualification"] is False
           and A.same(value["cases_source"], P.FIXED["divrem_cases"])
           and A.same(value["source_selection"], ARITHMETIC_SELECTION)
           and A.same(value["reference_input"], ARITHMETIC_REFERENCE_INPUT)
           and A.same(value["reference_program"], contract["programs"]["reference"])
           and A.same([value["original_cases"], value["original_actions"],
                       value["selected_cases"], value["observed_actions"]], [50, 183, 11, 33])
           and A.same(value["selected_actions"], [1, 2, 3]),
           "fixed independent actual33 reference contract without importing division boundary outcomes")
    rows = {row["id"]: row for row in originals}
    observed = value["cases"]
    A.need(type(observed) is list and len(observed) == 11
           and [row["input"]["id"] for row in observed] == [name for name, mode, opcode in PLAN]
           and type(value["complete_actual_child_evidence"]) is list
           and len(value["complete_actual_child_evidence"]) == 1,
           "eleven exact selected rows and one independently captured actual child")
    for item in observed:
        original = rows[item["input"]["id"]]
        A.need(type(item) is dict and set(item) == {"input", "left", "right", "results"}
               and A.same(item["input"], original) and original["expected_error"] is None,
               "complete unmodified selected original operand row")
        for side in ("left", "right"):
            P.metadata_contract(A, item[side])
            A.need(A.same(item[side], P.input_metadata(A, original[side])),
                   "all original actual reference input bytes and metadata")
        A.need(type(item["results"]) is list and len(item["results"]) == 3,
               "exact three independent actual arithmetic outcomes")
        for action, result in zip([1, 2, 3], item["results"]):
            A.need(type(result) is dict and set(result) == {"action", "name", "status", "default"}
                   and type(result["action"]) is int and result["action"] == action
                   and result["name"] == C.ACTIONS[action] == ACTIONS[action]
                   and result["status"] == "success", "complete ordered original arithmetic result")
            P.metadata_contract(A, result["default"])
    return {row["input"]["id"]: row for row in observed}


def admit_expanded_client(A, custody, root, modules, client14, client_admission, original33):
    """Admit the exact final14 and execute all95 unchanged Tensor-pair SOURCE observations."""
    path = A.relative(root, SCALAR_ADMISSION_WORKER["path"])
    scalar = A.load_module(custody.read(path, SCALAR_ADMISSION_WORKER, 1 << 20), path,
                           "expanded_arithmetic_fixed_scalar_admission")
    I, scalar14, scalar_source, source_paths = scalar.derive_client(A, custody, root)
    original_pins = {name: {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}
                     for name, pin in I["source_files"].items()}
    A.need(A.same({name: A.identity(raw) for name, raw in original33.items()}, original_pins),
           "the complete independent arithmetic33 candidate is exactly the scalar successor's original14")
    raw14, pin, report, helpers, admission_path, metadata_paths = scalar.admit_client14(
        A, custody, root, client14, client_admission, scalar14)
    cp = I["tensor_controls"]
    control_path = A.relative(root, cp["path"])
    pairs = A.load_module(custody.read(control_path, cp, 1 << 20), control_path,
                          "expanded_arithmetic_complete_pair95")
    direct = pairs.exercise(modules["source_controls"], raw14, "expanded_arithmetic_final_pair95", repaired=True)
    A.need(type(direct["controls"]) is int and direct["controls"] == 95
           and A.same(direct, scalar_source["unaffected_tensor_routes95"])
           and A.same(direct, report["complete_controls"]["merged_controls"]["tensor_pairs"]),
           "all95 complete Tensor-pair observations reexecuted on this exact final14")
    admitted = dict(schema="heptatorch.i64-expanded-arithmetic-client.complete-client-admission.v1",
                    status="PASS_COMPLETE_EXPANDED_ARITHMETIC_CLIENT_SOURCE_ONLY",
                    fixed_admission_program=SCALAR_ADMISSION_WORKER,
                    complete_caller_admission=dict(pin=pin, report=report),
                    complete_scalar_derivation=scalar_source,
                    complete_arithmetic_helpers=helpers,
                    complete_final_pair95=direct, complete_pair95_program=cp,
                    complete_independent_arithmetic14=original_pins,
                    complete_final14={name: A.identity(raw) for name, raw in raw14.items()},
                    actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
                    full_PyTorch_qualification=False)
    paths = [path, admission_path, control_path] + source_paths + metadata_paths
    paths.extend(A.relative(client14, name) for name in raw14)
    return raw14, admitted, paths


def load_inputs(A, custody, repository, client14, client_admission, reference_path, reference_pin):
    root, client14 = Path(repository).absolute(), Path(client14).absolute()
    own = Path(__file__).absolute()
    A.need(own == A.relative(root, PREFIX + "native_arithmetic_worker.py")
           and str(own) in custody.files, "parent whole-bound fixed arithmetic worker before import")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    P = load_parent(A, custody, root)
    modules, paths = {}, [own, A.relative(root, PARENT_WORKER["path"])]
    for role in ("source_controls", "owner_client", "observer", "divrem_cases", "wire"):
        pin = P.FIXED[role]
        path = A.relative(root, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path,
                                     "fixed_rankn_arithmetic_" + role)
        paths.append(path)
    I, expected14, source, source_paths = derive_client(A, custody, root)
    paths.extend(source_paths)
    raw14, admission, admission_paths = admit_expanded_client(
        A, custody, root, modules, client14, client_admission, expected14)
    paths.extend(admission_paths)
    rp = Path(reference_path).absolute()
    raw_reference = custody.read(rp, reference_pin, 32 << 20)
    contract_path = A.relative(root, ARITHMETIC_REFERENCE_INPUT["path"])
    contract = A.decode(custody.read(contract_path, ARITHMETIC_REFERENCE_INPUT, 1 << 20))
    selection_path = A.relative(root, ARITHMETIC_SELECTION["path"])
    selected = A.decode(custody.read(selection_path, ARITHMETIC_SELECTION, 1 << 20))
    A.need(contract["schema"] == "heptatorch.i64-rankn-arithmetic-client.reference-input.v1"
           and A.same(contract["selection"], ARITHMETIC_SELECTION)
           and A.same(selected["cases_source"], P.FIXED["divrem_cases"])
           and selected["selections"] == [
               dict(case_id=name, actions=[1, 2, 3], public_method=mode, native_opcode=opcode)
               for name, mode, opcode in PLAN], "complete exact independent reference selection")
    paths.extend([contract_path, selection_path])
    references = bind_arithmetic_reference(A, P, modules["divrem_cases"], contract, A.decode(raw_reference))
    paths.append(rp)
    reference_identity = dict(path=str(rp), **A.identity(raw_reference))
    return P, modules, raw14, references, reference_identity, source, paths, admission


def selected_routes(A, row, mode, opcode):
    A.need(row["expected_error"] is None and row["actions"] == [1, 2, 3, 4, 5, 6]
           and mode in ("function", "method", "operator", "reflected")
           and opcode == (150 if max(len(row["left"]["shape"]), len(row["right"]["shape"])) > 4 else 103),
           "fixed nonempty original successful arithmetic input and dispatch domain")
    return [dict(family="arithmetic", case_id=row["id"], action=action, name=name,
                 opcode=opcode, method=mode) for action, name in ACTIONS.items()]


def complete_plan(A, references):
    result = []
    A.need(len(PLAN) == 11 and len({name for name, mode, opcode in PLAN}) == 11,
           "exact eleven unique arithmetic reference cases")
    for name, mode, opcode in PLAN:
        A.need(name in references, "selected input retained in complete original reference")
        result.extend(selected_routes(A, references[name]["input"], mode, opcode))
    A.need(len(result) == 33 and sum(row["opcode"] == 103 for row in result) == 15
           and sum(row["opcode"] == 150 for row in result) == 18
           and {row["method"] for row in result} == {"function", "method", "operator", "reflected"},
           "exact33 reference observations,15 old and18 new protocol routes")
    return result


def expected_command(route, left, right):
    if route["opcode"] == 103:
        return [103, route["action"], left, right, 0, 0, 0, 0]
    return [150, 1, route["action"], left, right, 0, 0, 0]


def make_run(P):
    class ArithmeticRun(P.PublicRun):
        def invoke(self, route, left, right):
            name, mode = route["name"], route["method"]
            if mode == "function":
                return getattr(self.package, name)(left, right)
            if mode == "method":
                return getattr(left, name)(right)
            if mode == "operator":
                return OPERATOR_CALLS[name](left, right)
            self.A.need(mode == "reflected", "fixed reflected arithmetic call")
            return getattr(right, "__r" + name + "__")(left)

        def success(self, route, expected, left, right, before):
            self.A.need(type(left._rankn) is bool and type(right._rankn) is bool
                        and (left._rankn or right._rankn) == (route["opcode"] == 150),
                        "actual operand protocol flags match old or successor arithmetic route")
            started = self.session.native._attempted
            result = self.invoke(route, left, right)
            ended = self.session.native._completed
            self.A.need(isinstance(result, self.package.Tensor) and result._session is self.session
                        and type(result._rankn) is bool and result._rankn == (route["opcode"] == 150),
                        "real native public output has the original selected protocol domain")
            try:
                observed, memory = self.snapshot(result, route["case_id"] + "-" + route["name"]
                                                  + "-" + route["method"], output=True)
                self.unchanged(memory, before)
                self.A.need(observed["handle"] not in (left._handle, right._handle)
                            and observed["storage"] not in {before[side]["storage"] for side in ("left", "right")}
                            and observed["version_handle"] not in {
                                before[side]["version_handle"] for side in ("left", "right")},
                            "independent native result Tensor,Storage,Version")
                self.A.need(expected["status"] == "success"
                            and self.A.same(observed["metadata"], expected["default"]),
                            "all nine native metadata and complete byte fields equal actual fixed Torch result")
                self.records.append(dict(route=route, kind="reference-success", status=0,
                    frame_start=started, frame_end=ended, left_handle=left._handle, right_handle=right._handle,
                    left_rankn=left._rankn, right_rankn=right._rankn, result_rankn=result._rankn,
                    expected_command=expected_command(route, left._handle, right._handle),
                    result=observed, expected_reference=expected, full_input_owned_regions_unchanged=True))
            finally:
                result.release()

        def case(self, reference, mode, opcode):
            row = reference["input"]
            left, right, held, before = self.operands(row)
            first = len(self.records)
            outcomes = {item["action"]: item for item in reference["results"]}
            for route in selected_routes(self.A, row, mode, opcode):
                self.success(route, outcomes[route["action"]], left, right, before)
            memory, before_release = self.owner(row["id"] + "-arithmetic-before-release")
            self.unchanged(memory, before)
            released = []
            for tensor in reversed(held):
                if tensor._handle not in released:
                    released.append(tensor._handle)
                    tensor.release()
            memory, after_release = self.owner(row["id"] + "-arithmetic-released")
            self.A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                        "all actual arithmetic base,alias and geometry owners released")
            evidence = dict(family="arithmetic", input=row, mode=mode, opcode=opcode,
                            actual_inputs=before, record_first=first, record_end=len(self.records),
                            before_release=before_release, after_release=after_release,
                            released_handles=released, all_public_and_geometry_owners_released=True)
            path = "cases/arithmetic-" + row["id"] + ".json"
            raw = self.A.encode(evidence)
            self.A.put(self.A.relative(self.output, path), raw)
            self.case_records.append(dict(path=path, **self.A.identity(raw)))
    return ArithmeticRun


def tensor_handle(value):
    return type(value) is int and 0 < value < (1 << 64) and value >> 32 > 0 \
           and (value >> 24 & 255) == 1 and value & 0xffffff > 0


def parse_application_request(A, P, body):
    A.need(type(body) is bytes and 32 <= len(body) <= 1 << 20,
           "entire bounded arithmetic application frame")
    marker, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(length == len(body) and 0 < count <= 16383 and 32 + 64 * count <= len(body),
           "exact complete arithmetic request extent")
    commands = [list(struct.unpack_from("<8Q", body, 32 + 64 * n)) for n in range(count)]
    if any(command[0] == 103 for command in commands):
        A.need(marker == b"HTORCH03" and count == 1 and reserved == 0 and len(body) == 96,
               "one exact original legacy I64 arithmetic command")
        command = commands[0]
        A.need(command[0] == 103 and command[1] in (1, 2, 3)
               and tensor_handle(command[2]) and tensor_handle(command[3])
               and command[4:] == [0, 0, 0, 0], "original Tensor/Tensor opcode103 arguments and padding")
    else:
        A.need(P.parse_application_request(A, body) == commands,
               "unchanged exact ordinary and physical-inspection parent parser")
        A.need(not any(command[0] == 158 for command in commands),
               "no unrelated bitwise command in arithmetic successor")
        if any(command[0] == 150 for command in commands):
            A.need(marker == b"HTORCH03" and count == 1 and reserved == 0 and len(body) == 96,
                   "one exact new rank-N arithmetic command")
            command = commands[0]
            A.need(command[1] == 1 and command[2] in (1, 2, 3)
                   and tensor_handle(command[3]) and tensor_handle(command[4])
                   and command[5:] == [0, 0, 0], "exact new arithmetic version/action/Tensor handles/padding")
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
        if any(command[0] in (103, 150) for command in commands):
            A.need(count == 1 and len(body) == 96, "one complete operation command without hidden payload")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == 33, "all33 independent arithmetic public operations")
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
    A.need(sum(row["commands"][0][0] == 103 for row in decoded if row["frame"] in target_frames) == 15
           and sum(row["commands"][0][0] == 150 for row in decoded if row["frame"] in target_frames) == 18,
           "exact15 legacy and18 rank-N native arithmetic frames")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), native_operations=33, legacy_opcode103_operations=15,
                rankn_opcode150_operations=18, native_refusals=0,
                complete_transport_replayed=True, no_native_request_retries=True)


def source_facts(A, custody, paths, binary):
    names = sorted({str(Path(path).absolute()) for path in list(paths) + [binary]})
    A.need(all(name in custody.files for name in names), "complete selected successor input custody")
    return {name: custody.files[name] for name in names}


def run_expanded_rankn_native(A, custody, repository, binary, expected_binary_pin,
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
           "fresh separate arithmetic native output")
    for root in (repository, client14):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "successor output separated from every source root")
    P, modules, raw14, references, ref_identity, source, paths, admission = load_inputs(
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
                  binary=dict(path=str(binary), **binary_pin), source_input=RANKN_INPUT,
                  parent_worker=PARENT_WORKER, independent_reference_contract=ARITHMETIC_REFERENCE_INPUT,
                  final_client14={name: A.identity(raw) for name, raw in raw14.items()},
                  complete_SOURCE_derivation=source, complete_expanded_client_admission=admission,
                  reference_file=ref_identity,
                  public_plan=plan, numeric_qualification=False, complete=False,
                  only_fixed_tensor_tensor_noAD_I64_domain=True,
                  scalar_inplace_out_other_dtype_qualified=False)
    active, failure = None, None
    try:
        with modules["source_controls"].import_client(raw14, client14, "hia_i64_rankn_arithmetic_actual") as package:
            active = make_run(P)(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            for name, mode, opcode in PLAN:
                active.case(references[name], mode, opcode)
            A.need(len(active.records) == 33 and len(active.case_records) == 11,
                   "all33 actual routes in all11 original cases")
            A.need(active.session.audit() is True, "actual native final object obligation audit")
            memory, final_owner = active.owner("final-rankn-arithmetic-owner-before-close")
            A.need(memory.live_tensor_count() == 0 and memory.geometry_holds() == {},
                   "all actual public and geometry owners released before process stop")
            A.need(len(active.owner_records) == 89, "all89 complete original Owner captures")
            report["final_owner_before_close"] = final_owner
            active.session.close()
            A.need(active.session.closed, "actual arithmetic native process closed")
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records,
                          all11_cases_complete=True, public_reference_successes=33,
                          legacy_opcode103_successes=15, rankn_opcode150_successes=18,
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
        report.update(status="FAIL_RANKN_I64_ARITHMETIC_NATIVE", error_type=type(error).__name__,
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
    return read_expanded_rankn_report(A, custody, repository, binary, expected_binary_pin,
                                      client14, client_admission, reference_path, reference_pin, output)


def read_expanded_rankn_report(A, custody, repository, binary, expected_binary_pin,
                               client14, client_admission, reference_path, reference_pin, output):
    """Complete pure stopped-process readback; no subprocess, network, Torch or native rerun."""
    repository, binary, client14, output = (Path(value).absolute()
                                            for value in (repository, binary, client14, output))
    P, modules, raw14, references, ref_identity, source, paths, admission = load_inputs(
        A, custody, repository, client14, client_admission, reference_path, reference_pin)
    raw_report = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["target_source_version_equivalence_qualified"] is False
           and report["full_PyTorch_qualification"] is False
           and report["only_fixed_tensor_tensor_noAD_I64_domain"] is True
           and report["scalar_inplace_out_other_dtype_qualified"] is False,
           "complete successful arithmetic native report with exact qualification boundary")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["source_input"], RANKN_INPUT)
           and A.same(report["parent_worker"], PARENT_WORKER)
           and A.same(report["independent_reference_contract"], ARITHMETIC_REFERENCE_INPUT)
           and A.same(report["reference_file"], ref_identity)
           and A.same(report["complete_SOURCE_derivation"], source)
           and A.same(report["complete_expanded_client_admission"], admission)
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
    A.need(A.same(report["public_plan"], plan), "entire fixed33 public arithmetic call plan")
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
    A.need(type(report["owners"]) is list and len(report["owners"]) == 89
           and len({item["label"] for item in report["owners"]}) == 89,
           "exact89 unique complete original Owner observations")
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
    A.need(type(report["records"]) is list and len(report["records"]) == 33
           and type(report["cases"]) is list and len(report["cases"]) == 11
           and report["all11_cases_complete"] is True
           and A.same([report["public_reference_successes"], report["legacy_opcode103_successes"],
                       report["rankn_opcode150_successes"]], [33, 15, 18]),
           "all actual finite native case and protocol populations")
    transport = verify_transport(A, P, raw_files, binary_pin, report["records"], modules["wire"])
    A.need(A.same(transport, report["transport_replay"]), "entire original transport replay reproduced")
    expected_paths = {"transport/requests.frames.bin", "transport/responses.frames.bin",
                      "transport/frames.jsonl", "transport/transport.json", "transport/stderr.bin",
                      "transport/stdout-after-responses.bin"}
    expected_paths.update("cases/arithmetic-" + name + ".json" for name, mode, opcode in PLAN)
    A.need(set(raw_files) == expected_paths, "exact complete eleven cases and six native transport artifacts")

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
    for (name, mode, opcode), pin in zip(PLAN, report["cases"]):
        A.need(pin["path"] == "cases/arithmetic-" + name + ".json"
               and pin["path"] in artifact_pins and A.same(pin, artifact_pins[pin["path"]]),
               "complete original ordered arithmetic case artifact")
        case = A.decode(raw_files[pin["path"]])
        reference = references[name]
        row = reference["input"]
        A.need(case["family"] == "arithmetic" and case["mode"] == mode
               and type(case["opcode"]) is int and case["opcode"] == opcode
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
        for route in selected_routes(A, row, mode, opcode):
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
                              [opcode == 150, opcode == 150, opcode == 150])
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
               and case["before_release"]["label"] == name + "-arithmetic-before-release"
               and case["after_release"]["label"] == name + "-arithmetic-released",
               "complete actual case interval and original release observations")
        unchanged(owner(case["before_release"]), before)
        released = owner(case["after_release"])
        A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
               "entire original Owner after every case releases all public and geometry owners")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == 33, "all33 original actual operations consumed")
    final = report["final_owner_before_close"]
    A.need(final["label"] == "final-rankn-arithmetic-owner-before-close",
           "original complete final native Owner observation")
    final_owner = owner(final)
    A.need(final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {}
           and used_evidence == evidence_set,
           "all89 complete original Owner captures consumed and final Owner released")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True, "all declared native ownership predicates replayed")
    custody.stable()
    return dict(schema="heptatorch.i64-expanded-arithmetic-client.complete-native-readback.v1",
                status="PASS_COMPLETE_EXPANDED_I64_ARITHMETIC_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                all33_public_commands_replayed=True, all33_fixed_reference_successes_replayed=True,
                all15_legacy_and18_rankn_routes_replayed=True, all89_original_Owner_bytes_read=True,
                stopped_process_only=True, new_native_execution=False, Torch_executed=False,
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
    """Actual pure encoder/parser SOURCE execution; synthetic frames have no native authority."""
    A.need(reader.parse_application_request is parse_application_request
           and reader.complete_plan is complete_plan, "fixed actual successor parser and plan module")
    root = Path(repository).absolute()
    A.need(Path(__file__).absolute() == A.relative(root, PREFIX + "native_arithmetic_worker.py"),
           "SOURCE caller supplies the exact repository root and fixed complete worker")
    custody = A.Custody()
    P = load_parent(A, custody, root)
    cp = P.FIXED["divrem_cases"]
    path = A.relative(root, cp["path"])
    C = A.load_module(custody.read(path, cp, 1 << 20), path,
                      "fixed_rankn_arithmetic_SOURCE_cases")
    originals = C.cases()
    A.need(len(originals) == 50 and sum(len(row["actions"]) for row in originals) == 183,
           "entire original fixed50/183 case definition")
    plan = complete_plan(A, {row["id"]: {"input": row} for row in originals})
    ep = P.ORIGINAL_ENCODER
    path = A.relative(root, ep["path"])
    raw = custody.read(path, ep, 1 << 20)
    name = "hia_rankn_arithmetic_original_encoder_SOURCE"
    A.need(name not in sys.modules, "fresh complete original encoder SOURCE import")
    encoder = types.ModuleType(name)
    encoder.__file__ = str(path)
    sys.modules[name] = encoder
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), encoder.__dict__)
        left = (1 << 32) | (1 << 24) | 1
        right = (1 << 32) | (1 << 24) | 2
        controls = []
        for route in plan:
            command = expected_command(route, left, right)
            body = encoder.encode_packet([command])
            A.need(parse_application_request(A, P, body) == [command],
                   "real original encoder and exact declared arithmetic route")
            controls.append(dict(control=route["case_id"] + "-" + route["name"],
                                 kind="positive", expected_rejection=False,
                                 route=route, original_encoder_frame=A.identity(body)))
        inspection = encoder.encode_packet([(96, left, 6)])
        A.need(parse_application_request(A, P, inspection) == [[96, left, 6, 0, 0, 0, 0, 0]],
               "unchanged exact real physical metadata inspection profile")
        controls.append(dict(control="original-physical-inspection-query6",
                             kind="positive", expected_rejection=False,
                             original_encoder_frame=A.identity(inspection)))
        old = encoder.encode_packet([(103, 1, left, right)])
        new = encoder.encode_packet([(150, 1, 1, left, right)])
        def word(body, offset, value):
            return body[:offset] + struct.pack("<Q", value) + body[offset + 8:]
        tests = [
            ("legacy-action-zero", word(old, 40, 0)),
            ("legacy-action-four", word(old, 40, 4)),
            ("legacy-nonzero-padding", word(old, 88, 1)),
            ("legacy-storage-handle", word(old, 48, (1 << 32) | (2 << 24) | 1)),
            ("legacy-handle-without-generation", word(old, 56, (1 << 24) | 2)),
            ("legacy-reserved-one", word(old, 24, 1)),
            ("legacy-versioned-magic", b"HTINSP01" + word(old, 24, 1)[8:]),
            ("legacy-truncated", old[:-1]),
            ("legacy-hidden-payload", word(old + b"\0", 16, 97)),
            ("legacy-two-operations", encoder.encode_packet([(103, 1, left, right), (103, 2, left, right)])),
            ("rankn-version-two", word(new, 40, 2)),
            ("rankn-unrelated-divide-action", word(new, 48, 4)),
            ("rankn-storage-handle", word(new, 64, (1 << 32) | (2 << 24) | 2)),
            ("rankn-nonzero-padding", word(new, 88, 1)),
            ("other-inspection-query2", encoder.encode_packet([(96, left, 2)])),
        ]
        for label, body in tests:
            try:
                parse_application_request(A, P, body)
            except ValueError as error:
                A.need(str(error), "actual successor SOURCE parser rejection")
                controls.append(dict(control=label, kind="negative", expected_rejection=True,
                                     error_type=type(error).__name__, error_message=str(error)))
            else:
                raise ValueError("arithmetic request-profile SOURCE mutant escaped: " + label)
    finally:
        del sys.modules[name]
    A.need(len(controls) == 49 and len({row["control"] for row in controls}) == 49
           and sum(row["kind"] == "positive" for row in controls) == 34
           and sum(row["kind"] == "negative" for row in controls) == 15,
           "exact49 finite original encoder and successor parser SOURCE controls")
    custody.stable()
    boundary = source_identity_boundary_controls(A, root)
    return dict(schema="heptatorch.i64-expanded-arithmetic-client.native-source-controls.v1",
                source_identity_boundary_total=11, complete_source_identity_boundary=boundary,
                status="PASS_EXPANDED_ARITHMETIC_NATIVE_SOURCE_CONTROLS",
                controls=controls, total=49, positive=34, negative=15,
                exact_public_plan=plan, original_encoder_source=ep, original_case_source=cp,
                actual_original_encoder_executed=True, synthetic_SOURCE_only=True,
                actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False,
                qualification=False, full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Import through the pinned expanded arithmetic bridge with complete final14 admission.")
