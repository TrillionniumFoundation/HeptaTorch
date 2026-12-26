"""Supervise only the unchanged frozen NLL252 reference branch, then read it.

No native worker/comparator or general oracle program is executed. Installation
qualification is distinct from the saved reference observations and from native
or numerical comparison qualification. Every successful process keeps its full
original two streams and unchanged supervisor receipt.
"""
import argparse
import contextlib
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import stat
import sys
import time
import traceback
import types
import venv

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTRACT = {
  "path": "continuation/nll252_fixed_reference_only_v1/contract.py",
  "blob_sha": "1a4caa8b38b2f02cf2742941b90f096809d4529e",
  "bytes": 14780,
  "sha256": "5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"
}
CHILD = {
  "path": "continuation/nll252_fixed_reference_only_v1/reference.py",
  "blob_sha": "b60c25d7bc442d8dec025d5e4c3d92928547d626",
  "bytes": 6790,
  "sha256": "7e1dde4b4ecad78082ff9cfee896143b64c2967c0f16c9bbb0786766062dbaf5"
}
PREPARATION = {
  "path": "continuation/nll252_fixed_reference_only_v1/prepare.py",
  "blob_sha": "e71b930a8d1c6172ade32c2f2c401254a40a58a5",
  "bytes": 4463,
  "sha256": "f76de885d5d302139926d9331a9126a64f779dac89ad7d333f9875d25456a501"
}
RESOURCE_BOUNDS = {
  "path": "continuation/nll252_current_runtime_control_layout_v1/reference-environment-location-v1/root-reference-only-resource-bounds.json",
  "blob_sha": "5eb9fb74c3e73950bf436625184296b1d19f2b0d",
  "bytes": 3131,
  "sha256": "d72acaebc3d58763017764e31b0e543dcb82382b59ea748e4e192587138dfe76"
}
COMPARATOR = {
  "path": "continuation/nll252_current_runtime_control_layout_v1/controls/comparator.py",
  "blob_sha": "940be8fbbba9eb0cd87d248145a7f1d0d5b4f3d9",
  "bytes": 3279,
  "sha256": "5d1b0d0ee8ef12d32259c05d891f17409c853344dd7a96efb521032f6603f05c"
}
TEST_PATH = PREFIX + "finite_tests.py"
EMITTER_PATH = PREFIX + "retain.py"
PHASES = ("setup", "install-torch", "install-support", "prepare", "reference", "read")
SCHEMA = "heptatorch.nll252.fixed-reference-only.input.v1"

def require(value, message):
    if not value:
        raise ValueError("fixed NLL reference controller: " + message)

def pin3(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}

