#!/usr/bin/env python3
"""Bind an actual independent environment to two complete original Torch captures.

The numerical producers, collectors, readers, populations and budgets are unchanged.
Only six environment-identity source files are derived with whole inverses.
"""
import argparse
import ast
import base64
import copy
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import resource
import signal
import stat
import sys
import time
import traceback
import urllib.parse
import zlib

ORIGINAL_BINDER = (88457, "e05da08d1ec69af0b33eb23a1f3f0b7c8769769b459a54fb570091795fae8b49")
LOCAL_ENV_FACTORY = (37210, "30e4e6e7b97f2a39932e06d5a51e8f98ccf8543e517254fd0c31ff65b260b2d3")
FIXED_SOURCE = (35150, "a6f5e40a5853425976420d117042fd599c004ae2c9e389b53d4e1fc2ca14fb5e")
WATCH = {}
MAX_FILE = 1 << 30
HELPERS = ("enc", "pin", "need", "normalize_name", "verify_fresh_pip_report",
           "verify_declared_wheels", "row3", "projection", "compressed",
           "actual_processes", "environment_structure")

def need(value, message):
    if not value:
        raise ValueError(message)

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def entity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)

def whole(row):
    need(type(row) is dict and set(row) >= {"path", "bytes", "sha256"}, "complete declared file")
    path = Path(row["path"])
    need(path.is_absolute() and path.resolve(strict=True) == path
         and type(row["bytes"]) is int and 0 <= row["bytes"] <= MAX_FILE
         and type(row["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", row["sha256"]),
         "physical bounded complete file row")
    wanted = {k: row[k] for k in ("path", "bytes", "sha256")}
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and before.st_size == row["bytes"], "exact single-link regular input")
        pieces, total = [], 0
        digest = hashlib.sha256()
        while True:
            chunk = os.read(fd, 1048576)
            if not chunk:
                break
            total += len(chunk)
            need(total <= row["bytes"], "bounded complete stream")
            digest.update(chunk)
            pieces.append(chunk)
        need(entity(before) == entity(os.fstat(fd)) == entity(path.lstat())
             and total == row["bytes"] and digest.hexdigest() == row["sha256"],
             "whole actual file, SHA256, physical identity and EOF")
        recorded = {**wanted, "physical": list(entity(before))}
        need(str(path) not in WATCH or WATCH[str(path)] == recorded,
             "one actual identity per file path")
        WATCH[str(path)] = recorded
        return b"".join(pieces)
    finally:
        os.close(fd)

def take(path, expected):
    return whole({"path": str(path), "bytes": expected[0], "sha256": expected[1]})

def source_parts(raw):
    text = raw.decode("utf-8", "strict")
    lines = text.splitlines(keepends=True)
    answer = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            need(not node.decorator_list and node.name not in answer, "closed source definitions")
            answer[node.name] = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
    return answer

def load_module(raw, path, name):
    spec = importlib.util.spec_from_loader(name, loader=None)
    result = importlib.util.module_from_spec(spec)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def stage_authority(stage, report, report_row, prepared, request, request_row):
    need(stage["schema"] == "heptatorch.current110.independent-ci-stage.v1"
         and stage["stage"] == "environment"
         and stage["status"] == "PASS_INDEPENDENT_REFERENCE_ENVIRONMENT_ONLY"
         and stage["H_original_job_completed"] is False and stage["runtime_qualified"] is False
         and stage["all_watched_inputs_unchanged"] is True,
         "new independent CI environment stage, without inherited H or native qualification")
    limits = stage["limits"]
    need(limits["aggregate_memory_max_bytes"] == 4294967296
         and limits["runtime_max_seconds"] == 610 and limits["nice"] == 19
         and limits["service_CPU_quota"] is None
         and limits["properties"]["MemoryMax"] == "4294967296"
         and limits["properties"]["Nice"] == "19"
         and limits["properties"]["KillMode"] == "control-group"
         and limits["properties"]["CPUQuotaPerSecUSec"] == "infinity",
         "actual unchanged independent610-second/4GiB/Nice19 service")
    process = stage["process"]
    argv = [request["fixed"]["source_python"]["path"], "-I", "-S", "-B", "-c", request["program"]]
    need(process["argv"] == argv and process["cwd"] == str(Path(request["fixed"]["output"]).parent)
         and process["exit_code"] == 0 and process["child_reaped"] is True
         and process["all_child_processes_terminated"] is True
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["child_cgroups"] == []
         and {k: process["stdin"][k] for k in ("path", "bytes", "sha256")} == request_row,
         "actual full original controller argv/stdin, zero exit, EOF and no surviving children")
    stdout, stderr = whole(process["stdout"]), whole(process["stderr"])
    need(not stderr and len(stdout) <= 8388608, "complete bounded actual environment streams")
    terminal = json.loads(stdout)
    need(terminal["status"] == report["status"] and terminal["report"] == report_row
         and terminal["python"] == report["python"] and terminal["wheel"] == report["wheel"]
         and terminal["pip_report"] == report["pip_report"]
         and terminal["actual_reference_qualification"] is None,
         "actual complete stdout identifies the new environment report")
    need(stage["environment_result"] == report and prepared["status"] ==
         "PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY",
         "independent CI stage records the complete actual environment and binding")
    for row in stage["input_files"]:
        whole(row)
    return {"stage": stage["stage"], "head": stage["head"], "limits": limits,
            "process": process, "actual_report": report_row,
            "historical_H_receipts_used": False}

