#!/usr/bin/env python3
"""Supervise the complete current-main application after the unchanged two-cold gate."""

import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT = HERE / "source-contract.json"
SOURCE_EDITS = HERE / "source-edits.json"
SUPERVISOR = "tests/current_runtime_process.py"
COLD_EXPORT = "tools/current_runtime/common2817_cold_v1/export.py"
CHECKER = "tests/scoped_common2778_coexist225_v1/check.py"
RUNNER = "tests/scoped_common2778_coexist225_v1/run.py"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def state(value):
    return {key: getattr(value, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "complete canonical ordinary input: " + str(path))
    raw = path.read_bytes()
    need(state(before) == state(path.lstat()), "input changed during full read: " + str(path))
    return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
    temporary.replace(path)


def relative(name):
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts and ".." not in path.parts
         and "." not in path.parts and str(path) == name, "canonical repository path")
    return ROOT.joinpath(*path.parts)


def inputs(contract):
    facts = {}
    for name, expected in contract["fixed_inputs"].items():
        raw, fact = read(relative(name))
        need(identity(raw) == expected, "complete fixed input changed: " + name)
        facts[name] = fact
    for path in (Path(__file__).resolve(), CONTRACT, SOURCE_EDITS):
        _, fact = read(path)
        facts[str(path.relative_to(ROOT))] = fact
    return facts


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def check_receipt(receipt, directory):
    persisted = decode(read(directory / "runner.json")[0])
    need(persisted == receipt and receipt["started"] is True
         and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and not receipt.get("timed_out", False)
         and receipt["forced_cleanup"] is False and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == []
         and "execution_error" not in receipt,
         "complete successful supervised process and clean entire process tree")
    for name in ("stdout", "stderr"):
        raw = read(directory / ("runner." + name))[0]
        need(identity(raw) == dict(bytes=receipt[name + "_bytes"],
             sha256=receipt[name + "_sha256"]), "complete supervised output stream")
    need(receipt["stderr_bytes"] == 0, "original child stderr must remain empty")


def literal_positions(raw, token):
    need(token, "nonempty complete inverse literal")
    result, at = [], 0
    while True:
        at = raw.find(token, at)
        if at < 0:
            return result
        result.append(at)
        at += 1


def complete_definitions(raw, filename):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(node, scope):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = ".".join(scope + (child.name,))
                need(name not in result, "unique lexical complete definition: " + name)
                start = min([child.lineno] + [item.lineno for item in child.decorator_list])
                result[name] = b"".join(lines[start - 1:child.end_lineno])
                visit(child, scope + (child.name,))
            else:
                visit(child, scope)
    visit(ast.parse(raw, filename=filename), ())
    return result


def source_derivations():
    document = decode(read(SOURCE_EDITS)[0])
    need(document["schema"] == "heptatorch.common2817.native-application.source-inverse.v1"
         and [row["current_path"] for row in document["records"]] == [
             "tools/current_runtime/common2817_native_gate_v1/" + name
             for name in ("launch.py", "source-contract.json", "README.md")],
         "all three complete application receiving sources and exact order")
    checked = []
    for row in document["records"]:
        original = read(relative(row["original_path"]))[0]
        current = read(relative(row["current_path"]))[0]
        need(original == row["original_text"].encode("ascii")
             and identity(original) == row["original"] and identity(current) == row["current"],
             "entire original and current receiving source identity")
        forward, stages = original, []
        for edit in row["edits"]:
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(before != after and before and after and identity(forward) == edit["input"]
                 and literal_positions(forward, before) == edit["positions"]
                 and len(edit["positions"]) == edit["count"], "whole forward source edit")
            stages.append(forward)
            forward = forward.replace(before, after)
            need(identity(forward) == edit["output"]
                 and literal_positions(forward, after) == edit["inverse_positions"]
                 and len(edit["inverse_positions"]) == edit["count"], "whole current edit identity")
        need(forward == current, "complete forward derivation equals running source")
        global_inverse, positioned = current, current
        for edit, prior in zip(reversed(row["edits"]), reversed(stages)):
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(identity(global_inverse) == edit["output"]
                 and literal_positions(global_inverse, after) == edit["inverse_positions"],
                 "complete global inverse positions")
            global_inverse = global_inverse.replace(after, before)
            for at in reversed(edit["inverse_positions"]):
                need(positioned[at:at + len(after)] == after, "exact positional inverse interval")
                positioned = positioned[:at] + before + positioned[at + len(after):]
            need(global_inverse == positioned == prior
                 and identity(prior) == edit["input"], "every whole inverse stage")
        need(global_inverse == positioned == original, "whole original source recovered")
        definitions = row["complete_original_definitions"]
        protected = row["preserved_complete_definitions"]
        if row["current_path"].endswith(".py"):
            old = complete_definitions(original, row["original_path"])
            new = complete_definitions(current, row["current_path"])
            need({name: identity(body) for name, body in old.items()} == definitions,
                 "all original full lexical bodies, including decorators")
            for name, expected in protected.items():
                need(name in old and name in new and old[name] == new[name]
                     and identity(old[name]) == expected, "whole protected original helper: " + name)
            compile(current, str(relative(row["current_path"])), "exec", dont_inherit=True, optimize=0)
        else:
            need(definitions == protected == {}, "non-Python sources have no invented callable bodies")
        checked.append(dict(original_path=row["original_path"], current_path=row["current_path"],
                            original=row["original"], current=row["current"],
                            edits=len(row["edits"]), protected_complete_definitions=len(protected),
                            whole_forward_position_and_global_inverse=True))
    return dict(ledger=identity(read(SOURCE_EDITS)[0]), complete_records=checked,
                complete_original_source_preserved=True, Python_modules_executed=False)


