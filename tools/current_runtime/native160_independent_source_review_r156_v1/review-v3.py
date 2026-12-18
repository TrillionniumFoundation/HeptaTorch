#!/usr/bin/env python3
"""Independent source/data review only. Never import or execute candidate code."""
import argparse
import ast
import base64
import copy
import hashlib
import json
import sys
import zlib
from collections import Counter
from decimal import Decimal
from pathlib import Path

SOURCE = "b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"
PARENT = "fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4"
NATIVE = "65137821c392096a084912089177388a11b5103acdee2e15554d6dbb6820fa43"
AUDIT = dict(process_attempts=0, network_attempts=0, prohibited_import_attempts=0)

def guard(event, args):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "pty.spawn"):
        AUDIT["process_attempts"] += 1
        raise ValueError("No child processes in this source/data review")
    if event.startswith("socket."):
        AUDIT["network_attempts"] += 1
        raise ValueError("No network operations in this source/data review")
    if event == "import" and str(args[0]).split(".")[0] in ("torch", "numpy", "binding", "reader", "engine", "model", "controller"):
        AUDIT["prohibited_import_attempts"] += 1
        raise ValueError("No subject or numerical module imports")
sys.addaudithook(guard)

def need(ok, label):
    if not ok:
        raise ValueError(label)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pin_fields(row):
    return {k: row[k] for k in ("bytes", "sha256")}

