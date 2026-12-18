#!/usr/bin/env python3
"""Recover only original window4 from the fixed attempt1 handoff in a separate truthful run."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":5274,"sha256":"d44ff42bec9a5d4114b2cd429ac4f18e3cd14149aa7a2392f5b61b3766417967"}

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed native17 read-only receipt: " + reason)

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

def load_fixed(path, expected, name):
    raw, physical = read_stable(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read_stable(path, expected) == (raw, physical), "fixed local module unchanged during import")
    return module


def complete_metadata_value(value, kind):
    if kind == "run":
        return value
    key = "jobs" if kind == "jobs" else "artifacts"
    need(type(value) is dict and type(value[key]) is list
         and value["total_count"] == len(value[key])
         and len({row["id"] for row in value[key]}) == len(value[key]),
         "complete official metadata population")
    return dict(value, **{key: sorted(value[key], key=lambda row: row["id"])})


def original_failure(contract, evidence):
    values = {key: parse_json(raw.encode("utf-8")) for key, raw in evidence["complete_official"].items()}
    need(set(values) == {"run", "jobs", "artifacts"}, "three complete original official resources")
    run, jobs, artifacts = values["run"], values["jobs"]["jobs"], values["artifacts"]["artifacts"]
    need(run["id"] == 50358303128 and run["run_attempt"] == 1
         and run["head_sha"] == contract["original_receiving_head"]
         and run["status"] == "completed" and run["conclusion"] == "failure"
         and run["path"] == ".github/workflows/hia-rankn-double-matmul17-proof-parts.yml",
         "original receiving run remains its completed attempt1 failure")
    need(values["jobs"]["total_count"] == len(jobs) == 7
         and values["artifacts"]["total_count"] == len(artifacts) == 7,
         "all seven original jobs and seven actual artifacts")
    failed = [row for row in jobs if row["id"] == 155408541971]
    need(len(failed) == 1 and failed[0]["name"] == "Receive complete native17 report window 4"
         and failed[0]["conclusion"] == "failure" and failed[0]["status"] == "completed",
         "one original failed window4 job")
    need(all(row["run_id"] == run["id"] and row["head_sha"] == run["head_sha"]
             and row["run_attempt"] == 1 and row["status"] == "completed"
             and row["conclusion"] == ("failure" if row["id"] == failed[0]["id"] else "success")
             for row in jobs), "original preparation and only five successful windows preserved")
    steps = failed[0]["steps"]
    need(next(row for row in steps if row["number"] == 3)["conclusion"] == "failure"
         and all(next(row for row in steps if row["number"] == number)["conclusion"] == "skipped"
                 for number in (4, 5, 6, 7))
         and next(row for row in steps if row["number"] == 8)["conclusion"] == "failure",
         "original checkout failed before the receiver; absent upload is its actual consequence")
    names = {row["name"] for row in artifacts}
    expected = {"native17-complete-report-windows-50358303128-1",
                "native17-window-preparation-diagnostics-50358303128-1"}
    expected.update("native17-original-report-window-%d-50358303128-1" % index for index in (0, 1, 2, 3, 5))
    need(names == expected and len(names) == len(artifacts)
         and next(row for row in artifacts if row["id"] == 17261616827) == contract["handoff"]["complete_metadata"],
         "no original window4 artifact; only the fixed original finalized handoff")
    need("SSL connection timeout" in evidence["complete_failed_job_log"]
         and "from promisor remote" in evidence["complete_failed_job_log"]
         and "failed with exit code 128" in evidence["complete_failed_job_log"],
         "complete original checkout failure log is retained")
    need(evidence["complete_preparation_summary"]["index_identity"] == contract["index"]
         and evidence["complete_preparation_summary"]["windows"] == [0, 1, 2, 3, 4, 5]
         and evidence["complete_preparation_finalized_handoff"]["official_artifact"] ==
             contract["handoff"]["complete_metadata"], "same successful preparation and complete immutable index")
    return values


def parent_snapshot(base, contract, evidence, token, output):
    output.mkdir(parents=True, exist_ok=False)
    expected = original_failure(contract, evidence)
    urls = {"run": "/actions/runs/50358303128",
            "jobs": "/actions/runs/50358303128/jobs?per_page=100",
            "artifacts": "/actions/runs/50358303128/artifacts?per_page=100"}
    values = {}
    for kind, suffix in urls.items():
        value = base.H.api_json(contract, suffix, token, output / (kind + ".json"))
        need(complete_metadata_value(value, kind) == complete_metadata_value(expected[kind], kind),
             "all original terminal metadata values remain unchanged: " + kind)
        values[kind] = value
    return values


def source_admission(output, legacy, actual, baseline):
    output.mkdir(parents=True, exist_ok=False)
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.native17.window4.separate-recovery.contract.v1"
         and contract["namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["window_index"] == 4 and contract["recovery_attempt"] == 1,
         "one fixed window in a separate recovery namespace")
    manifest_raw, manifest_physical = read_stable(HERE / "source-manifest.json")
    manifest = parse_json(manifest_raw)
    expected_names = {"receive.py", "derived-window.py", "source-contract.json",
                      "derived-window-ledger.json", "original-failure.json", "README.md"}
    need(manifest["schema"] == "heptatorch.native17.window4.recovery-source-manifest.v1"
         and manifest["namespace"] == contract["namespace"]
         and set(manifest["files"]) == expected_names,
         "every complete new producer source exactly once")
    states, complete = {}, {}
    for relative, wanted in sorted(manifest["files"].items()):
        path = HERE / relative
        raw, physical = read_stable(path, wanted)
        complete[relative] = raw
        states[str(path)] = dict(identity=identity(raw), physical=physical,
                                role="recovery", relative=contract["namespace"] + "/" + relative)
        destination = output / "complete-sources" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        need(read_stable(destination)[0] == raw, "every complete recovery source independently retained")
        if relative.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    need(complete["source-contract.json"] == contract_raw
         and identity(complete["derived-window.py"]) == contract["derived_window"]
         and identity(complete["derived-window-ledger.json"]) == contract["derived_ledger"]
         and identity(complete["original-failure.json"]) == contract["failure_evidence"],
         "entire contract, source derivation, and actual failure are independently pinned")
    evidence = parse_json(complete["original-failure.json"])
    original_failure(contract, evidence)
    for relative, wanted in sorted(contract["original_files"].items()):
        raw, physical = read_stable(ROOT / relative, wanted)
        states[str(ROOT / relative)] = dict(identity=identity(raw), physical=physical,
                                             role="original", relative=relative)
    original_path = ROOT / contract["original_namespace"] / "receive.py"
    base = load_fixed(original_path, contract["original_files"][contract["original_namespace"] + "/receive.py"],
                      "native17_unchanged_v2_window_producer")
    parent_contract, parent_states, parent_proof = base.source_admission(
        output.parent / "parent-source-admission", legacy, actual, baseline)
    need(parent_contract["limits"] == contract["limits"]
         and parent_contract["window_limits"] == contract["window_limits"],
         "all original container, per-part, per-proof, encoded-window and total limits unchanged")
    original_raw = read_stable(original_path)[0]
    ledger = parse_json(complete["derived-window-ledger.json"])
    derivation = base.P.whole_derivation(ledger, original_raw, complete["derived-window.py"])
    original_defs, derived_defs = definitions(original_raw), definitions(complete["derived-window.py"])
    need(set(original_defs) == set(derived_defs), "all complete original definitions and names preserved")
    changed = sorted(name for name in original_defs if original_defs[name] != derived_defs[name])
    need(changed == ["handoff_artifact", "receive_window"],
         "only fixed original handoff admission and truthful custody label changed")
    need(derived_defs["receive_window"] ==
         original_defs["receive_window"].replace(
             b'PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY',
             b'PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY')
         and original_defs["receive_window"].count(b'PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY') == 1,
         "whole window validation, bytes, proofs, budgets and stream emission unchanged")
    derived = load_fixed(HERE / "derived-window.py", contract["derived_window"],
                         "native17_separate_window4_derived_producer")
    derived.P, derived.H, derived.CompleteXZ = base.P, base.H, base.CompleteXZ
    need(derived.__file__ == str(HERE / "derived-window.py")
         and base.__file__ == str(original_path)
         and derived.P is base.P and derived.H is base.H and derived.CompleteXZ is base.CompleteXZ,
         "truthful independent module paths and explicit original admitted module providers")
    for key, value in parent_states.items():
        need(key not in states or (states[key]["identity"] == value["identity"]
             and states[key]["physical"] == value["physical"]), "one consistent complete original source binding")
        states[key] = value
    states[str(HERE / "source-manifest.json")] = dict(
        identity=identity(manifest_raw), physical=manifest_physical,
        role="recovery", relative=contract["namespace"] + "/source-manifest.json")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["workflow_path"])
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"}
         and set(workflow["jobs"]) == {"recover_window4"}
         and workflow["jobs"]["recover_window4"]["timeout-minutes"] == 30
         and "strategy" not in workflow["jobs"]["recover_window4"]
         and "needs" not in workflow["jobs"]["recover_window4"]
         and len(workflow["jobs"]["recover_window4"]["steps"]) == 7,
         "one independent bounded read-only window4 job, without matrix or original preparation")
    states[str(ROOT / contract["workflow_path"])] = dict(
        identity=identity(workflow_raw), physical=workflow_physical,
        role="recovery-workflow", relative=contract["workflow_path"])
    for key, row in states.items():
        raw, physical = read_stable(Path(key), row["identity"])
        need(physical == row["physical"], "every complete old and new source physically unchanged")
    proof = dict(schema="heptatorch.native17.window4.separate-recovery.source-proof.v1",
        status="PASS_COMPLETE_SEPARATE_NATIVE17_WINDOW4_RECOVERY_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_manifest=identity(manifest_raw),
        current_receiver=identity(complete["receive.py"]), derived_window=contract["derived_window"],
        derived_ledger=contract["derived_ledger"], failure_evidence=contract["failure_evidence"],
        complete_source_identities=states, complete_original_source_proof=parent_proof,
        complete_original_source_proof_identity=identity(read_stable(
            output.parent / "parent-source-admission/source-proof.json")[0]),
        whole_source_forward_and_both_inverses=derivation,
        original_full_definition_count=len(original_defs), changed_complete_definitions=changed,
        original_receiving_run=contract["original_receiving_run"],
        original_receiving_attempt=1, original_receiving_conclusion="failure",
        original_failed_job=contract["original_failed_job"], fixed_window_index=4,
        fixed_original_handoff=contract["handoff"], fixed_complete_index=contract["index"],
        source_module_paths_truthful=True, original_source_gate_executed_unchanged=True,
        original_limits_unchanged=True, actual_archive_received_by_source_checks=False,
        original_preparation_reexecuted=False, successful_windows_reexecuted=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, original_qualifier_reexecuted=False,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "complete-source-identities.json", states)
    save(output / "source-proof.json", proof)
    return contract, parent_contract, states, proof, evidence, base, derived


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "isolated unoptimized CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("check", "window"), required=True)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--actual", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(), "one fresh bounded read-only output")
    output.mkdir(parents=True, exist_ok=False)
    run, attempt, head = int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"]), os.environ["GITHUB_SHA"]
    execution = dict(schema="heptatorch.native17.window4.separate-recovery.execution.v1",
        status="FAIL_SEPARATE_NATIVE17_WINDOW4_RECOVERY", phase=args.phase,
        current_run=run, current_attempt=attempt, current_head=head,
        original_receiving_run=50358303128, original_receiving_attempt=1,
        original_receiving_conclusion="failure", original_failed_job=155408541971,
        window_index=4, original_preparation_reexecuted=False,
        successful_windows_reexecuted=False, original_application_reexecuted=False,
        native_executed=False, Torch_executed=False, archived_code_executed=False,
        original_qualifier_reexecuted=False, original_failure_reclassified=False,
        public_qualification="HOLD")
    failed = False
    try:
        need(run not in (50358303128, 50291728808) and attempt == 1
             and len(head) == 40 and all(char in "0123456789abcdef" for char in head),
             "a truthful different recovery run at its actual first attempt")
        contract, parent_contract, states, proof, evidence, base, derived = source_admission(
            output / "source-admission", args.legacy.absolute(), args.actual.absolute(), args.baseline.absolute())
        execution["source_proof"] = identity(read_stable(output / "source-admission/source-proof.json")[0])
        if args.phase == "check":
            execution["status"] = "PASS_COMPLETE_SEPARATE_NATIVE17_WINDOW4_RECOVERY_SOURCES_ONLY"
        else:
            token = os.environ["GITHUB_TOKEN"]
            try:
                before = parent_snapshot(base, contract, evidence, token, output / "original-run-before")
                execution["complete_window"] = derived.receive_window(parent_contract, output,
                    contract["handoff"]["id"], contract["handoff"]["ZIP"]["sha256"],
                    contract["handoff"]["ZIP"]["bytes"], contract["index"], 4)
                after = parent_snapshot(base, contract, evidence, token, output / "original-run-after")
                need(all(complete_metadata_value(before[key], key) ==
                         complete_metadata_value(after[key], key) for key in before),
                     "all original terminal metadata unchanged across complete recovery")
                execution["original_terminal_metadata_stable"] = True
                execution["complete_original_terminal_identities"] = {
                    key: {"before": identity(read_stable(output / "original-run-before" / (key + ".json"))[0]),
                          "after": identity(read_stable(output / "original-run-after" / (key + ".json"))[0])}
                    for key in ("run", "jobs", "artifacts")}
                execution["status"] = "PASS_SEPARATE_NATIVE17_WINDOW4_RECOVERY_ONLY"
            finally:
                os.environ.pop("GITHUB_TOKEN", None)
                del token
        for name, row in states.items():
            raw, physical = read_stable(Path(name), row["identity"])
            need(physical == row["physical"], "every fixed source remains unchanged through the complete phase")
    except BaseException as error:
        failed = True
        execution["status"] = "FAIL_SEPARATE_NATIVE17_WINDOW4_RECOVERY"
        execution["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        try:
            save(output / "current-read-only-execution.json", execution)
            print(encoded(execution), flush=True)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