def validate_actual_environment(args):
    pipeline_raw = take(args.pipeline_report, (args.pipeline_bytes, args.pipeline_sha256))
    pipeline = json.loads(pipeline_raw)
    need(pipeline["schema"] == "heptatorch.logical-not.independent-environment-pipeline.v1"
         and pipeline["status"] == "PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY"
         and pipeline["source_populations"] == {"original": 731, "additional": 244, "total": 975}
         and pipeline["all_complete_inputs_unchanged"] is True
         and pipeline["H_original_qualification_inherited"] is False
         and pipeline["reference_qualification"] is None and pipeline["native_qualification"] is None,
         "actual independent pipeline, with both complete reference populations still unexecuted")
    for row in pipeline["complete_input_rows"]:
        whole(row)
        if "version" in row:
            need(WATCH[row["path"]]["physical"][:7] == row["version"],
                 "original physical pipeline inputs are unchanged")
    need(len(pipeline["launchers"]) == 5, "all five actual preparation stages")
    for row in pipeline["launchers"]:
        actual = json.loads(whole(row))
        need(actual["exit_code"] == 0 and actual["failure"] is None
             and actual["stdout_EOF"] is True and actual["stderr_EOF"] is True,
             "all five actual systemd caller terminals")
        whole(actual["stdout"])
        whole(actual["stderr"])
    prefix_row = pipeline["official_prefix"]
    prefix = json.loads(whole(prefix_row))
    need(prefix["schema"] == "heptatorch.reference-python.official-cpython-build.v1"
         and prefix["status"] == "PASS_INDEPENDENT_OFFICIAL_CPYTHON_PREFIX_ONLY"
         and prefix["actual_processes"] == 4
         and prefix["all_original_source_members_unchanged"] is True
         and prefix["all_committed_controls_and_actual_tools_unchanged"] is True
         and prefix["complete_source_prefix_observed"] is True
         and prefix["official_source"] == {
             "url": "https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz",
             "bytes": 20839652, "sha256": "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c"},
         "actual complete newly compiled official CPython origin")
    for row in prefix["processes"]:
        process = json.loads(whole(row))
        need(process["exit_code"] == 0 and process["failure"] is None
             and process["all_descendants_terminated"] is True
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
             "all four actual official-prefix processes completed")
        for stream in process["streams"].values():
            whole(stream)
    prepared_row = pipeline["environment_binding"]
    prepared = json.loads(whole(prepared_row))
    need(prepared["output_files"] == 8 and prepared["metadata_negatives"] == 15
         and prepared["all_whole_forward_inverse_relations"] is True,
         "actual full preparation before installing the environment")
    factory_raw = take(args.environment_factory, LOCAL_ENV_FACTORY)
    factory = load_module(factory_raw, args.environment_factory, "_local_environment_relation_helpers")
    products = {name: whole(row) for name, row in prepared["files"].items()}
    need(set(products) == {"ENVIRONMENT_CONTROLLER.py", "STDLIB_ONLY_SMOKE.py", "FIXED.json",
         "REQUEST.json", "EXECUTION_ARGS.json", "COMPLETE_CONTROLLER_INVERSE.json",
         "COMPLETE_SMOKE_INVERSE.json", "PREPARATION_RELATION.json"},
         "all eight exact prepared environment products")
    for kind, name, inverse_name in (
        ("controller", "ENVIRONMENT_CONTROLLER.py", "COMPLETE_CONTROLLER_INVERSE.json"),
        ("smoke", "STDLIB_ONLY_SMOKE.py", "COMPLETE_SMOKE_INVERSE.json")):
        relation = json.loads(products[inverse_name])
        before = relation["before"]["whole_utf8"].encode()
        after = relation["after"]["whole_utf8"].encode()
        need(pin(before) == {k: relation["before"][k] for k in ("bytes", "sha256")}
             and pin(after) == {k: relation["after"][k] for k in ("bytes", "sha256")}
             and (len(before), pin(before)["sha256"]) == factory.ORIGINAL[kind]
             and after == products[name], "complete original environment source endpoints")
        need(factory.inverse(before, after, relation["edits"]) == relation,
             "every complete original environment source intermediate and inverse")
    request = json.loads(products["REQUEST.json"])
    fixed = json.loads(products["FIXED.json"])
    need(request["fixed"] == fixed
         and request["program"].encode() == products["ENVIRONMENT_CONTROLLER.py"]
         and request["controller"] == pin(products["ENVIRONMENT_CONTROLLER.py"])
         and fixed["source_python"] == prefix["prefix_python"]
         and fixed["pip_version"] == prefix["observed_pip_version"],
         "actual official interpreter and complete exact environment controller")
    report_row = pipeline["actual_environment_report"]
    report = json.loads(whole(report_row))
    stage = json.loads(whole(pipeline["environment_stage"]))
    focused_negatives = metadata_controls(pipeline, prefix, prepared, stage, report)
    code_authority = exact_code_authority(pipeline, prefix, stage)
    authority = stage_authority(stage, report, report_row, prepared, request,
                                prepared["files"]["REQUEST.json"])
    need(stage["process"]["stdin_consumed_complete"] is True
         and stage["process"]["stdin_complete_bytes_unchanged"] is True
         and stage["preparation"]["complete_factory_replay_equal"] is True
         and stage["preparation"]["actual_binding_report"] == prepared_row,
         "actual complete request stdin and independent all-eight-product replay")
    need(whole({"path": fixed["output"] + "/CONTROLLER.py", **pin(products["ENVIRONMENT_CONTROLLER.py"])})
         == products["ENVIRONMENT_CONTROLLER.py"]
         and whole({"path": fixed["output"] + "/REQUEST.raw.json", **pin(products["REQUEST.json"])})
         == products["REQUEST.json"], "entire actually executed controller and original stdin retained")
    original_raw = take(args.original_binder, ORIGINAL_BINDER)
    definitions = source_parts(original_raw)
    need(set(HELPERS) <= definitions.keys(), "all original complete environment proof functions")
    scope = dict(globals(), FIXED=fixed)
    for name in HELPERS:
        if name != "environment_structure":
            exec(compile(definitions[name], str(args.original_binder) + ":" + name, "exec"), scope)
    compressed_raw = whole(report["complete_proof"])
    decoded, proof = scope["compressed"](compressed_raw, report["complete_proof"])
    decoded_identity = pin(decoded)
    del decoded, compressed_raw
    observation = json.loads(whole(fixed["independent_observation_report"]))
    observed = json.loads(whole(fixed["independent_observation_inputs"]))
    helper_observer = load_module(
        whole(next(row for row in prepared["complete_initial_inputs"]
                   if (row["bytes"], row["sha256"]) == factory.ORIGINAL["observer"])),
        Path(next(row["path"] for row in prepared["complete_initial_inputs"]
                  if (row["bytes"], row["sha256"]) == factory.ORIGINAL["observer"])),
        "_original_complete_prefix_helpers")
    original_controller = json.loads(products["COMPLETE_CONTROLLER_INVERSE.json"])["before"]["whole_utf8"].encode()
    helpers, helper_pins = helper_observer.original_helpers(original_controller)
    source = proof["source_before"]
    source_projection = helpers["content_projection"](source)
    need(source == proof["source_after"]
         and source["root"] == fixed["source_prefix"] == prefix["source_prefix"]
         and pin(enc(source_projection)) == observed["source_content_projection"]
         and observed["complete_original_helpers"] == helper_pins
         and observation["source_content_projection"] == observed["source_content_projection"],
         "entire actual source prefix matches the original independent observation")
    current_source = helpers["walk_tree"](Path(fixed["source_prefix"]), 12000, 536870912)
    need(current_source == source, "entire actual official source prefix remains physically and byte identical")
    marker = "lib/python3.12/EXTERNALLY-MANAGED"
    scope["OBSERVED_MANAGED_MARKER_PRESENT"] = marker in source_projection
    old = definitions["environment_structure"]
    edits = []
    new = factory.change(old,
        "'r54.smallint-classify.fresh-reference-environment.actual.v1'",
        "'r54.logical-not.independent-linux-reference-environment.actual.v1'",
        "explicit independent current environment result schema", edits)
    new = factory.change(new, "'PASS_RELOCATED_UV_STDLIB_ONLY'",
        "'PASS_RELOCATED_INDEPENDENT_LINUX_STDLIB_ONLY'",
        "actual independent original37 smoke identity", edits)
    marker_before = (
        " need(marker in source_projection and source_projection[marker]['kind']=='regular'\n"
        "      and installed_projection[marker]==source_projection[marker],'managed marker remains original bytes and mode')\n")
    marker_after = (
        " need((marker in source_projection)==OBSERVED_MANAGED_MARKER_PRESENT\n"
        "      and (marker in installed_projection)==OBSERVED_MANAGED_MARKER_PRESENT,\n"
        "      'managed marker presence exactly matches the entire independently observed source')\n"
        " if OBSERVED_MANAGED_MARKER_PRESENT:\n"
        "  need(source_projection[marker]['kind']=='regular' and installed_projection[marker]==source_projection[marker],\n"
        "       'managed marker remains original bytes and mode')\n")
    new = factory.change(new, marker_before, marker_after,
                         "preserve actual marker state of the new complete official prefix", edits)
    inverse = factory.inverse(old, new, edits)
    exec(compile(new, str(args.original_binder) + ":independent_environment_structure", "exec"), scope)
    detail = scope["environment_structure"](whole, report, proof)
    marker_negative = marker_negative_control(scope, report, proof)
    processes = scope["actual_processes"](whole, report, proof)
    del proof, current_source, source, source_projection
    need(report["independent_inputs"] == fixed["independent_source_inputs"]
         and report["independent_linux_prefix_observation_verified"] is True
         and report["independent_source_bank_verified"] is True
         and report["H_environment_qualification_inherited"] is False,
         "actual new environment checks complete independent source binding")
    for row in report["independent_inputs"]:
        whole(row)
    return {"pipeline": pipeline, "prefix": prefix, "prepared": prepared, "request": request,
            "fixed": fixed, "report": report, "report_row": report_row, "authority": authority,
            "decoded_proof": decoded_identity, "complete_environment_structure": detail,
            "complete_actual_processes": processes, "environment_helper_inverse": inverse,
            "unchanged_original_helpers": {n: pin(definitions[n]) for n in HELPERS if n != "environment_structure"},
            "source_marker_present": scope["OBSERVED_MANAGED_MARKER_PRESENT"],
            "metadata_negative_controls": focused_negatives,
            "marker_negative_control": marker_negative,
            "exact_independent_code_authority": code_authority,
            "factory": factory}