def duplicate_checked(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("Non-JSON number " + value)

def parse(raw):
    return json.loads(raw, parse_float=Decimal, object_pairs_hook=duplicate_checked, parse_constant=reject_constant)

def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def write(path, value):
    with Path(path).open("xb") as f:
        f.write(encode(value))

def packet(raw, population):
    value = parse(raw)
    need(len(value["files"]) == population, "whole packet population")
    files = {}
    for name, row in value["files"].items():
        data = row["text"].encode()
        expected = row["pin"] if "pin" in row else pin_fields(row)
        need(pin(data) == expected, "whole packet file " + name)
        files[name] = data
    return value, files

def unpack_base64(raw, raw_pin, gzip_pin=None, base64_pin=None):
    if base64_pin is not None:
        need(pin(raw) == base64_pin, "complete encoded transport")
    need(raw.endswith(b"\n") and raw.count(b"\n") == 1, "canonical single-line base64")
    compressed = base64.b64decode(raw[:-1], validate=True)
    need(base64.b64encode(compressed) + b"\n" == raw, "whole base64 roundtrip")
    if gzip_pin is not None:
        need(pin(compressed) == gzip_pin, "whole compressed transport")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    data = decoder.decompress(compressed, raw_pin["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, "complete single gzip EOF and CRC")
    need(pin(data) == raw_pin, "whole decompressed bytes")
    return data

def file_payload(raw, population, reference=False):
    value = parse(raw)
    need(len(value["files"]) == population, "complete captured file population")
    files = {}
    records = {}
    for name, row in value["files"].items():
        if reference:
            encoding = row["encoding"]
            need(encoding in ("utf-8", "base64"), "known payload encoding")
            data = row["content"].encode() if encoding == "utf-8" else base64.b64decode(row["content"], validate=True)
        else:
            data = row["text"].encode()
        need(pin(data) == row["pin"], "complete captured payload bytes " + name)
        files[name] = data
        records[name] = dict(pin=row["pin"], mode=row["mode"])
    return value, files, records

def edits(row):
    return [(e["before"], e["after"], e["count"]) for e in row["edits"]]

def transform(before, sequence, label):
    text = before.decode()
    for index, (old, new, count) in enumerate(sequence):
        need(isinstance(count, int) and count > 0 and text.count(old) == count and new not in text,
             label + ": exact forward cardinality " + str(index))
        text = text.replace(old, new)
    effective = text.encode()
    for index, (old, new, count) in enumerate(reversed(sequence)):
        need(text.count(new) == count, label + ": exact reverse cardinality " + str(index))
        text = text.replace(new, old)
    need(text.encode() == before, label + ": entire original inverse")
    return effective

def inverse(row, before, after, label):
    need(pin(before) == row["original"] and pin(after) == row["effective"], label + ": complete endpoints")
    need(transform(before, edits(row), label) == after, label + ": entire forward body")
    return dict(label=label, original=pin(before), effective=pin(after), edits=len(row["edits"]),
                complete_reverse=True, complete_forward=True)

def need_calls(raw):
    tree = ast.parse(raw)
    rows = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and ((isinstance(node.func, ast.Name) and node.func.id == "need")
             or (isinstance(node.func, ast.Attribute) and node.func.attr == "need")):
            rows.append(dict(line=node.lineno, predicate=ast.dump(node.args[0], include_attributes=False),
                             complete_call=ast.get_source_segment(raw.decode(), node)))
    return rows

def literal_assignments(raw):
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                result[node.targets[0].id] = ast.literal_eval(node.value)
            except (ValueError, TypeError):
                pass
    return result

def whole_function(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
    need(len(nodes) == 1, "unique whole function " + name)
    node = nodes[0]
    return "".join(raw.decode().splitlines(True)[node.lineno - 1:node.end_lineno]).encode()

def source_review(P, old, reference, bridge, integration, approved):
    expected_names = {n[6:] for n in P if n.startswith("probe/") and n != "probe/source-index.json"}
    index = parse(P["probe/source-index.json"])
    need(index["schema"] == "heptatorch.f64-singlelinear160.native-source.r156.v1", "actual source index schema")
    need(set(index["files"]) == expected_names and len(expected_names) == 65, "all65 source index entries")
    need(all(pin(P["probe/" + n]) == expected for n, expected in index["files"].items()), "all65 whole index byte identities")
    changed = sorted(n for n in old if old[n] != P[n])
    unchanged = sorted(n for n in old if old[n] == P[n])
    added = sorted(set(P) - set(old))
    need((len(changed), len(unchanged), len(added)) == (18, 41, 15), "complete old59 to new74 relation")
    for name in ("engine.py", "model.py", "derive.py", "model-derivation.json", "original277-source-pins.json"):
        need(P["probe/" + name] == old["probe/" + name], "unchanged original80 whole " + name)
    manifest = parse(P["probe/original277-source-pins.json"])
    need(len(manifest) == 277, "complete historical277 manifest retained")
    for name in ("model.py", "derive.py"):
        need(pin(P["probe/" + name]) == manifest["tests/f64_binary_ad_v1/" + name], "original manifest exact " + name)
    need(pin(P["probe/basis-sub36-engine.py"]) == manifest["tests/f64_binary_ad_v1/engine.py"], "whole historical engine basis")
    chains = []
    tables = {}
    for owner, files in (("parent80", old), ("current160", P)):
        for filename in ("whole-source-inverses.json", "whole-immediate-inverses.json"):
            table = parse(files["probe/" + filename])["files"]
            need(len(table) == 9, "all nine original inverse files")
            tables[(owner, filename)] = table
            for name, row in table.items():
                chains.append(inverse(row, files["probe/" + row["basis"]], files["probe/" + name], owner + "/" + filename + "/" + name))
    historical = tables[("current160", "whole-source-inverses.json")]
    immediate = tables[("current160", "whole-immediate-inverses.json")]
    previous = tables[("parent80", "whole-source-inverses.json")]
    for name, row in immediate.items():
        need(P["probe/" + row["basis"]] == old["probe/" + name], "entire immediate old80 basis " + name)
        need(edits(historical[name]) == edits(previous[name]) + edits(row), "whole historical plus exact immediate chain " + name)
    need(P["probe/basis-singlediv80-whole-source-inverses.json"] == old["probe/whole-source-inverses.json"]
         and P["probe/basis-singlediv80-whole-immediate-inverses.json"] == old["probe/whole-immediate-inverses.json"],
         "both entire prior inverse ledgers preserved")
    for name, sequence in approved["modules"].items():
        sequence = [tuple(row) for row in sequence]
        need(edits(immediate[name]) == sequence, "only independently reviewed source deltas " + name)
        need(transform(old["probe/" + name], sequence, "approved/" + name) == P["probe/" + name],
             "all source bytes outside approved deltas preserved " + name)
    need(not immediate["engine.py"]["edits"], "no engine adaptation from original80")
    need(P["probe/source-bridge.py"] == bridge, "entire previously independently executed source bridge")
    for key, target in (("whole_immediate_inverse_row", immediate), ("whole_source_inverse_row", historical)):
        row = integration[key]
        need(edits(row) == edits(target["source-bridge.py"]) and
             all(row[k] == target["source-bridge.py"][k] for k in ("basis", "original", "effective")),
             "entire prior source bridge integration relation " + key)
    for name in ("cases.py", "cases.json", "population-origin.json"):
        need(P["probe/" + name] == reference[name], "native and independently audited actual reference " + name)
    controller_rows = []
    row = parse(P["basis-div48-controller-inverse.json"])
    controller_rows.append(inverse(row, P["original-sub36-controller.py"], P["original-div48-controller.py"], "sub36-to-div48-controller"))
    previous_controller = parse(old["controller-inverse.json"])
    controller_rows.append(inverse(previous_controller, P["original-div48-controller.py"], old["controller.py"], "div48-to-old80-controller"))
    need(P["original-singlediv80-controller.py"] == old["controller.py"] and
         P["basis-singlediv80-controller-inverse.json"] == old["controller-inverse.json"], "entire previous controller and inverse")
    direct = parse(P["controller-immediate-inverse.json"])
    combined = parse(P["controller-inverse.json"])
    need(edits(combined) == edits(previous_controller) + edits(direct), "complete controller ancestry order")
    controller_rows.append(inverse(direct, old["controller.py"], P["controller.py"], "old80-to-current160-controller"))
    controller_rows.append(inverse(combined, P["original-div48-controller.py"], P["controller.py"], "entire-combined-controller"))
    expected_controller = [
      ("frozen new80 admission", "frozen new160 admission", 1),
      ('schema="heptatorch.singlediv80.native-and-whole-replay.r155.v1"', 'schema="heptatorch.singlelinear160.native-and-whole-replay.r156.v1"', 1),
      ("native80","native160",5), ("pure80","pure160",4),
      ("PASS_80_F64_DIVISION_BOUNDED_GATE","PASS_160_F64_ADD_SUB_BOUNDED_GATE",2),
      ("cases=80","cases=160",2),
      ('value["cases"]==value["sessions"]==80','value["cases"]==value["sessions"]==160',1),
      ('value["actual_backward_calls"]==204','value["actual_backward_calls"]==408',1),
      ('value["genuine_Saved_errors"]==20','value["genuine_Saved_errors"]==0',1),
      ('value["successful_backward_calls"]==184','value["successful_backward_calls"]==408',1),
      ('value["actual_mutations"]==24','value["actual_mutations"]==48',1),
      ('value["reference_cases"]==80 and value["reference_events"]==240 and value["reference_backwards"]==204','value["reference_cases"]==160 and value["reference_events"]==480 and value["reference_backwards"]==408',1),
      ('value["all80_forward_and_declared_backward_lifecycle_equivalence_claimed"] and value["new_same_shape_single_grad_cases"]==80','value["all160_forward_and_declared_backward_lifecycle_equivalence_claimed"] and value["new_same_shape_single_grad_cases"]==160',1),
      ("PASS_ALL80_ACTUAL_DIVISION_AND_FULL_ORIGINAL_RAW_REPLAY","PASS_ALL160_ACTUAL_ADD_SUB_AND_FULL_ORIGINAL_RAW_REPLAY",2),
      ("events=240,backwards=204,genuine_saved_errors=20,successful_backward_calls=184,mutations=24","events=480,backwards=408,genuine_saved_errors=0,successful_backward_calls=408,mutations=48",1),
      ("all160_individual_case_reports_reread=True","all320_individual_case_reports_reread=True",1)]
    need(edits(direct) == expected_controller, "controller only reviewed names and literal complete population counts")
    parsed = [name for name in P if name.endswith(".py") and ast.parse(P[name]) is not None]
    predicates = {}
    for name in ("probe/reader.py", "probe/run.py", "probe/preflight.py", "probe/gate_stage.py", "probe/binding.py", "probe/cold-reader.py", "controller.py"):
        before, after = need_calls(old[name]), need_calls(P[name])
        need(len(before) == len(after), "all original need call population " + name)
        predicates[name] = dict(original=before, current=after,
            exact_unchanged=sum(a["predicate"] == b["predicate"] for a, b in zip(before, after)))
    for name in ("clean", "same_object"):
        need(whole_function(P["probe/reader.py"], name) == whole_function(old["probe/reader.py"], name), "entire original reference function " + name)
    validation = parse(P["probe/fixed215-validation-derivation.json"])
    raw = reference["run.py"]
    need(raw == P["probe/basis-fixed215-singlelinear160-run.py"] and pin(raw) == validation["whole_original"], "entire actual160 reference coordinator basis")
    text = raw.decode()
    start = text.index(validation["start_marker"])
    end = text.index(validation["end_marker"], start)
    need(validation["dedent_spaces"] == 8, "exact original dedent")
    block = ("\n".join(line[8:] if line.startswith(" " * 8) else line for line in text[start:end].split("\n")) + "\n").encode()
    need(block == P["probe/fixed215-validation-block.py"] and pin(block) == validation["block"], "all current215 original validation statements byte-identical")
    return dict(source_index=pin(P["probe/source-index.json"]), original277_manifest=pin(P["probe/original277-source-pins.json"]),
                source_index_files=65, ast_files=len(parsed), complete_packet_files=74, unchanged=unchanged, changed=changed, added=added,
                source_inverse_results=chains, controller_inverse_results=controller_rows, original_predicates=predicates,
                validation_block=pin(block), validation_need_calls=need_calls(block),
                engine_and_model_whole_original80_bytes=True, complete_reader_file_unchanged=False,
                reader_original_numeric_version_owner_and_lifetime_predicates_preserved_outside_explicit_deltas=True)

def event_metadata(sample, row):
    need(row["id"] == sample["id"] and row["scope"] == sample["scope"] and row["input_sha256"] == digest(sample), "actual row matches exact literal case")
    need(row["calls"] == len(sample["actions"]) and [e["action"] for e in row["results"]] == sample["actions"], "every original action in exact order")
    need(row["actual_Torch_executed"] is True and row["native_executed"] is False and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False, "actual-only provenance labels")
    counts = Counter()
    for action, event in zip(sample["actions"], row["results"]):
        need(event["status"] == "success", "all declared linear events actually succeeded")
        counts["events"] += 1
        if action.startswith("backward_"):
            special = {"backward_saved_error", "backward_freed_error", "backward_after_unsaved_mutation", "backward_without_saved"}
            seed = 1 if action in special else (0 if action == "backward_free" else int(action.rsplit("_", 1)[1]))
            retain = action not in special | {"backward_free"} and seed < 2
            need(event["seed_index"] == seed and event["retain_graph"] is retain and event["create_graph"] is False, "full source seed/retain action identity")
            need(event["actual_Torch_operator_calls"] == 1, "one original backward event")
            counts["backwards"] += 1
            if action == "backward_without_saved":
                counts["without_saved"] += 1
            if action == "backward_after_unsaved_mutation":
                counts["old_unsaved"] += 1
        elif action.startswith("mutate_"):
            need(event["actual_Torch_operator_calls"] == 1, "one original mutation event")
            counts["mutations"] += 1
        else:
            need(action in ("release_left", "release_right", "release_both") and event["actual_Torch_operator_calls"] == 0, "original public release action")
            counts["releases"] += 1
    need(row["actual_forward_calls"] == 1 and row["actual_backward_calls"] == counts["backwards"]
         and row["actual_mutation_calls"] == counts["mutations"], "whole observed operation census")
    return counts

def population_review(P, old, reference, numeric):
    rows = parse(P["probe/cases.json"])
    parents = parse(old["probe/cases.json"])
    need(len(rows) == 160 and len(parents) == 80 and rows == parse(reference["cases.json"]), "complete original80 times two projection")
    details = []
    totals = Counter()
    action_changes = 0
    for index, row in enumerate(rows):
        parent = parents[index % 80]
        expected = copy.deepcopy(parent)
        operation = "add" if index < 80 else "sub"
        expected.update(id=index, operation=operation, operation_selector=1 if operation == "add" else 2,
                        name=operation + parent["name"][3:], error_events=0)
        expected["actions"] = ["backward_without_saved" if a in ("backward_saved_error", "backward_freed_error") else a for a in parent["actions"]]
        need(row == expected, "entire literal original80 case projection " + str(index))
        need(row["requires_grad"] in ([True, False], [False, True]) and row["shared_parent"] is False
             and row["scope"] == "single_grad_same_shape", "only declared original single-gradient domain")
        changes = [(i, a, b) for i, (a, b) in enumerate(zip(parent["actions"], row["actions"])) if a != b]
        action_changes += len(changes)
        observed = numeric["rows"][index]
        counts = event_metadata(row, observed)
        totals.update(counts)
        details.append(dict(id=index, operation=operation, parent_id=index % 80, input_sha256=digest(row),
                            original_actions=parent["actions"], actions=row["actions"], changes=changes, events=dict(counts)))
    need([r["id"] for r in numeric["rows"]] == list(range(160)), "entire160 actual rows in exact order")
    need(dict(totals) == dict(events=480, backwards=408, releases=24, mutations=48, old_unsaved=8, without_saved=40),
         "full160 events/backwards/mutations/release-event/action census")
    need(action_changes == 40 and sum(r["error_events"] for r in rows) == 0, "exact40 former Saved/freed actions and zero new expected errors")
    constants = literal_assignments(P["probe/cases.py"])
    need(constants["FIXTURE_BYTES"] == len(P["probe/cases.json"]) and constants["FIXTURE_SHA256"] == pin(P["probe/cases.json"])["sha256"]
         and constants["POPULATION_SHA256"] == digest(rows), "entire native literal population identities")
    need(tuple(constants[k] for k in ("CASES","EVENTS","BACKWARDS","ERRORS")) == (160,480,408,0), "all current cases module count constants")
    return dict(cases=160, totals=dict(totals), former_saved_or_freed_actions=40, expected_errors=0,
                release_count_is_events_not_individual_objects=True, rows=details)

def reference_review(C, reference, captured, numeric_raw, numeric):
    source_index = parse(reference["source-index.json"])
    need(pin(reference["source-index.json"]) == C["reference_source_manifest"] and source_index["files"] == C["reference_source_files"], "entire45 reference source index binding")
    need(len(C["reference_source_files"]) == 45 and set(reference) == set(C["reference_source_files"]) | {"source-index.json"}, "all46 original reference package files")
    for name, data in reference.items():
        need(captured["source/" + name] == data, "whole actual reference source equals frozen audited source " + name)
        if name != "source-index.json":
            need(pin(data) == C["reference_source_files"][name], "full reference source identity " + name)
    direct = {n for n in C["reference_files"] if n in captured}
    need(len(direct) == 8 and len(C["reference_files"]) == 11, "exact eleven reference inputs")
    for name in direct:
        need(pin(captured[name]) == C["reference_files"][name], "whole actual reference small file " + name)
    numeric_name = "actual/actual-provenance/native-reference.json"
    need(pin(numeric_raw) == C["reference_files"][numeric_name], "whole nine MB actual numeric JSON identity")
    outer = parse(captured["actual/report.json"])
    provenance = parse(captured["actual/actual-provenance/report.json"])
    data = parse(captured["actual/actual-provenance/singlelinear160-report.json"])
    receipt = parse(captured["actual/process/runner.json"])
    intent = parse(captured["actual/process/request-intent.json"])
    source_report = parse(captured["source-admission.json"])
    need(outer["status"] == "PASS_COMPLETE_FIXED_TORCH160_F64_ADD_SUB_AND_FULL_CUSTODY" and outer["error"] is None
         and outer["Torch_executed"] is True and outer["native_executed"] is False and outer["native_qualified"] is False
         and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"] and outer["lock_released_before_join"]
         and outer["private_files"] == 17467 and outer["official_members"] == 12567, "actual complete reference outer metadata")
    need(outer["source_manifest"] == C["reference_source_manifest"] and outer["environment"] == C["environment"], "actual source/environment identities")
    for name, key in ((numeric_name,"actual_native_reference"), ("actual/actual-provenance/report.json","actual_eleven_report"),
                      ("actual/actual-provenance/singlelinear160-report.json","actual_singlelinear160_report")):
        need(C["reference_files"][name] == outer[key], "outer binds complete actual file " + name)
    custody_names = {"actual/complete-private-before.json", "actual/complete-private-after.json"}
    need(set(C["reference_files"]) - direct - {numeric_name} == custody_names, "only two large custody files not reread here")
    for key, name in (("before","actual/complete-private-before.json"), ("after","actual/complete-private-after.json")):
        need(pin_fields(outer[key]) == C["custody"] == C["reference_files"][name], "recorded exact entire custody identity " + key)
    need(receipt["started"] is True and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
         and receipt["cleanup_errors"] == receipt["running_descendants_after_cleanup"] == receipt["terminated_process_groups"] == [],
         "whole original source receipt exit/EOF/cleanup metadata")
    for stream in ("stdout","stderr"):
        need(pin(captured["actual/process/runner." + stream]) == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]), "whole original receipt stream " + stream)
    need(receipt["argv"] == intent["argv"] and intent["timeout_seconds"] == receipt["timeout_seconds"] == 1200, "whole source request and actual argv binding")
    for value in (numeric, data, provenance):
        process = value["actual_process"]
        need(process["pid"] == receipt["pid"] and process["argv"] == intent["argv"] and process["cwd"] == intent["cwd"], "same recorded PID/argv/cwd for all current observations")
        need(process["flags"] == dict(dont_write_bytecode=1, isolated=0, no_site=0, optimize=0), "original reference Python flags")
    need([x["pid"] for x in receipt["tracked_processes"]].count(receipt["pid"]) == 1, "unique original tracked parent PID")
    checks = provenance["oracle_provenance"]["checks"]
    need(provenance["status"] == "PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and provenance["oracle_provenance"]["status"] == "PASS" and len(checks) == 11
         and all(value is True for value in checks.values()), "all11 current recorded original metadata predicates")
    need(provenance["oracle_provenance"] == numeric["oracle_provenance"], "all complete original11 provenance copied consistently")
    need(data["status"] == "OBSERVED_ALL160_ACTUAL_FIXED_TORCH_F64_ADD_SUB" and data["error"] is None
         and (data["cases"],data["actual_events"],data["actual_backward_calls"],data["observed_successes"],data["observed_exceptions"]) == (160,480,408,160,0),
         "all160 actual metadata counts")
    need(data["rng_unchanged"] is True and data["rng_before_hex"] == data["rng_after_hex"], "recorded whole original RNG equality")
    need(data["actual_cpu_capability"] == provenance["actual_cpu_capability"] == numeric["cpu_capability"] == "AVX2"
         and data["torch_threads"] == provenance["torch_threads"] == numeric["threads"] == 1, "same actual original CPU/thread profile")
    need(numeric["schema"] == "heptatorch.f64-singlelinear160.actual-fixed-reference.r156.v1"
         and (numeric["cases"],numeric["events"],numeric["backwards"]) == (160,480,408)
         and numeric["status"] == "PASS" and numeric["native_executed"] is False and numeric["actual_PyTorch_reference_executed"] is True
         and numeric["host_expected_numeric_values_computed"] is False and numeric["full_pytorch_rewrite_complete"] is False,
         "literal actual-only complete numeric reference scope")
    need(numeric["case_source"] == pin(reference["cases.json"]) and data["case_source"] == numeric["case_source"]
         and numeric["application_driver"] == pin(reference["driver.py"]) and data["application_driver"] == numeric["application_driver"],
         "entire executed cases and collector driver identity")
    need(source_report["status"] == "PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL160_LITERAL_CASES"
         and source_report["only_declared_operation_and_no_saved_action_changed"] is True
         and source_report["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"] is True,
         "actual independently audited reference source admission identity")
    return dict(actual_source_files_reread=46, current_small_files_reread=8, numeric_file=pin(numeric_raw),
                reference_bindings=copy.deepcopy(C["reference_files"]), actual_reference_pid=receipt["pid"],
                original11_recorded_checks=checks, whole_numeric_tensor_values_recomputed=False,
                original_full_read_reference_executed=False, source_proof_verify_repeated=False,
                two_custody_files_full_bytes_reread_here=False, custody_identity_records_match=True,
                original_mandatory_custody_guards_preserved=True, current_private_installation_rescanned_here=False)

def encode_in_original_order(value, template):
    """Restore only JSON member order from the pinned complete original config."""
    def ordered(current, original):
        need(type(current) is type(original), "original JSON node type retained")
        if isinstance(original, dict):
            need(set(current) == set(original), "original JSON object member set retained")
            return {key: ordered(current[key], original[key]) for key in original}
        if isinstance(original, list):
            need(len(current) == len(original), "original JSON array length retained")
            return [ordered(a, b) for a, b in zip(current, original)]
        need(current == original, "every original JSON scalar exactly restored")
        return current
    return (json.dumps(ordered(value, template), ensure_ascii=True, sort_keys=False,
                       indent=2, allow_nan=False) + "\n").encode()

def cold_review(C, H, sources, files, records):
    need(H["root"] == C["cold_root"], "same actual new cold root")
    need(H["expected_source"] == C["source"] and H["expected_native"] == C["native"], "full frozen H packet source/native identities")
    derived = {"source/config.json", "cold/config.json", "source-config-inverse.json", "cold-config-inverse.json"}
    need(set(C["cold_source_files"]) == set(sources) | derived and len(C["cold_source_files"]) == 68, "entire64 frozen plus four actual config-derived files")
    complete_sources = dict(sources)
    complete_sources.update({name: files[name] for name in derived})
    need(set(C["cold_files"]) == set(files) and len(files) == 37, "all37 current cold metadata records")
    for name, raw in files.items():
        need(pin(raw) == C["cold_files"][name], "whole actual cold result " + name)
    source_inverse = parse(files["source-config-inverse.json"])
    source_original = sources["source/original-local-config.json"]
    source_effective = files["source/config.json"]
    need(pin(source_original) == source_inverse["original"] and pin(source_effective) == source_inverse["effective"], "whole actual source config endpoints")
    sequence = [(source_inverse["before"], source_inverse["after"], source_inverse["count"])]
    need(transform(source_original, sequence, "source physical root") == source_effective, "entire source config exact one path inverse")
    cold_inverse = parse(files["cold-config-inverse.json"])
    cold_original = sources["cold/original-local-config.json"]
    cold_effective = files["cold/config.json"]
    need(pin(cold_original) == cold_inverse["original"] and pin(cold_effective) == cold_inverse["effective"], "whole cold config endpoints")
    before, after = parse(cold_original), parse(cold_effective)
    restored, forward = copy.deepcopy(after), copy.deepcopy(before)
    keys = []
    for edit in cold_inverse["edits"]:
        key = edit["key"]
        need(key not in keys and forward[key] == edit["before"] and restored[key] == edit["after"], "exact config field endpoints " + key)
        forward[key] = edit["after"]
        restored[key] = edit["before"]
        keys.append(key)
    need(len(keys) == 11 and forward == after and restored == before
         and encode(forward) == cold_effective and encode_in_original_order(restored, before) == cold_original, "whole11-field JSON config exact bytes both directions")
    need(set(keys) == {"builder","compiler","linker","output","parent","source","source_artifacts","source_producer","source_report","source_report_pin","supervisor"},
         "only actual physical roots and actual source report pin changed")
    need(after["source_report_pin"] == pin(files["source-out/source-admission.json"]), "cold config binds exact H source result")
    for name, row in after["source_artifacts"].items():
        actual_name = row["path"].removeprefix(C["cold_root"] + "/")
        need(pin(files[actual_name]) == row["pin"], "whole actual source artifact " + name)
    source = parse(files["source-out/source-admission.json"])
    need(source["source"] == C["source"] and source["parent"] == C["parent"] and source["functions"] == source["all_original_SSA_function_checks"] == 3400
         and source["changed_functions"] == ["binary","f64binaryad_node_valid","f64binaryad_backward"]
         and source["unchanged_parent_functions"] == 3397 and source["added_functions"] == []
         and source["whole_parent_inverse_exact"] is True and source["all_inputs_unchanged"] is True, "actual three-body current source admission record")
    need(source["strict_original_parser"] == dict(blocks=37123, functions=3400, instructions=157300), "entire recorded source parser census")
    need(len(source["inputs"]) == 23, "all23 recorded original source inputs")
    for path, expected in source["inputs"].items():
        if path == C["arguments"]["parent_source"]:
            need(expected == C["parent"], "recorded full immediate fe365 source parent")
        else:
            need(path.startswith(C["cold_root"] + "/"), "current source input physical root")
            name = path.removeprefix(C["cold_root"] + "/")
            need(name in complete_sources and pin(complete_sources[name]) == expected, "whole original source input " + name)
    for key, filename in (("whole_function_inverses","source-out/whole-function-inverses.json"), ("function_provenance","source-out/function-provenance.json")):
        need(pin(files[filename]) == source[key], "whole source result exact identity " + key)
    pair = parse(files["paired/report.json"])
    outer = parse(files["report.json"])
    need(pair["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD"
         and outer["status"] == "PASS_IDENTICAL_SINGLELINEAR3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS"
         and pair["source"] == outer["source"] == C["source"] and pair["native"] == outer["native"] == C["native"],
         "same actual paired source/native identity")
    need(pair["complete_products_identical"] and pair["complete_products_and_reports_reread_after_both_builds"]
         and pair["all_inputs_unchanged"] and outer["all_inputs_unchanged"], "actual paired completion metadata")
    need(C["arguments"]["binary"] == C["cold_root"] + "/paired/native-first/heptatorch"
         and C["arguments"]["build_report"] == C["cold_root"] + "/paired/native-first/build.json", "exact selected first image and full report")
    expected = parse(sources["expected-local-products.json"])
    first_products = parse(files["paired/native-first-products.json"])
    second_products = parse(files["paired/native-second-products.json"])
    need(expected == first_products == second_products and len(expected) == 94, "all188 product hash/size/mode records equal frozen local inventory")
    builder_tree = ast.parse(sources["cold/builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"])
    native_modes = [n for n in ast.walk(builder_tree) if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute) and n.func.attr == "chmod"
                    and ast.dump(n.func.value, include_attributes=False) == ast.dump(
                        ast.parse('(out / "heptatorch")', mode="eval").body, include_attributes=False)]
    need(len(native_modes) == 1 and len(native_modes[0].args) == 1
         and ast.literal_eval(native_modes[0].args[0]) == 0o500,
         "exact original builder sets native image mode0500")
    need(pin_fields(expected["heptatorch"]) == C["native"] and expected["heptatorch"]["mode"] == 0o500
         and pin_fields(expected["runtime.hepta"]) == C["source"], "whole actual ELF/source records")
    build_details = {}
    for which in ("native-first","native-second"):
        prefix = "paired/" + which + "/"
        build = parse(files[prefix + "build.json"])
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False and build["all_inputs_unchanged"] is True
             and build["source_sha256"] == SOURCE and build["native_sha256"] == NATIVE and build["native_bytes"] == C["native"]["bytes"]
             and build["functions"] == 3400 and len(build["units"]) == build["units_planned"] == 29 and len(build["processes"]) == 30,
             "entire original build metadata population " + which)
        need(build["compiler_sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
             and build["linker_sha256"] == "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68", "same original fixed compiler/linker")
        need(build["manifest_sha256"] == pin(files["paired/partition/manifest.json"])["sha256"], "full actual partition manifest")
        for unit, process in zip(build["units"], build["processes"]):
            name = unit["name"]
            need(name == process["name"] and unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0, "one original result per unit")
            desired = {".hepta":dict(bytes=process["input_bytes"],sha256=process["input_sha256"]),
                       ".o":dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"]),
                       ".stderr":dict(bytes=process["stderr_bytes"],sha256=process["stderr_sha256"])}
            for suffix, want in desired.items():
                need(pin_fields(expected[name + suffix]) == want and expected[name + suffix]["mode"] == 0o644, "whole unit metadata " + name + suffix)
            need(process["stdout_sha256"] == unit["object_sha256"] and process["stdout_bytes"] == unit["object_bytes"]
                 and process["input_sha256"] == unit["source_sha256"], "same complete compiler input/output metadata")
        link = build["processes"][-1]
        need(link["name"] == "link" and link["stdout_sha256"] == NATIVE and link["stdout_bytes"] == C["native"]["bytes"], "whole actual link output metadata")
        for name, stream in (("link.request.bin","input"), ("link.stderr","stderr")):
            need(pin_fields(expected[name]) == dict(bytes=link[stream + "_bytes"],sha256=link[stream + "_sha256"]), "whole actual link stream metadata " + name)
        need(all(p["started"] is True and p["exit_code"] == 0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True and p["stderr_bytes"] == 0
                 for p in build["processes"]), "all original30 process terminal metadata")
        binding = pair["builds"][which]
        need(binding["build"] == pin(files[prefix + "build.json"]) and binding["native"] == C["native"] and binding["source"] == C["source"]
             and binding["products"] == pin(files["paired/" + which + "-products.json"])
             and (binding["product_count"],binding["units"],binding["processes"]) == (94,29,30), "entire pair child report bindings")
        build_details[which] = dict(build=pin(files[prefix + "build.json"]), units=29, processes=30, products=94,
                                    whole_physical_products_reread_here=False)
    need(pair["partition"] == pin(files["paired/partition/partition.json"]), "whole partition result identity")
    for phase in ("partition","native-first","native-second"):
        base = "paired/processes/" + phase + "/"
        terminal = parse(files[base + "terminal.json"])
        request = parse(files[base + "request.json"])
        need(terminal["exit_code"] == 0 and terminal["started"] and terminal["stdout_EOF"] and terminal["stderr_EOF"]
             and terminal["stderr_bytes"] == 0 and terminal["cleanup_errors"] == [] and not terminal["forced_cleanup"], "complete original paired child receipt " + phase)
        need(terminal["argv"] == request["argv"], "same original paired request " + phase)
        for stream in ("stdout","stderr"):
            need(pin(files[base + "runner." + stream]) == dict(bytes=terminal[stream + "_bytes"],sha256=terminal[stream + "_sha256"]), "whole paired process stream " + phase + "/" + stream)
    return dict(cold_source_files=68, original_frozen_packet_files=64, actual_derived_files=sorted(derived),
                complete_current_cold_result_files=37, complete_source_inputs_bound=23, source_report=pin(files["source-out/source-admission.json"]),
                source_config_whole_inverse=True, cold_config_whole_inverse=True, cold_config_exact_changed_fields=keys,
                original_config_member_order_reconstructed_from_pinned_full_original_bytes=True,
                two_builds=build_details, identical_product_metadata_per_build=94,
                native_mode_bound_to_complete_original_producer_0500=True,
                physical_ELF_object_or_tool_files_reread_here=False, native_compilation_or_execution_repeated=False,
                cold_result_file_pins={name:pin(raw) for name,raw in sorted(files.items())})

def negative_controls(rows, observed):
    results = []
    def reject(label, mutation):
        changed = copy.deepcopy(observed[0])
        mutation(changed)
        try:
            event_metadata(rows[0], changed)
        except ValueError as exc:
            results.append(dict(control=label, rejected=True, reason=str(exc)))
        else:
            raise ValueError("metadata control not rejected: " + label)
    reject("wrong_reference_case_id", lambda row: row.__setitem__("id", 1))
    reject("wrong_complete_case_digest", lambda row: row.__setitem__("input_sha256", "0" * 64))
    reject("wrong_backward_seed", lambda row: row["results"][0].__setitem__("seed_index", 2))
    reject("wrong_backward_retain", lambda row: row["results"][0].__setitem__("retain_graph", False))
    reject("omitted_event", lambda row: row["results"].pop())
    reject("reordered_events", lambda row: row["results"].reverse())
    special_id = next(i for i, row in enumerate(rows) if "backward_without_saved" in row["actions"])
    special = copy.deepcopy(observed[special_id])
    position = rows[special_id]["actions"].index("backward_without_saved")
    for key, value in (("seed_index", 0), ("retain_graph", True)):
        changed = copy.deepcopy(special)
        changed["results"][position][key] = value
        try:
            event_metadata(rows[special_id], changed)
        except ValueError as exc:
            results.append(dict(control="without_saved_wrong_" + key, rejected=True, reason=str(exc)))
        else:
            raise ValueError("new no-Saved action control not rejected")
    return results

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(args.request.is_absolute() and args.output.is_absolute(), "absolute frozen review paths")
    root = args.request.parent
    request = parse(args.request.read_bytes())
    need(request["root"] == str(root) and request["output"] == str(args.output), "whole exact request paths")
    need(pin(Path(__file__).read_bytes()) == request["reviewer"], "entire frozen reviewer")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "isolated source/data reviewer")
    captured = {}
    for name, expected in request["inputs"].items():
        raw = (root / name).read_bytes()
        need(pin(raw) == expected, "complete immutable review input " + name)
        captured[name] = raw
    def I(name):
        return captured["inputs/" + name]
    final, P = packet(I("final-native160-package.json"), 74)
    parent, old = packet(I("parent-native80-package.json"), 59)
    ref_package, reference = packet(I("reference160-source-package.json"), 46)
    H, h64 = packet(I("h64-cold-source-package.json"), 64)
    C = parse(P["probe/runtime-config.json"])
    need(C["schema"] == "heptatorch.singlelinear160.native-binding.r156.v1"
         and C["source"] == dict(bytes=11157158,sha256=SOURCE)
         and C["native"] == dict(bytes=12558336,sha256=NATIVE)
         and C["parent"] == dict(bytes=11152676,sha256=PARENT), "actual immutable source/native/parent scope")
    need(final["source_manifest"] == pin(P["probe/source-index.json"]), "whole74 packet source index identity")
    old_config = parse(old["probe/runtime-config.json"])
    need(C["fixed215_source_files"] == old_config["fixed215_source_files"], "whole original fixed215 eleven-source closure unchanged")
    need(C["original277_manifest"] == pin(P["probe/original277-source-pins.json"]), "complete original277 manifest binding")
    transports = parse(I("transport-inputs.json"))
    decoded = {}
    for which in ("cold", "reference"):
        spec = transports[which]
        raw = unpack_base64(I(which + "-payload.json.gz.base64"), spec["payload"], spec["gzip"], spec["transport"])
        need(pin(I(which + "-restore-report.json")) == spec["restore_report"], "complete existing transport report " + which)
        decoded[which] = file_payload(raw, spec["files"], reference=(which == "reference"))
    cold_payload, cold_files, cold_records = decoded["cold"]
    reference_payload, reference_files, reference_records = decoded["reference"]
    need(cold_payload["root"] == C["cold_root"] and reference_payload["root"] == C["reference_root"], "whole actual captured physical roots")
    numeric_transport = parse(I("numeric-transport.json"))
    numeric_raw = unpack_base64(I("reference-numeric.json.gz.base64"), numeric_transport["raw"], numeric_transport["gzip"], numeric_transport["base64"])
    numeric = parse(numeric_raw)
    approved = parse(captured["approved-edits.json"])
    source = source_review(P, old, reference, I("verified-source-bridge.py"), parse(I("verified-bridge-inverse-rows.json")), approved)
    need(source["ast_files"] == 55, "all55 complete Python AST files")
    population = population_review(P, old, reference, numeric)
    refs = reference_review(C, reference, reference_files, numeric_raw, numeric)
    cold = cold_review(C, H, h64, cold_files, cold_records)
    controls = negative_controls(parse(P["probe/cases.json"]), numeric["rows"])
    need(len(controls) == 8 and all(row["rejected"] for row in controls), "all eight semantic metadata controls rejected")
    for name, raw in captured.items():
        need((root / name).read_bytes() == raw, "entire review input reread unchanged " + name)
    need(AUDIT == dict(process_attempts=0, network_attempts=0, prohibited_import_attempts=0), "pure data/source review audit")
    args.output.mkdir(parents=True, exist_ok=False)
    details = dict(schema="heptatorch.native160.independent-source-data-review.details.r156.v1",
        source=source, population=population, reference=refs, cold=cold, negative_controls=controls,
        complete_input_pins=request["inputs"], original_subject_sources_imported_or_executed=False)
    write(args.output / "details.json", details)
    report = dict(schema="heptatorch.native160.independent-source-data-review.r156.v1",
        status="PASS_INDEPENDENT_NATIVE160_SOURCE_AND_RECORDED_DATA_BINDINGS",
        final_packet=pin(I("final-native160-package.json")), source_index=source["source_index"],
        runtime_config=pin(P["probe/runtime-config.json"]), source=C["source"], native=C["native"], parent=C["parent"],
        full_source_files=74, source_index_files=65, python_AST_files=55, original_files_unchanged=41,
        explicit_existing_files_changed=18, additional_complete_basis_files=15,
        current_whole_historical_inverses=9,current_whole_immediate_inverses=9,
        parent_whole_historical_inverses_rechecked=9,parent_whole_immediate_inverses_rechecked=9,
        controller_whole_inverse_relations=4, original277_manifest_preserved=True,
        engine_and_model_whole_original80=True, reader_complete_file_unchanged=False,
        reader_all_original_predicates_outside_reviewed_deltas_preserved=True,
        cases=160,events=480,backwards=408,declared_saved_errors=0,mutations=48,release_events=24,
        new_without_saved_actions=40,original_after_unsaved_actions=8,
        complete_reference_source_files=46,complete_reference_small_actual_files=8,
        complete_reference_numeric_file=pin(numeric_raw),recorded_original11_checks=11,
        reference_actual_pid=refs["actual_reference_pid"],cold_source_files=68,cold_result_files=37,
        paired_recorded_units_each=29,paired_recorded_products_each=94,negative_controls_rejected=8,
        all_inputs_unchanged=True,details=pin((args.output / "details.json").read_bytes()),audit=AUDIT,
        scope=dict(subject_code_imported_or_executed=False,source_proof_repeated=False,
            native_executed=False,Torch_executed=False,controller_or_runtime_observer_executed=False,
            tensor_numeric_values_computed=False,complete_original_read_reference_executed=False,
            complete_current_custody_file_bytes_reread=False,current_private_installation_rescanned=False,
            physical_native_objects_or_tool_files_reread=False,runtime_or_numeric_qualification_transferred=False,
            family_source_universal_proof_closed=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False),
        limitations=[
          "Two current custody files are bound to exact actual outer identity records and retained mandatory full reader predicates; this review did not reread their entire bytes.",
          "All188 product hash/size/mode records agree; this source/data review did not physically reread their ELF/object/tool files.",
          "The original full reader, reference source-proof, preflight, controller, native engine, Torch and runtime observers were not executed.",
          "The original277 full manifest is preserved and its reader calls remain; original277 live files were not independently rescanned here.",
          "This review supplies source/data wiring evidence only and grants no native, numeric, family or default-runtime qualification."])
    write(args.output / "report.json", report)
    print(json.dumps({k:report[k] for k in ("status","full_source_files","cases","events","backwards","negative_controls_rejected")},sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