def all_inputs(contract):
    facts = inputs(contract)
    path = HERE / "README.md"
    _, fact = read(path)
    name = str(path.relative_to(ROOT))
    need(name not in facts or facts[name] == fact, "one complete current README source identity")
    facts[name] = fact
    return facts


def require_fields(value, expected, label):
    need(isinstance(value, dict) and isinstance(expected, dict) and expected,
         label + ": complete ordinary JSON object and declared required fields")
    for name, wanted in expected.items():
        need(name in value and type(value[name]) is type(wanted) and value[name] == wanted,
             label + ": " + name)


def complete_population(result, contract):
    population = result["complete_population"]
    require_fields(population, contract["application"]["population_required_fields"],
                   "whole actual application population counters")
    need("expected_population" in population,
         "whole independent recipe-derived population retained beside actual counters")
    accounting = population["complete_owner_storage_accounting"]
    need(isinstance(accounting, dict) and set(accounting) == {
        "cumulative_raw_bytes", "actual_observations", "sum_per_process_unique_owners",
        "sum_per_process_unique_blocks", "stored_compressed_block_bytes"},
        "exact distinct cumulative logical reads and actual CAS storage fields")
    require_fields(accounting, contract["application"]["owner_read_required_fields"],
                   "complete cumulative original Owner observations")
    need(accounting["actual_observations"]
         == population["actual_population"]["complete_owner_observations"],
         "all actual Owner events have complete storage accounting")
    for name in ("sum_per_process_unique_owners", "sum_per_process_unique_blocks",
                 "stored_compressed_block_bytes"):
        need(type(accounting[name]) is int and accounting[name] >= 0,
             "actual unpredicted per-process CAS storage value: " + name)
    return population


def commands(root):
    preflight = root / "native-pair/application-source-preflight.json"
    application = root / "native-pair/application"
    return (
        ("source-check", [sys.executable, "-I", "-S", "-B", str(relative(CHECKER)),
            "--cold-root", str(root), "--output", str(preflight)], 1800),
        ("application", [sys.executable, "-I", "-S", "-B", str(relative(RUNNER)),
            "--cold-root", str(root), "--preflight", str(preflight),
            "--output", str(application)], 7200),
    )


def cold_reports(root, contract):
    source_path = root / "admission/result.json"
    native_path = root / "native-pair/result.json"
    source_raw, source_fact = read(source_path)
    native_raw, native_fact = read(native_path)
    source, native = decode(source_raw), decode(native_raw)
    need(source["schema"] == native["schema"] == "heptatorch.common2817.double-cold.v1"
         and source["phase"] == "source" and native["phase"] == "native"
         and source["status"] == "PASS_COMPLETE_MAIN2817_SOURCE_READBACK_ONLY"
         and native["status"] == "PASS_EXACT_MAIN2817_DOUBLE_COLD_BUILD_ONLY"
         and source["all_fixed_inputs_unchanged"] is True
         and native["all_fixed_inputs_unchanged"] is True
         and native["source"] == contract["candidate"]
         and native["functions"] == 2817 and native["units_per_cold"] == 54
         and native["independently_produced_objects"] == 108
         and native["application_compiler_linker_children"] == 110
         and native["native_tools_executed"] is True
         and native["application_executed"] is False
         and native["runtime_qualified"] is False,
         "the entire actual original double-cold reports remain build-only admissions")
    runtime = root / "native-pair/a/native/heptatorch"
    other_runtime = root / "native-pair/b/native/heptatorch"
    first_raw, first_fact = read(runtime)
    second_raw, second_fact = read(other_runtime)
    need(identity(first_raw) == identity(second_raw) == native["native"]
         and first_raw == second_raw
         and (first_fact["stat"]["st_dev"], first_fact["stat"]["st_ino"])
             != (second_fact["stat"]["st_dev"], second_fact["stat"]["st_ino"]),
         "the two actual complete production ELF bytes and distinct cold inodes")
    return dict(source_report=source_fact, native_report=native_fact,
                runtime=str(runtime), runtime_identity=identity(first_raw),
                first_runtime=first_fact, second_runtime=second_fact)