def bind_reference_sources(args, state, destination):
    pipeline, report, fixed = state["pipeline"], state["report"], state["fixed"]
    bank = json.loads(whole(pipeline["source_bank"]))
    need(bank["status"] == "PASS_EXACT123_INDEPENDENT_SOURCE_BANK_ONLY"
         and bank["all_target_files"] == 123 and len(bank["files"]) == 123
         and bank["all_complete_input_versions_unchanged"] is True,
         "complete actual 123-file source bank")
    original_fixed_raw = whole(bank["files"]["FIXED.original.json"])
    need((len(original_fixed_raw), pin(original_fixed_raw)["sha256"]) == FIXED_SOURCE,
         "exact original closed 92-reference-input declaration")
    original_fixed = json.loads(original_fixed_raw)
    wanted = dict(original_fixed["files"], **original_fixed["copies"])
    need(len(wanted) == 92, "all 91 originals and full official wheel manifest")
    original = {}
    for name, row in sorted(wanted.items()):
        relative = PurePosixPath(name)
        need(str(relative) == name and not relative.is_absolute()
             and ".." not in relative.parts and "." not in relative.parts, "closed complete source filename")
        current = bank["files"]["reference-inputs/" + name]
        need({k: current[k] for k in ("bytes", "sha256")} == {k: row[k] for k in ("bytes", "sha256")},
             "each original complete source byte identity")
        original[name] = whole(current)
    source_rows = {name: {"path": str(destination / "reference-inputs" / name), **pin(raw)}
                   for name, raw in original.items()}
    environment = {
        "schema": "r54.logical-not.fixed-independent-linux-environment-inputs.v1",
        "python": dict(report["python"]), "wheel": dict(report["wheel"]),
        "pip_install": dict(report["pip_report"]), "actual_environment_report": dict(state["report_row"]),
        "actual_environment_job": None, "actual_independent_CI_pipeline": {
            "path": str(args.pipeline_report), "bytes": args.pipeline_bytes, "sha256": args.pipeline_sha256},
        "actual_independent_CI_stage": pipeline["environment_stage"],
        "actual_official_prefix": pipeline["official_prefix"],
        "CI_head": pipeline["head"], "CI_run_id": pipeline["run_id"], "CI_attempt": pipeline["attempt"],
        "reference_qualification": None, "native_qualification": None,
    }
    environment_raw = enc(environment)
    candidate = dict(original)
    changes = []
    factory = state["factory"]
    folders = ("repository/tests/rankn_logical_not_v2", "repository/tests/r54_logical_not_smallint_v1")
    for folder in folders:
        json_name, py_name, lock_name = (folder + "/" + n for n in
                                       ("REFERENCE_ENVIRONMENT.json", "environment.py", "inputs-lock.json"))
        before = original[json_name]
        json_edit = []
        candidate[json_name] = factory.change(before, before, environment_raw,
                                             "exact newly executed independent environment identity", json_edit)
        changes.append({"name": json_name, **factory.inverse(before, candidate[json_name], json_edit)})
        before = original[py_name]
        text, lines = before.decode(), before.decode().splitlines(keepends=True)
        assigns = {}
        for node in ast.parse(text).body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                if node.targets[0].id in ("EXPECTED", "EXPECTED_FILE"):
                    assigns[node.targets[0].id] = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
        need(set(assigns) == {"EXPECTED", "EXPECTED_FILE"}, "two exact original environment declarations")
        edits, after = [], before
        after = factory.change(after, assigns["EXPECTED"],
            ("EXPECTED = " + repr(environment) + "\n").encode(),
            "actual independent environment declaration; all functions unchanged", edits)
        after = factory.change(after, assigns["EXPECTED_FILE"],
            ("EXPECTED_FILE = " + repr(pin(environment_raw)) + "\n").encode(),
            "whole actual independent environment file identity", edits)
        need(source_parts(before) == source_parts(after), "every complete original environment function unchanged")
        candidate[py_name] = after
        changes.append({"name": py_name, **factory.inverse(before, after, edits)})
        before = original[lock_name]
        lock = json.loads(before)
        previous = copy.deepcopy(lock)
        for changed_name in (json_name, py_name):
            key = changed_name[len("repository/"):]
            need(lock["inherited_sources"][key] == pin(original[changed_name])["sha256"],
                 "exact old inherited environment source pin")
            lock["inherited_sources"][key] = pin(candidate[changed_name])["sha256"]
        restored = copy.deepcopy(lock)
        for changed_name in (json_name, py_name):
            key = changed_name[len("repository/"):]
            restored["inherited_sources"][key] = previous["inherited_sources"][key]
        need(enc(restored) == before, "all original case/count/budget/source lock fields restore")
        edits = []
        candidate[lock_name] = factory.change(before, before, enc(lock),
                                              "only two exact environment SHA declarations", edits)
        changes.append({"name": lock_name, **factory.inverse(before, candidate[lock_name], edits)})
    changed = {name for name in original if original[name] != candidate[name]}
    expected_changed = {folder + "/" + name for folder in folders
                        for name in ("REFERENCE_ENVIRONMENT.json", "environment.py", "inputs-lock.json")}
    need(changed == expected_changed and len(changed) == 6
         and len(candidate) == 92 and sum(original[n] == candidate[n] for n in original) == 86,
         "exact six identity files changed, all other86 entire originals identical")
    compiled = []
    for name, raw in candidate.items():
        if name.endswith(".py"):
            ast.parse(raw.decode("utf-8", "strict"), filename=name)
            compile(raw, name, "exec", dont_inherit=True)
            compiled.append(name)
    need(len(compiled) == 71, "all71 original reference Python files compile")
    for name, raw in candidate.items():
        source_rows[name] = {"path": str(destination / "reference-inputs" / name), **pin(raw)}
    original_case_names = ("ORIGINAL731_FIXED_INPUT.json", "ADDITIONAL244_PROJECTED_INPUT.json")
    need(all(candidate[name] == original[name] for name in original_case_names),
         "both complete original case objects remain byte identical")
    namespace = json.loads(whole(pipeline["namespace"]))
    need(namespace["status"] == "PASS_COMPLETE975_SOURCE_AND_NAMESPACE_REPLAY_ONLY"
         and (namespace["original_cases"], namespace["additional_cases"], namespace["total_cases"]) == (731, 244, 975),
         "actual complete source namespaces and controls precede both genuine collections")
    relation = {
        "schema": "r54.logical-not.independent92-environment-identity-relation.v1",
        "original_fixed_source": {"path": bank["files"]["FIXED.original.json"]["path"], **pin(original_fixed_raw)},
        "original_complete_source_rows": {n: bank["files"]["reference-inputs/" + n] for n in original},
        "current_complete_source_rows": source_rows, "changed_files": sorted(changed),
        "whole_inverse_files": changes, "unchanged_complete_files": sorted(set(original) - changed),
        "complete_original_environment_functions_unchanged": True, "original_Python_AST_files": compiled,
        "original_case_bytes_unchanged": {n: pin(candidate[n]) for n in original_case_names},
        "all_original_producer_collector_reader_supervisor_installation_controls_unchanged": True,
        "reference_qualification": None, "native_qualification": None,
    }
    return original, candidate, source_rows, relation


