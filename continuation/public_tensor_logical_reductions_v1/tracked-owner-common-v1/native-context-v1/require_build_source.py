#!/usr/bin/env python3
"""Join complete common131 SOURCE with fresh same-job SOURCE before build tools."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/"
FIXED_INPUT = json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/admission-input.json\",\"blob_sha\":\"b495c63408576a9e7d7b7da0da41f61214fafc94\",\"bytes\":295162,\"sha256\":\"5521eb608db67e8c84d00a3b17df6af2bcbe12528ef4adbfccf6b8ded5621731\"}")
CONTEXT_SOURCE_CONTROL_NAMES = json.loads("[\"complete-actual-stopped31-source-tree\",\"only-fourteen-current-public-fields\",\"environment-mapping-is-not-a-readonly-request\",\"typed-count-refuses-same-value-float-complete_files\",\"typed-count-refuses-same-value-float-complete_directories\",\"typed-count-refuses-same-value-float-controls\",\"typed-count-refuses-same-value-float-positive_controls\",\"typed-count-refuses-same-value-float-rejection_controls\",\"typed-count-refuses-same-value-float-complete_original_supervisor_children\",\"typed-count-refuses-same-value-float-complete_original_validator_children\",\"typed-count-refuses-same-value-float-complete_original_typed_record_refusals\",\"different-actual-run\",\"different-source-input-path\",\"source-program-same-value-float\",\"reader-pid-cannot-replace-producer\",\"source-does-not-grant-native\"]")
FIXED_CONTEXT_REQUEST = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/context_request.py\",\"blob_sha\":\"2010c38663a85fdf9c8ee692094a0fe224f169cc\",\"bytes\":17831,\"sha256\":\"c0ebdc7f039ed62469f71432d51ac7910468911285fed951790f3f21b62c7fdc\"}")
CONTEXT_FIELDS = ["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP","HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"]
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
AUTH_STATUS = "PASS_CURRENT_COMMON_BUILD_SOURCE_ADMISSION_ONLY"
CONTROL_STATUS = "PASS_COMMON_BUILD_ENTRY_SOURCE_CONTROLS_ONLY"
ENTRY_SOURCE_REPORT_LIMIT = 2 << 20
ENTRY_SOURCE_REPORT_CONTROL_NAMES = ["small-complete-report","observed-complete-report-above-old-limit","old-limit-refuses-observed-complete-report","exact-two-MiB-complete-report","one-byte-over-limit-refused","symbolic-link-report-refused"]
SOURCE_OUTPUT_POLICY = json.loads("{\"schema\":\"heptatorch.common-build.closed-source-output-inventory-policy.v1\",\"producer\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py\",\"blob_sha\":\"06a9da4686db49517d9ce571e3a87d8b4a034703\",\"bytes\":62605,\"sha256\":\"012d254ab23d7edfe3d77daa7fb6d0e8cd4bd8da4019ca469c3942d0dab0a2b5\"},\"producer_function_name\":\"physical_source_controls\",\"producer_function_identity\":{\"blob_sha\":\"9abc8a6e9f654758c13d876930b6d46c2a2e9c16\",\"bytes\":1138,\"sha256\":\"f91a012ddb23154b5e713fd34e1f9809d431ccf004d87fcfff860d1a4280db3f\"},\"producer_function_complete_source\":\"def physical_source_controls(output, frontend):\\n    directory = output / \\\"physical-source-controls\\\"\\n    directory.mkdir(exist_ok=False)\\n    path = directory / \\\"complete.txt\\\"\\n    original = b\\\"complete original logical tracked SOURCE fixture\\\\n\\\"\\n    frontend.save(path, original)\\n    raw, before = whole(path, identity(original))\\n    need(raw == original and whole(path, identity(original))[1] == before,\\n         \\\"same-helper full real-file physical identity\\\")\\n    path.write_bytes(original + b\\\"changed\\\\n\\\")\\n    need(whole(path)[1] != before, \\\"a changed complete real file is not its original physical receipt\\\")\\n    changed_error = expect_failure(lambda: whole(path, identity(original)), ValueError,\\n                                   \\\"complete declared byte count\\\")\\n    link = directory / \\\"source-symlink\\\"\\n    link.symlink_to(path)\\n    link_error = expect_failure(lambda: whole(link), ValueError, \\\"canonical regular whole file\\\")\\n    return [dict(name=\\\"complete-real-file-change-is-refused\\\", status=\\\"PASS\\\", complete_error=changed_error),\\n            dict(name=\\\"actual-source-symlink-is-refused\\\", status=\\\"PASS\\\", complete_error=link_error)]\\n\\n\\n\",\"frontend\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source_controls.py\",\"blob_sha\":\"d4b62a7ada18788386a1535bf20f7a491690bdab\",\"bytes\":60796,\"sha256\":\"c02bf91b8fe3725ecad0ff2da49e0b711677de7d2e402f3050cb688cb21d02ca\"},\"report_schema\":\"heptatorch.public-logical-reductions.tracked-owner-source-report.v1\",\"report_status\":\"PASS_ACTUAL_CPYTHON_LOGICAL_TRACKED_OWNER_SOURCE_ONLY\",\"scope_roots\":[\"logical-controls\",\"controls\"],\"fixed_root_files\":[\"compile-report.json\",\"compile-stdout.txt\",\"compile-stderr.txt\",\"compile-exit.txt\",\"logical-stdout.txt\",\"logical-stderr.txt\",\"logical-exit.txt\",\"stdout.txt\",\"stderr.txt\",\"common-exit.txt\",\"source-summary.json\",\"native-entry-source/report.json\"],\"special_path\":\"logical-controls/physical-source-controls/source-symlink\",\"target_relative\":\"logical-controls/physical-source-controls/complete.txt\",\"target_complete_text\":\"complete original logical tracked SOURCE fixture\\nchanged\\n\",\"target_identity\":{\"blob_sha\":\"68642e192931dbeef4938ac96f661d5a74a87573\",\"bytes\":57,\"sha256\":\"8e338e4089ba1e9656dd0bce80a5cc8587ea2134dd94259abf28a9c73d4b5425\"},\"special_type\":\"symbolic-link\",\"follow_special_nodes\":false,\"ordinary_files_remain_canonical\":true,\"unknown_special_nodes_rejected\":true,\"all_directories_censused\":true,\"max_regular_plus_special_files\":8192,\"max_directories\":8192,\"min_regular_plus_special_files\":30,\"mutation_of_producer_output_permitted\":false}")
SOURCE_INVENTORY_CONTROL_NAMES = json.loads("[\"actual-original-rejection-producer-and-typed-positive\",\"repeat-complete-typed-inventory-stable\",\"missing-original-rejection-symlink\",\"relative-link-text\",\"changed-internal-link-target\",\"dangling-link-target\",\"unknown-symbolic-link\",\"aliased-source-directory\",\"unknown-FIFO-node\",\"rejection-link-replaced-by-file\",\"rejection-link-replaced-by-directory\",\"original-target-bytes-changed\",\"original-target-hardlink\",\"original-control-name-changed\",\"original-control-error-changed\",\"original-target-replaced-by-symlink\",\"ordinary-file-added-after-admission\",\"ordinary-file-removed-after-admission\",\"ordinary-file-replaced-with-same-bytes\",\"empty-directory-removed-after-admission\",\"symlink-replaced-with-same-target\",\"typed-snapshot-unknown-field\",\"typed-repeated-integer-value-became-float\"]")
SOURCE_INVENTORY_TYPE_PATHS = json.loads("[[\"producer\",\"bytes\"],[\"producer_function\",\"bytes\"],[\"rejected_fixture_nodes\",0,\"producer\",\"bytes\"],[\"rejected_fixture_nodes\",0,\"producer_function\",\"bytes\"],[\"rejected_fixture_nodes\",0,\"link_text_identity\",\"bytes\"],[\"rejected_fixture_nodes\",0,\"target_fact\",\"identity\",\"bytes\"],[\"rejected_fixture_nodes\",0,\"target_fact\",\"stat\",\"links\"],[\"control_report\",\"identity\",\"bytes\"],[\"control_report\",\"stat\",\"links\"]]")

def need(ok,label):
    if not ok:
        raise AssertionError("F64 no-AD mean outer build gate: "+label)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def decode(raw):
    def object_pairs(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,"no duplicate JSON object key")
            result[key]=value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant "+value)
    return json.loads(raw,object_pairs_hook=object_pairs,parse_constant=nonfinite)

def physical(path):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and path.is_file()
        and not path.is_symlink(),"canonical complete regular file "+str(path))
    def fact(info):
        return dict(device=info.st_dev,inode=info.st_ino,mode=info.st_mode,
                    links=info.st_nlink,size=info.st_size,
                    mtime_ns=info.st_mtime_ns,ctime_ns=info.st_ctime_ns)
    before=fact(path.stat())
    raw=path.read_bytes()
    need(fact(path.stat())==before and len(raw)==before["size"],"whole file stable during read "+str(path))
    return raw,dict(path=str(path),identity=identity(raw),stat=before)

def fixed(root,pin):
    need(isinstance(pin,dict) and type(pin.get("path")) is str,"whole fixed source pin")
    path=Path(pin["path"])
    need(not path.is_absolute() and path.as_posix()==pin["path"] and path.parts and all(x not in (".","..") for x in path.parts),
         "canonical repository relative input")
    raw,fact=physical(root/path)
    need(all(type(pin.get(k)) is type(fact["identity"][k]) and pin[k]==fact["identity"][k]
             for k in ("bytes","sha256","blob_sha")),"whole source three identities "+pin["path"])
    return raw,fact

def module_from_raw(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    need(spec is not None and spec.loader is not None,"original module spec")
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def error_record(error):
    return dict(type=type(error).__name__,message=str(error),
                traceback="".join(traceback.format_exception(error)))

def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
    with Path(path).open("xb") as stream:
        stream.write(raw)
    reread,fact=physical(path)
    need(reread==raw and decode(reread)==value,"complete gate report write and readback")
    return fact


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def strict_pin(pin):
    need(type(pin) is dict and set(pin) == PIN_FIELDS
         and type(pin["path"]) is str and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= 3 << 20
         and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None
         and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None,
         "one complete canonical source descriptor")
    rel = Path(pin["path"])
    need(not rel.is_absolute() and rel.parts and rel.as_posix() == pin["path"]
         and all(part not in ("", ".", "..") for part in rel.parts),
         "one normalized source path")
    return pin


def bounded(path, limit=1 << 26):
    need(type(limit) is int and 0 <= limit <= 1 << 26, "fixed complete read bound")
    need(Path(path).stat().st_size <= limit, "whole file is inside its original bound")
    raw, fact = physical(path)
    need(len(raw) <= limit, "complete bounded file")
    return raw, fact


def read_entry_source_report(path):
    """Read this full SOURCE report under its explicit two-MiB role bound."""
    return bounded(path, ENTRY_SOURCE_REPORT_LIMIT)


def exact(root, pin):
    strict_pin(pin)
    return fixed(root, pin)


def pure_context(environ, config):
    need(environ.get("GITHUB_ACTIONS") == "true"
         and environ.get("GITHUB_REPOSITORY") == config["repository"]
         and environ.get("GITHUB_REF") == config["branch"]
         and environ.get("GITHUB_WORKFLOW") == config["workflow_name"]
         and environ.get("GITHUB_JOB") == config["job"],
         "exact common build GitHub job context")
    for key, pattern in (("GITHUB_SHA", r"[0-9a-f]{40}"),
                         ("GITHUB_RUN_ID", r"[1-9][0-9]*"),
                         ("GITHUB_RUN_ATTEMPT", r"[1-9][0-9]*")):
        need(type(environ.get(key)) is str and re.fullmatch(pattern, environ[key]) is not None,
             "complete current context field " + key)
    return dict(repository=environ["GITHUB_REPOSITORY"], ref=environ["GITHUB_REF"],
                workflow=environ["GITHUB_WORKFLOW"], job=environ["GITHUB_JOB"],
                head=environ["GITHUB_SHA"], run_id=environ["GITHUB_RUN_ID"],
                attempt=environ["GITHUB_RUN_ATTEMPT"])


def configuration(fixture_raw, fixture, root, immutable):
    need(decode(fixture_raw) == fixture and type(fixture) is dict
         and fixture["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and fixture["native_execution_enabled"] is True and fixture["source_only"] is False
         and fixture["current_build_activation"]["input"] == FIXED_INPUT
         and fixture["current_build_activation"]["Runtime_admission_enabled"] is False
         and fixture["current_build_activation"]["numerical_qualification_enabled"] is False
         and fixture["numerical_bundle"] is None
         and fixture["actual_tracked_common_build"] is None
         and fixture["actual_native_admission"] is None
         and fixture["actual_current_native_suite_binding"] is None,
         "new build-only fixture, without native application qualification")
    raw, unused = exact(immutable, FIXED_INPUT)
    need(exact(root, FIXED_INPUT)[0] == raw, "both complete same-commit admission declarations")
    config = decode(raw)
    need(config["schema"] == "heptatorch.public-logical-reductions.tracked-common.current-build-source-admission-input.v1"
         and config["namespace"] == PREFIX and config["same_job_required"] is True
         and config["archive_evidence_grants_current_job_execution"] is False
         and config["source_only_controls_before_HIA"] is True
         and config["pending_actual_native_build"] is True
         and config["Runtime_admission_enabled"] is config["numerical_qualification_enabled"] is False
         and config["source_output_inventory_policy"] == SOURCE_OUTPUT_POLICY,
         "exact current build prerequisite scope")
    need(fixture["dependencies"]["current_build_source_gate"]["path"] == PREFIX + "require_build_source.py",
         "fixed source admission program role")
    for checkout in (root, immutable):
        current, unused = bounded(checkout / PREFIX / "fixture-input.json", 1 << 20)
        need(current == fixture_raw, "entire same-commit candidate fixture in both checkouts")
        own, unused = exact(checkout, fixture["dependencies"]["current_build_source_gate"])
        need(own == Path(__file__).read_bytes(), "whole actual current source gate in both checkouts")
    return config


def current_request_module(root):
    raw, unused = exact(root, FIXED_CONTEXT_REQUEST)
    return module_from_raw(raw, Path(root) / FIXED_CONTEXT_REQUEST["path"],
                           "common_complete_actual_context_request")


def current_public_context(root, *, supervised_context=None):
    if supervised_context is None:
        fields = {key: os.environ[key] for key in CONTEXT_FIELDS}
    else:
        request = current_request_module(root)
        verified = request.verify_request(supervised_context)
        need(verified["status"] == "PASS_COMPLETE_PRODUCTION_PARENT_CONTEXT_ONLY",
             "entire actual parent or child request verification")
        fields = dict(verified["context"])
    need(type(fields) is dict and set(fields) == set(CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in fields.values()),
         "only fourteen complete actual public job context fields")
    return fields


def complete_context_source_value(value, config, fields):
    declaration = config["current_supervised_context"]
    need(type(value) is dict
         and value["schema"] == "heptatorch.actual-parent-context.complete-stopped-source-readback.v1"
         and value["status"] == "PASS_COMPLETE_STOPPED_CONTEXT_SOURCE_READBACK_ONLY"
         and source_typed_equal(value["current_public_context"], fields)
         and source_typed_equal(value["source_program"], declaration["source_program"])
         and source_typed_equal(value["source_input"], declaration["source_input"]),
         "entire same-job stopped context SOURCE readback identity")
    for key, expected in (
            ("complete_files", 369), ("complete_directories", 124),
            ("controls", 31), ("positive_controls", 3), ("rejection_controls", 28),
            ("complete_original_supervisor_children", 30),
            ("complete_original_validator_children", 30),
            ("complete_original_typed_record_refusals", 10)):
        need(type(value[key]) is int and value[key] == expected,
             "exact complete stopped context SOURCE count " + key)
    need(value["before_after_all_files_equal"] is True
         and value["original_parent_required_live"] is False
         and value["new_reader_PID_substituted_for_original_parent"] is False
         and value["actual_CPython"] is value["actual_file_IO"] is value["source_only"] is True
         and all(value[key] is False for key in (
             "actual_native", "actual_Torch", "actual_HIA_compiler",
             "Runtime_constructed", "Tensor_constructed", "Owner_constructed",
             "native_qualification_granted", "numerical_qualification_granted", "full_PyTorch_qualification")),
         "complete original stopped SOURCE evidence never grants native authority")
    return value


def read_current_context_source(config, immutable, source, *, supervised_context=None):
    fields = current_public_context(immutable, supervised_context=supervised_context)
    declaration = config["current_supervised_context"]
    pin = declaration["source_reader"]
    raw, reader_fact = exact(immutable, pin)
    reader = module_from_raw(raw, immutable / pin["path"], "whole_stopped_context_SOURCE_reader")
    value = reader.read_stopped_source(immutable, source / declaration["source_output_relative"],
                                      current_context=fields)
    complete_context_source_value(value, config, fields)
    need(exact(immutable, pin)[1] == reader_fact,
         "complete stopped SOURCE reader unchanged through every file and control")
    return value


def read_saved_context_source(config, immutable, source, *, supervised_context=None):
    declaration = config["current_supervised_context"]
    value = read_current_context_source(config, immutable, source, supervised_context=supervised_context)
    raw, fact = bounded(source / declaration["entry_readback_relative"])
    need(source_typed_equal(decode(raw), value),
         "entire independently repeated stopped context SOURCE tree equals saved readback")
    terminals = {}
    for role in ("stdout", "stderr", "exit"):
        data, terminal_fact = bounded(source / declaration["source_" + role + "_relative"])
        terminals[role] = terminal_fact
        if role == "stdout":
            expected = dict(status=value["original_main_report"]["value"]["status"],
                control_count=31, actual_original_supervisor_children=30,
                complete_report=value["original_main_report"]["fact"]["identity"],
                actual_native=False, actual_Torch=False)
            summaries = []
            for row in value["original_main_report"]["value"]["controls"]:
                details = row["details"]
                if details.get("actual_child_launched") is True:
                    child = details["complete_child_value"]
                    child_fact = details["complete_child_report"]
                    summary = dict(status=child["status"], case=row["name"],
                        report=child_fact["identity"], actual_native=False, actual_Torch=False)
                    line = (json.dumps(summary, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
                    need(identity(line) == details["complete_stdout"]["identity"]
                         and len(line) == details["complete_original_supervisor"]["stdout_bytes"]
                         and identity(line)["sha256"] == details["complete_original_supervisor"]["stdout_sha256"],
                         "entire original mirrored child stdout agrees with child report and original supervisor")
                    summaries.append(line)
            need(len(summaries) == 30, "every original supervised context child stdout retained in plan order")
            summaries.append((json.dumps(expected, sort_keys=True, allow_nan=False) + "\n").encode("utf-8"))
            need(data == b"".join(summaries),
                 "whole parent stdout retains every original thirty mirrored child line and final parent summary")
        elif role == "stderr":
            need(data == b"", "complete original context SOURCE parent stderr is empty")
        else:
            need(data == b"0\n", "actual context SOURCE parent exited zero")
    return dict(reader=declaration["source_reader"], saved_readback=fact,
                complete_readback=value, complete_original_parent_terminal=terminals)


def context(config, native_root, immutable_root, *, supervised_context=None):
    fields = current_public_context(native_root, supervised_context=supervised_context)
    ctx = pure_context(fields, config)
    workspace = Path(fields["GITHUB_WORKSPACE"])
    temp = Path(fields["RUNNER_TEMP"])
    need(workspace.is_absolute() and workspace.resolve(strict=True) == workspace
         and temp.is_absolute() and temp.resolve(strict=True) == temp
         and workspace.is_dir() and temp.is_dir(), "canonical original workspace and runner temp")
    layout = config["checkout_layout"]
    need(native_root == workspace / layout["active_relative"]
         and immutable_root == workspace / layout["immutable_relative"]
         and native_root.resolve(strict=True) == native_root
         and immutable_root.resolve(strict=True) == immutable_root
         and len({native_root, immutable_root, workspace, workspace / layout["upstream_relative"]}) == 4,
         "distinct original canonical, active, immutable and toolchain roots")
    heads = {}
    for role, checkout, commit in (
            ("legacy", workspace, layout["legacy_commit"]),
            ("active", native_root, ctx["head"]),
            ("immutable", immutable_root, ctx["head"]),
            ("upstream", workspace / layout["upstream_relative"], layout["upstream_commit"])):
        need(checkout.is_dir() and not checkout.is_symlink()
             and (checkout / ".git").is_dir() and not (checkout / ".git").is_symlink(),
             "complete real checkout " + role)
        raw, fact = bounded(checkout / ".git/HEAD", 128)
        need(raw == (commit + "\n").encode("ascii"), "exact detached checkout " + role)
        heads[role] = fact
    source = temp / ("heptatorch-logical-tracked-common-source-" + ctx["run_id"] + "-" + ctx["attempt"])
    need(source.is_dir() and not source.is_symlink() and source.resolve(strict=True) == source
         and fields.get("HIA_COMMON_SOURCE_DIR") == str(source)
         and all(checkout not in source.parents for checkout in (workspace, native_root, immutable_root)),
         "one fresh current run SOURCE directory outside every checkout")
    ctx.update(workspace=str(workspace), runner_temp=str(temp), native_root=str(native_root),
               immutable_root=str(immutable_root), source_directory=str(source), complete_detached_heads=heads)
    return ctx, source


def declared(config, fixture, fixture_raw):
    rows = {}
    def add(pin):
        strict_pin(pin)
        need(pin["path"] not in rows or rows[pin["path"]] == pin,
             "no conflicting current source physical identity")
        rows[pin["path"]] = pin
    for pin in config["files"]:
        add(pin)
    need(len(rows) == config["complete_fixed_file_count"] == 878
         and sum(path.endswith(".py") for path in rows) == config["complete_fixed_Python_file_count"] == 340,
         "all current admission inputs and Python sources")
    add(FIXED_INPUT)
    for pin in fixture["programs"].values():
        add(pin)
    add(fixture["dependencies"]["current_build_source_gate"])
    add(fixture["dependencies"]["current_build_source_controls"])
    add(dict(path=PREFIX + "fixture-input.json", **identity(fixture_raw)))
    return rows


def complete_parts(parts, bound, expected, offset_key, expected_count):
    need(type(parts) is list and len(parts) == expected_count, "every ordered complete part")
    bodies = []
    offset = 0
    for ordinal, row in enumerate(parts):
        need(row["ordinal"] == ordinal and row[offset_key] == offset
             and 0 < row["pin"]["bytes"] <= 400000, "exact part ordinal, byte offset and bound")
        raw = bound(row["pin"])
        bodies.append(raw)
        offset += len(raw)
    whole = b"".join(bodies)
    need(identity(whole) == expected and offset == expected["bytes"], "all original bytes and all three whole identities")
    return whole


def historical(config, bound):
    gate = decode(bound(config["complete_prior_actual_SOURCE_gate"]))
    need(gate == config["prior_gate_expected"]
         and gate["status"] == "PASS_ACTUAL_COMMON131_COMPLETE_SOURCE_REPORTS_AND_SEMANTIC_RELATIONS_NATIVE_HELD"
         and gate["complete_semantic_check_count"] == 16894
         and gate["targeted_refusal_control_count"] == 30
         and gate["current_SOURCE_prerequisite_met"] is True
         and gate["current_native_activation_granted"] is gate["native_qualification_granted"]
             is gate["numerical_qualification_granted"] is gate["full_PyTorch_qualification"] is False,
         "whole reviewed prior SOURCE gate grants no current native result")
    manifest = decode(bound(config["complete_prior_actual_SOURCE_reports"]))
    need(manifest["source_head"] == gate["source_head"]
         and manifest["source_run_id"] == gate["source_run"]
         and manifest["source_job_id"] == gate["source_job"]
         and len(manifest["reports"]) == 4,
         "one closed exact four-report original source artifact")
    reports = {}
    pins = []
    for row, expected in zip(manifest["reports"], config["prior_report_expected"]):
        need(row["role"] == expected["role"] and row["member"] == expected["member"]
             and row["identity"] == expected["identity"]
             and row["part_count"] == expected["expected_parts"], "all four original report roles")
        raw = complete_parts(row["parts"], bound, expected["identity"], "offset", expected["expected_parts"])
        reports[row["role"]] = decode(raw)
        pins.append(dict(role=row["role"], identity=identity(raw), parts=len(row["parts"])))
    need(sum(row["identity"]["bytes"] for row in pins) == 11074369
         and sum(row["parts"] for row in pins) == 29, "all original report bytes and all29 physical parts")
    review_manifest = decode(bound(config["complete_prior_review_manifest"]))
    raw = complete_parts(review_manifest["parts"], bound, gate["complete_semantic_review_identity"], "byte_offset", 9)
    review = decode(raw)
    need(review["status"] == "PASS_WHOLE_ACTUAL_COMMON131_FOUR_REPORT_SOURCE_RELATIONS_NATIVE_HELD"
         and review["total_check_count"] == 16894 and review["complete_report_count"] == 4
         and review["complete_original_report_bytes"] == 11074369
         and review["source_only"] is True
         and review["actual_HIA_compiler"] is review["actual_native"] is review["actual_Torch"] is False,
         "complete prior semantic review and original integer-bearing JSON bytes")
    need(reports["common"]["complete_fresh_logical_source_report"]["identity"] == pins[1]["identity"]
         and reports["common"]["complete_fresh_owner_source_report"]["identity"] == pins[2]["identity"]
         and reports["common"]["complete_source_readmission_outputs"]["complete-source-readmission.json"]["identity"] == pins[3]["identity"],
         "all original common-to-logical/tracked/readmission complete identities")
    return dict(gate=config["complete_prior_actual_SOURCE_gate"], reports=pins,
                complete_review=identity(raw), complete_checks=16894, targeted_refusals=30,
                archived_reports_used_as_same_job_results=False, numerical_qualification_granted=False)


def original_reader(root, source_input, pipeline):
    PIN_FIELDS = pipeline.PIN_FIELDS
    need, physical, identity, wanted = pipeline.need, pipeline.physical, pipeline.identity, pipeline.wanted
    registry = {pin["path"]: pin for pin in source_input["files"]}
    facts, raws = {}, {}
    def read(pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS)
             and registry.get(pin["path"]) == pin, "exact bound source input")
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and all(part not in (".", "..", "") for part in rel.parts), "normalized source path")
        raw, fact = physical(root / rel, 3 << 20)
        need(identity(raw) == wanted(pin), "all three complete fixed source identities")
        need(pin["path"] not in facts or facts[pin["path"]] == fact,
             "every repeated source read is physically unchanged")
        facts[pin["path"]], raws[pin["path"]] = fact, raw
        return raw
    return read, facts, raws


def source_typed_equal(left, right):
    """Exact JSON model equality, including every repeated integer's Python type."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(source_typed_equal(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(source_typed_equal(a, b) for a, b in zip(left, right))
    return left == right


