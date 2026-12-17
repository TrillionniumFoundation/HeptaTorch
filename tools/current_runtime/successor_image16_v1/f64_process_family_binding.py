#!/usr/bin/env python3
"""Join original F64 physical replay, independent1175 births and complete V5.

All original tensor/Owner/reference comparisons run through the unchanged
qualify function. Process identity comes from the original client's live PID,
not from the hardware observer. No process is started by this reader.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

PROFILE_READER = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
COORDINATOR = "36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5"
OBSERVER = "74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c"
CONSUMER = "f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6"
BASE_PROFILE = "bde1b00c10c9158ea298a77442df413f636672e56d300935a1632298be029528"
ADAPTER = "7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
PREFIX = "tools/current_runtime/successor_admission/"
EXTRA = "tools/current_runtime/successor_image16_v1/"


def need(value, message):
    if not value:
        raise ValueError("complete original F64 process-family join: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def same(left, right):
    return encoded(left) == encoded(right)


def strict(raw):
    def pairs(rows):
        need(len(rows) == len(dict(rows)), "no repeated JSON key")
        return dict(rows)
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def load(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


class StreamingInputs:
    """Retain full physical identities and original records, not payload caches.

    The original numerical reader's Inputs also records complete SHA/bytes/mode
    rather than retaining every Owner payload. This additional join strengthens
    that interface with canonical paths, single links and cross-read identities.
    Every call and the final recheck still read the whole original file.
    """
    def __init__(self):
        self.records = {}
        self.identities = {}
        self.complete_reads = 0

    @staticmethod
    def identity(row):
        return (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                row.st_mtime_ns, row.st_ctime_ns, row.st_nlink)

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path,
             "canonical complete physical input: " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "ordinary single-link complete physical input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        identity = self.identity(after)
        need(self.identity(before) == identity, "complete input changed while reading")
        digest = sha(raw)
        need(expected is None or expected == digest, "complete expected physical input SHA")
        row = dict(bytes=len(raw), sha256=digest, mode=stat.S_IMODE(after.st_mode))
        key = str(path)
        if key in self.records:
            need(same(row, self.records[key]) and identity == self.identities[key],
                 "complete previously bound input bytes/mode/identity changed")
        self.records[key] = row
        self.identities[key] = identity
        self.complete_reads += 1
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(Path(path), row["sha256"])


def original_arguments(argv):
    need(type(argv) is list and all(type(v) is str and v for v in argv)
         and len(argv) == 17 and argv[1:4] == ["-I", "-S", "-B"],
         "the independent full original coordinator argv")
    flags = argv[5::2]
    wanted = {"--prepared", "--source-gate", "--expected-source-gate-sha256",
              "--torch-python", "--oracle-lock", "--output"}
    need(len(flags) == len(set(flags)) and set(flags) == wanted,
         "every original coordinator argument exactly once")
    return dict(zip(flags, argv[6::2], strict=True))


def original_population(report, directory):
    """Use the original full1175 ordered plan results, never trace discovery."""
    need(report["status"] == "PASS_NATIVE_F64_VIEW" and report["failures"] == []
         and type(report["cases"]) is int and report["cases"] == 1124
         and type(report["native_sessions"]) is int and report["native_sessions"] == 1175
         and len(report["results"]) == 1175,
         "the entire original1124-case/1175-session denominator")
    result, seen, frames = [], set(), 0
    for row in report["results"]:
        name = row["name"]
        need(type(name) is str and name and name not in (".", "..")
             and Path(name).parts == (name,) and "\\" not in name and name not in seen,
             "one unique canonical original plan name")
        need(row["status"] == "PASS" and row["original_native_process_observed"] is True
             and type(row["finish"]["frames"]) is int and row["finish"]["frames"] > 0,
             "every original successful child and every original frame count")
        seen.add(name)
        frames += row["finish"]["frames"]
        result.append(str(Path(directory) / name / "raw"))
    need(type(report["frames"]) is int and frames == report["frames"],
         "all complete original frames counted with multiplicity")
    return result


def complete_stage(stage, directory, expected_name, timeout, expected_argv, bind):
    need(stage["name"] == expected_name
         and Path(stage["process_directory"]) == directory / expected_name,
         "the exact original stage and output directory")
    raw = bind(directory / expected_name / "process.json", stage["process_sha256"])
    receipt = strict(raw)
    need(same(receipt, stage["receipt"])
         and same(receipt, strict(bind(directory / expected_name / "runner.json")))
         and same(receipt["argv"], stage["argv"])
         and same(stage["argv"], expected_argv),
         "both entire unchanged original supervisor receipts and original argv")
    need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and type(receipt["stderr_bytes"]) is int and receipt["stderr_bytes"] == 0
         and type(receipt["timeout_seconds"]) is int and receipt["timeout_seconds"] == timeout
         and "timed_out" not in receipt and receipt["forced_cleanup"] is False
         and receipt["stderr_mirrored"] is False and "execution_error" not in receipt
         and type(receipt["cleanup_errors"]) is list and receipt["cleanup_errors"] == []
         and type(receipt["running_descendants_after_cleanup"]) is list
         and receipt["running_descendants_after_cleanup"] == [],
         "the original deadline, actual exit, empty stderr and both physical EOFs")
    for stream in ("stdout", "stderr"):
        data = bind(directory / expected_name / ("runner." + stream), receipt[stream + "_sha256"])
        need(type(receipt[stream + "_bytes"]) is int and len(data) == receipt[stream + "_bytes"],
             "the complete original supervisor stream")
    return receipt


def recheck_original_inputs(records, bind):
    need(type(records) is dict and records, "nonempty complete original input inventory")
    for spelling, row in records.items():
        need(type(spelling) is str and Path(spelling).is_absolute(),
             "every original input retains its absolute physical path")
        path = Path(spelling)
        raw = bind(path, row["sha256"])
        need(same(row, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))),
             "every field of each complete original input and mode remains identical")


def verify(candidate, execution_report, capture_root, trace_directory, *,
           profile_path, observer_source_path, consumer_source_path,
           expected_root_argv, expected_root_cwd):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original CPython3.12 predicates")
    candidate = Path(candidate).resolve(strict=True)
    execution_report = Path(execution_report).resolve(strict=True)
    execution_directory = execution_report.parent
    args = original_arguments(expected_root_argv)
    need(Path(args["--prepared"]).absolute() / "candidate" == candidate
         and Path(args["--output"]).absolute() == execution_directory,
         "the actual prepared repository and original coordinator output")
    common_path = candidate / PREFIX / "profile.py"
    raw = common_path.read_bytes()
    need(sha(raw) == PROFILE_READER, "the complete original physical input reader")
    # Keep the unchanged original profile source pinned. Its optional raw-byte
    # cache is not used by this additional whole-population join.
    load(common_path, raw, "complete_F64_family_physical_inputs")
    inputs = StreamingInputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(common_path, PROFILE_READER)
    inputs.bind(Path(expected_root_argv[4]).resolve(strict=True), COORDINATOR)
    runtime_path = candidate / PREFIX / "runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "complete_F64_family_actual_runtime")
    config, inventory = runtime.configuration(inputs.bind)
    profile = runtime.profile(inputs.bind)
    need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE
         and type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54,
         "same complete source/image before every original predicate")
    half_path = candidate / "tests/half_logical/native.py"
    half_raw = inputs.bind(half_path)
    _, half_inverse = runtime.restore_observer("tests/half_logical/native.py", half_raw, inputs.bind)
    need(half_inverse["whole_file_inverse_exact"] is True
         and half_inverse["original_sha256"] == "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
         and half_inverse["derived_sha256"] != half_inverse["original_sha256"],
         "explicit complete original Live constructor inverse is actually registered")
    gate_path = Path(args["--source-gate"]).resolve(strict=True)
    gate = strict(inputs.bind(gate_path, args["--expected-source-gate-sha256"]))
    need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and gate["failures"] == []
         and len(gate["stages"]) == 33
         and all(row["status"] == "PASS_SOURCE_ADMISSION_ONLY" for row in gate["stages"])
         and (gate["original_group_count"], gate["original_case_count"],
              gate["mandatory_f64_cases"], gate["mandatory_f64_sessions"]) == (35, 16365, 1124, 1175)
         and gate["source_sha256"] == SOURCE and gate["native_sha256"] == IMAGE,
         "new complete original33 source qualification on this actual image")
    need(gate["inputs"][str(half_path)]["sha256"] == sha(half_raw)
         and gate["inputs"][str(candidate / PREFIX / "run-config.json")]["sha256"]
             == sha(inputs.bind(candidate / PREFIX / "run-config.json")),
         "the new source gate actually read this changed observer and complete configuration")
    recheck_original_inputs(gate["inputs"], inputs.bind)
    execution = strict(inputs.bind(execution_report))
    need(execution["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
         and execution["source_sha256"] == SOURCE and execution["native_sha256"] == IMAGE
         and execution["build_sha256"] == profile["build_sha256"]
         and execution["source_gate_sha256"] == args["--expected-source-gate-sha256"]
         and execution["cases"] == 1124 and execution["native_sessions"] == 1175
         and len(execution["stages"]) == 3,
         "the whole same-run original F64 coordinator result")
    recheck_original_inputs(execution["inputs"], inputs.bind)
    native_directory = execution_directory / "native"
    core = expected_root_argv[:4]
    stage_specs = (
        ("strict-two-control-reference", 600, core + [
            str(candidate / "tests/f64_half_controls/run.py"),
            "--torch-python", str(Path(args["--torch-python"]).absolute()),
            "--output", str(execution_directory / "strict-two-controls")]),
        ("native-process", 3600, core + [
            str(candidate / "tests/f64_view/run.py"),
            "--build-directory", profile["build_directory"],
            "--expected-build-sha256", profile["build_sha256"],
            "--torch-python", str(Path(args["--torch-python"]).absolute()),
            "--output", str(native_directory)]),
        ("physical-readback", 3600, core + [
            str(candidate / "tests/f64_view/qualify.py"),
            "--build-directory", profile["build_directory"],
            "--expected-build-sha256", profile["build_sha256"],
            "--directory", str(native_directory),
            "--output", str(native_directory / "physical-qualification.json")]))
    stages = [complete_stage(row, execution_directory, name, timeout, command, inputs.bind)
              for row, (name, timeout, command) in zip(execution["stages"], stage_specs, strict=True)]
    need(Path(execution["native_directory"]) == native_directory,
         "one unchanged original complete native output directory")
    report = strict(inputs.bind(native_directory / "report.json"))
    # Import exactly the already-derived original module in this fresh process.
    # The complete original module inverse is independently reapplied first.
    run_path = candidate / "tests/f64_view/run.py"
    run_raw = inputs.bind(run_path)
    _, run_inverse = runtime.restore_observer("tests/f64_view/run.py", run_raw, inputs.bind)
    need(run_inverse["whole_file_inverse_exact"] is True, "entire original numerical reader inverse")
    need(not any(n == "torch" or n.startswith("torch.") for n in sys.modules), "no imported Torch")
    sys.path.insert(0, str(candidate / "tests"))
    reader = load(run_path, run_raw, "complete_F64_original_numerical_and_Owner_replay")
    physical = reader.qualify(report, candidate, Path(profile["build_directory"]),
                              profile["build_sha256"], native_directory, inputs)
    original_physical = strict(inputs.bind(native_directory / "physical-qualification.json"))
    need(same(physical, original_physical) and physical["status"] == "PASS_PHYSICAL_F64_VIEW"
         and physical["complete_raw_physical_replay"] is True
         and physical["cases"] == 1124 and physical["native_sessions"] == 1175,
         "every original numeric/Owner/reference/raw-byte predicate exactly reproduces the original physical result")
    transports = original_population(report, native_directory)
    for row in report["results"]:
        need(same(row, strict(inputs.bind(native_directory / row["name"] / "observation.json"))),
             "all1175 entire original observations are the independent population authority")
    adapter_path = candidate / EXTRA / "full35_standard_process_sources.py"
    adapter = load(adapter_path, inputs.bind(adapter_path, ADAPTER), "final_F64_standard_process_population")
    population = adapter.readback_all(capture_root, transports, inputs.bind)
    expected = population["expected_native_processes"]
    need(len(expected) == 1175 and population["complete_original_population"]["complete_native_processes"] == 1175
         and population["complete_original_population"]["complete_original_wire_occurrences"] == report["frames"],
         "all independent original child births and every original repeated wire occurrence")
    for row, observed, complete in zip(report["results"], expected,
            population["complete_original_population"]["sessions"], strict=True):
        need(observed["image_sha256"] == IMAGE and type(observed["exit_code"]) is int and observed["exit_code"] == 0
             and observed["minimum_entry_calls"] == row["finish"]["frames"]
             and complete["transport_directory"] == str(native_directory / row["name"] / "raw"),
             "each entire original plan has exactly its own independently recorded child and frames")
    observer_source_path = Path(observer_source_path).resolve(strict=True)
    consumer_source_path = Path(consumer_source_path).resolve(strict=True)
    profile_path = Path(profile_path).resolve(strict=True)
    inputs.bind(observer_source_path, OBSERVER)
    consumer_raw = inputs.bind(consumer_source_path, CONSUMER)
    inputs.bind(profile_path, BASE_PROFILE)
    consumer = load(consumer_source_path, consumer_raw, "complete_fixed_V5_F64_journal_consumer")
    family = consumer.verify_trace(trace_directory, profile_path=profile_path,
        observer_source_path=observer_source_path, expected_root_argv=expected_root_argv,
        expected_root_cwd=expected_root_cwd, expected_native_processes=expected)
    need(family["status"] == "PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN"
         and family["family_preconditions_observed_for_all_expected_processes"] is True
         and family["complete_native_processes"] == 1175
         and family["original_minimum_entry_calls"] == report["frames"]
         and family["original_required_wire_occurrences"] == report["frames"],
         "complete independent V5 replay for all the same original1175 processes")
    inputs.recheck()
    return dict(schema="heptatorch.original35.complete-F64-process-family-join.v1",
        status="PASS_COMPLETE_F64_ORIGINAL_PHYSICAL_AND1175_FAMILY_PROCESS_JOIN",
        cases=1124, native_sessions=1175, source_sha256=SOURCE, native_sha256=IMAGE,
        actual_build_sha256=profile["build_sha256"],
        source_gate_sha256=args["--expected-source-gate-sha256"],
        whole_constructor_inverse=half_inverse, whole_original_reader_inverse=run_inverse,
        original_coordinator=execution, original_stages=stages, complete_original_physical_replay=physical,
        complete_original_process_population=population, complete_family_replay=family,
        all_inputs_unchanged=True, inputs=inputs.records,
        complete_input_reads=inputs.complete_reads, physical_input_identities=inputs.identities,
        input_payloads_retained_in_reader_cache=False,
        native_executed_by_this_reader=False, Torch_executed_by_this_reader=False,
        universal_source_noninterference_proved=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)


def audit(event, arguments):
    if event.startswith(("subprocess.", "os.exec", "os.spawn")) or event in (
            "os.system", "os.fork", "os.posix_spawn"):
        raise RuntimeError("the complete F64 family reader cannot start processes")
    if event == "import" and str(arguments[0]).split(".")[0] == "torch":
        raise RuntimeError("the complete F64 family reader cannot import Torch")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "execution-report", "capture-root", "trace-directory", "profile-path",
                 "observer-source-path", "consumer-source-path", "original-argv", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--original-cwd")
    args = parser.parse_args()
    need(not args.output.exists(), "new complete result path")
    argv = strict(args.original_argv.read_bytes())
    sys.addaudithook(audit)
    result = verify(args.candidate, args.execution_report, args.capture_root, args.trace_directory,
        profile_path=args.profile_path, observer_source_path=args.observer_source_path,
        consumer_source_path=args.consumer_source_path, expected_root_argv=argv,
        expected_root_cwd=args.original_cwd)
    raw = encoded(result)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as file:
        file.write(gzip.compress(raw, compresslevel=6, mtime=0))
    need(gzip.decompress(args.output.read_bytes()) == raw, "complete final JSON gzip CRC and EOF replay")
    print(json.dumps(dict(status=result["status"], cases=1124, native_sessions=1175,
                         complete_report_bytes=len(raw), complete_report_sha256=sha(raw))))


if __name__ == "__main__":
    main()