def independent_metadata(pipeline, prefix, prepared, stage, report):
    need(pipeline["status"] == "PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY"
         and pipeline["source_populations"] == {"original": 731, "additional": 244, "total": 975}
         and pipeline["H_original_qualification_inherited"] is False
         and pipeline["reference_qualification"] is None and pipeline["native_qualification"] is None
         and pipeline["all_complete_inputs_unchanged"] is True,
         "actual independent pipeline with complete unqualified numerical populations")
    need(re.fullmatch("[0-9a-f]{40}", pipeline["head"])
         and prefix["head"] == stage["head"] == pipeline["head"],
         "one actual independent checkout for all environment stages")
    need(prefix["status"] == "PASS_INDEPENDENT_OFFICIAL_CPYTHON_PREFIX_ONLY"
         and prefix["actual_processes"] == 4 and prefix["H_qualification_inherited"] is False
         and prefix["all_original_source_members_unchanged"] is True
         and prefix["all_committed_controls_and_actual_tools_unchanged"] is True,
         "complete independent source prefix, no transferred execution")
    need(prepared["status"] == "PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY"
         and prepared["output_files"] == 8 and prepared["metadata_negatives"] == 15
         and prepared["all_whole_forward_inverse_relations"] is True,
         "complete actual environment binding")
    need(stage["status"] == "PASS_INDEPENDENT_REFERENCE_ENVIRONMENT_ONLY"
         and stage["H_original_job_completed"] is False and stage["runtime_qualified"] is False
         and stage["process"]["exit_code"] == 0
         and stage["process"]["stdout_EOF"] is True and stage["process"]["stderr_EOF"] is True
         and stage["process"]["all_child_processes_terminated"] is True
         and stage["process"]["child_cgroups"] == []
         and stage["process"]["stdin_consumed_complete"] is True
         and stage["process"]["stdin_complete_bytes_unchanged"] is True
         and stage["limits"]["aggregate_memory_max_bytes"] == 4294967296
         and stage["limits"]["runtime_max_seconds"] == 610 and stage["limits"]["nice"] == 19
         and stage["limits"]["service_CPU_quota"] is None,
         "actual environment execution, exact request, EOF and unchanged limits")
    need(report["schema"] == "r54.logical-not.independent-linux-reference-environment.actual.v1"
         and report["status"] == "PASS_COMPLETE_FIXED_REFERENCE_ENVIRONMENT_PREPARATION_ONLY"
         and report["original_wheels"] == 11 and report["installed_distributions"] == 12
         and report["complete_immutable_Torch_members"] == 12567
         and report["complete_immutable_Torch_bytes"] == 751277549
         and report["complete_installed_RECORDs_verified"] == 11
         and report["original_stdlib_modules"] == 37
         and report["H_environment_qualification_inherited"] is False
         and report["independent_linux_prefix_observation_verified"] is True
         and report["independent_source_bank_verified"] is True
         and report["Torch_imported"] is False and report["Torch_operations_executed"] == 0
         and report["Hepta_native_executed"] is False
         and report["actual_reference_qualification"] is None and report["native_qualification"] is None,
         "complete original installation predicates without numerical qualification")

