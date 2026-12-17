#!/usr/bin/env python3
"""Admit the entire unchanged physical original2440 refusal algorithm and independent route."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_COMMON = HERE / "common.py"
_RAW = _COMMON.read_bytes()
if hashlib.sha256(_RAW).hexdigest() != "7f9521834e09caa0aab65a00f7160ceb4e7dddee8205c3c9d6c3cdd730107b18":
    raise ValueError("whole original2440 refusal orchestration")
_SPEC = importlib.util.spec_from_file_location(__name__ + "_common", _COMMON)
common = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = common
exec(compile(_RAW, str(_COMMON), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _COMMON.read_bytes() != _RAW:
    raise ValueError("complete original2440 orchestration changed during load")
need, identity, canonical = common.need, common.identity, common.canonical
import ast

WORKFLOW = ".github/workflows/hia-typed-triangle-original2440-refusal.yml"
ORIGINAL_WORKFLOW = ".github/workflows/hia-typed-triangle-scoped-positive64.yml"
ORIGINAL_WORKFLOW_IDENTITY = dict(bytes=83639,
    sha256="fdae04ec439930b6901d983f655b2bb542ccdd6845234df4c0fec9a3b9cf1314")
OLD_TEMP = "hia-typed-triangle-scoped-positive64"
TEMP = "hia-typed-triangle-original2440-refusal"
FILES = {"common.py", "check.py", "run.py", "verify.py", "README.md",
         "source-edits.json", "workflow-edits.json"}
ORIGINAL_DEFINITIONS = {"population", "refusal_memory", "capture", "refuse", "execute",
                        "entry_census", "inventory", "process_proof", "main"}


def definitions(raw):
    text = raw.decode("utf-8")
    lines, result = text.splitlines(keepends=True), {}
    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                key = ".".join((*prefix, child.name))
                need(key not in result, "one complete lexical definition: " + key)
                result[key] = "".join(lines[child.lineno - 1:child.end_lineno]).encode("utf-8")
                walk(child, (*prefix, child.name))
            else:
                walk(child, prefix)
    walk(ast.parse(text), ())
    return result


def inverse(before, current, edits):
    stages, raw = [], before
    for index, row in enumerate(edits):
        old, new = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        need(old and new and row["count"] > 0 and identity(raw) == row["input"],
             "complete nonempty workflow stage input")
        starts, offset = [], 0
        while True:
            at = raw.find(old, offset)
            if at < 0:
                break
            starts.append(at)
            offset = at + len(old)
        need(starts == row["before_positions"] and len(starts) == row["count"],
             "every original workflow literal occurrence")
        chunks, cursor, length, positions = [], 0, 0, []
        for at in starts:
            part = raw[cursor:at]
            chunks.append(part)
            length += len(part)
            positions.append(length)
            chunks.append(new)
            length += len(new)
            cursor = at + len(old)
        chunks.append(raw[cursor:])
        result = b"".join(chunks)
        need(positions == row["positions"] and identity(result) == row["output"],
             "recorded positions are measured in the complete after-stage bytes")
        stages.append((raw, result, old, new, positions, row["count"]))
        raw = result
    need(raw == current, "entire forward workflow derivation")
    for previous, following, old, new, positions, count in reversed(stages):
        need(raw == following, "whole positioned inverse input")
        for at in reversed(positions):
            need(raw[at:at + len(new)] == new, "exact complete inverse position")
            raw = raw[:at] + old + raw[at + len(new):]
        need(raw == previous, "whole positioned inverse result")
    need(raw == before, "entire original workflow reconstructed by positions")
    raw = current
    for previous, following, old, new, positions, count in reversed(stages):
        need(raw == following and raw.count(new) == count, "complete global inverse multiplicity")
        raw = raw.replace(new, old)
        need(raw == previous, "whole global inverse stage")
    need(raw == before, "entire original workflow reconstructed globally")
    return dict(stages=len(stages), positions=sum(len(row[4]) for row in stages),
                whole_forward=True, whole_position_inverse=True, whole_global_inverse=True)


def steps(raw):
    lines, starts = raw.splitlines(keepends=True), []
    for index, line in enumerate(lines):
        if line.startswith(b"      - name: "):
            starts.append((index, line[len(b"      - name: "):].strip().decode("utf-8")))
    need(len({name for _, name in starts}) == len(starts), "unique whole workflow step labels")
    return {name:b"".join(lines[start:starts[index + 1][0] if index + 1 < len(starts) else len(lines)])
            for index, (start, name) in enumerate(starts)}


def workflow(inputs, files, ledger_identity):
    path = HERE / "workflow-edits.json"
    ledger = inputs.json(path)
    need(ledger["schema"] == "heptatorch.original2440-refusal.workflow-inverse.v1"
         and ledger["original_path"] == ORIGINAL_WORKFLOW
         and ledger["path"] == WORKFLOW
         and ledger["original"] == ORIGINAL_WORKFLOW_IDENTITY
         and ledger["job_timeout_minutes"] == 360
         and ledger["original_six_deadlines"] == [7200,7200,600,600,1800,1800]
         and ledger["actual_selected_deadlines"] == [600,600,600]
         and ledger["old_negative_source_changed"] is False
         and ledger["original_failure_reclassified"] is False,
         "explicit historical route, fixed whole parent and unchanged limits")
    before = inputs.read(ROOT / ORIGINAL_WORKFLOW, ORIGINAL_WORKFLOW_IDENTITY)
    current = inputs.read(ROOT / WORKFLOW, ledger["current"])
    need(ledger["original_text"].encode("utf-8") == before, "complete original23-step workflow retained")
    proof = inverse(before, current, ledger["edits"])
    old, new = steps(before), steps(current)
    need(len(old) == 23 and len(new) == 19
         and list(new) == ledger["current_order"]
         and list(old) == ledger["original_order"],
         "entire historical23-step registry and explicit19-step independent route")
    preserved = {}
    for name in ledger["complete_preserved_original_steps"]:
        expected = old[name].replace(OLD_TEMP.encode(), TEMP.encode())
        need(new[name] == expected, "complete original source/cold/archive gate: " + name)
        preserved[name] = identity(expected)
    need(len(preserved) == 15, "all12 source/bootstrap/four-cold plus3 complete archive/upload gates")
    pins = dict(files)
    pins[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = ledger_identity
    marker = b"original_refusal_pins = json.loads(r'''"
    need(current.count(marker) == 1, "one whole actual independent-route pin map")
    start = current.index(marker) + len(marker)
    end = current.index(b"''')", start)
    need(json.loads(current[start:end]) == pins == ledger["complete_source_pins"],
         "all actual authored file and source-ledger identities are bound in the workflow")
    need(current.count(b"timeout-minutes: 360") == 1
         and b"cancel-in-progress: false" in current,
         "original360-minute job bound and no cancellation of active historical evidence")
    return dict(original=ORIGINAL_WORKFLOW_IDENTITY, current=identity(current),
        complete_preserved_original_steps=preserved, complete_source_pins=pins,
        whole_inverse=proof, current_order=list(new), job_timeout_minutes=360,
        actual_selected_deadlines=[600,600,600], old_negative_source_changed=False)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host -I -S -B")
    inputs = common.reference.Inputs()
    need({path.name for path in HERE.iterdir()} == FILES
         and all(path.is_file() and not path.is_symlink() for path in HERE.iterdir()),
         "entire independent receiving directory with no omitted or redirected file")
    ledger_raw = inputs.read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.original2440-refusal.source-closure.v1"
         and ledger["original_namespace"] == common.ORIGINAL.relative_to(ROOT).as_posix()
         and ledger["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and ledger["selected_source"] == common.SOURCE
         and ledger["parent_source"] == common.PARENT_SOURCE
         and ledger["whole_original_negative_edits"] == []
         and ledger["native_HIA_changed_here"] is False
         and ledger["original_failure_reclassified"] is False,
         "fixed exact historical image and zero changes to the entire original algorithm")
    expected_names = {str(HERE.relative_to(ROOT) / name)
                      for name in FILES - {"source-edits.json", "workflow-edits.json"}}
    need(set(ledger["files"]) == expected_names, "all four authored Python files and README")
    files = {}
    for name, fact in sorted(ledger["files"].items()):
        raw = inputs.read(ROOT / name, fact)
        files[name] = identity(raw)
        if name.endswith(".py"):
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
    for name, fact in sorted(ledger["fixed_sources"].items()):
        inputs.read(ROOT / name, fact)
    original = ledger["original_negative"]
    old_path = common.ORIGINAL / "negative.py"
    need(original["path"] == old_path.relative_to(ROOT).as_posix()
         and original["identity"]["sha256"] == common.NEGATIVE_SHA,
         "real physical original entry rather than a virtual or projected replacement")
    raw = inputs.read(old_path, original["identity"])
    need(original["complete_text"].encode("utf-8") == raw, "entire unchanged original negative source")
    bodies = definitions(raw)
    need(set(bodies) == ORIGINAL_DEFINITIONS == set(original["complete_definitions"]),
         "every complete original lexical callable, including main")
    preserved = {}
    for name, record in original["complete_definitions"].items():
        need(bodies[name] == record["complete_text"].encode("utf-8")
             and identity(bodies[name]) == record["identity"], "whole original body: " + name)
        preserved[name] = identity(bodies[name])
    historical = common.historical_source()
    population = common.negative.population()
    need(population == historical["complete_refusal_population"]
         and len(population) == 4, "every original raw16/rank5/rank64 refusal recipe")
    base = Path("/ordinary-source-plan")
    whole = common.launcher.stages(base / "binary", base / "candidate", base / "reference", base / "output")
    _, selected = common.original_plan(base / "binary", base / "candidate", base / "output")
    need(json.loads(canonical(whole)) == historical["whole_stage_plan"] and selected == whole[2:4],
         "complete six-stage function has its original argv and original deadlines")
    source_raw = inputs.read(ROOT / "reports/scoped_view_positive_depth64_v1/candidate2440.hepta", common.SOURCE)
    parent_raw = inputs.read(ROOT / "reports/public_leaf_canonical_handle_v1/candidate2440.hepta", common.PARENT_SOURCE)
    need(identity(source_raw) == ledger["selected_source"] and identity(parent_raw) == ledger["parent_source"],
         "complete historical2440 source pair is fixed before native compilation")
    actual_common = common.census(common)
    actual_entry = common.negative.entry_census()
    actual_guard = common.census(sys.modules[__name__])
    workflow_proof = workflow(inputs, files, identity(ledger_raw))
    need(common.census(common) == actual_common and common.negative.entry_census() == actual_entry
         and common.census(sys.modules[__name__]) == actual_guard,
         "all nineteen live CodeType fields and nested values remain unchanged")
    complete = inputs.recheck()
    result = dict(schema="heptatorch.original2440-refusal.source-readback.v1",
        status="PASS_COMPLETE_ORIGINAL2440_REFUSAL_SOURCE_AND_UNCHANGED_PHYSICAL_ENTRY",
        complete_original_source_guard=historical, complete_original_negative=original["identity"],
        preserved_complete_original_definitions=preserved, complete_population=population,
        complete_original_stage_plan=whole, selected_original_stages=selected,
        source=common.SOURCE, parent_source=common.PARENT_SOURCE,
        functions=2440, four_cold_images_required=4, object_files_required=176,
        compile_link_children_required=180, native_sessions_required=4,
        unsupported_domain_refusals_required=24, late_rollbacks_required=12,
        stale_permission_refusals_required=8, rollback_frames_required=44,
        actual_common_CodeTypes=actual_common, actual_original_entry_CodeTypes=actual_entry,
        actual_guard_CodeTypes=actual_guard, whole_workflow=workflow_proof,
        complete_inputs=complete, original_negative_source_changed=False,
        original_3104_numerical_qualification_transferred=False,
        old_native_qualification_transferred=False, runtime_qualified=False,
        native_executed=False, Torch_executed=False, public_qualification="HOLD",
        full_pytorch_rewrite_complete=False)
    return json.loads(canonical(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    common.reference.dump(args.output, result)
    print(canonical({key:result[key] for key in
        ("status", "functions", "native_sessions_required", "unsupported_domain_refusals_required",
         "late_rollbacks_required", "stale_permission_refusals_required", "native_executed", "Torch_executed")}))


if __name__ == "__main__":
    main()