def source_output_lstat(path):
    info = os.lstat(path)
    return dict(device=info.st_dev, inode=info.st_ino, mode=info.st_mode, links=info.st_nlink,
                size=info.st_size, mtime_ns=info.st_mtime_ns, ctime_ns=info.st_ctime_ns)


def source_rejection_controls(source):
    target = str(source / SOURCE_OUTPUT_POLICY["target_relative"])
    link = str(source / SOURCE_OUTPUT_POLICY["special_path"])
    return [
        dict(name="complete-real-file-change-is-refused", status="PASS",
             complete_error=dict(type="ValueError",
                 message="public collector SOURCE: complete declared byte count " + target)),
        dict(name="actual-source-symlink-is-refused", status="PASS",
             complete_error=dict(type="ValueError",
                 message="public collector SOURCE: canonical regular whole file " + link)),
    ]


def source_inventory_value(value, source):
    """Validate the entire saved typed census without following any special node."""
    policy = SOURCE_OUTPUT_POLICY
    need(type(value) is dict and set(value) == {
        "schema", "source_directory", "producer", "producer_function", "scope_roots", "fixed_root_files",
        "directories", "regular_files", "rejected_fixture_nodes", "control_report", "control_rows",
        "regular_file_count", "directory_count", "rejected_fixture_count", "node_count"},
        "complete typed SOURCE inventory schema")
    need(value["schema"] == "heptatorch.common-build.complete-typed-source-output-inventory.v1"
         and value["source_directory"] == str(source)
         and source_typed_equal(value["producer"], policy["producer"])
         and source_typed_equal(value["producer_function"], policy["producer_function_identity"])
         and source_typed_equal(value["scope_roots"], policy["scope_roots"])
         and source_typed_equal(value["fixed_root_files"], policy["fixed_root_files"]),
         "exact typed SOURCE inventory origin and scope")
    def relative(name):
        need(type(name) is str, "typed SOURCE path string")
        rel = Path(name)
        need(rel.parts and not rel.is_absolute() and rel.as_posix() == name
             and all(part not in ("", ".", "..") for part in rel.parts),
             "canonical typed SOURCE relative path")
        return rel
    def in_tree(name):
        return any(name == root or name.startswith(root + "/") for root in policy["scope_roots"])
    def stat_value(value, kind):
        need(type(value) is dict and set(value) == {
            "device", "inode", "mode", "links", "size", "mtime_ns", "ctime_ns"}
             and all(type(x) is int for x in value.values())
             and value["device"] >= 0 and value["inode"] > 0 and value["links"] > 0
             and value["size"] >= 0 and stat.S_IFMT(value["mode"]) == kind,
             "complete exact typed SOURCE lstat")
    def identity_value(value):
        need(type(value) is dict and set(value) == {"blob_sha", "bytes", "sha256"}
             and type(value["bytes"]) is int and 0 <= value["bytes"] <= 1 << 26
             and type(value["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"])
             and type(value["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]),
             "complete typed SOURCE byte identity")
    dirs, regular, special = value["directories"], value["regular_files"], value["rejected_fixture_nodes"]
    need(type(dirs) is type(regular) is type(special) is list
         and 2 <= len(dirs) <= policy["max_directories"]
         and policy["min_regular_plus_special_files"] <= len(regular) + len(special)
             <= policy["max_regular_plus_special_files"]
         and len(special) == 1,
         "complete bounded typed SOURCE node population")
    dir_map = {}
    fixed_parents = {str(Path(name).parent) for name in policy["fixed_root_files"]}
    for row in dirs:
        need(type(row) is dict and set(row) == {"relative", "stat"}, "complete SOURCE directory record")
        relative(row["relative"])
        need(in_tree(row["relative"]) or row["relative"] in fixed_parents,
             "SOURCE directory belongs to the complete declared scope")
        need(row["relative"] not in dir_map, "unique SOURCE directory")
        stat_value(row["stat"], stat.S_IFDIR)
        dir_map[row["relative"]] = row["stat"]
    need([row["relative"] for row in dirs] == sorted(dir_map)
         and all(root in dir_map for root in policy["scope_roots"]),
         "whole ordered SOURCE directory census")
    file_map = {}
    for row in regular:
        need(type(row) is dict and set(row) == {"relative", "fact"}, "complete ordinary SOURCE output descriptor")
        rel = relative(row["relative"])
        need((in_tree(row["relative"]) or row["relative"] in policy["fixed_root_files"])
             and row["relative"] != policy["special_path"]
             and row["relative"] not in file_map and row["relative"] not in dir_map,
             "unique scoped ordinary SOURCE output")
        fact = row["fact"]
        need(type(fact) is dict and set(fact) == {"path", "identity", "stat"}
             and fact["path"] == str(source / rel), "whole ordinary SOURCE physical receipt")
        identity_value(fact["identity"])
        stat_value(fact["stat"], stat.S_IFREG)
        need(fact["stat"]["size"] == fact["identity"]["bytes"], "ordinary SOURCE full byte population")
        parent = rel.parent.as_posix()
        need(parent == "." or parent in dir_map, "every ordinary SOURCE parent retained")
        file_map[row["relative"]] = fact
    need([row["relative"] for row in regular] == sorted(file_map)
         and all(name in file_map for name in policy["fixed_root_files"])
         and policy["target_relative"] in file_map,
         "all ordered ordinary SOURCE outputs and original fixed files")
    row = special[0]
    need(type(row) is dict and set(row) == {
        "relative", "kind", "stat", "link_text", "link_text_identity",
        "target_relative", "target_fact", "producer", "producer_function", "control_name"},
        "complete rejected fixture node record")
    need(row["relative"] == policy["special_path"] and row["kind"] == "symbolic-link"
         and row["relative"] not in file_map and row["relative"] not in dir_map
         and relative(row["relative"]).parent.as_posix() in dir_map,
         "only the exact original rejected fixture node")
    stat_value(row["stat"], stat.S_IFLNK)
    expected_link = str(source / policy["target_relative"])
    need(row["stat"]["links"] == 1 and row["link_text"] == expected_link
         and source_typed_equal(row["link_text_identity"], identity(os.fsencode(expected_link)))
         and row["stat"]["size"] == len(os.fsencode(expected_link))
         and row["target_relative"] == policy["target_relative"]
         and source_typed_equal(row["target_fact"], file_map[policy["target_relative"]])
         and source_typed_equal(row["target_fact"]["identity"], policy["target_identity"])
         and row["target_fact"]["stat"]["links"] == 1,
         "exact original rejected fixture link and complete target bytes")
    need(source_typed_equal(row["producer"], policy["producer"])
         and source_typed_equal(row["producer_function"], policy["producer_function_identity"])
         and row["control_name"] == "actual-source-symlink-is-refused"
         and source_typed_equal(value["control_rows"], source_rejection_controls(source))
         and source_typed_equal(value["control_report"], file_map["logical-controls/source-report.json"]),
         "complete original rejection producer controls and physical report")
    for name in dir_map:
        parent = Path(name).parent.as_posix()
        need(parent == "." or parent in dir_map, "every SOURCE directory parent retained")
    need(type(value["regular_file_count"]) is type(value["directory_count"]) is
         type(value["rejected_fixture_count"]) is type(value["node_count"]) is int
         and value["regular_file_count"] == len(regular)
         and value["directory_count"] == len(dirs) and value["rejected_fixture_count"] == 1
         and value["node_count"] == len(dirs) + len(regular) + 1,
         "every complete typed SOURCE node counted exactly once")
    return value


def source_inventory(source):
    """Retain the one producer-owned rejection symlink as data; never follow it."""
    policy = SOURCE_OUTPUT_POLICY
    source = Path(source)
    need(source.is_absolute() and source.resolve(strict=True) == source
         and source.is_dir() and not source.is_symlink(), "one canonical SOURCE output root")
    def scan():
        directories, files, special = {}, {}, {}
        def directory(path):
            name = path.relative_to(source).as_posix()
            before = source_output_lstat(path)
            need(stat.S_ISDIR(before["mode"]) and not path.is_symlink()
                 and path.resolve(strict=True) == path,
                 "no aliased SOURCE directory " + name)
            need(name not in directories or directories[name] == before,
                 "stable complete SOURCE directory during traversal")
            directories[name] = before
        def ordinary(path):
            name = path.relative_to(source).as_posix()
            need(name != policy["special_path"], "original rejection fixture must remain a symlink")
            before = source_output_lstat(path)
            need(stat.S_ISREG(before["mode"]) and not path.is_symlink()
                 and path.resolve(strict=True) == path,
                 "unknown special SOURCE node " + name)
            raw, fact = bounded(path)
            need(source_output_lstat(path) == before == fact["stat"],
                 "ordinary SOURCE output stable through full read")
            need(name not in files, "unique complete ordinary SOURCE output")
            files[name] = fact
        def walk_error(error):
            raise error
        for root in policy["scope_roots"]:
            base = source / root
            directory(base)
            for parent, names, members in os.walk(base, topdown=True, onerror=walk_error, followlinks=False):
                names.sort()
                members.sort()
                directory(Path(parent))
                for name in names:
                    directory(Path(parent) / name)
                for name in members:
                    path = Path(parent) / name
                    relative = path.relative_to(source).as_posix()
                    before = source_output_lstat(path)
                    if stat.S_ISLNK(before["mode"]):
                        need(relative == policy["special_path"] and relative not in special,
                             "unknown special SOURCE node " + relative)
                        text = os.readlink(path)
                        after = source_output_lstat(path)
                        need(before == after and before["links"] == 1
                             and text == str(source / policy["target_relative"])
                             and before["size"] == len(os.fsencode(text)),
                             "exact original rejected fixture link text and stable lstat")
                        special[relative] = dict(relative=relative, kind="symbolic-link", stat=before,
                            link_text=text, link_text_identity=identity(os.fsencode(text)),
                            target_relative=policy["target_relative"], producer=policy["producer"],
                            producer_function=policy["producer_function_identity"],
                            control_name="actual-source-symlink-is-refused")
                    else:
                        ordinary(path)
        for name in policy["fixed_root_files"]:
            path = source / name
            parent = path.parent
            while parent != source:
                directory(parent)
                parent = parent.parent
            ordinary(path)
        need(set(special) == {policy["special_path"]}, "the exact original rejection fixture is present")
        need(policy["target_relative"] in files, "complete rejected fixture target retained")
        target_raw, target_fact = bounded(source / policy["target_relative"])
        need(target_raw == policy["target_complete_text"].encode("utf-8")
             and identity(target_raw) == policy["target_identity"]
             and target_fact == files[policy["target_relative"]] and target_fact["stat"]["links"] == 1,
             "exact original rejection fixture target bytes and single physical link")
        special[policy["special_path"]]["target_fact"] = target_fact
        logical_raw, logical_fact = bounded(source / "logical-controls/source-report.json")
        logical = decode(logical_raw)
        need(logical["schema"] == policy["report_schema"] and logical["status"] == policy["report_status"]
             and logical["real_file_source_controls"] == 2
             and logical["real_file_controls"] == source_rejection_controls(source)
             and logical_fact == files["logical-controls/source-report.json"],
             "complete actual original rejection producer controls")
        for name, saved in directories.items():
            need(source_output_lstat(source / name) == saved,
                 "whole SOURCE directory stable after every output read")
        result = dict(schema="heptatorch.common-build.complete-typed-source-output-inventory.v1",
            source_directory=str(source), producer=policy["producer"],
            producer_function=policy["producer_function_identity"],
            scope_roots=policy["scope_roots"], fixed_root_files=policy["fixed_root_files"],
            directories=[dict(relative=name, stat=directories[name]) for name in sorted(directories)],
            regular_files=[dict(relative=name, fact=files[name]) for name in sorted(files)],
            rejected_fixture_nodes=[special[name] for name in sorted(special)],
            control_report=logical_fact, control_rows=logical["real_file_controls"],
            regular_file_count=len(files), directory_count=len(directories), rejected_fixture_count=len(special),
            node_count=len(files)+len(directories)+len(special))
        return source_inventory_value(result, source)
    before, after = scan(), scan()
    need(source_typed_equal(before, after), "every typed SOURCE node and full ordinary byte receipt unchanged across both scans")
    return before


def recheck_source_inventory(source, expected):
    source_inventory_value(expected, source)
    current = source_inventory(source)
    need(source_typed_equal(current, expected), "whole current SOURCE topology, special data and ordinary bytes unchanged")
    return current


def fresh(config, immutable, source, bound):
    checker_raw = bound(config["current_source"]["checker"])
    need(Path.cwd().resolve(strict=True) == immutable,
         "fresh common checker executes only in its fixed immutable checkout")
    namespace = {"__name__": "common_build_exact_fresh_source_checker",
                 "__file__": str(immutable / config["current_source"]["checker"]["path"])}
    exec(compile(checker_raw, namespace["__file__"], "exec", dont_inherit=True, optimize=0), namespace)
    current = config["current_source"]
    pipeline_raw = bound(current["pipeline"])
    pipeline = module_from_raw(pipeline_raw, immutable / current["pipeline"]["path"], "common_build_original_pipeline")
    source_input = decode(bound(current["pipeline_input"]))
    read, facts, raws = original_reader(immutable, source_input, pipeline)
    need(len(source_input["files"]) == 767, "fixed767 current common inputs")
    for pin in source_input["files"]:
        read(pin)
    report_raw, report_fact = bounded(source / "controls/source-report.json")
    report = decode(report_raw)
    need(report["complete_inputs"] == source_input["files"]
         and report["complete_physical_readbacks"] == [facts[path] for path in sorted(facts)]
         and report["complete_compiled_python"] == [p for p in source_input["files"] if p["path"].endswith(".py")],
         "every common input is the actual unchanged same-job file")
    logical_raw, logical_fact = bounded(source / "logical-controls/source-report.json")
    logical = decode(logical_raw)
    L = decode(bound(current["logical_input"]))
    logical_program_raw = bound(current["logical_program"])
    producer_body = SOURCE_OUTPUT_POLICY["producer_function_complete_source"].encode("utf-8")
    need(current["logical_program"] == SOURCE_OUTPUT_POLICY["producer"]
         and identity(producer_body) == SOURCE_OUTPUT_POLICY["producer_function_identity"]
         and logical_program_raw.count(producer_body) == 1,
         "whole original source-rejection producer and complete function bytes")
    logical_program = module_from_raw(logical_program_raw,
        immutable / current["logical_program"]["path"], "common_build_original_logical_source")
    logical_program.validate_complete_report(logical, L, read, source / "logical-controls")
    for pin in L["files"]:
        read(pin)
        unused, current_fact = logical_program.whole(immutable / pin["path"], pin)
        expected = dict(pin=pin, fact=current_fact)
        need(logical["complete_fixed_inputs_before"][str(immutable / pin["path"])] == expected
             and logical["complete_fixed_inputs_after"][str(immutable / pin["path"])] == expected,
             "all679 complete logical custody facts still bind this current checkout")
    owner_raw, owner_fact = bounded(source / "logical-controls/tracked-owner-source/source-report.json")
    owner = decode(owner_raw)
    owner_summary = logical_program.validate_tracked_report(owner, decode(bound(current["tracked_input"])))
    need(owner_summary == report["complete_fresh_owner_source_summary"],
         "the complete tracked producer result has its exact current consumer summary")
    for row in owner["complete_source_inputs"]:
        read(row["pin"])
        need(facts[row["pin"]["path"]]["physical"] == row["physical"],
             "all144 complete tracked source physical inputs")
    admission = module_from_raw(bound(current["admission"]),
        immutable / current["admission"]["path"], "common_build_original_complete_readmission")
    old_fixture = decode(read(current["fixture"]))
    controls = admission.source_descriptor_controls(read)
    need(controls == report["complete_ancestor_descriptor_controls"],
         "all12 descriptor groups,73 positive and646 refusals re-executed with the original reader")
    readmission_raw, readmission_fact = bounded(source / "controls/complete-source-readmission.json")
    readmission = admission.verify_union(immutable, old_fixture["union_source_inputs"], read)
    need(readmission == decode(readmission_raw),
         "the complete original common admission is recomputed and equals every saved readmission field")
    need(readmission["exact_ancestor_descriptor_readback"]["actual_decorated_request_count"] == 555
         and len(readmission["complete_input_pins"]) == 426,
         "all555 exact ancestor callbacks and426 complete readmission inputs")
    need(report["complete_source_readmission_outputs"]["complete-source-readmission.json"]["identity"] == identity(readmission_raw),
         "the common result binds the entire independently reconsumed readmission")
    for name in ("compile-exit.txt", "logical-exit.txt", "common-exit.txt"):
        need(bounded(source / name, 32)[0] == b"0\n", "complete original successful process exit " + name)
    for name in ("compile-stderr.txt", "logical-stderr.txt", "stderr.txt"):
        need(bounded(source / name)[0] == b"", "original SOURCE stderr is completely empty " + name)
    control_raw, control_fact = read_entry_source_report(source / config["source_controls_relative"])
    control_report = decode(control_raw)
    need(control_report["status"] == CONTROL_STATUS
         and control_report["actual_CPython"] is True
         and control_report["actual_HIA_compiler"] is control_report["actual_native"] is control_report["actual_Torch"] is False
         and control_report["all_controls_passed"] is True
         and control_report["control_count"] == len(control_report["controls"]) == 64
         and all(row["status"] == "PASS" for row in control_report["controls"])
         and control_report["admission_input"] == FIXED_INPUT
         and control_report["fixture"] == identity(bounded(immutable / PREFIX / "fixture-input.json", 1 << 20)[0]),
         "new actual entry guards and fixed-current binding controls precede authorization")
    report_bound = control_report["complete_report_boundary_controls"]
    need(report_bound["schema"] == "heptatorch.common-build.entry-report-boundary-controls.v1"
         and report_bound["status"] == "PASS_COMPLETE_ENTRY_REPORT_BOUNDARY_SOURCE_ONLY"
         and type(report_bound["maximum_bytes"]) is int
         and report_bound["maximum_bytes"] == ENTRY_SOURCE_REPORT_LIMIT
         and report_bound["original_reader_maximum_bytes"] == 1 << 20
         and report_bound["original_observed_bytes"] == 1052768
         and report_bound["control_count"] == len(report_bound["controls"]) == 6
         and [row["name"] for row in report_bound["controls"]] == ENTRY_SOURCE_REPORT_CONTROL_NAMES
         and all(row["status"] == "PASS" and type(row["positive"]) is bool
                 for row in report_bound["controls"])
         and report_bound["positive_count"] == sum(row["positive"] for row in report_bound["controls"]) == 3
         and report_bound["rejection_count"] == 3
         and report_bound["actual_CPython"] is report_bound["actual_file_IO"] is True
         and report_bound["actual_native"] is report_bound["actual_Torch"] is
             report_bound["native_qualification_granted"] is False,
         "complete report role bound has all six real-file controls")
    typed_controls = control_report["typed_inventory_controls"]
    need(typed_controls["schema"] == "heptatorch.common-build.typed-source-inventory-controls.v1"
         and typed_controls["status"] == "PASS_ACTUAL_TYPED_SOURCE_INVENTORY_CONTROLS_ONLY"
         and typed_controls["control_count"] == len(typed_controls["controls"]) == 23
         and [row["name"] for row in typed_controls["controls"]] == SOURCE_INVENTORY_CONTROL_NAMES
         and all(row["status"] == "PASS" for row in typed_controls["controls"])
         and typed_controls["positive_count"] == 2 and typed_controls["rejection_count"] == 21
         and typed_controls["same_value_integer_type_refusal_count"] == 9
         and typed_controls["producer"] == SOURCE_OUTPUT_POLICY["producer"]
         and typed_controls["producer_function"] == SOURCE_OUTPUT_POLICY["producer_function_identity"]
         and typed_controls["actual_CPython"] is typed_controls["actual_file_IO"] is True
         and typed_controls["actual_native"] is typed_controls["actual_Torch"] is
             typed_controls["native_qualification_granted"] is False,
         "all23 actual original-producer typed inventory controls before any build authority")
    repeated = typed_controls["controls"][-1]["variants"]
    need(len(repeated) == 9 and [row["path"] for row in repeated] == SOURCE_INVENTORY_TYPE_PATHS
         and all(row["status"] == "PASS" and row["source_type"] == "int" and row["mutant_type"] == "float"
                 and row["unchanged_numeric_value"] is True for row in repeated),
         "all nine exact same-value repeated integer type refusals actually retained")
    context_controls = control_report["complete_context_source_controls"]
    need(context_controls["schema"] == "heptatorch.common-build.complete-context-source-controls.v1"
         and context_controls["status"] == "PASS_COMPLETE_CONTEXT_SOURCE_BINDING_CONTROLS_ONLY"
         and type(context_controls["control_count"]) is int
         and context_controls["control_count"] == len(context_controls["controls"]) == 16
         and [row["name"] for row in context_controls["controls"]] == CONTEXT_SOURCE_CONTROL_NAMES
         and all(row["status"] == "PASS" and type(row["positive"]) is bool for row in context_controls["controls"])
         and context_controls["positive_count"] == sum(row["positive"] for row in context_controls["controls"]) == 2
         and context_controls["rejection_count"] == 14
         and context_controls["actual_CPython"] is context_controls["actual_file_IO"] is True
         and context_controls["actual_native"] is context_controls["actual_Torch"] is
             context_controls["native_qualification_granted"] is False,
         "all16 actual whole context SOURCE binding controls preserve both positives and14 refusals")
    workflow_path = immutable / config["workflow_path"]
    workflow_raw, workflow_fact = bounded(workflow_path, 1 << 20)
    fields = current_public_context(immutable)
    active_workflow_raw, active_workflow_fact = bounded(Path(fields["GITHUB_WORKSPACE"]) / ".native-active" /
        config["workflow_path"], 1 << 20)
    need(workflow_raw == active_workflow_raw
         and control_report["whole_current_workflow"] == workflow_fact
         and type(control_report["complete_current_embedded_count"]) is int
         and control_report["complete_current_embedded_count"] == len(control_report["complete_current_embedded"]) >= 4
         and control_report["complete_original_embedded_count"] == 4
         and source_typed_equal(control_report["complete_original_embedded"],
             config["current_supervised_context"]["required_original_workflow_embedded"]),
         "both current workflow bodies equal the exact precompiled same-job workflow")
    context_source = read_saved_context_source(config, immutable, source)
    need(source_typed_equal(control_report["complete_supervised_context_source_readback"],
                            context_source["saved_readback"]),
         "entry controls bind the entire separately saved context SOURCE readback")
    inventory = source_inventory(source)
    files = inventory["regular_files"]
    return dict(reports={role: identity(raw) for role, raw in (
                    ("common", report_raw), ("logical", logical_raw), ("tracked", owner_raw), ("readmission", readmission_raw))},
                complete_inputs=767, complete_Python=300, logical_inputs=679, tracked_inputs=144,
                readmission_inputs=426, independently_recomputed_readmission=True,
                descriptor_groups=12, descriptor_positive=73, descriptor_refusals=646, descriptor_callbacks=555,
                original_SOURCE_control_status=report["status"], current_native_application_admitted=False,
                current_Runtime_and_qualifier_remain_HELD=True, files=files,
                typed_output_inventory=inventory,
                complete_supervised_context_SOURCE=context_source,
                complete_current_workflow=workflow_fact, complete_active_workflow=active_workflow_fact)


def authorization_value(value, config, fixture_raw, ctx, required):
    need(type(value) is dict and value.get("schema") == "heptatorch.tracked-common.current-build-source-authorization.v1"
         and value.get("status") == AUTH_STATUS and value.get("context") == ctx
         and value.get("admission_input") == FIXED_INPUT and value.get("fixture") == identity(fixture_raw)
         and value.get("source_prerequisite_met") is True
         and value.get("build_tools_permission_only") is True
         and value.get("native_application_executed") is False
         and value.get("native_qualification_granted") is False
         and value.get("numeric_qualification") is False
         and value.get("full_PyTorch_qualification") is False
         and value.get("primary_present") is False
         and value.get("complete_retention_errors") == [],
         "whole current build-only SOURCE authorization")
    need(value["historical"]["gate"] == config["complete_prior_actual_SOURCE_gate"]
         and value["historical"]["complete_checks"] == 16894
         and value["historical"]["archived_reports_used_as_same_job_results"] is False,
         "reviewed historical evidence is distinct from fresh SOURCE")
    fresh_value = value["fresh"]
    need(fresh_value["complete_inputs"] == 767 and fresh_value["complete_Python"] == 300
         and fresh_value["logical_inputs"] == 679 and fresh_value["tracked_inputs"] == 144
         and fresh_value["readmission_inputs"] == 426
         and fresh_value["independently_recomputed_readmission"] is True
         and fresh_value["current_native_application_admitted"] is False
         and fresh_value["current_Runtime_and_qualifier_remain_HELD"] is True,
         "whole fresh source authorization counts and admission boundary")
    need([row["pin"] for row in value["fixed_inputs"]] == [required[path] for path in sorted(required)],
         "every fixed source pin in the exact current admission registry")
    need(value["fixed_count"] == len(required) and value["complete_inputs_unchanged"] is True,
         "complete current fixed-input population and unchanged readbacks")
    expected_prior = [dict(role=row["role"], identity=row["identity"], parts=row["expected_parts"])
                      for row in config["prior_report_expected"]]
    need(value["historical"]["reports"] == expected_prior
         and value["historical"]["complete_review"] == config["prior_gate_expected"]["complete_semantic_review_identity"]
         and value["historical"]["targeted_refusals"] == 30
         and value["historical"]["numerical_qualification_granted"] is False,
         "all complete prior report and review identities remain bound")
    source = Path(ctx["source_directory"])
    output_facts = {}
    for row in fresh_value["files"]:
        need(set(row) == {"relative", "fact"} and type(row["relative"]) is str,
             "complete current output descriptor")
        rel = Path(row["relative"])
        need(rel.parts and not rel.is_absolute() and rel.as_posix() == row["relative"]
             and all(part not in ("", ".", "..") for part in rel.parts)
             and row["relative"] not in output_facts
             and row["fact"]["path"] == str(source / rel),
             "unique exact current SOURCE output path")
        output_facts[row["relative"]] = row["fact"]
    members = dict(common="controls/source-report.json", logical="logical-controls/source-report.json",
                   tracked="logical-controls/tracked-owner-source/source-report.json",
                   readmission="controls/complete-source-readmission.json")
    need(set(fresh_value["reports"]) == set(members)
         and all(fresh_value["reports"][role] == output_facts[path]["identity"] for role,path in members.items()),
         "all four fresh complete report identities equal their physical output receipts")
    source_inventory_value(fresh_value["typed_output_inventory"], source)
    need(source_typed_equal(fresh_value["files"], fresh_value["typed_output_inventory"]["regular_files"]),
         "all ordinary SOURCE receipts equal their complete typed census")


def require_active_baseline(config, ctx, root, immutable, *, supervised_context=None):
    pin = config["baseline"]["native_contract"]
    before, unused = exact(immutable, pin)
    active, fact = bounded(root / pin["path"], 1 << 20)
    value = decode(active)
    changed = {"native_execution_enabled", "status", "actual_source_qualification"}
    original = decode(before)
    need(set(value) == set(original)
         and {k:v for k,v in value.items() if k not in changed} == {k:v for k,v in original.items() if k not in changed},
         "only the original three baseline contract fields may differ")
    activation_pin = config["baseline"]["activation_controller"]
    raw, unused = exact(root, activation_pin)
    activation = module_from_raw(raw, root / activation_pin["path"], "common_build_original_baseline_activation")
    config_raw, unused = exact(root, config["baseline"]["workspace_config"])
    original_config = decode(config_raw)
    scope = root / ("build/unified4005-scalar-native/" + ctx["run_id"] + "-" + ctx["attempt"])
    inputs = activation.C.Inputs()
    request = current_request_module(root)
    current = request.current_baseline_context(activation, original_config, ctx["head"], scope, inputs,
                                               supervised_context=supervised_context)
    qualification = value["actual_source_qualification"]
    need(qualification["same_run"] == current and qualification["native_qualification_granted"] is False,
         "same current run baseline activation and no candidate image qualification")
    expected, qualified = activation.derive_active(before, pin, current, qualification["complete_source_report"])
    need(expected == active and qualified == qualification,
         "whole original baseline three-field forward/inverse with actual current SOURCE report")
    inputs.bind(activation.C.relative(root, qualification["complete_source_report"]["path"]),
                qualification["complete_source_report"])
    prepared_raw = inputs.bind(scope / "pre-native-source-admission/result.json")
    prepared = activation.C.decode(prepared_raw)
    need(prepared["status"] == "PASS_ORIGINAL4005_SOURCE_ADMISSION_BEFORE_COMPILER"
         and prepared["context"] == current and prepared["native_qualification_granted"] is False
         and prepared["actual_compiler"] is prepared["actual_native"] is False
         and prepared["complete_original_source_admission_return"] == qualification
         and prepared["complete_inputs_after"] == prepared["complete_inputs"],
         "unchanged original baseline whole SOURCE admission passed before any compiler")
    need(inputs.recheck() == inputs.rows, "all original baseline activation inputs remain unchanged")
    return fact


def require_current_source(root, fixture, fixture_raw, *, supervised_context=None):
    root = Path(root)
    fields = current_public_context(root, supervised_context=supervised_context)
    immutable = Path(fields["GITHUB_WORKSPACE"]) / ".frontend"
    config = configuration(fixture_raw, fixture, root, immutable)
    ctx, source = context(config, root, immutable, supervised_context=supervised_context)
    required = declared(config, fixture, fixture_raw)
    raw, authorization_fact = bounded(source / config["authorization_relative"])
    value = decode(raw)
    authorization_value(value, config, fixture_raw, ctx, required)
    active_fact = require_active_baseline(config, ctx, root, immutable, supervised_context=supervised_context)
    active_path = config["baseline"]["native_contract"]["path"]
    for row in value["fixed_inputs"]:
        pin = row["pin"]
        unused, current = exact(immutable, pin)
        need(current == row["immutable"], "whole immutable current input unchanged " + pin["path"])
        if pin["path"] == active_path:
            need(row["active"]["identity"] == wanted(pin)
                 and active_fact["path"] == str(root / active_path),
                 "sole exact originally inactive-to-active baseline contract")
        else:
            unused, current = exact(root, pin)
            need(current == row["active"], "whole active checkout input unchanged " + pin["path"])
    for role, checkout in (("complete_current_workflow", immutable), ("complete_active_workflow", root)):
        unused, current = bounded(checkout / config["workflow_path"], 1 << 20)
        need(current == value["fresh"][role], "the exact complete current workflow is unchanged " + role)
    recheck_source_inventory(source, value["fresh"]["typed_output_inventory"])
    for row in value["fresh"]["files"]:
        unused, current = bounded(source / row["relative"])
        need(current == row["fact"], "entire same-job SOURCE output physically unchanged " + row["relative"])
    context_source = read_saved_context_source(config, immutable, source, supervised_context=supervised_context)
    need(source_typed_equal(context_source, value["fresh"]["complete_supervised_context_SOURCE"]),
         "entire independent context SOURCE369 files and124 directories unchanged through current authorization")
    need(bounded(source / config["authorization_relative"])[1] == authorization_fact,
         "whole current authorization unchanged through independent readback")
    return dict(status=AUTH_STATUS, authorization=authorization_fact, context=ctx,
                complete_fixed_inputs=len(required), complete_current_reports=value["fresh"]["reports"],
                complete_prior_actual_SOURCE_gate=config["complete_prior_actual_SOURCE_gate"],
                sole_exact_original_three_field_active_contract=active_fact,
                same_job_SOURCE_rechecked=True, build_tools_permission_only=True,
                complete_supervised_context_SOURCE_readback=context_source["saved_readback"],
                complete_supervised_context_SOURCE_files=369, complete_supervised_context_SOURCE_directories=124,
                complete_supervised_context_SOURCE_controls=31, complete_supervised_context_SOURCE_children=30,
                native_application_executed=False, native_qualification_granted=False,
                numeric_qualification=False, full_PyTorch_qualification=False)


def admit(fixture_raw, fixture, root, immutable, config, ctx, source):
    required = declared(config, fixture, fixture_raw)
    rows = []
    for path in sorted(required):
        pin = required[path]
        raw, immutable_fact = exact(immutable, pin)
        other, active_fact = exact(root, pin)
        need(raw == other, "all source bytes identical before exact baseline activation")
        if path.endswith(".py"):
            compile(raw, path, "exec", dont_inherit=True, optimize=0)
        rows.append(dict(pin=pin, immutable=immutable_fact, active=active_fact))
    def bound(pin):
        need(type(pin) is dict and set(pin) == PIN_FIELDS and required.get(pin["path"]) == pin,
             "exact declared historical or current source dependency")
        return exact(immutable, pin)[0]
    prior = historical(config, bound)
    current = fresh(config, immutable, source, bound)
    for row in rows:
        need(exact(immutable, row["pin"])[1] == row["immutable"]
             and exact(root, row["pin"])[1] == row["active"],
             "both complete checkout identities unchanged after SOURCE admission")
    result = dict(schema="heptatorch.tracked-common.current-build-source-authorization.v1",
        status=AUTH_STATUS, context=ctx, admission_input=FIXED_INPUT, fixture=identity(fixture_raw),
        historical=prior, fresh=current, fixed_inputs=rows, fixed_count=len(required),
        complete_inputs_unchanged=True, source_prerequisite_met=True, build_tools_permission_only=True,
        native_application_executed=False, native_qualification_granted=False,
        numeric_qualification=False, full_PyTorch_qualification=False,
        primary_present=False, complete_retention_errors=[])
    authorization_value(result, config, fixture_raw, ctx, required)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("admit", "require"), required=True)
    parser.add_argument("--fixture-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated CPython3.12 current SOURCE admission")
    workspace = Path(os.environ["GITHUB_WORKSPACE"])
    root, immutable = workspace / ".native-active", workspace / ".frontend"
    fixture_raw, unused = bounded(immutable / PREFIX / "fixture-input.json", 1 << 20)
    need(identity(fixture_raw)["sha256"] == args.fixture_sha256, "whole caller current build fixture")
    fixture = decode(fixture_raw)
    if args.phase == "require":
        result = require_current_source(root, fixture, fixture_raw)
        print(json.dumps(result, sort_keys=True))
        return
    config = configuration(fixture_raw, fixture, root, immutable)
    ctx, source = context(config, root, immutable)
    output = source / "native-build-admission"
    need(output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(),
         "one fresh current build SOURCE admission output")
    output.mkdir()
    result = dict(schema="heptatorch.tracked-common.current-build-source-authorization.v1",
        status="FAIL", context=ctx, primary_present=False, complete_retention_errors=[],
        native_application_executed=False, native_qualification_granted=False,
        numeric_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        result = admit(fixture_raw, fixture, root, immutable, config, ctx, source)
    except BaseException as error:
        primary = error
        result["primary_present"] = True
        result["complete_primary"] = error_record(error)
        raise
    finally:
        try:
            fact = save(output / "authorization.json", result)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("whole source authorization retention also failed: " + repr(secondary))
                raise primary from secondary
            raise
    print(json.dumps(dict(status=result["status"], authorization=fact,
        native_application_executed=False, native_qualification_granted=False), sort_keys=True))


if __name__ == "__main__":
    main()