def metadata_controls(pipeline, prefix, prepared, stage, report):
    original = [pipeline, prefix, prepared, stage, report]
    independent_metadata(*original)
    edits = [
        (0, ("source_populations", "original"), 730),
        (0, ("source_populations", "additional"), 243),
        (0, ("H_original_qualification_inherited",), True),
        (0, ("native_qualification",), "PASS"),
        (1, ("actual_processes",), 3),
        (1, ("head",), "0" * 40 if pipeline["head"] != "0" * 40 else "1" * 40),
        (2, ("metadata_negatives",), 14),
        (2, ("all_whole_forward_inverse_relations",), False),
        (3, ("process", "stdout_EOF"), False),
        (3, ("process", "child_cgroups"), ["/unexpected-child"]),
        (3, ("process", "stdin_consumed_complete"), False),
        (3, ("process", "stdin_complete_bytes_unchanged"), False),
        (3, ("limits", "runtime_max_seconds"), 611),
        (3, ("limits", "aggregate_memory_max_bytes"), 4294967297),
        (3, ("limits", "service_CPU_quota"), "100000 100000"),
        (4, ("original_wheels",), 10),
        (4, ("complete_immutable_Torch_members",), 12566),
        (4, ("complete_immutable_Torch_bytes",), 751277548),
        (4, ("complete_installed_RECORDs_verified",), 10),
        (4, ("original_stdlib_modules",), 36),
        (4, ("schema",), "r54.smallint-classify.fresh-reference-environment.actual.v1"),
        (4, ("H_environment_qualification_inherited",), True),
        (4, ("Torch_imported",), True),
        (4, ("actual_reference_qualification",), "PASS"),
    ]
    results = []
    for index, path, replacement in edits:
        values = list(original)
        changed = dict(values[index])
        values[index] = changed
        old = original[index]
        cursor = changed
        for key in path[:-1]:
            old = old[key]
            cursor[key] = dict(old)
            cursor = cursor[key]
        need(cursor[path[-1]] != replacement, "a real metadata mutation")
        cursor[path[-1]] = replacement
        try:
            independent_metadata(*values)
        except ValueError as error:
            results.append({"target": index, "path": list(path), "rejected": True, "message": str(error)})
        else:
            raise ValueError("actual metadata mutant accepted: " + repr((index, path)))
    need(len(results) == 24, "all24 focused actual metadata mutations rejected")
    independent_metadata(*original)
    return results

