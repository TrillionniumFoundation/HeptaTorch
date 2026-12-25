#!/usr/bin/env python3
"""Ordinary power calls through the frozen fourteen-client profile; no value emulation."""
import argparse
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

SUPPORT = {
    "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
    "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
    "bytes": 23528,
    "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
}
REPORT_LIMIT = 64 << 20
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}

def load_support(repository):
    path = Path(repository).absolute() / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("complete fixed finite power support")
    module = types.ModuleType("_power_functional_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def make_public_run(P, S):
    class PowerRun(P.PublicRun):
        def __init__(self, A, custody, modules, package, binary, binary_pin, output):
            super().__init__(A, custody, modules, package, binary, binary_pin, output)
            self.current_operation = None
            self.failed_operation = None

        def invoke(self, route, left, right):
            self.A.need(route["name"] == "pow" and route["action"] == 8 and route["opcode"] == 150
                        and route["method"] in ("method", "function", "operator"),
                        "only the fixed three ordinary power call forms")
            if route["method"] == "operator":
                return left ** right
            return super().invoke(route, left, right)

        def snapshot(self, tensor, label, *, output=False):
            try:
                value, memory = super().snapshot(tensor, label, output=output)
            except BaseException:
                if output and self.current_operation is not None:
                    try:
                        retained_memory, retained_pin = self.owner(label + "-snapshot-failure")
                        retained = dict(complete_owner=retained_pin, metadata_snapshot_completed=False)
                        try:
                            retained["actual_tensor"] = retained_memory.tensor(tensor._handle)
                        except BaseException as observation:
                            retained["tensor_observation_error"] = dict(
                                type=type(observation).__name__, message=str(observation))
                        self.current_operation["actual_observed"] = self.A.decode(self.A.encode(retained))
                    except BaseException as retention:
                        self.current_operation["actual_observation_retention_error"] = dict(
                            type=type(retention).__name__, message=str(retention))
                raise
            value["version"] = value["witness"]["version_row"][2]
            value["signed_values"] = S.values(value["metadata"])
            if output and self.current_operation is not None:
                self.current_operation["actual_observed"] = self.A.decode(self.A.encode(value))
            return value, memory

        def success(self, route, expected, left, right, before, *, recovery=False):
            self.A.need(recovery is False, "this finite population has only successful ordinary values")
            self.current_operation = self.A.decode(self.A.encode(dict(
                route=route, expected_reference=expected, original_left_input=before["left"],
                original_right_input=before["right"], actual_observed=None,
                frame_start=self.session.native._attempted)))
            try:
                super().success(route, expected, left, right, before, recovery=False)
                record = self.records[-1]
                self.A.need(record["result"]["version"] == expected["version"]
                            and record["result"]["signed_values"] == expected["signed_values"],
                            "complete actual output version and signed values equal exact31a")
            except BaseException as failure:
                value = self.A.decode(self.A.encode(self.current_operation))
                value.update(primary_failure=dict(type=type(failure).__name__, message=str(failure),
                    traceback=traceback.format_exc()), frame_completed=self.session.native._completed,
                    native_numeric_qualification=False, full_PyTorch_qualification=False)
                self.failed_operation = value
                try:
                    self.A.json_report(self.output / "current-operation-failure.json", value)
                except BaseException as retention:
                    value["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
                raise
            finally:
                self.current_operation = None

        def case(self, reference):
            row = reference["input"]
            left, right, held, before = self.operands(row)
            for side in ("left", "right"):
                self.A.need(before[side]["version"] == reference[side + "_version"],
                            "exact original input version matches the actual reference")
            first = len(self.records)
            for route, expected in zip(S.routes(row), reference["results"]):
                self.A.need(route["method"] == expected["form"] and expected["status"] == "success",
                            "fixed reference form bound to exact public call")
                self.success(route, expected, left, right, before)
            memory, before_release = self.owner("power-" + row["id"] + "-before-release")
            self.unchanged(memory, before)
            handles = []
            for tensor in reversed(held):
                if tensor._handle not in handles:
                    handles.append(tensor._handle)
                    tensor.release()
            memory, after_release = self.owner("power-" + row["id"] + "-released")
            counts = self.modules["release"].released(self.A, memory)
            value = dict(input=row, actual_inputs=before, record_first=first, record_end=len(self.records),
                         before_release=before_release, after_release=after_release,
                         released_handles=handles, exact_eight_table_counts=counts,
                         all_public_and_geometry_owners_released=True)
            relative = "cases/" + row["id"] + ".json"
            raw = self.A.encode(value)
            self.A.put(self.output / relative, raw)
            self.case_records.append(dict(path=relative, **self.A.identity(raw)))
    return PowerRun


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
        if any(command[0] == 150 for command in commands):
            A.need(count == 1 and len(body) == 96, "one complete operation command without hidden payload")
            target_frames.append(number)

    A.need(len(records) == len(target_frames) == 111, "all111 public power operations")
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
    A.need(errors == [] and all(row["commands"][0][0] == 150
           and row["commands"][0][1:3] == [1, 8]
           for row in decoded if row["frame"] in target_frames),
           "all111 successful public power commands and no hidden metadata errors")
    return dict(transport=summary, full_frames=decoded, native_operation_frames=target_frames,
                actual_frames=len(decoded), primary_operations=111,
                native_operations=111, complete_transport_replayed=True,
                no_native_request_retries=True)


def read_native(repository, input_path, input_sha256, profile_root, request_path, reference_output, output):
    S = load_support(repository)
    A, custody, I, root, bodies, modules, cases = S.bootstrap(
        repository, input_path, input_sha256, "native")
    output, request_path = Path(output).absolute(), Path(request_path).absolute()
    reference_output = Path(reference_output).absolute()
    profile = S.profile_read(A, I, root, modules, profile_root)
    reference = S.inspect_reference(A, custody, I, root, modules, cases, request_path, reference_output)
    raw = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.i64-tensor-power.actual-native.v1"
           and report["status"] == "PASS_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS"
           and report["complete"] is True and report["actual_HIA_execution"] is True
           and report["Torch_executed"] is False and report["native_numeric_qualification"] is False
           and report["exact_source_reference_compared"] is True
           and report["requires_parent_oracle_admission"] is True
           and report["full_PyTorch_qualification"] is False,
           "whole native comparison retains independent parent oracle admission")
    A.need(A.same(report["profile"], S.profile_binding(A, profile))
           and A.same(report["profile_after"], report["profile"])
           and A.same(report["reference"], reference["report_pin"])
           and A.same(report["reference_request"], reference["request_pin"])
           and A.same(report["functional_input"], dict(path=str(Path(input_path).absolute()),
                   **A.identity(custody.read(Path(input_path).absolute()))))
           and A.same(report["source_runtime"], I["source_runtime"])
           and report["source_commit"] == S.COMMIT,
           "all new source/profile/client and actual reference bindings")
    binary = profile["binary"]
    custody.read(Path(binary["path"]), binary, 16 << 20)
    A.need(A.same(report["binary"], binary)
           and A.same(report["client14"], I["client14"]), "complete actual executable and fourteen clients")
    pins = report["artifacts"]
    A.need([p["path"] for p in pins] == sorted({p["path"] for p in pins})
           and A.inventory(output) == sorted(["REPORT.json"] + [p["path"] for p in pins]),
           "exact entire stopped native output tree")
    raw_files, by_name = {}, {}
    for pin in pins:
        body = custody.read(A.relative(output, pin["path"]), pin, REPORT_LIMIT)
        by_name[pin["path"]] = pin
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = body
    P = modules["public_support"]
    cache, evidence, paths = OrderedDict(), set(), set()
    for item in report["owners"]:
        A.need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
               and type(item["pointer"]) is str and str(int(item["pointer"])) == item["pointer"]
               and 0 < int(item["pointer"]) < 1 << 64
               and type(item["live"]) is int and item["live"] == 1
               and type(item["length"]) is int and 0 < item["length"] == item["raw"]["bytes"] <= REPORT_LIMIT,
               "complete actual Owner pointer/length/live/full identity")
        name = item["compressed"]["path"]
        A.need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
               and name in by_name and A.same(item["compressed"], by_name[name]),
               "all full Owner carriers belong to the retained artifact tree")
        evidence.add(A.encode(item))
        paths.add(name)
    A.need(paths == {name for name in by_name if name.startswith("owners/")},
           "all retained Owner bytes accounted for")
    def owner(item):
        A.need(A.encode(item) in evidence, "actual captured complete Owner indexed")
        name = item["compressed"]["path"]
        if name not in cache:
            zipped = custody.read(A.relative(output, name), item["compressed"], REPORT_LIMIT)
            decoder = zlib.decompressobj(31)
            body = decoder.decompress(zipped, REPORT_LIMIT + 1)
            A.need(decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""
                   and len(body) <= REPORT_LIMIT and A.same(A.identity(body), item["raw"]),
                   "whole single-stream gzip/CRC/full original Owner")
            cache[name] = modules["observer"].Memory(body)
            if len(cache) > 2:
                cache.popitem(last=False)
        else:
            cache.move_to_end(name)
        return cache[name]
    for item in report["owners"]:
        owner(item)
    def snapshot(value, output_value=False):
        memory = owner(value["owner"])
        decoded = (memory.tensor(value["handle"]) if output_value
                   else P.input_from_owner(A, memory, value["handle"]))
        metadata = {key: decoded[key] for key in META_KEYS}
        witness = P.input_witness(memory, value["handle"])
        A.need(A.same(metadata, value["metadata"]) and A.same(witness, value["witness"])
               and value["version"] == witness["version_row"][2]
               and value["signed_values"] == S.values(metadata),
               "all stopped values/layout/version and complete owned input/output regions")
        node = memory.node(memory.row(1, value["handle"])[6])
        A.need(value["storage"] == node[27] and value["version_handle"] == node[28]
               and value["incarnation"] == node[40], "entire recorded Tensor identities")
        return memory
    def unchanged(memory, before):
        for handle, value in before["input_witnesses"].items():
            A.need(A.same(P.input_witness(memory, int(handle)), value),
                   "all entire held base/alias input-owned regions unchanged")
    A.need(len(report["records"]) == 111 and len(report["cases"]) == 37,
           "all37 normal cases and111 actual native power calls retained")
    transport = verify_transport(A, raw_files, S.pin3(binary), report["records"], modules["wire"], P)
    A.need(A.same(transport, report["transport_replay"])
           and type(report["native_pid"]) is int and report["native_pid"] > 0
           and transport["transport"]["pid"] == report["native_pid"]
           and report["process"]["cwd"] == str(root), "complete actual transport and process binding")
    index, decoded_cases = 0, []
    for declared, original, case_pin in zip(cases["cases"], reference["report"]["cases"], report["cases"]):
        name = "cases/" + declared["id"] + ".json"
        A.need(case_pin["path"] == name and A.same(case_pin, by_name[name]), "ordered complete native case")
        case = A.decode(raw_files[name])
        A.need(A.same(case["input"], declared) and case["record_first"] == index,
               "complete fixed recipe and native record start")
        before = case["actual_inputs"]
        for side in ("left", "right"):
            snapshot(before[side])
            A.need(A.same(before[side]["metadata"], original[side])
                   and before[side]["version"] == original[side + "_version"],
                   "complete actual input/reference equality including version")
        unchanged(owner(before["complete_owner"]), before)
        A.need(set(before["input_witnesses"]) == {str(h) for h in case["released_handles"]}
               and len(case["released_handles"]) == len(set(case["released_handles"])),
               "every actual base and alias handle is fully witnessed and released")
        for route, expected in zip(S.routes(declared), original["results"]):
            record = report["records"][index]
            index += 1
            A.need(A.same(record["route"], route) and record["status"] == 0
                   and record["kind"] == "reference-success"
                   and record["full_input_owned_regions_unchanged"] is True
                   and record["left_handle"] == before["left"]["handle"]
                   and record["right_handle"] == before["right"]["handle"]
                   and record["expected_command"] == [150, 1, 8, record["left_handle"],
                                                      record["right_handle"], 0, 0, 0]
                   and A.same(record["expected_reference"], expected),
                   "each actual public Tensor/Tensor action8 and exact reference form")
            value = record["result"]
            memory = snapshot(value, True)
            unchanged(memory, before)
            A.need(A.same(value["metadata"], expected["default"])
                   and value["version"] == expected["version"]
                   and value["signed_values"] == expected["signed_values"],
                   "all complete actual values, shape/dtype/stride/storage and version equal exact31a")
            A.need(value["handle"] not in (record["left_handle"], record["right_handle"])
                   and value["storage"] not in {before[s]["storage"] for s in ("left", "right")}
                   and value["version_handle"] not in {before[s]["version_handle"] for s in ("left", "right")},
                   "new result owns independent Tensor/Storage/Version")
        A.need(case["record_end"] == index and case["all_public_and_geometry_owners_released"] is True,
               "whole case completion and release declaration")
        unchanged(owner(case["before_release"]), before)
        counts = modules["release"].released(A, owner(case["after_release"]))
        A.need(A.same(counts, case["exact_eight_table_counts"]), "original eight-table zero gate replayed")
        decoded_cases.append(dict(artifact=case_pin, decoded=case))
    A.need(index == 111, "every original native operation consumed")
    counts = modules["release"].released(A, owner(report["final_owner_before_close"]))
    A.need(A.same(counts, report["final_exact_eight_table_counts"])
           and report["all37_cases_complete"] is True
           and report["all_input_owned_regions_unchanged"] is True
           and report["all_public_handles_released"] is True
           and report["all_geometry_holds_released"] is True
           and report["private_client_context_closed"] is True,
           "all ordinary completion, release and client-lifetime claims independently checked")
    custody.stable()
    return dict(schema="heptatorch.i64-tensor-power.native-readback.v1",
                status="PASS_COMPLETE_POWER37_STOPPED_NATIVE_READBACK",
                report=report, original_report=dict(path=str(output / "REPORT.json"), **A.identity(raw)),
                decoded_cases=decoded_cases, complete_transport=transport, artifacts=pins,
                all111_public_calls_replayed=True, all37_eight_table_zero_conditions_replayed=True,
                all_original_Owner_bytes_read=True, actual_HIA_reexecuted=False,
                Torch_executed=False, requires_parent_oracle_admission=True,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def run_native(repository, input_path, input_sha256, profile_root, request_path, reference_output, output):
    S = load_support(repository)
    A, custody, I, root, bodies, modules, cases = S.bootstrap(
        repository, input_path, input_sha256, "native")
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(Path.cwd() == root and not output.exists() and output.parent.is_dir()
           and root / I["programs"]["native"]["path"] == Path(__file__).absolute(),
           "fresh original native output, exact program and real repository cwd")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-tensor-power.actual-native.v1",
        status="FAIL_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS", complete=False,
        actual_HIA_execution=False, Torch_executed=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        exact_source_reference_compared=False, requires_parent_oracle_admission=True,
        source_commit=S.COMMIT, source_runtime=I["source_runtime"],
        functional_input=dict(path=str(Path(input_path).absolute()),
                              **A.identity(custody.read(Path(input_path).absolute()))),
        records=[], cases=[], owners=[], primary_failure=None,
        process=dict(pid=os.getpid(), ppid=os.getppid(), cwd=str(Path.cwd())), native_pid=None)
    primary, active = None, None
    try:
        profile = S.profile_read(A, I, root, modules, profile_root)
        reference = S.inspect_reference(A, custody, I, root, modules, cases,
            Path(request_path).absolute(), Path(reference_output).absolute())
        binary = profile["binary"]
        raw14 = A.whole_tree(custody, Path(profile["client_root"]), I["client14"])
        custody.read(Path(binary["path"]), binary, 16 << 20)
        report.update(profile=S.profile_binding(A, profile), reference=reference["report_pin"],
                      reference_request=reference["request_pin"], binary=binary, client14=I["client14"])
        package_name = "_i64_power_actual_" + uuid.uuid4().hex
        with modules["client_import"].import_client(raw14, Path(profile["client_root"]), package_name) as package:
            report["actual_HIA_execution"] = None
            active = make_public_run(modules["public_support"], S)(
                A, custody, modules, package, Path(binary["path"]), binary, output)
            report["actual_HIA_execution"] = True
            report["native_pid"] = active.session.native.pid
            for row in reference["report"]["cases"]:
                active.case(row)
            A.need(len(active.records) == 111 and len(active.case_records) == 37
                   and active.session.audit() is True, "all complete real public operations and original final audit")
            memory, pin = active.owner("final-public-power-owner-before-close")
            counts = modules["release"].released(A, memory)
            report["final_owner_before_close"], report["final_exact_eight_table_counts"] = pin, counts
            active.session.close()
            A.need(active.session.closed, "actual native process closed before readback")
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records)
        A.need(not any(name == package_name or name.startswith(package_name + ".") for name in sys.modules),
               "complete private client namespace unloaded")
        after = S.profile_read(A, I, root, modules, profile_root)
        A.need(A.same(after, profile), "whole source/binary/products/client profile unchanged after actual operations")
        report["profile_after"] = S.profile_binding(A, after)
        report["artifacts"] = S.artifacts(A, custody, output)
        streams = {p["path"]: custody.read(output / p["path"], p, REPORT_LIMIT)
                   for p in report["artifacts"] if p["path"].startswith("transport/")}
        report["transport_replay"] = verify_transport(A, streams, S.pin3(binary), active.records,
                                                       modules["wire"], modules["public_support"])
        custody.stable()
        report.update(status="PASS_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS", complete=True,
            exact_source_reference_compared=True, all37_cases_complete=True,
            all_input_owned_regions_unchanged=True, all_public_handles_released=True,
            all_geometry_holds_released=True, private_client_context_closed=True)
    except BaseException as failure:
        primary = failure
        report["primary_failure"] = dict(type=type(failure).__name__, message=str(failure),
                                         traceback=traceback.format_exc())
        if active is not None:
            try:
                active.session.close()
            except BaseException as close:
                report["close_error"] = dict(type=type(close).__name__, message=str(close))
            report.update(records=active.records, cases=active.case_records, owners=active.owner_records,
                          current_operation_failure=active.failed_operation)
        A.json_report(output / "FAILURE.json", dict(primary_failure=report["primary_failure"],
            current_operation_failure=report.get("current_operation_failure"),
            complete_cases=len(report["cases"]), actual_HIA_execution=report["actual_HIA_execution"],
            native_numeric_qualification=False))
        try:
            report["artifacts"] = S.artifacts(A, custody, output)
        except BaseException as retention:
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
    A.json_report(output / "REPORT.json", report)
    if primary is not None:
        raise primary
    return read_native(root, input_path, input_sha256, profile_root, request_path, reference_output, output)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    for name in ("repository", "input", "input-sha256", "profile-root", "reference-request",
                 "reference-output", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    S = load_support(args.repository)
    A = S.utility(args.repository)
    code = 0
    try:
        function = run_native if args.mode == "run" else read_native
        result = function(args.repository, args.input, args.input_sha256, args.profile_root,
                          args.reference_request, args.reference_output, args.output)
        summary = dict(status=result["status"], original_report=result["original_report"],
                       cases=37, actual_calls=111, native_numeric_qualification=False,
                       requires_parent_oracle_admission=True)
    except BaseException as failure:
        code = 1
        summary = dict(status="FAIL_POWER_NATIVE_DRIVER", error=dict(
            type=type(failure).__name__, message=str(failure), traceback=traceback.format_exc()),
            native_numeric_qualification=False)
    print(A.encode(summary).decode(), end="", flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