def load_contract(repository):
    path = repository / CONTRACT["path"]
    before = path.lstat()
    require(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "exact ordinary contract")
    raw = path.read_bytes()
    after = path.lstat()
    require(tuple(getattr(before, k) for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
            == tuple(getattr(after, k) for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
            "complete contract unchanged during read")
    require(len(raw) == CONTRACT["bytes"] and hashlib.sha256(raw).hexdigest() == CONTRACT["sha256"]
            and hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest() == CONTRACT["blob_sha"],
            "complete fixed contract identity")
    module = types.ModuleType("nll252_reference_parent_contract")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def bind(repository, input_path, expected_sha256):
    repo = Path(repository)
    require(repo.is_absolute() and repo.resolve(strict=True) == repo and Path.cwd().resolve(strict=True) == repo,
            "actual canonical repository cwd")
    require(Path(__file__).resolve(strict=True) == repo / PREFIX / "run.py",
            "the original custody reader's explicit same-directory supervising run.py")
    require(__debug__ and sys.flags.optimize == 0 and sys.flags.dont_write_bytecode
            and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
            "selected real CPython3.12 with original assertions and no bytecode writes")
    require(not os.environ.get("ATEN_CPU_CAPABILITY"), "no parent CPU-dispatch override")
    K = load_contract(repo)
    input_raw, input_fact = K.complete(Path(input_path))
    require(type(expected_sha256) is str and input_fact["sha256"] == expected_sha256, "exact immutable input bytes")
    I = json.loads(input_raw)
    require(I["schema"] == SCHEMA and I["reference_only"] is True
            and I["actual_target"] is None and I["native_qualification"] is False
            and I["numerical_comparison_performed"] is False, "source-only fixed reference task")
    require(I["program"]["path"] == PREFIX + "run.py" and I["contract"] == CONTRACT
            and I["child"] == CHILD and I["preparation"] == PREPARATION
            and I["resource_bounds"] == RESOURCE_BOUNDS and I["comparator"] == COMPARATOR
            and I["finite_tests"]["path"] == TEST_PATH and I["retention"]["path"] == EMITTER_PATH,
            "exact source roles; comparator retained as source only")
    expected = {path: dict(path=path, **identity) for path, identity in K.SOURCE_PINS.items()}
    for pin in (I["program"], CONTRACT, CHILD, PREPARATION, RESOURCE_BOUNDS, COMPARATOR,
                I["finite_tests"], I["retention"]):
        if pin["path"] in expected:
            require(expected[pin["path"]] == pin, "unambiguous full fixed source identity")
        expected[pin["path"]] = pin
    require(type(I["files"]) is list and len(I["files"]) == len(expected)
            and {p["path"]: p for p in I["files"]} == expected
            and I["file_count"] == len(expected)
            and I["full_file_bytes"] == sum(p["bytes"] for p in expected.values())
            and I["python_count"] == sum(p.endswith(".py") for p in expected),
            "complete exact runtime source union, with no hidden source dependency")
    facts = {}
    for path, pin in expected.items():
        source, facts[path] = K.complete(repo / path, pin3(pin))
        if path.endswith(".py"):
            compile(source, str(repo / path), "exec", dont_inherit=True, optimize=0)
    bounds_raw, _ = K.complete(repo / RESOURCE_BOUNDS["path"], pin3(RESOURCE_BOUNDS))
    bounds = json.loads(bounds_raw)
    require(bounds == I["bounds"] and bounds["reference_worker_seconds"] == 300
            and bounds["job_seconds"] == 2700 and bounds["job_minutes"] == 45
            and bounds["budget_sum_seconds"] == 2700
            and bounds["full_payload_console_limit_bytes"] == 2097152
            and bounds["ATEN_CPU_CAPABILITY_override_permitted"] is False
            and bounds["original_eleven_checks_relaxed"] is False, "original gates and explicit new engineering bounds")
    K.controls(repo)
    C = K.load_source(repo, PREFIX + "reference_custody.py", "nll252_parent_custody")
    S = K.load_source(repo, "tests/current_runtime_process.py", "nll252_parent_supervisor")
    require(C.BASE_ENVIRONMENT == {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
            and os.defpath == C.BASE_ENVIRONMENT["PATH"], "unchanged supervisor child environment")
    return types.SimpleNamespace(repo=repo, K=K, C=C, S=S, I=I, input_fact=input_fact, sources=facts, bounds=bounds)

def read_raw(B, path, expected_sha256=None):
    raw, fact = B.K.complete(Path(path))
    if expected_sha256 is not None:
        require(fact["sha256"] == expected_sha256, "full original physical input checksum")
    return raw

def read_json(B, path):
    raw, fact = B.K.complete(Path(path))
    return json.loads(raw), fact, raw

def check_root(output, existing):
    out = Path(output)
    require(out.is_absolute() and out.resolve() == out and out.parent.is_dir(), "canonical isolated task output")
    if existing:
        require(out.is_dir() and not out.is_symlink(), "existing ordinary task output")
    else:
        require(not out.exists() and not out.is_symlink(), "new task output, never an old qualification")
    return out

def reference_python(out):
    # Preserve the selected venv argv; the original custody separately binds
    # the complete resolved interpreter executable and actual sys.prefix.
    path = out / "environment" / "bin" / "python"
    require(path.is_file() and path.resolve(strict=True).is_file(), "selected real reference interpreter")
    return str(path)

def phase_seconds(B, phase):
    return B.bounds[{
        "setup": "source_setup_seconds", "install-torch": "official_torch_install_seconds",
        "install-support": "official_support_install_seconds", "prepare": "complete_installed_preparation_seconds",
        "reference": "reference_worker_seconds", "read": "independent_complete_readback_seconds"}[phase]]

def fixed_command(B, out, phase):
    if phase == "setup":
        return [sys.executable, "-B", str(B.repo / PREFIX / "run.py"), "setup-worker",
                "--repository", str(B.repo), "--output", str(out),
                "--input", B.input_fact["path"], "--input-sha256", B.input_fact["sha256"]]
    python = reference_python(out)
    requirements = str(B.repo / "compatibility/pytorch-reference-requirements.txt")
    if phase == "install-torch":
        lock = json.loads(read_raw(B, B.repo / "compatibility/pytorch-oracle-lock.json"))
        wheel = lock["oracle"]["wheel"]
        require(wheel["sha256"] == B.C.WHEEL_SHA256, "original locked official wheel")
        return [python, "-B", "-m", "pip", "install", "--disable-pip-version-check", "--force-reinstall",
                "--index-url", "https://download.pytorch.org/whl/cpu",
                "--report", str(B.repo / "build/pytorch-install.json"), "-r", requirements,
                wheel["url"] + "#sha256=" + wheel["sha256"]]
    if phase == "install-support":
        return [python, "-B", "-m", "pip", "install", "--disable-pip-version-check", "--force-reinstall",
                "--report", str(B.repo / "build/pytorch-reference-support-install.json"), "-r", requirements]
    if phase == "prepare":
        return [python, "-B", str(B.repo / PREPARATION["path"]), "--output", str(out / "stages" / "prepare")]
    if phase == "reference":
        return [python, "-B", str(B.repo / CHILD["path"]), "--output", str(out / "reference")]
    raise ValueError("no process command for the independent reader")

def exact_stopped(B, value, seconds):
    require(value["timeout_seconds"] == seconds and value["started"] is True
            and type(value["pid"]) is int and value["pid"] > 0 and value["exit_code"] == 0
            and value["stdout_EOF"] is True and value["stderr_EOF"] is True
            and value["forced_cleanup"] is False and not value.get("timed_out")
            and not value.get("execution_error") and not value.get("error")
            and value["stderr_mirrored"] is True and value["cleanup_errors"] == []
            and value["running_descendants_after_cleanup"] == [] and value["terminated_process_groups"] == []
            and value["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
            "complete actual successful process with both original streams and exact cleanup")
    rows = value["tracked_processes"]
    require(any(row["pid"] == value["pid"] for row in rows), "actual root incarnation tracked")
    for row in rows:
        require(type(row["pid"]) is int and row["pid"] > 0 and type(row["start_ticks"]) is int
                and row["start_ticks"] >= 0, "complete actual process incarnation")
        try:
            current = B.S.process_row(row["pid"])
        except (FileNotFoundError, ProcessLookupError):
            continue
        require(current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X"),
                "no live owned process incarnation at independent readback")

def observe_phase(B, out, phase):
    directory = out / "stages" / phase
    intent, intent_fact, _ = read_json(B, directory / "INTENT.json")
    value, fact, raw = read_json(B, directory / "runner.json")
    command = fixed_command(B, out, phase)
    # setup ran under its selected, byte-bound parent interpreter. Its lexical
    # executable need not be the independent reader's argv spelling.
    if phase == "setup":
        command[0] = intent["argv"][0]
        require(B.C.identity(command[0]) == intent["python"], "same complete setup interpreter")
    require(intent["schema"] == "heptatorch.nll252.reference-only.phase-intent.v1"
            and intent["phase"] == phase and intent["argv"] == command == value["argv"]
            and intent["cwd"] == str(B.repo) and intent["environment"] == B.C.BASE_ENVIRONMENT
            and intent["timeout_seconds"] == phase_seconds(B, phase)
            and intent["input"] == B.input_fact and intent["source_inputs"] == B.sources,
            "actual full phase argv/source/environment intent, not an invented receipt cwd")
    require(B.C.identity(command[0]) == intent["python"], "actual chosen phase interpreter bytes")
    exact_stopped(B, value, phase_seconds(B, phase))
    streams = {}
    for channel in ("stdout", "stderr"):
        body, stream_fact = B.K.complete(directory / ("runner." + channel))
        require(len(body) == value[channel + "_bytes"] and B.K.sha(body) == value[channel + "_sha256"],
                "complete retained original " + phase + " " + channel)
        streams[channel] = dict(fact=stream_fact, raw=body)
    return dict(fact=fact, value=value, raw=raw, intent=intent, intent_fact=intent_fact, streams=streams)

def process_phase(B, out, phase):
    directory = out / "stages" / phase
    directory.mkdir(exist_ok=False)
    command = fixed_command(B, out, phase)
    intent = dict(schema="heptatorch.nll252.reference-only.phase-intent.v1", phase=phase,
                  argv=command, cwd=str(B.repo), environment=B.C.BASE_ENVIRONMENT,
                  timeout_seconds=phase_seconds(B, phase), python=B.C.identity(command[0]),
                  input=B.input_fact, source_inputs=B.sources)
    B.K.save_json(directory / "INTENT.json", intent)
    if phase == "reference":
        value = B.C.supervise(B.S, command, directory, 300, B.repo,
                              lambda path, expected=None: read_raw(B, path, expected))
    else:
        value = B.S.execute(command, directory, phase_seconds(B, phase), cwd=B.repo)
    runner_raw, runner_fact = B.K.complete(directory / "runner.json")
    require(json.loads(runner_raw) == value, "original supervisor return equals full saved receipt")
    if phase == "reference":
        B.K.save_raw(directory / "process.json", runner_raw)
    observed = observe_phase(B, out, phase)
    require(observed["fact"] == runner_fact, "same complete just-written process receipt")
    return observed

def setup_worker(B, out):
    require(dict(os.environ) == B.C.BASE_ENVIRONMENT, "clean supervised setup environment")
    require(not (out / "environment").exists(), "new independent reference interpreter environment")
    test_pin = B.I["finite_tests"]
    raw, _ = B.K.complete(B.repo / test_pin["path"], pin3(test_pin))
    tests = types.ModuleType("nll252_reference_source_finite_tests")
    tests.__file__ = str(B.repo / test_pin["path"])
    exec(compile(raw, tests.__file__, "exec", dont_inherit=True, optimize=0), tests.__dict__)
    # This suite has no Torch/worker/native invocation. Its full unittest
    # diagnostics remain on stderr; the supervisor retains and mirrors them.
    result = tests.run_suite(B.repo, out / "stages" / "setup", B.I)
    require(result["status"] == "PASS_FINITE_SOURCE_BOUNDARIES_ONLY"
            and result["failures"] == result["errors"] == result["skipped"]
            == result["expected_failures"] == result["unexpected_successes"] == 0,
            "every fixed finite source-boundary test passed, with no skipped case")
    venv.EnvBuilder(with_pip=True, symlinks=True, clear=False).create(out / "environment")
    require(reference_python(out), "real reference venv created")
    return 0

@contextlib.contextmanager
def deadline(seconds):
    previous_handler = signal.getsignal(signal.SIGALRM)
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    require(previous_timer == (0.0, 0.0), "no inherited alarm hidden or extended")
    expired = False
    started = time.monotonic()
    def alarm(signum, frame):
        nonlocal expired
        expired = True
        raise TimeoutError("complete independent fixed reference readback exceeded its engineering bound")
    signal.signal(signal.SIGALRM, alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
        require(not expired and time.monotonic() - started < seconds, "full independent readback within bound")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)

def independent_read(B, out):
    phases = {phase: observe_phase(B, out, phase) for phase in PHASES[:-1]}
    reference = out / "reference"
    report, report_fact, _ = read_json(B, reference / "REFERENCE.json")
    context, context_fact, _ = read_json(B, reference / "reference-custody/context.json")
    invocation, invocation_fact, _ = read_json(B, reference / "worker-invocation.json")
    exit_record, exit_fact, _ = read_json(B, reference / "worker-exit.json")
    actual = context["initialized_process"]
    require(report["schema"] == B.K.REFERENCE_SCHEMA
            and report["status"] == "SAVED_COMPLETE_FIXED_REFERENCE_ORIGINALS"
            and report["actual_process"] == actual == invocation["actual_process"]
            and invocation["actual_OS_argv"] == actual["argv"] == phases["reference"]["value"]["argv"]
            and invocation["delivered_worker_argv"] == B.K.worker_argv(B.repo, reference)
            and invocation["mode"] == "complete-original-source-exec-in-this-reference-child",
            "full actual OS process retained separately from original worker's delivered argv")
    plan, worker_raw, control_facts = B.K.controls(B.repo)
    require(report["original_control_sources"] == control_facts == invocation["control_sources"]
            and invocation["worker_source"] == control_facts["worker"]
            and report["complete_source_inputs"] == B.K.source_set(B.repo)
            and report["worker_invocation"] == invocation_fact and report["worker_exit"] == exit_fact
            and exit_record == dict(schema="heptatorch.nll252.reference-only.worker-exit.v1",
                actual_exit_code=0, original_worker_source_sha256=control_facts["worker"]["sha256"],
                actual_process_unchanged=True, numerical_comparison_performed=False, native_qualification=False),
            "complete original source, invocation and actual original worker exit")
    for value in (report, invocation):
        require(value["native_qualification"] is False, "no native qualification transferred")
    require(report["numerical_comparison_performed"] is False and report["full_PyTorch_qualification"] is False
            and report["original_qualification_STATUS_reused"] is False
            and report["independent_read_completed"] is False
            and report["all_original_reference_bytes_saved"] is True
            and report["original_worker_bytes_unchanged"] is True
            and invocation["native_image_bound"] is False and invocation["native_comparator_executed"] is False,
            "producer saved observations only, with no reused numerical or native qualification")
    ignored = B.K.check_unused(reference)
    require(report["unused_native_arguments"] == invocation["unused_native_arguments"] == ignored,
            "all three original required native arguments explicitly unused")
    interpreter = report["actual_reference_interpreter"]
    require(interpreter["executable"] == reference_python(out)
            and Path(interpreter["prefix"]).resolve(strict=True) == out / "environment"
            and interpreter["prefix"] != interpreter["base_prefix"], "actual separate selected Torch environment")
    installed_before, _, _ = read_json(B, reference / "reference-custody/installed-before.json")
    require(Path(installed_before["distribution_root"]).is_relative_to(Path(interpreter["prefix"])),
            "the physical Torch distribution belongs to that actual selected interpreter environment")
    # The original read() accepts a three-field receipt view. The complete
    # actual_process above remains mandatory; this view does not rewrite any
    # original file or claim to be the complete original process record.
    custody_view = dict(report, actual_process=dict(pid=actual["pid"],
                        argv=actual["argv"], python=actual["python"]))
    custody = B.C.read(B.repo, reference, out / "stages/reference", custody_view,
                       lambda path, expected=None: read_raw(B, path, expected), CHILD["path"], False)
    B.K.stopped(B.S, phases["reference"]["value"])
    originals = B.K.worker_originals(B.repo, reference)
    require(report["original_worker_report"] == originals["report_fact"]
            and report["original_worker_files"] == originals["files"]
            and report["original_cases"] == report["captured"] == B.K.EXPECTED_CASES
            and report["reference_cpu_dispatch"] == dict(ATEN_CPU_CAPABILITY=None,
                observed=originals["report"]["cpu"], intra_threads=1, interop_threads=1)
            and originals["report"]["python"] == actual["python_runtime"]["full_version"],
            "all 253 complete original files, original interpreter and unchanged default CPU domain")
    child_packet = (json.dumps(dict(status=report["status"], reference_report_sha256=report_fact["sha256"],
                                   native_qualification=False), sort_keys=True) + "\n").encode()
    require(phases["reference"]["streams"]["stdout"]["raw"]
            == originals["expected_worker_stdout"] + child_packet
            and phases["reference"]["streams"]["stderr"]["raw"] == b"",
            "the complete two original stdout documents with no clipped noise, and original empty stderr")
    preparation, preparation_fact, _ = read_json(B, out / "stages/prepare/PREPARATION.json")
    require(preparation["schema"] == "heptatorch.nll252.reference-only.installed-preparation.v1"
            and preparation["status"] == "PREPARED_COMPLETE_ORIGINAL_INSTALLATION_INPUTS_ONLY"
            and preparation["Torch_imported"] is False and preparation["native_qualification"] is False
            and preparation["NLL252_numerical_qualification"] is False
            and preparation["ATEN_CPU_CAPABILITY_override"] is False
            and preparation["complete_source_inputs"] == B.K.source_set(B.repo)
            and preparation["original_prepare_installed"]["installed_members"] == 12567
            and preparation["original_prepare_installed"]["installed_bytes"] == 751277549,
            "complete original installed preparation, not numerical qualification")
    prep_actual = preparation["actual_process"]
    require(preparation["actual_python"] == reference_python(out)
            and prep_actual["argv"] == phases["prepare"]["value"]["argv"]
            and prep_actual["pid"] == phases["prepare"]["value"]["pid"]
            and prep_actual["cwd"] == str(B.repo)
            and prep_actual["environment"] == B.C.BASE_ENVIRONMENT
            and prep_actual["python"] == phases["prepare"]["intent"]["python"],
            "actual complete preparation process belongs to its saved supervised invocation")
    prep_packet = (json.dumps(dict(status=preparation["status"],
        report_sha256=preparation_fact["sha256"], installed_members=12567,
        installed_bytes=751277549, native_qualification=False), sort_keys=True) + "\n").encode()
    require(phases["prepare"]["streams"]["stdout"]["raw"] == prep_packet,
            "complete original preparation stdout, with no discarded diagnostic")
    for path, expected in preparation["complete_original_installation_inputs"].items():
        _, fact = B.K.complete(B.repo / path)
        require(fact == expected, "whole preparation artifact remains physically unchanged")
    finite, finite_fact, _ = read_json(B, out / "stages/setup/FINITE-RESULT.json")
    require(finite["status"] == "PASS_FINITE_SOURCE_BOUNDARIES_ONLY"
            and finite["failures"] == finite["errors"] == finite["skipped"]
            == finite["expected_failures"] == finite["unexpected_successes"] == 0
            and finite["tests_run"] == B.I["finite_test_count"]
            and finite["test_names"] == B.I["finite_test_names"], "all explicitly fixed finite tests ran")
    retained_phases = {}
    for phase, observed in phases.items():
        retained_phases[phase] = dict(fact=observed["fact"], value=observed["value"],
            intent=observed["intent"], intent_fact=observed["intent_fact"],
            streams={channel: row["fact"] for channel, row in observed["streams"].items()})
    value = dict(schema=B.K.READBACK_SCHEMA, status="COMPLETE_STOPPED_FIXED_REFERENCE_ORIGINALS_ONLY",
        source_inputs=B.sources, input=B.input_fact, resource_bounds=RESOURCE_BOUNDS,
        producer_report=report_fact, complete_producer_report=report, context=context_fact,
        worker_invocation=invocation_fact, worker_exit=exit_fact, complete_installed_custody_readback=custody,
        original_control_sources=control_facts, original_reference_files=originals["files"],
        original_reference_report=originals["report_fact"], original_cases=252,
        actual_reference_interpreter=interpreter, actual_complete_process=actual,
        original_eleven_provenance_checks=report["oracle_provenance"]["checks"],
        processes=retained_phases, preparation=preparation_fact, finite_source_tests=finite_fact,
        full_reference_original_bytes_verified=True, independent_read_completed=True,
        original_qualification_STATUS_reused=False, historical_whole252_budget_claimed=False,
        numerical_comparison_performed=False, native_qualification=False,
        full_PyTorch_qualification=False, formal_acceptance="HOLD0/17")
    fact = B.K.save_json(out / "READBACK.json", value)
    print(json.dumps(dict(status=value["status"], report_sha256=fact["sha256"],
                          original_cases=252, native_qualification=False), sort_keys=True), flush=True)
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("phase", choices=PHASES + ("setup-worker",))
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    started = time.monotonic()
    out = check_root(args.output, args.phase != "setup")
    if args.phase == "read":
        # Bound from the first read, including bind and all physical rechecks.
        with deadline(300):
            B = bind(args.repository, args.input, args.input_sha256)
            return independent_read(B, out)
    B = bind(args.repository, args.input, args.input_sha256)
    if args.phase == "setup-worker":
        return setup_worker(B, out)
    if args.phase == "setup":
        out.mkdir(exist_ok=False)
        (out / "stages").mkdir(exist_ok=False)
        build = B.repo / "build"
        build.mkdir(exist_ok=True)
        for relative in ("pytorch-install.json", "pytorch-reference-support-install.json",
                         "pytorch-reference-wheel.whl", "pytorch-reference-installed"):
            require(not (build / relative).exists() and not (build / relative).is_symlink(),
                    "no preexisting installation receipt/snapshot or reused original qualification")
    else:
        previous = PHASES[PHASES.index(args.phase) - 1]
        observe_phase(B, out, previous)
    result = process_phase(B, out, args.phase)
    if args.phase == "reference":
        report, report_fact, _ = read_json(B, out / "reference/REFERENCE.json")
        require(report["status"] == "SAVED_COMPLETE_FIXED_REFERENCE_ORIGINALS"
                and report["native_qualification"] is False, "producer's bounded saved reference result")
        B.K.save_json(out / "SAVED.json", dict(schema="heptatorch.nll252.reference-only.parent-saved.v1",
            status="SAVED_REFERENCE_ORIGINALS_INDEPENDENT_READ_PENDING", reference_report=report_fact,
            process=result["fact"], independent_read_completed=False, numerical_comparison_performed=False,
            native_qualification=False, full_PyTorch_qualification=False))
    print(json.dumps(dict(phase=args.phase, status="COMPLETE_PROCESS_ONLY",
                          receipt_sha256=result["fact"]["sha256"],
                          elapsed_controller_seconds=time.monotonic()-started,
                          native_qualification=False), sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        # Never suppress the original parent diagnostic or convert failure to
        # success. Raw child streams/receipts have already been kept by S.
        failure = dict(schema="heptatorch.nll252.reference-only.controller-failure.v1",
                       actual_argv=list(sys.orig_argv), type=type(error).__name__,
                       message=str(error), traceback=traceback.format_exc(),
                       native_qualification=False, numerical_comparison_performed=False)
        try:
            at = sys.argv.index("--output")
            target = Path(sys.argv[at + 1])
            if target.is_dir():
                phase = sys.argv[1]
                destination = target / ("FAILURE-" + phase + ".json")
                with destination.open("x", encoding="utf-8") as stream:
                    json.dump(failure, stream, indent=2, sort_keys=True, allow_nan=False)
                    stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
        except Exception:
            traceback.print_exc()
        raise