def application(root, contract, source_proof):
    pair = root / "native-pair"
    need(pair.is_dir() and pair.resolve(strict=True) == pair,
         "the complete actual native-pair directory exists")
    output = pair / "application-supervision"
    preflight = pair / "application-source-preflight.json"
    actual_output = pair / "application"
    need(not output.exists() and not preflight.exists() and not actual_output.exists(),
         "fresh source preflight, complete supervision, and actual application outputs")
    output.mkdir(parents=False, exist_ok=False)
    report_path = output / "report.json"
    report = dict(schema="heptatorch.common2817.native-application-launch.v1",
        status="FAIL_COMPLETE_MAIN2817_APPLICATION_LAUNCH",
        cold_root=str(root), preflight_path=str(preflight), application_path=str(actual_output),
        argv=list(sys.argv), cwd=str(Path.cwd().resolve(strict=True)),
        source_derivations=source_proof, supervised_processes=[],
        source_preflight_timeout_seconds=1800, complete_application_timeout_seconds=7200,
        cold_reports_upgraded_to_application_qualification=False,
        complete_3104_qualified=False, full_pytorch_rewrite_complete=False,
        public_qualification="HOLD")
    before = None
    save(report_path, report)
    try:
        before = all_inputs(contract)
        report["complete_fixed_inputs_before"] = before
        cold_before = cold_reports(root, contract)
        report["complete_cold_report_bindings_before"] = cold_before
        supervisor = module(relative(SUPERVISOR), "main2817_complete_original_application_supervisor")
        need(identity(read(relative(SUPERVISOR))[0]) == contract["fixed_inputs"][SUPERVISOR],
             "whole unchanged original process-tree supervisor")
        preflight_pair = None
        for phase, argv, timeout in commands(root):
            report["active_phase"] = phase
            save(report_path, report)
            directory = output / phase
            directory.mkdir(parents=False, exist_ok=False)
            receipt = supervisor.execute(argv, directory, timeout, cwd=ROOT)
            report["supervised_processes"].append(dict(phase=phase, receipt=receipt))
            save(report_path, report)
            check_receipt(receipt, directory)
            need(receipt["argv"] == argv and receipt["timeout_seconds"] == timeout,
                 "exact source/application child argv and unchanged complete phase deadlines")
            if phase == "source-check":
                preflight_pair = read(preflight)
                checked = decode(preflight_pair[0])
                require_fields(checked, contract["application"]["preflight_required_fields"],
                               "entire actual application source preflight")
                need(checked["cold_root"] == str(root)
                     and checked["runtime"] == cold_before["runtime"]
                     and checked["runtime_identity"] == cold_before["runtime_identity"]
                     and checked["application_sources"] == contract["application"]["source_inventory"],
                     "exact actual production ELF, physical cold root and complete application source census")
                report["source_preflight_file"] = dict(path=str(preflight), **preflight_pair[1])
                report["source_preflight_schema"] = checked["schema"]
                report["source_preflight_status"] = checked["status"]
            else:
                result_path = actual_output / "report.json"
                result_raw, result_fact = read(result_path)
                result = decode(result_raw)
                require_fields(result, contract["application"]["result_required_fields"],
                               "entire actual native application and one complete pure readback")
                need(result["cold_root"] == str(root)
                     and result["runtime"] == cold_before["runtime"]
                     and result["runtime_identity"] == cold_before["runtime_identity"]
                     and result["preflight_path"] == str(preflight)
                     and result["preflight"] == identity(preflight_pair[0])
                     and result["application_sources"] == contract["application"]["source_inventory"]
                     and result["complete_population"]["production_image"] == cold_before["runtime_identity"],
                     "actual final application binds the complete production ELF, preflight bytes and paths, and whole source census")
                report["complete_population"] = complete_population(result, contract)
                report["application_report_file"] = dict(path=str(result_path), **result_fact)
                report["application_report_schema"] = result["schema"]
                report["application_report_status"] = result["status"]
                report["verified_application_fields"] = {
                    name:result[name] for name in contract["application"]["result_required_fields"]}
        need(len(report["supervised_processes"]) == 2
             and preflight_pair is not None and read(preflight) == preflight_pair,
             "one actual source preflight and one whole application coordinator, with stable preflight")
        report["complete_cold_report_bindings_after"] = cold_reports(root, contract)
        need(report["complete_cold_report_bindings_after"] == cold_before,
             "all original cold report and complete production ELF physical identities remain unchanged")
        report["complete_fixed_inputs_after"] = all_inputs(contract)
        need(report["complete_fixed_inputs_after"] == before,
             "every complete original and new source input remains unchanged through all child processes")
        report["all_fixed_inputs_unchanged"] = True
        report["active_phase"] = None
        report["status"] = "PASS_COMPLETE_MAIN2817_APPLICATION_AND_PURE_READBACK_LAUNCH"
    except BaseException:
        report["traceback"] = traceback.format_exc()
        if before is not None:
            try:
                report["complete_fixed_inputs_after_failure"] = all_inputs(contract)
                report["all_fixed_inputs_unchanged_after_failure"] = (
                    report["complete_fixed_inputs_after_failure"] == before)
            except BaseException:
                report["complete_input_readback_failure"] = traceback.format_exc()
        raise
    finally:
        save(report_path, report)
    print(json.dumps(dict(status=report["status"], cold_root=str(root),
        application_report=report["application_report_file"],
        supervised_processes=len(report["supervised_processes"]),
        complete_3104_qualified=False, public_qualification="HOLD"), sort_keys=True))