def exact_code_authority(pipeline, prefix, stage):
    rows = list(pipeline["complete_input_rows"]) + list(prefix["complete_input_rows"]) + list(stage["input_files"])
    expected = {
        "RUN_REFERENCE_ENVIRONMENT_PIPELINE.py": (18686, "12b4db3ccbae093501381552d3990b9cab48638e39ab41e2a7514e8af7745985"),
        "BUILD_OFFICIAL_CPYTHON_PREFIX.py": (27298, "f8f5867db56c5c94f266f4dfffec54c1f184c09cd3dbc780030780bfdae46e67"),
        "RUN_INDEPENDENT_ENVIRONMENT_CI.py": (27635, "779c9e464bcd7d26d643a5d91c0ab522e527def587c985ddedc02756fb2de7a8"),
    }
    answer = {}
    for name, value in expected.items():
        matches = {r["path"]: r for r in rows if Path(r["path"]).name == name}
        need(len(matches) == 1, "one actual immutable independent stage controller")
        row = next(iter(matches.values()))
        take(row["path"], value)
        answer[name] = {k: row[k] for k in ("path", "bytes", "sha256")}
    for record, name in ((pipeline, "RUN_REFERENCE_ENVIRONMENT_PIPELINE.py"),
                         (prefix, "BUILD_OFFICIAL_CPYTHON_PREFIX.py")):
        argv = record["actual_argv"]
        need(argv[1:4] == ["-I", "-S", "-B"] and argv[4] == answer[name]["path"],
             "actual complete stage invocation uses its exact frozen controller")
    return answer

