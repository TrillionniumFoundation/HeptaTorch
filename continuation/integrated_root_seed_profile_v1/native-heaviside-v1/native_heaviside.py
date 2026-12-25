"""Finite installed public I64 Heaviside comparison with the complete fixed52 Torch family.

Only the original TensorSession, native public operations, existing metadata and
Owner readers are used. This file contains no numerical fallback. Its run/read
entry points bind the explicit client variant to the whole optional source
profile and preserve the complete original stopped-process evidence.
"""
import argparse
import contextlib
from collections import OrderedDict
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types
import uuid
import zlib

PREFIX = "continuation/integrated_root_seed_profile_v1/native-heaviside-v1/"
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
VARIANT = "integrated-heaviside-power-v1"
SCHEMA = "heptatorch.public-heaviside-i64.native-functional.v1"
STATUS = "PASS_INSTALLED_PUBLIC_HEAVISIDE52_METHOD_AND_FUNCTION"
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}
UTILITY = {
    "path": "continuation/public_heaviside_i64_v1/apply_client.py",
    "blob_sha": "1452edb24d63ff07afc7d3bce3c0616a6f0a91ad",
    "bytes": 19278,
    "sha256": "fa0ad6349ebebb50e853cb7403b7957c790eff8d2e1ffe0b30750b65c371ff89"
}
REPORT_LIMIT = 64 << 20


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: UTILITY[key] for key in actual}:
        raise ValueError("complete fixed public Heaviside utility")
    A = types.ModuleType("_public_heaviside_functional_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.no_site == 1
           and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__
           and sys.platform == "linux" and os.uname().machine == "x86_64",
           "actual CPython3.12 -I -S -B Linux x86-64 functional entry")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "functional-input.json",
           "complete fixed repository, cwd and functional input")
    custody = A.Custody()
    custody.read(path, UTILITY)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "whole explicit functional input SHA256")
    I = A.decode(raw)
    A.need(I["schema"] == "heptatorch.public-heaviside-i64.functional-input.v1"
           and I["profile"] == PROFILE and I["client_variant"] == VARIANT
           and A.same(I["utility"], UTILITY)
           and I["cases"] == 52 and I["primary_calls"] == 104
           and I["reference_successes"] == 100 and I["shape_refusals"] == 4
           and I["continuations"] == 4 and I["native_operations"] == 108
           and I["source_controls"] == 19 and I["native_seconds"] == 600
           and I["reference_parent_seconds"] == 2040,
           "complete fixed finite Heaviside function/method contract")
    pins = I["files"]
    A.need(type(pins) is list and [p["path"] for p in pins] == sorted({p["path"] for p in pins})
           and len(pins) == I["file_count"]
           and sum(p["bytes"] for p in pins) == I["full_file_bytes"]
           and sum(p["path"].endswith(".py") for p in pins) == I["python_count"],
           "entire sorted functional dependency census")
    bodies = {}
    for pin in pins:
        raw = custody.read(A.relative(root, pin["path"]), pin, max(32 << 20, pin["bytes"]))
        bodies[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
    for pin in list(I["programs"].values()) + list(I["inputs"].values()) + list(I["variant_programs"].values()):
        A.need(pin["path"] in bodies and A.same(A.identity(bodies[pin["path"]]),
               {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
               "every actual program and input role belongs to complete closure")
    own = I["programs"]["native"]
    A.need(root / own["path"] == Path(__file__).absolute()
           and own["path"] == PREFIX + "native_heaviside.py",
           "complete actual finite native worker")
    modules = {}
    for role in ("public_support", "reference", "reference_binder", "observer",
                 "owner_client", "wire", "release", "supervisor", "profile_reader"):
        pin = I["programs"][role]
        modules[role] = A.load_module(bodies[pin["path"]], root / pin["path"],
                                      "_public_heaviside_fixed_" + role)
    custody.stable()
    return A, custody, I, root, bodies, modules


@contextlib.contextmanager
def installed_variant(A, custody, I, installation):
    """Compatibility entry yielding the exact three-file integrated profile facade."""
    installation = Path(installation).absolute()
    A.no_links(installation)
    A.need(installation.resolve(strict=True) == installation and installation.is_dir(),
           "complete existing explicit integrated profile installation")
    name = "_public_heaviside_installed_" + uuid.uuid4().hex
    package_root = installation / "heptatorch_integrated"
    raw = {filename: custody.read(package_root / filename, pin, 1 << 20)
           for filename, pin in I["variant_programs"].items()}
    A.need(set(raw) == {"__init__.py", "_client.py", "_profile.py"},
           "exact three installed integrated facade files")
    A.need(not any(key == name or key.startswith(name + ".") for key in sys.modules),
           "fresh private installed facade namespace")
    package = types.ModuleType(name)
    package.__file__ = str(package_root / "__init__.py")
    package.__package__ = name
    package.__path__ = [str(package_root)]
    client, reader = types.ModuleType(name + "._client"), types.ModuleType(name + "._profile")
    for module, filename in ((client, "_client.py"), (reader, "_profile.py")):
        module.__file__ = str(package_root / filename)
        module.__package__ = name
    sys.modules[name] = package
    sys.modules[client.__name__] = client
    sys.modules[reader.__name__] = reader
    package._client, package._profile = client, reader
    try:
        for module, filename in ((client, "_client.py"), (reader, "_profile.py"),
                                 (package, "__init__.py")):
            exec(compile(raw[filename], module.__file__, "exec", dont_inherit=True, optimize=0),
                 module.__dict__)
        A.need(package.open_profile is reader.open_profile
               and package.__all__ == ("open_profile",) and client.PROFILE == PROFILE,
               "exact installed integrated public factory export")
        yield package
    finally:
        A.need(sys.modules.get(name) is package and sys.modules.get(client.__name__) is client
               and sys.modules.get(reader.__name__) is reader,
               "same three installed integrated facade modules")
        del sys.modules[reader.__name__]
        del sys.modules[client.__name__]
        del sys.modules[name]


def read_installed_profile(A, custody, I, root, package, installation):
    """Read the full fixed producer and installation; start no native process."""
    installation = Path(installation).absolute()
    wrapper = package._profile
    A.need(A.same(wrapper.READER, I["programs"]["profile_reader"])
           and A.same(wrapper.INPUT, I["inputs"]["profile"])
           and wrapper.PROFILE == PROFILE,
           "installed facade binds the exact current integrated producer and input")
    installed, repository, profile_root, previous = wrapper._installation(installation)
    A.need(repository == root and installed["profile"] == PROFILE,
           "same actual repository and explicit installed profile")
    current, current_raw = wrapper._read_full_profile(repository, profile_root)
    A.need(A.same(current, A.decode(current_raw)) and A.same(previous, current),
           "whole original installation readback equals complete current source and both stopped builds")
    installation_raw = custody.read(installation / "INSTALLATION.json", limit=1 << 20)
    frozen_raw = custody.read(installation / "install-readback.json",
                             installed["complete_install_readback"], REPORT_LIMIT)
    A.need(A.same(A.decode(installation_raw), installed) and frozen_raw == current_raw,
           "complete original installation receipt and all saved producer bytes")
    return dict(schema="heptatorch.integrated-heaviside.profile-installation-binding.v1",
        status="PASS_COMPLETE_INTEGRATED_PROFILE_INSTALLATION_BINDING_ONLY",
        profile=PROFILE, source_profile=PROFILE, client_variant=VARIANT,
        installation_root=str(installation), binary=current["binary"],
        client_root=current["client_root"], complete_client14=current["complete_client14"],
        qualification=current["qualification"],
        complete_installation=dict(path=str(installation / "INSTALLATION.json"),
            **A.identity(installation_raw), value=installed),
        source_profile_readback=dict(path=str(installation / "install-readback.json"),
            **A.identity(current_raw), value=current))


def selected_routes(A, family, recipe, mode):
    A.need(family == "heaviside" and mode == "both" and recipe["actions"] == [7],
           "fixed existing Heaviside case and two public forms")
    return [dict(family=family, case_id=recipe["id"], action=7, name="heaviside",
                 opcode=150, method=form) for form in ("method", "function")]


def complete_plan(A, references):
    rows = references["heaviside"]
    A.need(len(rows) == 52, "entire original52 reference recipes")
    result = [route for row in rows.values()
              for route in selected_routes(A, "heaviside", row["input"], "both")]
    A.need(len(result) == 104, "exact104 public method/function primary calls")
    return result


def admission(A, custody, I, root, bodies, modules, V, installation, source_output, reference_output):
    source_pin = I["inputs"]["source"]
    checked_root, SI, source_identity, source_bodies = A.bind_inputs(
        root, root / source_pin["path"], source_pin["sha256"], custody)
    A.need(checked_root == root, "same complete SOURCE producer repository")
    source = A.read_source(root, SI, source_identity, custody, source_output, source_bodies)
    A.need(source["value"]["source_controls"]["total"] == 19
           and source["value"]["source_controls"]["status"] ==
               "PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY"
           and A.same(SI["after_client14"], I["original_heaviside_client14"]),
           "all original19 actual SOURCE controls and complete target14")
    F, fp = modules["reference"], I["inputs"]["reference"]
    reference = F.read_complete_reference(root, root / fp["path"], fp["sha256"], reference_output)
    A.need(reference["status"] == "PASS_COMPLETE_STOPPED_HEAVISIDE52_TORCH_REFERENCE_ONLY"
           and reference["actual_Torch_rerun"] is False and reference["actual_HIA"] is False,
           "entire original real52 Torch reference readback")
    family = reference["complete_family_file"]
    original_input = A.decode(bodies[I["inputs"]["original_heaviside"]["path"]])
    family_value, rows, cases_module, family_raw = modules["reference_binder"].bind_reference(
        A, custody, original_input, root, Path(family["pin"]["path"]), family["pin"])
    A.need(A.same(family_value, family["value"]),
           "entire original binder and reference reader agree")
    references = {"heaviside": {row["input"]["id"]: row for row in rows}}
    A.need(len(references["heaviside"]) == 52, "unique complete original52 recipes")
    current = read_installed_profile(A, custody, I, root, V, installation)
    A.need(current["schema"] == "heptatorch.integrated-heaviside.profile-installation-binding.v1"
           and current["status"] == "PASS_COMPLETE_INTEGRATED_PROFILE_INSTALLATION_BINDING_ONLY"
           and current["profile"] == current["source_profile"] == PROFILE
           and current["client_variant"] == VARIANT
           and current["installation_root"] == str(Path(installation).absolute()),
           "explicit complete installed integrated Heaviside and power profile")
    source_profile = current["source_profile_readback"]["value"]
    A.need(source_profile["schema"] == "heptatorch.integrated-operator-profile.readback.v1"
           and source_profile["status"] == "PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"
           and A.same(source_profile["source_runtime"], I["source_runtime"])
           and A.same(source_profile["runtime_counts"], I["runtime_counts"])
           and source_profile["units"] == 53 and source_profile["external_calls"] == 22463
           and source_profile["all44_original_objects_exact_each"] is True
           and source_profile["all108_tool_processes_stopped"] is True
           and source_profile["all114_product_instances_read"] is True
           and source_profile["all57_products_equal"] is True
           and A.same(current["binary"], source_profile["binary"]),
           "whole current integrated source and two-cold receipt remain the binary authority")
    A.need(current["qualification"]["native_numeric_qualification"] is False
           and current["qualification"]["full_PyTorch_qualification"] is False
           and current["qualification"]["historical_qualification_transferred"] is False,
           "installed variant label transfers no numerical qualification")
    final_source = source_profile["full_report"]["value"]["source"]["value"]
    integrated_controls = final_source["complete_integrated_SOURCE_controls"]
    A.need(integrated_controls["status"] == "PASS_COMPLETE_INTEGRATED_OPERATOR_PROFILE_SOURCE_ONLY"
           and A.same(integrated_controls["complete_original_heaviside"],
                      source["value"]["source_controls"])
           and A.same(integrated_controls["complete_final_client14"], I["client14"])
           and integrated_controls["actual_CPython"] is True
           and integrated_controls["actual_HIA_compilation"] is False,
           "all nineteen original Heaviside SOURCE controls also replay on complete final integrated14")
    client_root = Path(current["client_root"]).absolute()
    raw14 = {}
    A.need(set(current["complete_client14"]) == set(I["client14"]), "whole installed14 roster")
    for name, expected in I["client14"].items():
        actual = current["complete_client14"][name]
        A.need(actual["path"] == str(client_root / name)
               and A.same({key: actual[key] for key in expected}, expected),
               "every installed client body is the fixed public successor")
        raw14[name] = custody.read(client_root / name, expected, 1 << 20)
    A.need(A.inventory(client_root) == sorted(raw14), "exact physical installed14")
    installation = Path(installation).absolute()
    custody.read(installation / "INSTALLATION.json", limit=1 << 20)
    custody.read(installation / "install-readback.json", limit=REPORT_LIMIT)
    binary = current["binary"]
    binary_raw = custody.read(Path(binary["path"]), binary, 16 << 20)
    A.need(binary_raw[:6] == b"\x7fELF\x02\x01" and os.access(binary["path"], os.X_OK),
           "actual receipt-bound complete executable ELF64")
    return dict(source=source, reference=reference, variant=current,
                references=references, client_root=client_root, raw14=raw14,
                binary=binary, reference_identity=dict(path=family["pin"]["path"],
                    **A.identity(family_raw)))


def source_facts(A, custody, I, root, input_path, admitted, installation):
    paths = [str(root / pin["path"]) for pin in I["files"]] + [str(Path(input_path).absolute())]
    paths += [str(admitted["client_root"] / name) for name in I["client14"]]
    paths += [admitted["binary"]["path"], admitted["reference_identity"]["path"]]
    paths += [str(Path(installation).absolute() / member) for member in
              ("INSTALLATION.json", "install-readback.json",
               "heptatorch_integrated/__init__.py", "heptatorch_integrated/_client.py",
               "heptatorch_integrated/_profile.py")]
    paths = sorted(set(paths))
    A.need(all(path in custody.files for path in paths), "all selected whole functional inputs observed")
    return {path: custody.files[path] for path in paths}


def make_public_run(P):
    class HeavisideRun(P.PublicRun):
        def __init__(self, A, custody, modules, bound, output):
            self.A, self.custody, self.modules, self.package = A, custody, modules, bound.api
            self.output = output
            self.records, self.case_records, self.owner_records = [], [], []
            self.saved_owners = {}
            self.current_operation = None
            self.failed_operation = None
            self.session = bound.session(timeout=120, trace_directory=output / "transport")
            original = modules["owner_client"]
            class BorrowedOwner(original.OwnerSession):
                def __init__(borrowed, native):
                    borrowed.native, borrowed.pid, borrowed.base = native, native.pid, None
                def poll(borrowed):
                    return borrowed.native._process.poll()
            self.owner_view = BorrowedOwner(self.session.native)

        def snapshot(self, tensor, label, *, output=False):
            observed, memory = super().snapshot(tensor, label, output=output)
            if output and self.current_operation is not None:
                self.current_operation["actual_observed"] = self.A.decode(self.A.encode(observed))
            return observed, memory

        def success(self, route, expected, left, right, before, *, recovery=False):
            self.current_operation = self.A.decode(self.A.encode(dict(
                route=route, expected_reference=expected, recovery=recovery,
                original_left_input=before["left"], original_right_input=before["right"],
                frame_start=self.session.native._attempted, actual_observed=None)))
            try:
                return super().success(route, expected, left, right, before, recovery=recovery)
            except BaseException as error:
                failure = self.A.decode(self.A.encode(self.current_operation))
                failure.update(schema="heptatorch.public-heaviside.current-operation-failure.v1",
                    primary_failure=dict(type=type(error).__name__, message=str(error),
                                         traceback=traceback.format_exc()),
                    frame_completed=self.session.native._completed,
                    original_success_predicates_unchanged=True,
                    numeric_qualification=False, full_PyTorch_qualification=False)
                self.failed_operation = failure
                try:
                    self.A.json_report(self.output / "current-operation-failure.json", failure)
                except BaseException as retention:
                    failure["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
                raise
            finally:
                self.current_operation = None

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
                    self.A.need(row["expected_error"] == "shape", "only two original shape recipes refuse")
                    self.refusal(route, expected, 2, left, right, before)
            memory, owner_pin = self.owner(family + "-" + row["id"] + "-before-release")
            self.unchanged(memory, before)
            released = []
            for tensor in reversed(held):
                if tensor._handle not in released:
                    released.append(tensor._handle)
                    tensor.release()
            memory, after_release = self.owner(family + "-" + row["id"] + "-released")
            counts = self.modules["release"].released(self.A, memory)
            evidence = dict(family=family, input=row, mode=mode, actual_inputs=before,
                            record_first=first_record, record_end=len(self.records),
                            before_release=owner_pin, after_release=after_release,
                            released_handles=released, all_public_and_geometry_owners_released=True,
                            exact_eight_table_counts=counts)
            path = "cases/" + family + "-" + row["id"] + ".json"
            self.A.put(self.A.relative(self.output, path), self.A.encode(evidence))
            self.case_records.append(dict(path=path, **self.A.identity(self.A.encode(evidence))))
    return HeavisideRun


def verify_transport(A, raw_files, binary_pin, records, wire, public_support):
    request_raw, response_raw = raw_files["transport/requests.frames.bin"], raw_files["transport/responses.frames.bin"]
    requests = public_support.parse_envelopes(A, request_raw, b"HTOWNR01")
    responses = public_support.parse_envelopes(A, response_raw, b"HTOWNS01")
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
        commands = public_support.parse_application_request(A, body)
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

    A.need(len(records) == len(target_frames) == 108, "all108 public primary and continuation operations")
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
    A.need(len(errors) == 4 and all(row["frame"] in target_frames for row in errors)
           and sum(row["status"] == 2 for row in errors) == 4
           and sum(row["status"] == 7 for row in errors) == 0,
           "exact4 public-native shape refusals, no hidden metadata errors")
    A.need(sum(row["commands"][0][0] == 158 for row in decoded if row["frame"] in target_frames) == 4
           and sum(row["commands"][0][0] == 150 for row in decoded if row["frame"] in target_frames) == 104,
           "exact native opcode population including continuation")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), primary_operations=104, continuation_operations=4,
                native_operations=108, shape_refusals=4, zero_domain_refusals=0,
                complete_transport_replayed=True, no_native_request_retries=True)


def read_native(repository, input_path, input_sha256, installation, source_output, reference_output, output):
    """Pure whole stopped native readback; runs no Torch or native process."""
    A, custody, I, root, bodies, modules = bootstrap(repository, input_path, input_sha256)
    output, installation = Path(output).absolute(), Path(installation).absolute()
    with installed_variant(A, custody, I, installation) as V:
        admitted = admission(A, custody, I, root, bodies, modules, V, installation,
                             source_output, reference_output)
    references, raw14 = admitted["references"], admitted["raw14"]
    P = modules["public_support"]
    input_witness, input_from_owner = P.input_witness, P.input_from_owner
    raw_report = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)
    report = A.decode(raw_report)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["complete"] is True and report["numeric_qualification"] is True
           and report["actual_HIA_execution"] is True and report["Torch_executed"] is False
           and report["reference_Torch_executed"] is True
           and report["exact_Torch_error_text_qualified"] is False
           and report["target_source_version_equivalence_qualified"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete finite public52 report with exact qualification boundary")
    A.need(report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and report["source_profile"] == PROFILE and report["client_variant"] == VARIANT
           and A.same(report["reference_files"], {"heaviside": admitted["reference_identity"]})
           and A.same(report["source_programs"], I["programs"])
           and A.same(report["functional_input"], dict(path=str(Path(input_path).absolute()),
               **A.identity(custody.read(Path(input_path).absolute()))))
           and A.same(report["final_client14"], {name: A.identity(raw) for name, raw in raw14.items()}),
           "whole original program, input, installed14 and real-reference identities")
    binary = admitted["binary"]
    binary_path = Path(binary["path"]).absolute()
    binary_raw = custody.read(binary_path, binary, 16 << 20)
    binary_pin = A.identity(binary_raw)
    A.need(A.same(report["binary"], binary),
           "actual report binary equals whole current optional two-cold selection")
    selected = source_facts(A, custody, I, root, input_path, admitted, installation)
    A.need(A.same(report["selected_input_custody"], selected),
           "all selected complete source/installed files and nine physical fields")
    A.need(A.same(report["public_plan"], complete_plan(A, references)),
           "entire fixed original52 method/function plan")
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
    admission_names = [stage + "-" + role + ".json"
                       for stage in ("before", "after") for role in ("source", "reference", "variant")]
    A.need([pin["path"] for pin in report["admission_files"]] == admission_names,
           "all six whole before/after admissions retained in fixed order")
    for pin in report["admission_files"]:
        name = pin["path"]
        A.need(name in artifact_pins and A.same(pin, artifact_pins[name]),
               "admission evidence is part of the exact complete artifact tree")
        role = name.split("-", 1)[1][:-5]
        A.need(A.same(A.decode(raw_files[name]), admitted[role]),
               "entire source19, real52-reference and installed profile admission unchanged")
    A.need(report["variant_context_closed_normally"] is True
           and report["profile_qualification_unchanged"] is True,
           "original variant factory lifetime and unpromoted installation qualification")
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
    A.need(len(report["records"]) == 108 and len(report["cases"]) == 52
           and report["all52_cases_complete"] is True
           and report["public_reference_successes"] == 100
           and report["public_refusals"] == 4 and report["public_recoveries"] == 4,
           "complete finite observed public population")
    transport = verify_transport(A, raw_files, binary_pin, report["records"], modules["wire"], P)
    A.need(A.same(transport, report["transport_replay"]), "complete original transport replay reruns identically")
    expected_cases = [("heaviside", name, "both") for name in references["heaviside"]]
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
        counts = modules["release"].released(A, released)
        A.need(A.same(case["exact_eight_table_counts"], counts),
               "whole case preserves the original eight-table release condition")
        case_results.append(dict(artifact=pin, decoded=case))
    A.need(operation_index == len(report["records"]) == 108, "all complete actual public records consumed")
    final_owner = owner(report["final_owner_before_close"])
    counts = modules["release"].released(A, final_owner)
    A.need(A.same(report["final_exact_eight_table_counts"], counts),
           "original eight-table condition holds before clean process stop")
    A.need(report["all_input_owned_regions_unchanged"] is True
           and report["all4_failures_whole_owner_rollback"] is True
           and report["original_NativeError_retained"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True, "all claimed public-native conditions actually replayed")
    custody.stable()
    return dict(schema="heptatorch.public-heaviside-i64.complete-native-readback.v1",
                status="PASS_COMPLETE_INSTALLED_HEAVISIDE52_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw_report)),
                report=report, artifact_files=pins, decoded_cases=case_results,
                complete_transport=transport, selected_original_inputs=selected,
                all108_public_commands_replayed=True, all100_fixed_reference_successes_replayed=True,
                all4_refusals_and_continuations_replayed=True, all_original_Owner_bytes_read=True,
                all52_eight_table_release_conditions_replayed=True,
                stopped_process_only=True, new_native_execution=False, Torch_executed=False,
                full_PyTorch_qualification=False, exact_Torch_error_text_qualified=False)



def save_admissions(A, output, stage, admitted):
    pins = []
    for role in ("source", "reference", "variant"):
        name = stage + "-" + role + ".json"
        raw = A.encode(admitted[role])
        A.json_report(output / name, admitted[role])
        pins.append(dict(path=name, **A.identity(raw)))
    return pins


def run_native(repository, input_path, input_sha256, installation, source_output, reference_output, output):
    A, custody, I, root, bodies, modules = bootstrap(repository, input_path, input_sha256)
    installation, output = Path(installation).absolute(), Path(output).absolute()
    source_output, reference_output = Path(source_output).absolute(), Path(reference_output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh independent finite public output")
    for other in (root, installation, source_output, reference_output):
        A.need(output != other and not output.is_relative_to(other) and not other.is_relative_to(output),
               "native evidence does not alter any original source, installation or reference")
    output.mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", complete=False,
        numeric_qualification=False, actual_HIA_execution=False, Torch_executed=False,
        reference_Torch_executed=False, full_PyTorch_qualification=False,
        source_profile=PROFILE, client_variant=VARIANT,
        source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
        target_source_version_equivalence_qualified=False, exact_Torch_error_text_qualified=False,
        source_programs=I["programs"], functional_input=dict(path=str(Path(input_path).absolute()),
            **A.identity(custody.read(Path(input_path).absolute()))),
        admission_files=[], records=[], cases=[], owners=[])
    primary, active, admitted = None, None, None
    P = modules["public_support"]
    try:
        with installed_variant(A, custody, I, installation) as V:
            admitted = admission(A, custody, I, root, bodies, modules, V, installation,
                                 source_output, reference_output)
            report["admission_files"].extend(save_admissions(A, output, "before", admitted))
            report.update(binary=admitted["binary"],
                final_client14={name: A.identity(raw) for name, raw in admitted["raw14"].items()},
                reference_files={"heaviside": admitted["reference_identity"]},
                reference_Torch_executed=True, public_plan=complete_plan(A, admitted["references"]))
            with V.open_profile(installation, profile=PROFILE) as bound:
                A.need(bound.profile == PROFILE
                       and A.same(bound.binary, admitted["binary"])
                       and A.same(bound.qualification, admitted["variant"]["qualification"]),
                       "actual factory is the same whole receipt-bound installed variant")
                report["actual_HIA_execution"] = None
                active = make_public_run(P)(A, custody, modules, bound, output)
                report["actual_HIA_execution"] = True
                for row in admitted["references"]["heaviside"].values():
                    active.case("heaviside", row, "both")
                A.need(len(active.records) == 108 and len(active.case_records) == 52,
                       "all fixed52 cases,104 primary and4 existing continuations")
                A.need(active.session.audit() is True, "original final object obligation audit")
                memory, final_owner = active.owner("final-public-heaviside-owner-before-close")
                counts = modules["release"].released(A, memory)
                report["final_owner_before_close"] = final_owner
                report["final_exact_eight_table_counts"] = counts
                active.session.close()
                A.need(active.session.closed, "actual public native process closed")
                report.update(records=active.records, cases=active.case_records,
                    owners=active.owner_records, all52_cases_complete=True,
                    public_reference_successes=100, public_refusals=4, public_recoveries=4,
                    all_input_owned_regions_unchanged=True, all4_failures_whole_owner_rollback=True,
                    original_NativeError_retained=True, all_public_handles_released=True,
                    all_geometry_holds_released=True)
            report["variant_context_closed_normally"] = True
            after = admission(A, custody, I, root, bodies, modules, V, installation,
                              source_output, reference_output)
            for role in ("source", "reference", "variant"):
                A.need(A.same(after[role], admitted[role]), "entire post-stop admission unchanged: " + role)
            report["admission_files"].extend(save_admissions(A, output, "after", after))
            report["profile_qualification_unchanged"] = True
        custody.stable()
        report["selected_input_custody"] = source_facts(
            A, custody, I, root, input_path, admitted, installation)
        report["artifacts"] = P.artifact_manifest(A, custody, output)
        raw_files = {pin["path"]: custody.read(A.relative(output, pin["path"]), pin, REPORT_LIMIT)
                     for pin in report["artifacts"] if pin["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(A, raw_files, admitted["binary"],
                                                      active.records, modules["wire"], P)
        report.update(status=STATUS, numeric_qualification=True, complete=True)
    except BaseException as error:
        primary = error
        report.update(status="FAIL_INSTALLED_PUBLIC_HEAVISIDE_FUNCTIONAL",
            numeric_qualification=False, complete=False,
            primary_failure=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if active is not None:
            try:
                active.session.close()
            except BaseException as cleanup:
                report["close_error"] = dict(type=type(cleanup).__name__, message=str(cleanup))
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records,
                          complete_current_operation_failure=active.failed_operation)
        try:
            report["artifacts"] = P.artifact_manifest(A, custody, output)
        except BaseException as retention:
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
    A.json_report(output / "REPORT.json", report)
    if primary is not None:
        raise primary
    return read_native(root, input_path, input_sha256, installation, source_output, reference_output, output)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("mode", choices=("run", "read"))
    for key in ("repository", "input", "input-sha256", "installation",
                "source-output", "reference-output", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    function = run_native if args.mode == "run" else read_native
    result = function(args.repository, args.input, args.input_sha256, args.installation,
                      args.source_output, args.reference_output, args.output)
    print(json.dumps(dict(status=result["status"], report=result["original_report"],
        cases=52, primary_calls=104, reference_successes=100, shape_refusals=4,
        continuations=4, native_operations=108, full_PyTorch_qualification=False),
        sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
