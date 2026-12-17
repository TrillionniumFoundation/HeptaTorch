#!/usr/bin/env python3
"""Read complete original35 execution custody before the independent family join.

This reader starts no processes. It keeps the original scoped coordinator and
all original numerical readers unchanged. Complete original checked-input rows,
streams, deadlines and reports are reread; no payload cache is retained.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/successor_admission/"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
SCOPED_SHA = "8abe2f2e7bc1fc03dee634128d2a8a3bad754758ce9270521f1ddb7303a398d1"
SCOPED_BYTES = 13974
F64_READER_SHA = "1f64dae91dae43cdb8d897fa62c7973f630671af662c1593e41140a04b63f8c7"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ORIGINAL_QUALIFIER_SHA = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
ORIGINAL_QUALIFIER_BYTES = 120839
# These suite groups have their own independently checked capture domains.
SEPARATE_GROUPS = ("bool27", "original76", "integral24", "sum_f32_17",
    "current35", "base270", "sum32", "live32", "resource7", "asstrided16",
    "cat4", "generator131", "f64_48", "half47")


def need(value, message):
    if not value:
        raise ValueError("complete original35 execution custody: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def same(left, right):
    return encoded(left) == encoded(right)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(items):
        result = {}
        for name, value in items:
            need(name not in result, "no duplicate JSON field")
            result[name] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def canonical(value, *, directory=False):
    path = Path(value)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "the exact absolute original path")
    need(path.is_dir() if directory else path.is_file(), "the exact original file/directory type")
    return path


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def source_paths():
    return [Path(__file__).resolve(), HERE / "f64_process_family_binding.py"]


def original_arguments(argv):
    need(type(argv) is list and len(argv) == 27 and all(type(x) is str for x in argv)
         and argv[1:4] == ["-I", "-S", "-B"] and Path(argv[0]).is_absolute()
         and Path(argv[4]).is_absolute(), "one complete original isolated coordinator invocation")
    names = ("--prepared", "--source-gate", "--expected-source-gate-sha256",
             "--f64-execution-report", "--expected-f64-execution-sha256",
             "--tool-build", "--expected-tool-build-sha256", "--stack-build",
             "--torch-python", "--oracle-lock", "--output")
    # Eleven required option/value pairs plus the original executable, flags and script.
    need(len(argv) == 5 + 2 * len(names), "the exact original option population")
    result = {}
    for index in range(5, len(argv), 2):
        name, value = argv[index:index + 2]
        need(name in names and name not in result, "one value per original required option")
        result[name] = value
    need(set(result) == set(names), "every original required option")
    for name, value in result.items():
        if "sha256" in name:
            need(len(value) == 64 and all(c in "0123456789abcdef" for c in value),
                 "complete original expected SHA256")
        elif name == "--torch-python":
            # The original coordinator preserves the requested absolute interpreter
            # spelling; its physical executable is independently resolved and bound.
            need(Path(value).is_absolute() and str(Path(value)) == value,
                 "original absolute Torch interpreter argument spelling")
        else:
            need(Path(value).is_absolute() and Path(value).absolute().resolve(strict=False) == Path(value),
                 "canonical original argument spelling")
    return result


def stage_specs(candidate, output, profile, arguments, core):
    candidate, output = Path(candidate), Path(output)
    build = Path(profile["build_directory"])
    torch = str(Path(arguments["--torch-python"]).absolute())
    native = output / "native"
    f64 = Path(arguments["--f64-execution-report"]).parent / "native"
    return (
        ("strict-two-sqrt-control-reference", 600, core + [
            str(candidate / "tests/public_f64_sqrt_controls/run.py"),
            "--torch-python", torch, "--output", str(output / "strict-two-sqrt-controls")]),
        ("strict-sixteen-semantic-reference", 600, core + [
            str(candidate / "tools/current_runtime/canonical927_integration/semantic_reference_runner.py"),
            "--torch-python", torch, "--output", str(output / "strict-sixteen-semantics")]),
        ("strict-ten-typed-control-reference", 600, core + [
            str(candidate / "tests/typed_relu_controls/run.py"),
            "--torch-python", torch, "--output", str(output / "strict-ten-typed-controls")]),
        ("complete-original35", 43200, core + [
            str(candidate / "tests/qualify_current_runtime.py"), "--build-directory", str(build),
            "--torch-python", torch, "--tool-build", str(Path(arguments["--tool-build"])),
            "--stack-build", str(Path(arguments["--stack-build"])),
            "--f64-view-directory", str(f64),
            "--oracle-lock", str(Path(arguments["--oracle-lock"]).absolute()),
            "--output", str(native)]))


def original_inventories(original_raw):
    need(len(original_raw) == ORIGINAL_QUALIFIER_BYTES and sha(original_raw) == ORIGINAL_QUALIFIER_SHA,
         "whole original numerical coordinator source")
    tree = ast.parse(original_raw)
    wanted = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("GROUPS", "SUITE_TIMEOUT_SECONDS"):
                need(name not in wanted, "one original suite/deadline declaration")
                wanted[name] = ast.literal_eval(node.value)
    need(set(wanted) == {"GROUPS", "SUITE_TIMEOUT_SECONDS"} and len(wanted["GROUPS"]) == 35
         and len(set(wanted["GROUPS"])) == 35
         and set(wanted["GROUPS"]) == set(wanted["SUITE_TIMEOUT_SECONDS"])
         and all(type(v) is int and v > 0 for v in wanted["SUITE_TIMEOUT_SECONDS"].values()),
         "entire original35 name/order and every original deadline")
    return wanted


def clean_receipt(receipt, timeout, *, mirror):
    need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and type(receipt["stderr_bytes"]) is int and receipt["stderr_bytes"] == 0
         and type(receipt["timeout_seconds"]) is int and receipt["timeout_seconds"] == timeout
         and "timed_out" not in receipt and receipt["forced_cleanup"] is False
         and receipt["stderr_mirrored"] is mirror and "execution_error" not in receipt
         and type(receipt["cleanup_errors"]) is list and receipt["cleanup_errors"] == []
         and type(receipt["running_descendants_after_cleanup"]) is list
         and receipt["running_descendants_after_cleanup"] == []
         and type(receipt["pid"]) is int and receipt["pid"] > 0,
         "all original deadline, exit, EOF, stream and cleanup conditions")


def complete_streams(directory, receipt, bind):
    records = {}
    for name in ("stdout", "stderr"):
        path = directory / ("runner." + name)
        raw = bind(path, receipt[name + "_sha256"])
        need(type(receipt[name + "_bytes"]) is int and len(raw) == receipt[name + "_bytes"],
             "all bytes in each complete original supervisor stream")
        records[name] = dict(path=str(path), bytes=len(raw), sha256=sha(raw))
    return records


def verify_qualification(value, profile, original_scoped):
    # Execute the original complete35 result predicate, then enforce strict JSON scalar types.
    census = original_scoped.verify_result(value, profile)
    expected = dict(original_scoped.GROUPS)
    need(type(value["functions"]) is int and value["functions"] == 2831
         and type(value["units"]) is int and value["units"] == 54
         and same(value["required_cases"], expected)
         and type(value["required_cases_total"]) is int and value["required_cases_total"] == 16365
         and type(value["executed_cases_total"]) is int and value["executed_cases_total"] == 16365,
         "complete original fixed case denominator and strict scalar types")
    need(type(value["suites"]) is list and len(value["suites"]) == 35
         and all(type(row["cases"]) is int and row["cases"] == expected[row["name"]]
                 for row in value["suites"]), "all original suite cases retain integer types")
    need(same(census, dict(groups=35, cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175)),
         "entire original result census")
    return census


def complete_suite_rows(value, native_root, profile, deadlines, bind):
    """Consume every original suite receipt and report without re-running numerical code."""
    need(same(value["suite_timeout_seconds"], deadlines), "all unchanged original per-suite deadlines")
    expected_names = value["required_suites"]
    result = []
    for row in value["suites"]:
        name = row["name"]
        need(type(name) is str and name in expected_names and Path(name).name == name,
             "one fixed original group")
        directory = native_root / name
        execution = native_root / (name + "-execution")
        receipt = strict(bind(execution / "runner.json"))
        need(same(receipt, row["runner"]), "complete original suite receipt matches the final numerical reader")
        clean_receipt(receipt, deadlines[name], mirror=True)
        argv = receipt["argv"]
        need(type(argv) is list and all(type(x) is str for x in argv)
             and argv.count("--output") == 1
             and argv[argv.index("--output") + 1] == str(directory),
             "the actual original suite argv targets this exact output domain")
        report_path = directory / "report.json"
        pin = row["original_report"]
        need(same(pin, dict(path=name + "/report.json",
                           bytes=pin["bytes"], sha256=pin["sha256"]))
             and type(pin["bytes"]) is int, "one exact complete original report reference")
        raw = bind(report_path, pin["sha256"])
        report = strict(raw)
        need(len(raw) == pin["bytes"] and report["source_sha256"] == profile["source_sha256"]
             and report["native_sha256"] == profile["native_sha256"]
             and report.get("status") == row["original_report_status"],
             "entire same-image original report and original final-reader identity")
        need(str(report_path) in value["checked_inputs"]
             and same(value["checked_inputs"][str(report_path)],
                 dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(report_path.stat().st_mode))),
             "the actual original numerical reader bound this complete report")
        result.append(dict(name=name, cases=row["cases"], output=str(directory), execution=str(execution),
            receipt=receipt, streams=complete_streams(execution, receipt, bind),
            report_path=str(report_path), report_bytes=len(raw), report_sha256=sha(raw),
            complete_original_qualification_row=row))
    need([row["name"] for row in result] == expected_names, "the complete original group order")
    return result


def standard_transport_population(qualification, native_root, bind):
    """Use the original numerical reader's complete bound ledgers as authority.

    No capture or hardware-journal scan supplies expected processes. The entire
    actual ledger population in each standard-suite output must equal the set
    bound by the original final numerical reader.
    """
    native_root = canonical(native_root, directory=True)
    names = qualification["required_suites"]
    need(len(names) == 35 and len(set(names)) == 35 and set(SEPARATE_GROUPS) <= set(names),
         "the complete original suite partition")
    records = qualification["checked_inputs"]
    result, transports = [], []
    for name in names:
        if name in SEPARATE_GROUPS:
            continue
        root = canonical(native_root / name, directory=True)
        expected = []
        for spelling, row in records.items():
            path = Path(spelling)
            if path.name == "transport.json" and path.is_relative_to(root):
                raw = bind(path, row["sha256"])
                need(same(row, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))),
                     "whole original reader-bound native ledger")
                expected.append(path)
        expected.sort(key=str)
        actual = []
        for path in root.rglob("*"):
            need(not path.is_symlink(), "no indirect standard-suite output member")
            if path.is_file() and path.name == "transport.json":
                actual.append(path)
        need(expected and set(expected) == set(actual) and len(expected) == len(set(expected)),
             "complete bidirectional original-reader and actual standard-suite ledger population")
        directories = [str(path.parent) for path in expected]
        need(not set(directories).intersection(transports), "one original standard transport per process")
        transports.extend(directories)
        result.append(dict(name=name, original_bound_transport_paths=[str(path) for path in expected],
            original_transport_directories=directories, complete_native_transports=len(directories)))
    need(len(result) == 21 and len(transports) == len(set(transports)),
         "all twenty-one standard-constructor suite domains")
    return dict(schema="heptatorch.full35.original-standard-transport-authority.v1",
        status="PASS_COMPLETE_ORIGINAL_READER_BOUND_STANDARD_TRANSPORTS",
        original_suite_groups=result, original_transports=transports,
        complete_native_transports=len(transports), expected_population_from_capture=False,
        expected_population_from_hardware_trace=False,
        all_original_report_and_numerical_checks_still_required=True)


def verify(candidate, execution_report, *, expected_root_argv, inputs):
    """Read the original4-stage/35-group execution under one unchanged source gate.

    inputs must expose bind(), records and final recheck(); its full-file reader
    must not retain an aggregate raw payload cache. The outer final family join
    owns that reader and performs the final recheck after every population.
    """
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated original Python3.12 predicates")
    candidate = canonical(candidate, directory=True)
    execution_report = canonical(execution_report)
    output = execution_report.parent
    bind = inputs.bind
    arguments = original_arguments(expected_root_argv)
    need(Path(arguments["--prepared"]) / "candidate" == candidate
         and Path(arguments["--output"]) == output, "exact coordinator candidate and output domains")
    own_raw = bind(Path(__file__).resolve())
    prior_path = HERE / "f64_process_family_binding.py"
    prior_raw = bind(prior_path, F64_READER_SHA)
    need(len(prior_raw) == 20815, "whole unchanged complete F64 physical utility")
    utility = load(prior_path, prior_raw, "original35_frozen_complete_physical_utilities")
    scoped_path = canonical(expected_root_argv[4])
    scoped_raw = bind(scoped_path, SCOPED_SHA)
    need(len(scoped_raw) == SCOPED_BYTES, "the entire unchanged scoped35 coordinator")
    original = load(scoped_path, scoped_raw, "original35_complete_unchanged_result_reader")
    bind(Path(expected_root_argv[0]).resolve(strict=True))
    runtime_path = candidate / PREFIX / "runtime.py"
    runtime = load(runtime_path, bind(runtime_path), "original35_complete_actual_runtime")
    config, inventory = runtime.configuration(bind)
    profile = runtime.profile(bind)
    need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE
         and type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54,
         "same original actual2831 image and full54 partition profile")
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    gate_path = canonical(arguments["--source-gate"])
    gate = strict(bind(gate_path, arguments["--expected-source-gate-sha256"]))
    need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and gate["failures"] == []
         and len(gate["stages"]) == 33
         and all(row["status"] == "PASS_SOURCE_ADMISSION_ONLY" for row in gate["stages"])
         and same([gate["original_group_count"], gate["original_case_count"],
                   gate["mandatory_f64_cases"], gate["mandatory_f64_sessions"]], [35, 16365, 1124, 1175])
         and gate["source_sha256"] == SOURCE and gate["native_sha256"] == IMAGE,
         "complete original33 source admission on exactly this final candidate")
    utility.recheck_original_inputs(gate["inputs"], bind)
    for path in (runtime_path, candidate / PREFIX / "run-config.json",
                 candidate / PREFIX / "derivations.json", candidate / "tests/qualify_current_runtime.py"):
        need(str(path) in gate["inputs"] and gate["inputs"][str(path)]["sha256"] == sha(bind(path)),
             "source33 actually bound every final coordinator/runtime/source ledger")
    execution_raw = bind(execution_report)
    execution = strict(execution_raw)
    need(execution["status"] == "PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION"
         and execution["source_sha256"] == SOURCE and execution["native_sha256"] == IMAGE
         and execution["build_sha256"] == profile["build_sha256"]
         and execution["source_gate_sha256"] == arguments["--expected-source-gate-sha256"]
         and execution["f64_execution_sha256"] == arguments["--expected-f64-execution-sha256"]
         and same([execution["original_groups"], execution["original_cases"],
                   execution["mandatory_F64_cases"], execution["mandatory_F64_sessions"]],
                  [35, 16365, 1124, 1175])
         and execution["original_per_group_deadlines_unchanged"] is True
         and execution["historical_numerical_qualification_transferred"] is False
         and execution["full_pytorch_rewrite_complete"] is False,
         "complete original coordinator result and finite original scope")
    utility.recheck_original_inputs(execution["inputs"], bind)
    f64_path = canonical(arguments["--f64-execution-report"])
    f64 = strict(bind(f64_path, arguments["--expected-f64-execution-sha256"]))
    need(f64["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
         and f64["source_sha256"] == SOURCE and f64["native_sha256"] == IMAGE
         and f64["build_sha256"] == profile["build_sha256"]
         and f64["source_gate_sha256"] == execution["source_gate_sha256"]
         and same([f64["cases"], f64["native_sessions"]], [1124, 1175])
         and Path(f64["native_directory"]) == f64_path.parent / "native"
         and f64["historical_numerical_qualification_transferred"] is False,
         "same source gate and unchanged original mandatory1124/1175 execution")
    utility.recheck_original_inputs(f64["inputs"], bind)
    bind(Path(arguments["--tool-build"]) / "build.json", arguments["--expected-tool-build-sha256"])
    bind(candidate / "tests/current_runtime_process.py", SUPERVISOR_SHA)
    specs = stage_specs(candidate, output, profile, arguments, expected_root_argv[:4])
    need(len(execution["stages"]) == 4, "all four original scoped35 stages")
    stages = [utility.complete_stage(row, output, name, timeout, argv, bind)
        for row, (name, timeout, argv) in zip(execution["stages"], specs, strict=True)]
    native_root = output / "native"
    need(Path(execution["native_directory"]) == native_root, "one exact original35 native output root")
    qualification_raw = bind(native_root / "qualification.json", execution["qualification_sha256"])
    qualification = strict(qualification_raw)
    census = verify_qualification(qualification, profile, original)
    need(same(census, execution["census"]), "every complete original coordinator census field")
    utility.recheck_original_inputs(qualification["checked_inputs"], bind)
    qualify_path = candidate / "tests/qualify_current_runtime.py"
    qualify_raw = bind(qualify_path)
    original_qualify, source_inverse = runtime.restore_observer(
        "tests/qualify_current_runtime.py", qualify_raw, bind)
    need(source_inverse["whole_file_inverse_exact"] is True,
         "whole original numerical coordinator through all explicit source stages")
    declared = original_inventories(original_qualify)
    need(list(declared["GROUPS"]) == qualification["required_suites"]
         and list(declared["GROUPS"]) == [name for name, count in original.GROUPS],
         "whole original source and original scoped coordinator agree on every group")
    suites = complete_suite_rows(qualification, native_root, profile,
                                declared["SUITE_TIMEOUT_SECONDS"], bind)
    standard = standard_transport_population(qualification, native_root, bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    need(bind(execution_report) == execution_raw and bind(native_root / "qualification.json") == qualification_raw
         and bind(Path(__file__).resolve()) == own_raw,
         "complete execution/numerical report and this reader unchanged at completion")
    return dict(schema="heptatorch.full35.complete-original-execution-custody.v1",
        status="PASS_COMPLETE_ORIGINAL35_EXECUTION_CUSTODY_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, actual_build_sha256=profile["build_sha256"],
        source_gate_sha256=execution["source_gate_sha256"],
        f64_execution_sha256=execution["f64_execution_sha256"],
        original_groups=35, original_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        complete_original_arguments=arguments, complete_original_root_argv=expected_root_argv,
        complete_original_coordinator=execution, original_stages=stages,
        original_numerical_qualification_sha256=sha(qualification_raw),
        original_numerical_source_inverse=source_inverse,
        complete_original_qualification=qualification, complete_original_suite_rows=suites,
        original_standard_transport_population=standard,
        whole_original_numerical_checked_inputs_rechecked=True,
        original_numerical_readers_reexecuted_by_this_reader=False,
        additional_family_and_all_process_population_join_required=True,
        native_executed_by_this_reader=False, Torch_executed_by_this_reader=False,
        numerical_qualification_transferred=False, original35_qualified=False)
