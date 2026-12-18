#!/usr/bin/env python3
"""Authenticate the fixed failed pure-join archive and diagnose its complete saved values without replay."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":45554,"sha256":"73174ae595ce8df25f30bdb770d7f1f2c111a33309a6a787bf27313ccfb63bb9"}
READER_PATH = "tools/explicit2492_short32_failure_recovery_v1/recover.py"
WRAPPER_PATH = "tools/scoped_complete2487_binary_pure_failure_v1/original-failed-wrapper.py"
FAILURE_MESSAGE = ("fixed guarded2487 pure join: the complete original join body passes "
                   "every original predicate on the actual fixed original image")

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed guarded2487 pure join: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON object key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", IEEE754_binary64=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise AssertionError(("unknown immutable source constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {name: getattr(code, name) for name in fields}
    for name in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[name] = getattr(code, name).hex()
    result["co_consts"] = [constant(item) for item in code.co_consts]
    need(len(result) == 19, "every declared immutable CodeType field is represented")
    return result



def qualified(raw):
    lines = raw.decode("utf-8").splitlines(keepends=True)
    result = {}
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, kinds):
                current = (*prefix, child.name)
                name = ".".join(current)
                need(name not in result, "unique complete qualified source definition")
                first = min([child.lineno] + [item.lineno for item in child.decorator_list])
                result[name] = "".join(lines[first - 1:child.end_lineno]).encode("utf-8")
                visit(child, current)
            else:
                visit(child, prefix)
    visit(ast.parse(raw), ())
    return result


def whole(record, original):
    need(original == record["original_source"].encode("utf-8")
         and identity(original) == record["original"], "whole actual physical before-image")
    need(len(record["edits"]) == len(record["stages"]) > 0, "all complete source transformation stages")
    current, journal, prior = original, [], []
    for edit, stage in zip(record["edits"], record["stages"]):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        count = edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and identity(current) == edit["input"] == stage["input"]
             and current.count(before) == count, "strict complete forward stage")
        prior.append(current)
        offsets, cursor = [], 0
        for _ in range(count):
            at = current.index(before, cursor)
            current = current[:at] + after + current[at + len(before):]
            offsets.append(at)
            journal.append([at, before.decode("utf-8"), after.decode("utf-8")])
            cursor = at + len(after)
        need(offsets == stage["positions"] and identity(current) == edit["output"] == stage["output"],
             "every whole replacement interval and stage output")
    need(journal == record["positions"] and identity(current) == record["derived"],
         "entire derived producer and exact all-position journal")
    positioned, global_inverse = current, current
    for at, before, after in reversed(journal):
        before, after = before.encode("utf-8"), after.encode("utf-8")
        need(positioned[at:at + len(after)] == after, "complete positional inverse context")
        positioned = positioned[:at] + before + positioned[at + len(after):]
    for edit, previous in zip(reversed(record["edits"]), reversed(prior)):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(global_inverse.count(after) == edit["count"] and identity(global_inverse) == edit["output"],
             "strict complete global inverse multiplicity and output")
        global_inverse = global_inverse.replace(after, before)
        need(global_inverse == previous and identity(global_inverse) == edit["input"],
             "every whole original intermediate producer recovered")
    need(positioned == global_inverse == original, "both whole-source inverses recover the actual parent")
    if "complete_original_qualified_definitions" in record:
        old, new = qualified(original), qualified(current)
        need({name: identity(body) for name, body in old.items()} == record["complete_original_qualified_definitions"],
             "all complete original qualified definitions including nested definitions")
        for name, expected in record["preserved_complete_qualified_definitions"].items():
            need(name in new and old[name] == new[name] and identity(new[name]) == expected,
                 "every protected whole original body: " + name)
    compile(current, record["path"], "exec", dont_inherit=True, optimize=0)
    return current


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_stable(path)[0] == raw, "whole independent report bytes through EOF")
    return identity(raw)


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    tree = ast.parse(raw)
    answer = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in answer, "unique complete top-level source definition")
            answer[node.name] = b"".join(lines[node.lineno - 1:node.end_lineno])
    return answer


def representation_controls():
    def specimen(first, second):
        return (first, second, None, Ellipsis, True, 7, 1.0, 2j, "text", b"\x00")
    live = code_record(specimen.__code__)
    decoded = parse_json((encoded(live) + "\n").encode("utf-8"))
    fields = ("co_names", "co_varnames", "co_freevars", "co_cellvars")
    need(all(type(live[key]) is tuple and type(decoded[key]) is list for key in fields),
         "all four unchanged original CodeType tuple fields become JSON arrays")
    need(live != decoded and encoded(live) == encoded(decoded),
         "whole live dict equality fails while the unchanged full JSON encoding agrees")
    controls = []
    for label, mutate in (
        ("append-an-entire-co_name", lambda value: value["co_names"].append("different")),
        ("reverse-co_varnames-order", lambda value: value["co_varnames"].reverse()),
        ("change-entire-bytecode", lambda value: value.update(co_code=value["co_code"] + "00")),
        ("replace-integer-with-boolean", lambda value: value.update(co_argcount=True)),
        ("omit-a-complete-CodeType-field", lambda value: value.pop("co_cellvars")),
        ("add-an-unknown-field", lambda value: value.update(unexpected=True)),
        ("change-a-typed-constant", lambda value: value["co_consts"].append(dict(type="int", decimal="9"))),
    ):
        changed = copy.deepcopy(decoded)
        mutate(changed)
        need(encoded(changed) != encoded(live), "full canonical equality rejects " + label)
        controls.append(dict(name=label, rejected=True))
    return dict(complete_live_CodeType=live, complete_JSON_decoded_CodeType=decoded,
        four_original_tuple_fields=list(fields), direct_whole_dict_equality=False,
        complete_encoded_equality=True, refused_complete_value_changes=controls,
        CodeType_fields_removed_or_projected=False, archived_code_executed=False)


def source_proof(output):
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    ledger_raw, ledger_physical = read_stable(HERE / "source-edits.json")
    ledger = parse_json(ledger_raw)
    need(contract["schema"] == "heptatorch.guarded2487.pure-join-failure-diagnostic.contract.v1"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["execution"] == dict(native=False, Torch=False, compiler=False,
             archived_code=False, original_join_reexecuted=False, original_source_gate_reexecuted=False)
         and ledger["schema"] == "heptatorch.guarded2487.pure-join-failure-diagnostic.source-proof.v1",
         "one fixed diagnostic scope without an archived replay mode")
    need(ledger["source_contract"] == CONTRACT_ID
         and ledger["fixed_helper_inputs"] == contract["fixed_helper_inputs"]
         and set(ledger["fixed_helper_inputs"]) == {READER_PATH, WRAPPER_PATH},
         "complete fixed unmodified helper graph")
    expected_paths = {contract["current_namespace"] + "/" + name
                      for name in ("diagnose.py", "source-contract.json", "README.md", "original-job.log")}
    need(set(ledger["current_sources"]) == expected_paths,
         "all current diagnostic source files are explicitly bound")
    pins = dict(ledger["fixed_helper_inputs"])
    pins.update(ledger["current_sources"])
    sources, states = {}, {}
    for relative, expected in sorted(pins.items()):
        path = ROOT / relative
        need(path.is_relative_to(ROOT), "source remains under one complete checkout")
        raw, physical = read_stable(path, expected)
        sources[relative] = raw
        states[str(path)] = dict(identity=identity(raw), physical=physical)
        target = output / "complete-current-sources" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(read_stable(target)[0] == raw, "retained complete source copy")
        if relative.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    own = sources[contract["current_namespace"] + "/diagnose.py"]
    need(identity(own) == ledger["current_receiver"]
         and sources[READER_PATH] == ledger["complete_unchanged_reader"].encode("utf-8")
         and sources[WRAPPER_PATH] == ledger["complete_unchanged_failed_wrapper"].encode("utf-8"),
         "entire current receiver and both complete unchanged original helpers")
    originals, current = definitions(sources[WRAPPER_PATH]), definitions(own)
    copied = ledger["copied_complete_helpers"]
    need(set(copied) == {"need", "identity", "encoded", "parse_json", "read_stable", "code_record", "qualified", "whole"},
         "all eight complete original semantic and source-inverse helpers")
    for name, pin in copied.items():
        need(current[name] == originals[name] and identity(current[name]) == pin,
             "entire original helper body preserved: " + name)
    log_raw = sources[contract["official_job_log"]["path"]]
    need(identity(log_raw) == contract["original_failure_log"]
         and FAILURE_MESSAGE.encode("utf-8") in log_raw
         and b"line 866, in replay_fixed_artifacts" in log_raw,
         "full actual original failure log, message and compound-guard location")
    archive_rows = []
    for line in log_raw.decode("utf-8").splitlines():
        marker = line.find("{")
        if marker < 0:
            continue
        try:
            value = parse_json(line[marker:].encode("utf-8"))
        except (ValueError, AssertionError):
            continue
        if type(value) is dict and value.get("status") == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK":
            archive_rows.append(value)
    need(len(archive_rows) == 1
         and encoded(archive_rows[0]) == encoded(contract["actual_original_native_readback"]),
         "all five full actual archive stdout fields from the complete original job log")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"diagnose"}
         and workflow["jobs"]["diagnose"]["timeout-minutes"]
             == contract["limits"]["source_and_diagnostic_job_minutes"] == 30,
         "one read-only bounded diagnostic workflow")
    states[str(HERE / "source-contract.json")] = dict(identity=identity(contract_raw), physical=contract_physical)
    states[str(HERE / "source-edits.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical)
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical)
    save(output / "complete-source-identities.json", states)
    for name, raw in (("source-contract.json", contract_raw), ("source-edits.json", ledger_raw),
                      ("current-workflow.json", workflow_raw)):
        with (output / name).open("xb") as stream:
            stream.write(raw)
    spec = importlib.util.spec_from_file_location("fixed_pure_failure_archive_reader", ROOT / READER_PATH)
    need(spec is not None and spec.loader is not None, "complete fixed current archive reader module")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    controls = representation_controls()
    for absolute, row in states.items():
        raw, physical = read_stable(Path(absolute), row["identity"])
        need(physical == row["physical"], "every source physical field unchanged after admission")
    proof = dict(schema="heptatorch.guarded2487.pure-join-failure-diagnostic.source-admission.v1",
        status="PASS_COMPLETE_FIXED_DIAGNOSTIC_SOURCES_ONLY", complete_sources=states,
        complete_source_contract=CONTRACT_ID, complete_source_ledger=identity(ledger_raw),
        complete_current_receiver=identity(own), unchanged_reader=identity(sources[READER_PATH]),
        unchanged_failed_wrapper=identity(sources[WRAPPER_PATH]), copied_complete_helpers=copied,
        complete_representation_controls=controls,
        original_failure_log=identity(log_raw), original_complete_archive_stdout=archive_rows[0],
        complete_original_archive_received=False, original_join_reexecuted=False,
        original_source_gate_reexecuted=False, archived_code_executed=False,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "source-proof.json", proof)
    return contract, helper, proof, states


def official(helper, contract, token, output, label):
    prefix = "/actions/runs/" + str(contract["run_id"])
    run = helper.api_json(contract, prefix, token, output / (label + "-run.json"))
    need(encoded(run) == encoded(contract["expected_run_metadata"])
         and run["run_attempt"] == contract["run_attempt"] == 1
         and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the entire fixed actual original failed run remains unchanged")
    populations = {}
    for kind, expected in (("jobs", contract["expected_jobs"]),
                           ("artifacts", contract["expected_artifacts_metadata"])):
        rows, totals = [], []
        for page in range(1, 21):
            suffix = prefix + "/" + kind + "?per_page=100&page=" + str(page)
            value = helper.api_json(contract, suffix, token,
                output / (label + "-" + kind + "-" + str(page) + ".json"))
            need(type(value["total_count"]) is int and type(value[kind]) is list,
                 "complete official population response")
            totals.append(value["total_count"])
            rows.extend(value[kind])
            if len(value[kind]) < 100:
                break
        else:
            need(False, "complete original official population reached EOF")
        need(len(set(totals)) == 1 and totals[0] == len(rows)
             and len({row["id"] for row in rows}) == len(rows)
             and encoded(sorted(rows, key=lambda row: row["id"]))
                 == encoded(sorted(expected, key=lambda row: row["id"])),
             "every full original " + kind + " record and population census remains unchanged")
        populations[kind] = rows
        save(output / (label + "-complete-" + kind + ".json"), rows)
    artifact = next(row for row in populations["artifacts"] if row["id"] == contract["artifact_id"])
    need(artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "the one exact whole fixed failed-replay archive")
    return dict(run=run, jobs=populations["jobs"], artifacts=populations["artifacts"],
                fixed_artifact=artifact)


def complete_code_witness(preflight):
    fields = {"co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars", "co_code", "co_lnotab",
        "co_linetable", "co_exceptiontable", "co_consts"}
    tuples = ("co_names", "co_varnames", "co_freevars", "co_cellvars")
    stack, count, first = [([], preflight)], 0, None
    while stack:
        path, value = stack.pop()
        if type(value) is dict:
            if set(value) == fields:
                need(all(type(value[name]) is list for name in tuples),
                     "actual complete JSON CodeType records contain all four serialized arrays")
                count += 1
                if first is None:
                    first = dict(JSON_path=path,
                        complete_CodeType_canonical_identity=identity(encoded(value).encode("utf-8")),
                        complete_four_serialized_tuple_fields={name: value[name] for name in tuples})
            stack.extend((path + [key], item) for key, item in reversed(list(value.items())))
        elif type(value) is list:
            stack.extend((path + [index], value[index]) for index in range(len(value) - 1, -1, -1))
    need(count > 0 and first is not None, "actual complete saved preflight includes original19-field CodeType records")
    return dict(complete_CodeType_record_count=count, first_actual_serialized_record=first,
        all_four_fields_are_lists_in_every_actual_serialized_CodeType_record=True,
        original_live_tuple_types_inferred_from_complete_unchanged_code_record=True,
        original_live_context_received=False)


def diagnose(contract, helper, archive, output):
    member_root = output / "complete-members"
    raw, values, states = {}, {}, {}
    maximum = contract["limits"]["maximum_complete_report_bytes"]
    for role, member in contract["critical_members"].items():
        path = member_root / member
        need(path.stat().st_size <= maximum, "whole diagnostic input within the declared complete-file limit")
        raw[role], physical = read_stable(path, archive["complete_selected_members"][member])
        states[str(path)] = dict(identity=identity(raw[role]), physical=physical)
        if member.endswith(".json"):
            values[role] = parse_json(raw[role])
    joined, saved = values["join_result"], values["source_preflight"]
    execution, proof = values["execution"], values["source_proof"]
    original_contract = values["original_contract"]
    need(execution["schema"] == "heptatorch.guarded2487.fixed-original-pure-join.execution.v1"
         and execution["status"] == "FAIL_FIXED_ORIGINAL_PURE_JOIN"
         and execution["mode"] == "replay"
         and execution["current_run"] == contract["run_id"]
         and execution["current_head"] == contract["run_head"]
         and execution["complete_source_admission_attempted"] is True
         and execution["complete_original_diagnostic_archive_read_completed"] is True
         and execution["both_original_pure_artifacts_and_join_replay_attempted"] is True
         and execution["actual_complete_pure_join_executed"] is False
         and execution["original_failure_reclassified"] is False
         and execution["native_executed"] is execution["actual_Torch_executed"] is False
         and execution["failure"]["type"] == "AssertionError"
         and execution["failure"]["message"] == FAILURE_MESSAGE
         and "line 866, in replay_fixed_artifacts" in execution["failure"]["complete_traceback"],
         "the whole saved execution agrees with the actual original compound-guard failure")
    need(proof["schema"] == "heptatorch.guarded2487.fixed-original-pure-join.source-proof.v1"
         and proof["status"] == "PASS_COMPLETE_FIXED_ORIGINAL_PURE_JOIN_SOURCES_AND_NEGATIVE_CONTROLS"
         and proof["current_receiving_run"] == contract["run_id"]
         and proof["current_receiving_head"] == contract["run_head"]
         and proof["original_complete_source_preflight"] == identity(raw["source_preflight"])
         and proof["complete_source_contract"] == identity(raw["original_contract"])
         and execution["complete_source_proof"] == identity(raw["source_proof"]),
         "entire saved source preflight, source proof and execution form one complete identity chain")
    need(saved["schema"] == "heptatorch.scoped-complete2487.binary-family-source-preflight.v1"
         and saved["status"] == "PASS_COMPLETE_SCOPED2487_BINARY_FAMILY_SOURCES_AND_WORKFLOW"
         and saved["all19_live_CodeType_fields_required"] is True
         and original_contract["original_expected_parent"] == contract["original_expected_parent"]
         and original_contract["original_expected_candidate"] == contract["original_expected_candidate"],
         "the complete original source gate and both unchanged whole source image identities")
    original_ledger = values["original_ledger"]
    need(original_ledger["source_contract"] == identity(raw["original_contract"])
         and original_ledger["original_commit"] == original_contract["original_commit"]
         and proof["complete_source_ledger"] == identity(raw["original_ledger"])
         and set(original_ledger["records"]) == {"join", "transport"},
         "all complete actual original source derivations remain tied to the saved proof")
    original_derivations = {}
    for name, before_role, after_role in (
        ("join", "original_join_source", "derived_join_source"),
        ("transport", "original_transport_source", "derived_transport_source"),
    ):
        record = original_ledger["records"][name]
        derived = whole(record, raw[before_role])
        need(derived == raw[after_role],
             "full actual archived derived " + name + " equals the complete original forward and two inverses")
        original_derivations[name] = dict(original=identity(raw[before_role]), derived=identity(derived),
            complete_forward_and_position_and_global_inverses=True, complete_stages=record["stages"],
            complete_original_qualified_definitions=record["complete_original_qualified_definitions"],
            preserved_complete_qualified_definitions=record["preserved_complete_qualified_definitions"],
            complete_edit_count=len(record["edits"]), complete_position_count=len(record["positions"]),
            archived_source_compiled_only=True, archived_code_executed=False)
    attempt_expected = dict(original_run=original_contract["original_run"],
        original_failed_job=original_contract["original_failed_job"], pure_join_invocation_attempted=True,
        pure_join_completed=False, original_failure_reclassified=False,
        native_executed=False, actual_Torch_executed=False)
    need(encoded(values["join_attempt"]) == encoded(attempt_expected),
         "the complete original join attempt remains incomplete")
    manifest_raw = read_stable(output / "original-manifest.json", archive["manifest"])[0]
    manifest = parse_json(manifest_raw)
    member_names = {row["path"] for row in manifest["members"]}
    need(all(path not in member_names for path in contract["known_missing_success_files"]),
         "the original post-guard success and physical-after files are absent from the complete archive")
    wrapper_tree = ast.parse(raw["original_wrapper"])
    nodes = [node for node in ast.walk(wrapper_tree) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name) and node.func.id == "need"
        and len(node.args) == 2 and isinstance(node.args[1], ast.Constant)
        and node.args[1].value == FAILURE_MESSAGE.removeprefix("fixed guarded2487 pure join: ")]
    need(len(nodes) == 1, "one complete original compound guard in the fixed full wrapper")
    lines = raw["original_wrapper"].splitlines(keepends=True)
    guard_raw = b"".join(lines[nodes[0].lineno - 1:nodes[0].end_lineno])
    need(guard_raw.count(b'joined["source_preflight"] == context["original_preflight"]') == 1,
         "the exact original live-dict versus decoded-JSON predicate is present")
    left_canonical = encoded(joined["source_preflight"])
    right_canonical = encoded(saved)
    preflight_equal = left_canonical == right_canonical
    predicates = []
    def predicate(name, actual, expected, passed):
        predicates.append(dict(name=name, actual=actual, expected=expected, passed=bool(passed)))
    predicate("schema", joined["schema"],
        "heptatorch.scoped-complete2487.binary-complete-two-family-archive-join.v1",
        joined["schema"] == "heptatorch.scoped-complete2487.binary-complete-two-family-archive-join.v1")
    predicate("status", joined["status"],
        "PASS_COMPLETE_SCOPED2487_INT32_AND_I64_BINARY_FAMILIES_WITH_FULL_PURE_READBACK",
        joined["status"] == "PASS_COMPLETE_SCOPED2487_INT32_AND_I64_BINARY_FAMILIES_WITH_FULL_PURE_READBACK")
    predicate("entire_source_preflight_encoded_equality",
        identity(left_canonical.encode("utf-8")), identity(right_canonical.encode("utf-8")), preflight_equal)
    predicate("both_input_pair_counts",
        dict(native=joined["native_input_pairs"], reference=joined["fresh_reference_input_pairs"]),
        dict(native=5118, reference=5118),
        joined["native_input_pairs"] == joined["fresh_reference_input_pairs"] == 5118)
    predicate("binary_matrix_calls", joined["binary_matrix_calls"], 15354, joined["binary_matrix_calls"] == 15354)
    predicate("actual_native_child_processes", joined["actual_native_child_processes"], 166,
        joined["actual_native_child_processes"] == 166)
    predicate("allocation_and_recovery_counts",
        dict(allocation=joined["actual_allocation_failures"], recovery=joined["same_process_recovery_results"]),
        dict(allocation=6, recovery=6),
        joined["actual_allocation_failures"] == joined["same_process_recovery_results"] == 6)
    predicate("entire_original_source_identity", joined["original_source"], contract["original_expected_parent"],
        joined["original_source"] == contract["original_expected_parent"])
    predicate("entire_candidate_source_identity", joined["source"], contract["original_expected_candidate"],
        joined["source"] == contract["original_expected_candidate"])
    predicate("native_executed_by_join_is_False", joined["native_executed_by_join"], False,
        joined["native_executed_by_join"] is False)
    predicate("actual_Torch_executed_by_join_is_False", joined["actual_Torch_executed_by_join"], False,
        joined["actual_Torch_executed_by_join"] is False)
    projection_fields = ("status", "profile", "functions", "native", "source", "native_input_pairs",
        "binary_matrix_calls", "actual_native_child_processes", "actual_allocation_failures",
        "same_process_recovery_results", "native_executed_by_join", "actual_Torch_executed_by_join")
    projection = {key: joined[key] for key in projection_fields}
    actual_stdout = parse_json(raw["join_stdout"])
    stdout_equal = actual_stdout == projection
    witness = complete_code_witness(saved)
    controls = representation_controls()
    for absolute, row in states.items():
        current, physical = read_stable(Path(absolute), row["identity"])
        need(physical == row["physical"], "every complete diagnostic input remains physically unchanged")
    report = dict(schema="heptatorch.guarded2487.pure-join-failure.complete-actual-diagnosis.v1",
        status="PASS_COMPLETE_FIXED_FAILED_JOIN_REPRESENTATION_DIAGNOSIS_ONLY"
            if len(predicates) == 11 and all(row["passed"] for row in predicates) and stdout_equal
            else "FAIL_COMPLETE_FIXED_FAILED_JOIN_HAS_ADDITIONAL_VALUE_MISMATCH",
        original_failed_run=contract["run_id"], original_failed_job=contract["job_id"],
        original_failed_head=contract["run_head"], original_failure_message=FAILURE_MESSAGE,
        original_whole_archive=archive, complete_input_identities={role: identity(value) for role, value in raw.items()},
        complete_current_diagnostic_input_physical_states=states,
        original_complete_compound_guard=guard_raw.decode("utf-8"),
        original_complete_compound_guard_identity=identity(guard_raw),
        original_compound_predicates_with_full_canonical_preflight_comparison=predicates,
        every_other_original_compound_predicate_verified=all(row["passed"] for row in predicates
            if row["name"] != "entire_source_preflight_encoded_equality"),
        full_source_preflight_compared_without_field_projection=preflight_equal,
        complete_actual_join_stdout=actual_stdout, complete_expected_join_stdout=projection,
        complete_original_join_stdout_equal=stdout_equal, source_preflight_CodeType_witness=witness,
        complete_representation_controls=controls, complete_original_source_derivations=original_derivations,
        original_live_context_received=False,
        original_live_tuple_representation_inferred_from_fixed_complete_helper=True,
        original_saved_body_result_received=True, original_body_executed_again=False,
        original_saved_execution=execution, original_saved_attempt=values["join_attempt"],
        absent_original_post_guard_success_files=contract["known_missing_success_files"],
        original_post_guard_physical_checks_executed=False,
        archived_physical_receipts_are_not_current_execution_receipts=True,
        original_failure_reclassified=False, archived_code_executed=False, compiler_executed=False,
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    save(output / "complete-actual-diagnosis.json", report)
    export_members = [
        ("complete-actual-diagnosis.json", read_stable(output / "complete-actual-diagnosis.json")[0]),
        *[(contract["critical_members"][role], raw[role]) for role in
          ("join_result", "source_preflight", "execution", "join_stdout", "join_stderr", "join_attempt")]]
    streams = [(name, helper.binary_chunks(name, value, "complete-fixed-pure-join-failure-diagnostic"))
               for name, value in export_members]
    export_characters = sum(len(row["encoded"]) for _, rows in streams for row in rows)
    export_inventory = dict(complete_streams={name: dict(identity=identity(value))
        for name, value in export_members}, encoded_characters=export_characters,
        complete_stream_count=len(streams), whole_member_bytes_truncated=False,
        all_streams_within_inline_bound=export_characters <= contract["limits"]["maximum_total_encoded_report_characters"])
    save(output / "complete-diagnostic-export-inventory.json", export_inventory)
    if not export_inventory["all_streams_within_inline_bound"]:
        for record in streams[0][1]:
            print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)
        need(False, "all complete diagnostic streams exceed inline bound; original full files retained in artifact")
    for _, records in streams:
        for record in records:
            print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)
    need(report["status"] == "PASS_COMPLETE_FIXED_FAILED_JOIN_REPRESENTATION_DIAGNOSIS_ONLY",
         "every full actual original value and the complete original stdout agree")
    return report, export_inventory


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "actual unoptimized isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(),
         "one fresh complete diagnostic directory under the actual runner temporary root")
    output.mkdir(parents=True)
    execution = dict(schema="heptatorch.guarded2487.pure-join-failure-diagnostic.execution.v1",
        status="FAIL_FIXED_PURE_JOIN_FAILURE_DIAGNOSTIC", source_only=args.check_only,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_failed_run=50167447750, original_failed_job=154730500518,
        original_failure_reclassified=False, whole_fixed_archive_received=False,
        original_source_gate_reexecuted=False, original_join_reexecuted=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        public_qualification="HOLD")
    failed = False
    try:
        source_output = output / "current-source-admission"
        source_output.mkdir()
        contract, helper, source, sources = source_proof(source_output)
        execution["complete_current_source_proof"] = identity(read_stable(source_output / "source-proof.json")[0])
        if args.check_only:
            execution["status"] = "PASS_COMPLETE_FIXED_DIAGNOSTIC_SOURCES_ONLY"
        else:
            token = os.environ.pop("GITHUB_TOKEN")
            try:
                before = official(helper, contract, token, output, "official-before")
                zip_path = output.parent / (output.name + ".fixed-original-artifact.zip")
                need(not zip_path.exists() and not zip_path.is_symlink(),
                     "one fresh exact fixed archive download destination")
                downloaded = helper.download(contract, token, zip_path)
                save(output / "whole-original-ZIP.json", downloaded)
                archive = helper.complete_archive(zip_path, contract, output)
                save(output / "complete-original-archive-readback.json", archive)
                execution["whole_fixed_archive_received"] = True
                after = official(helper, contract, token, output, "official-after")
                need(encoded(before) == encoded(after),
                     "every complete original official record unchanged across full archive receipt")
            finally:
                del token
            zip_path.unlink()
            result, export = diagnose(contract, helper, archive, output)
            execution.update(status=result["status"],
                complete_actual_diagnosis=identity(read_stable(output / "complete-actual-diagnosis.json")[0]),
                complete_actual_export_inventory=export,
                every_other_original_compound_predicate_verified=result["every_other_original_compound_predicate_verified"],
                full_source_preflight_compared_without_field_projection=result["full_source_preflight_compared_without_field_projection"])
        for absolute, row in sources.items():
            raw, physical = read_stable(Path(absolute), row["identity"])
            need(physical == row["physical"], "complete current source custody through diagnostic EOF")
        print(json.dumps(execution, sort_keys=True, separators=(",", ":")), flush=True)
    except BaseException as error:
        failed = True
        execution["failure"] = dict(type=type(error).__name__, message=str(error),
                                   complete_traceback=traceback.format_exc())
        raise
    finally:
        try:
            save(output / "current-diagnostic-execution.json", execution)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