def export_reports(root, contract):
    before = all_inputs(contract)
    exporter_path = relative(COLD_EXPORT)
    need(identity(read(exporter_path)[0]) == contract["fixed_inputs"][COLD_EXPORT],
         "whole unchanged original lossless report exporter")
    exporter = module(exporter_path, "main2817_original_complete_report_exporter")
    names = (
        "native-pair/application-source-preflight.json",
        "native-pair/application-supervision/source-check/runner.json",
        "native-pair/application-supervision/application/runner.json",
        "native-pair/application-supervision/report.json",
        "native-pair/application/report.json",
    )
    for name in names:
        path = root / name
        if not path.exists():
            print(json.dumps(dict(status="MISSING_COMPLETE_APPLICATION_REPORT",
                original_member=name, earlier_failure_conclusions_changed=False),
                sort_keys=True), flush=True)
            continue
        raw, fact = read(path)
        for record in exporter.binary_chunks(name, raw, "actual-main2817-production-application-report"):
            print(json.dumps(record, sort_keys=True), flush=True)
        need(read(path) == (raw, fact), "all exported original application bytes remain unchanged")
    need(all_inputs(contract) == before, "all complete source inputs unchanged during pure lossless export")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cold-root", type=Path, required=True)
    parser.add_argument("--phase", choices=("application", "export"), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12),
         "complete original isolated CPython3.12 -I -S -B invocation")
    need(Path.cwd().resolve(strict=True) == ROOT, "physical complete repository working directory")
    root = args.cold_root.absolute()
    need(root == root.resolve(strict=True) and root.is_dir(), "canonical existing complete cold root")
    contract = decode(read(CONTRACT)[0])
    need(contract["schema"] == "heptatorch.common2817.native-application.source-contract.v1"
         and contract["composer"] == "tools/current_runtime/scoped_common2778_coexist225_v1/compose.py"
         and contract["checker"] == "tools/current_runtime/scoped_common2778_coexist225_v1/check.py"
         and contract["application"]["checker"] == CHECKER
         and contract["application"]["runner"] == RUNNER
         and contract["application"]["preflight_timeout_seconds"] == 1800
         and contract["application"]["run_timeout_seconds"] == 7200,
         "exact frozen original cold and separately supervised complete application interface")
    source_proof = source_derivations()
    if args.phase == "application":
        application(root, contract, source_proof)
    else:
        export_reports(root, contract)


if __name__ == "__main__":
    main()