def request_products(state, candidate, source_rows, destination):
    original_raw = candidate["REFERENCE_REQUESTS.unbound.json"]
    original = json.loads(original_raw)
    need(original["schema"] == "r54.logical-not.actual-reference-requests.v1"
         and original["actual_reference_qualification"] is None
         and original["fixed_Torch_version"] == "2.15.0+cpu"
         and original["fixed_Torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and len(original["roles"]) == 2, "complete original fixed reference request")
    ready = copy.deepcopy(original)
    output = {}
    role_names = (("original731", 731, "rankn_logical_not_v2"),
                  ("additional244", 244, "r54_logical_not_smallint_v1"))
    changes = []
    for index, (role, count, folder) in enumerate(role_names):
        before, after = original["roles"][index], ready["roles"][index]
        name = "repository/tests/" + folder + "/supervise_reference.py"
        entry = source_rows[name]
        need(before["role"] == role and before["cases"] == before["calls"] == count
             and before["ready"] is False
             and all(before[k] is None for k in ("python", "wheel", "pip_install", "external_host_launch"))
             and {k: before["entry"][k] for k in ("bytes", "sha256")} == pin(candidate[name])
             and before["original_inner_timeout_seconds"] == 600
             and before["original_supervisor_timeout_seconds"] == 610
             and before["original_output_cap_bytes"] == 12582912
             and before["original_free_floor_bytes"] == 402653184
             and before["original_MemAvailable_floor_bytes"] == 2147483648,
             "entire original role population, supervisor and resource gates")
        values = {
            "entry": entry, "output": str(destination / ("actual-" + role)),
            "process_output": str(destination / ("process-" + role)),
            "python": dict(state["report"]["python"]), "wheel": dict(state["report"]["wheel"]),
            "pip_install": dict(state["report"]["pip_report"]), "ready": True,
            "external_host_launch": str(destination / (role.upper() + "_EXECUTION_ARGS.json")),
        }
        for key, value in values.items():
            need(after[key] != value, "explicit changed reference identity")
            changes.append({"role": role, "field": key, "before": after[key], "after": value})
            after[key] = value
        command = [after["python"]["path"], "-I", "-S", "-B", entry["path"],
                   "--python", after["python"]["path"], "--wheel", after["wheel"]["path"],
                   "--pip-install", after["pip_install"]["path"], "--output", after["output"],
                   "--process-output", after["process_output"], "--timeout", "600"]
        launch = {
            "schema": "heptatorch.logical-not.independent-reference-execution.v1",
            "role": role, "command": command[0], "args": command[1:], "stdin": "",
            "cwd": str(destination), "output": after["output"], "process_output": after["process_output"],
            "entry": entry, "environment": {k: after[k] for k in ("python", "wheel", "pip_install")},
            "systemd": {"runtime_max_seconds": 610, "memory_max_bytes": 4294967296,
                        "nice": 19, "CPUQuota": None, "kill_mode": "control-group"},
            "original_inner_timeout_seconds": 600, "original_supervisor_timeout_seconds": 610,
            "original_output_cap_bytes": 12582912, "original_free_floor_bytes": 402653184,
            "original_MemAvailable_floor_bytes": 2147483648,
            "cases": count, "calls": count, "actual_reference_qualification": None,
            "native_qualification": None, "historical_H_execution_inherited": False,
        }
        output[role.upper() + "_EXECUTION_ARGS.json"] = enc(launch)
    restored = copy.deepcopy(ready)
    for item in reversed(changes):
        index = 0 if item["role"] == "original731" else 1
        need(restored["roles"][index][item["field"]] == item["after"], "whole role reverse endpoint")
        restored["roles"][index][item["field"]] = item["before"]
    need(len(changes) == 16 and enc(restored) == original_raw, "complete original request restored after16 identity changes")
    ready_raw, edits = enc(ready), []
    state["factory"].change(original_raw, original_raw, ready_raw,
                            "sixteen explicit genuine independent role bindings", edits)
    output["READY.json"] = ready_raw
    output["REQUEST_BINDING_WHOLE_INVERSE.json"] = enc({
        "source": "REFERENCE_REQUESTS.unbound.json", "role_field_changes": changes,
        "whole_relation": state["factory"].inverse(original_raw, ready_raw, edits),
        "all_original_population_budget_and_predicate_fields_unchanged": True})
    return output, ready

def marker_negative_control(scope, report, proof):
    marker = "lib/python3.12/EXTERNALLY-MANAGED"
    installed = proof["complete_prefix_before"]
    altered = dict(installed)
    altered["files"] = dict(installed["files"])
    if scope["OBSERVED_MANAGED_MARKER_PRESENT"]:
        member = altered["files"].pop(marker)
        need(member["kind"] == "regular", "actual managed marker is regular")
        altered["entries"] -= 1
        altered["regular_files"] -= 1
        altered["bytes"] -= member["content"]["bytes"]
        mutation = "remove the original observed marker from the installed prefix"
    else:
        member = copy.deepcopy(next(r for r in installed["files"].values() if r["kind"] == "regular"))
        altered["files"][marker] = member
        altered["entries"] += 1
        altered["regular_files"] += 1
        altered["bytes"] += member["content"]["bytes"]
        mutation = "introduce a marker absent from the complete official source prefix"
    bad = dict(proof, complete_prefix_before=altered, complete_prefix_after=altered)
    try:
        scope["environment_structure"](whole, report, bad)
    except (ValueError, KeyError) as error:
        return {"mutation": mutation, "rejected": True, "exception": type(error).__name__,
                "message": str(error), "complete_original_body_used": True}
    raise ValueError("changed managed marker state was accepted")

def derive(args, destination):
    state = validate_actual_environment(args)
    original, candidates, rows, source_relation = bind_reference_sources(args, state, destination)
    products, ready = request_products(state, candidates, rows, destination)
    products.update({"reference-inputs/" + n: raw for n, raw in candidates.items()})
    products["COMPLETE92_SOURCE_RELATION.json"] = enc(source_relation)
    products["COMPLETE_ENVIRONMENT_HELPER_INVERSE.json"] = enc(state["environment_helper_inverse"])
    products["COMPLETE_ENVIRONMENT_BINDING.json"] = enc({
        "schema": "r54.logical-not.independent-environment-to-original975.v1",
        "status": "PASS_COMPLETE_ENVIRONMENT_AND_SOURCE_RELATIONS_ONLY",
        "actual_pipeline": {"path": str(args.pipeline_report), "bytes": args.pipeline_bytes,
                            "sha256": args.pipeline_sha256},
        "actual_environment": state["report_row"], "actual_authority": state["authority"],
        "complete_environment_proof_decoded": state["decoded_proof"],
        "complete_environment_structure": state["complete_environment_structure"],
        "complete_actual_processes": state["complete_actual_processes"],
        "unchanged_original_helpers": state["unchanged_original_helpers"],
        "exact_independent_code_authority": state["exact_independent_code_authority"],
        "metadata_negative_controls": state["metadata_negative_controls"],
        "marker_negative_control": state["marker_negative_control"],
        "source_marker_present": state["source_marker_present"],
        "original731": 731, "additional244": 244, "total_cases": 975,
        "source_files": 92, "complete_original_files_unchanged": 86,
        "six_environment_identity_files_derived": True,
        "reference_qualification": None, "native_qualification": None,
        "H_environment_qualification_inherited": False,
    })
    products["SOURCE_PLAN.json"] = enc({
        "schema": "r54.logical-not.independent-reference-source-plan.v1",
        "files": rows, "original_files": {
            n: source_relation["original_complete_source_rows"][n] for n in sorted(original)},
        "source_relation": {"path": str(destination / "COMPLETE92_SOURCE_RELATION.json"),
                            **pin(products["COMPLETE92_SOURCE_RELATION.json"])},
        "namespace": state["pipeline"]["namespace"],
        "ready": {"path": str(destination / "READY.json"), **pin(products["READY.json"])},
        "populations": {"original": 731, "additional": 244, "total": 975},
        "reference_qualification": None, "native_qualification": None,
    })
    need(len(products) == 100 and all(type(v) is bytes for v in products.values()),
         "complete92 source files, four request products and four complete relation products")
    for name, raw in products.items():
        relative = PurePosixPath(name)
        need(name == str(relative) and not relative.is_absolute() and ".." not in relative.parts,
             "closed ordinary output member")
        need(len(raw) <= 16777216, "bounded complete metadata or source output")
    return products, state


def alarm(signum, frame):
    raise TimeoutError("independent complete-reference preparation bound")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--pipeline-report", type=Path, required=True)
    parser.add_argument("--pipeline-bytes", type=int, required=True)
    parser.add_argument("--pipeline-sha256", required=True)
    parser.add_argument("--original-binder", type=Path, required=True)
    parser.add_argument("--environment-factory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "pure isolated standard-library reference binder")
    destination = Path(os.path.abspath(args.output))
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(), "one fresh physical output root")
    for name in ("pipeline_report", "original_binder", "environment_factory"):
        path = getattr(args, name)
        need(path.is_absolute() and path.resolve(strict=True) == path
             and destination != path and destination not in path.parents,
             "complete binding inputs outside the create-only output")
    factory_raw = take(args.environment_factory, LOCAL_ENV_FACTORY)
    factory = load_module(factory_raw, args.environment_factory, "_reference_binding_pure_IO_helpers")
    # This is an explicit new independent CI preparation envelope.
    # Both numerical producers retain their original600/610-second4GiB bounds.
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    resource.setrlimit(resource.RLIMIT_FSIZE, (16777216, 16777216))
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(90)
    factory.restrict(destination)
    started, failure = time.monotonic(), None
    destination.mkdir(mode=0o700, exist_ok=False)
    report = {
        "schema": "r54.logical-not.independent-reference-binding.actual.v1",
        "status": "FAIL", "actual_argv": list(sys.orig_argv), "actual_python": sys.version,
        "resource": {"cpu_seconds": 60, "alarm_seconds": 90, "memory_bytes": 2147483648,
                     "independent_new_preparation_service_seconds": 95},
        "Torch_executed": False, "native_executed": False,
        "reference_qualification": None, "native_qualification": None,
        "historical_H_execution_inherited": False,
    }
    factory.emit(destination, "START.json", enc(report))
    try:
        self_path = Path(__file__).resolve(strict=True)
        self_raw, _ = factory.raw_read(self_path)
        whole({"path": str(self_path), **pin(self_raw)})
        products, state = derive(args, destination)
        outputs = {name: factory.emit(destination, name, raw) for name, raw in products.items()}
        first = list(WATCH.values())
        final = []
        for row in first:
            whole(row)
            need(WATCH[row["path"]] == row, "all original physical inputs unchanged after complete binding")
            final.append(dict(WATCH[row["path"]]))
        need(first == final and "torch" not in sys.modules, "complete final input readback without importing Torch")
        readback = {"schema": "r54.logical-not.independent-reference-complete-inputs.v1",
                    "first": first, "last": final, "complete_inputs": len(first),
                    "all_nine_physical_fields_and_entire_bytes_equal": True}
        input_row = factory.emit(destination, "COMPLETE_INPUT_READBACK.json", enc(readback))
        handoff = factory.emit(destination, "HANDOFF.json", enc({
            "status": "READY_FOR_TWO_GENUINE_INDEPENDENT_REFERENCES_ONLY",
            "ready": outputs["READY.json"], "source_plan": outputs["SOURCE_PLAN.json"],
            "launches": [outputs["ORIGINAL731_EXECUTION_ARGS.json"], outputs["ADDITIONAL244_EXECUTION_ARGS.json"]],
            "environment_relation": outputs["COMPLETE_ENVIRONMENT_BINDING.json"],
            "source_relation": outputs["COMPLETE92_SOURCE_RELATION.json"],
            "input_readback": input_row, "reference_qualification": None, "native_qualification": None,
        }))
        report.update(status="PASS_INDEPENDENT_REFERENCE_BINDING_ONLY",
            files=outputs, output_files=100, source_files=92, Python_AST_files=71,
            source_identity_changes=6, other_complete_source_files_unchanged=86,
            request_identity_changes=16, focused_metadata_negatives=24, marker_state_negative=1,
            original_cases=731, additional_cases=244, total_cases=975,
            complete_inputs=input_row, handoff=handoff,
            all_complete_forward_inverse_relations=True, all_complete_input_identities_unchanged=True)
    except BaseException:
        failure = traceback.format_exc()
        report["error"] = failure
    signal.alarm(0)
    report["elapsed_seconds"] = time.monotonic() - started
    row = factory.emit(destination, "REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "report": row,
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
