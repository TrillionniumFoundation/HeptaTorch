"""Bound one unchanged collector and retain its complete original file output.

The original collectors, their explicitly fixed 600-second children, and complete
numerical/custody/EOF checks remain unchanged. No Tensor implementation or
numerical qualification is supplied by this outer process supervisor.
"""
import argparse
import contextlib
import ctypes
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback
import types

PREFIX = "continuation/collector_execution_bounds_v1/outer-supervision-v1"
INPUT_SCHEMA = "heptatorch.collector.outer-supervision.fixed-input.v1"
REPORT_SCHEMA = "heptatorch.collector.outer-supervision.receipt.v1"
SEAL_SCHEMA = "heptatorch.collector.outer-supervision.complete-stream-seal.v1"
LIMITS = dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60)
DONOR = dict(path="tests/current_runtime_process.py",
    blob_sha="d4341ebeaea9423433f92b1ea19807445a843724", bytes=9586,
    sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
               "st_ctime_ns", "st_nlink")
MAX_SMALL = 1048576
POLL_SECONDS = 0.05
CREATED_OUTPUT = None
ERROR_FILE_NAME = "outer-top-level-error.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "unique JSON object keys")
            result[key] = value
        return result
    def bad_constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_constant)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def physical(info):
    return {name: getattr(info, name) for name in STAT_FIELDS}


def error_value(error):
    return dict(type=type(error).__name__, message=str(error),
        traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def canonical(path, *, directory=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(),
         "complete canonical existing path: " + str(path))
    info = path.lstat()
    need(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode),
         "expected directory or regular file: " + str(path))
    return path


def whole_small(path, expected=None):
    path = canonical(path)
    before = physical(path.lstat())
    need(before["st_size"] <= MAX_SMALL, "bounded small control file")
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == before, "small file original descriptor")
        raw = stream.read(MAX_SMALL + 1)
        need(len(raw) <= MAX_SMALL and physical(os.fstat(stream.fileno())) == before,
             "small file full stable read")
    need(physical(path.lstat()) == before and len(raw) == before["st_size"],
         "small file complete unchanged pathname")
    observed = identity(raw)
    if expected is not None:
        need(observed == {key: expected[key] for key in ("bytes", "sha256", "blob_sha")},
             "all three fixed source identities: " + str(path))
    return raw, dict(path=str(path), identity=observed, physical=before)


def atomic_small(path, value):
    raw = encode(value)
    need(len(raw) <= MAX_SMALL, "bounded complete phase receipt")
    path = Path(path)
    canonical(path.parent, directory=True)
    temporary = path.with_name("." + path.name + "." + str(os.getpid()) + ".new")
    need(not temporary.exists() and not temporary.is_symlink(), "fresh receipt temporary")
    with temporary.open("xb", buffering=0) as stream:
        count = stream.write(raw)
        need(count == len(raw), "complete small write")
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    readback, fact = whole_small(path)
    need(readback == raw, "complete receipt readback")
    return fact


class PhaseDeadline(TimeoutError):
    pass


@contextlib.contextmanager
def deadline(seconds, label):
    need(seconds > 0, "positive remaining phase budget")
    old_handler = signal.getsignal(signal.SIGALRM)
    old_timer = signal.getitimer(signal.ITIMER_REAL)
    need(old_timer == (0.0, 0.0), "no unrelated active wall-clock timer")
    def expired(signum, frame):
        raise PhaseDeadline(label + " wall-clock deadline exceeded")
    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)


def original_process(raw, path):
    """Execute the complete fixed module, without rewriting any original class."""
    name = "_heptatorch_outer_original_process_d4341ebe"
    need(name not in sys.modules, "unique original supervisor module registration")
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec"), module.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def set_subreaper():
    """Kernel adoption closes the short-lived, nested-setsid discovery race."""
    need(sys.platform == "linux" and hasattr(os, "pidfd_open")
         and hasattr(signal, "pidfd_send_signal"), "Linux exact pidfd supervision")
    library = ctypes.CDLL(None, use_errno=True)
    library.prctl.restype = ctypes.c_int
    previous = ctypes.c_int()
    need(library.prctl(37, ctypes.byref(previous), 0, 0, 0) == 0,
         "read original Linux child-subreaper state")
    need(library.prctl(36, 1, 0, 0, 0) == 0, "enable Linux child subreaper")
    actual = ctypes.c_int()
    need(library.prctl(37, ctypes.byref(actual), 0, 0, 0) == 0 and actual.value == 1,
         "verify Linux child subreaper")
    return int(previous.value)


def direct_children(process):
    return {pid: row for pid, row in process.process_table().items()
            if row["ppid"] == os.getpid()}


def track_owned(tree, process, root_pid, adopted):
    """Bind kernel-direct children only during this exclusive owned launch phase."""
    for pid, row in direct_children(process).items():
        if pid == root_pid:
            continue
        need(row["session"] != os.getsid(0), "never adopt our own process session")
        old = tree.known.get(pid)
        need(old is None or old["start_ticks"] == row["start_ticks"],
             "never retarget an owned PID after reuse")
        tree.known[pid] = row
        key = str(pid) + ":" + str(row["start_ticks"])
        if key not in adopted:
            adopted[key] = dict(pid=pid, kernel_parent=os.getpid(),
                start_ticks=row["start_ticks"], session=row["session"],
                reason="kernel-direct-child-during-exclusive-owned-launch-phase")
    return tree.running()


def reap_adopted(tree, process, adopted):
    for value in adopted.values():
        pid = value["pid"]
        try:
            row = process.process_row(pid)
            if row["start_ticks"] == value["start_ticks"] and row["ppid"] == os.getpid():
                os.waitpid(pid, os.WNOHANG)
        except (FileNotFoundError, ProcessLookupError, ChildProcessError):
            pass

def process_tree_shell(process, root_pid):
    """Complete local shell before returning; no constructor or /proc work here."""
    shell = object.__new__(process.ProcessTree)
    shell.__dict__.update(root=root_pid, known={}, root_initialized=True,
                          cleanup_errors=[], terminated_groups=set())
    # True prevents a bare historical root PID from granting authority in a
    # fallback. Only actual kernel-direct children seed that fallback.
    return shell


def run_process(command, cwd, output, process, execution_seconds, cleanup_seconds,
                *, phase, fixed_context=None, sources=(), precreated=False):
    """Direct regular-file capture; no pipes, stream mirroring, or console writes."""
    global CREATED_OUTPUT
    started = time.monotonic()
    output = Path(output).absolute()
    child = tree = stdout = stderr = None
    tree_ready = False
    root_pid = 0
    adopted = {}
    created = False
    receipt = dict(schema=REPORT_SCHEMA, phase=phase, status="ENTERED",
        argv=[str(value) for value in command], cwd=str(cwd),
        execution_seconds=execution_seconds, cleanup_seconds=cleanup_seconds,
        started=False, launch_attempted=False, timed_out=False, forced_cleanup=False,
        complete_initialization_cleanup_fallback=False, complete_primary=None,
        complete_cleanup_errors=[], capture="direct-regular-files",
        original_environment_inherited=True, live_console_mirroring=False,
        pipe_EOF_assertion_applicable=False, fixed_context=fixed_context,
        full_PyTorch_qualification=False, numerical_verdict_inferred=False)
    try:
        with deadline(execution_seconds, phase + "-execution"):
            canonical(cwd, directory=True)
            canonical(output.parent, directory=True)
            if precreated:
                canonical(output, directory=True)
                need(phase == "original-collector" and CREATED_OUTPUT == output
                     and sorted(path.name for path in output.iterdir()) == ["phase-progress.json"],
                     "only this invocation created the preflight directory")
            else:
                need(not output.exists() and not output.is_symlink(), "fresh outer process directory")
                output.mkdir()
            created = True
            if phase == "original-collector":
                CREATED_OUTPUT = output
            need(not direct_children(process), "no pre-existing children before this owned process")
            receipt["original_subreaper"] = set_subreaper()
            atomic_small(output / "phase-progress.json", receipt)
            receipt["complete_actual_execution_sources"] = copy_sources(output, sources) if sources else {}
            stdout = (output / "collector.stdout").open("xb", buffering=0)
            stderr = (output / "collector.stderr").open("xb", buffering=0)
            receipt["launch_attempted"] = True
            child = subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL,
                stdout=stdout, stderr=stderr, start_new_session=True)
            receipt.update(started=True, pid=child.pid, status="RUNNING")
            root_pid = child.pid
            tree = process_tree_shell(process, root_pid)
            process.ProcessTree.__init__(tree, root_pid)
            tree_ready = True
            atomic_small(output / "phase-progress.json", receipt)
            end = started + execution_seconds
            while True:
                track_owned(tree, process, child.pid, adopted)
                result = child.poll()
                if result is not None:
                    receipt["exit_code"] = result
                    break
                if time.monotonic() >= end:
                    raise PhaseDeadline(phase + " wall-clock deadline exceeded")
                time.sleep(min(POLL_SECONDS, max(0.001, end - time.monotonic())))
    except BaseException as error:
        receipt["complete_primary"] = error_value(error)
        receipt["timed_out"] = isinstance(error, PhaseDeadline)
    finally:
        cleanup_started = time.monotonic()
        try:
            with deadline(cleanup_seconds, phase + "-cleanup"):
                if receipt["launch_attempted"] and not tree_ready:
                    root_pid = child.pid if child is not None else 0
                    tree = process_tree_shell(process, root_pid)
                    # Prelaunch kernel census was empty. This also covers a
                    # Popen interrupted before assigning its returned object.
                    track_owned(tree, process, -1, adopted)
                    receipt["complete_initialization_cleanup_fallback"] = True
                if tree is not None:
                    end = cleanup_started + cleanup_seconds
                    while True:
                        remaining = track_owned(tree, process, root_pid, adopted)
                        if not remaining:
                            break
                        receipt["forced_cleanup"] = True
                        tree.stop()
                        if time.monotonic() >= end:
                            raise PhaseDeadline(phase + " cleanup wall-clock deadline exceeded")
                        time.sleep(min(POLL_SECONDS, max(0.001, end - time.monotonic())))
                    if child is not None and child.poll() is None:
                        child.wait(timeout=max(0.001, end - time.monotonic()))
                    reap_adopted(tree, process, adopted)
                    receipt.update(
                        tracked_processes=[dict(pid=pid, **row)
                                           for pid, row in sorted(tree.known.items())],
                        complete_adopted_descendants=list(adopted.values()),
                        termination_method="original-exact-PID-starttime-and-pidfd-signals",
                        terminated_process_groups=sorted(tree.terminated_groups),
                        complete_original_cleanup_errors=tree.cleanup_errors,
                        running_descendants_after_cleanup=sorted(track_owned(
                            tree, process, root_pid, adopted)))
                else:
                    receipt.update(tracked_processes=[], complete_adopted_descendants=[],
                        complete_original_cleanup_errors=[], running_descendants_after_cleanup=[],
                        terminated_process_groups=[], termination_method="no-started-owned-tree")
                if child is not None:
                    receipt["exit_code"] = child.poll()
                for stream in (stdout, stderr):
                    if stream is not None:
                        stream.close()
                receipt["stream_writer_tree_quiescent"] = (
                    receipt["running_descendants_after_cleanup"] == []
                    and receipt["complete_original_cleanup_errors"] == [])
                receipt["execution_and_cleanup_elapsed_seconds"] = time.monotonic() - started
                receipt["cleanup_elapsed_seconds"] = time.monotonic() - cleanup_started
                receipt["status"] = ("ORIGINAL_PROCESS_COMPLETED"
                    if receipt["started"] and receipt.get("exit_code") == 0
                    and receipt["complete_primary"] is None and not receipt["forced_cleanup"]
                    and receipt["stream_writer_tree_quiescent"] else "FAIL_ORIGINAL_PROCESS")
                if created:
                    atomic_small(output / "execution-receipt.json", receipt)
                    atomic_small(output / "phase-progress.json", receipt)
        except BaseException as error:
            receipt["complete_cleanup_errors"].append(error_value(error))
            receipt["status"] = "FAIL_OUTER_PROCESS_CLEANUP"
            receipt["stream_writer_tree_quiescent"] = False
    return receipt


def stream_fact(path, expected_physical):
    path = canonical(path)
    before = physical(path.lstat())
    need(before == expected_physical and before["st_nlink"] == 1,
         "same single-link raw stream before complete seal")
    sha256 = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(before["st_size"]).encode("ascii") + b"\0")
    total = 0
    with path.open("rb", buffering=0) as stream:
        need(physical(os.fstat(stream.fileno())) == before, "same raw stream descriptor")
        while True:
            raw = stream.read(1048576)
            if not raw:
                break
            total += len(raw)
            sha256.update(raw)
            git.update(raw)
        os.fsync(stream.fileno())
        need(physical(os.fstat(stream.fileno())) == before, "complete raw stream descriptor unchanged")
    need(total == before["st_size"] and physical(path.lstat()) == before,
         "complete raw stream EOF and unchanged pathname")
    return dict(path=str(path), identity=dict(bytes=total, sha256=sha256.hexdigest(),
        blob_sha=git.hexdigest()), physical=before)


def seal_worker(request_path, request_sha256):
    global CREATED_OUTPUT, ERROR_FILE_NAME
    raw, request_fact = whole_small(request_path)
    need(identity(raw)["sha256"] == request_sha256, "exact complete seal request")
    request = decode(raw)
    need(set(request) == {"schema", "wrapper", "streams", "output"},
         "closed complete seal request fields")
    need(request["schema"] == "heptatorch.collector.outer-supervision.seal-request.v1",
         "complete seal request schema")
    whole_small(Path(__file__).resolve(strict=True), request["wrapper"])
    out = canonical(request["output"], directory=True)
    CREATED_OUTPUT = out
    ERROR_FILE_NAME = "seal-worker-error.json"
    need(canonical(request_path).parent == out, "seal request inside original outer directory")
    need([row["name"] for row in request["streams"]] == ["stdout", "stderr"],
         "both original streams exactly once")
    files = {}
    for row in request["streams"]:
        need(set(row) == {"name", "path", "physical"}, "closed original stream row")
        path = canonical(row["path"])
        need(path == out / ("collector." + row["name"]), "fixed original stream pathname")
        files[row["name"]] = stream_fact(path, row["physical"])
    report = dict(schema=SEAL_SCHEMA, status="COMPLETE_ORIGINAL_RAW_STREAMS",
        complete_request=request_fact, complete_streams=files,
        raw_bytes_changed=False, full_PyTorch_qualification=False)
    need(not (out / "complete-stream-seal.json").exists(), "fresh complete stream seal")
    atomic_small(out / "complete-stream-seal.json", report)

def seal_output(output, process, wrapper_pin, seconds):
    """Full raw-stream read/fsync runs in a separate bounded quiet process."""
    start = time.monotonic()
    out = canonical(output, directory=True)
    result = dict(status="ENTERED", budget_seconds=seconds, complete_process=None,
                  complete_manifest=None, complete_error=None)
    try:
        with deadline(seconds, "outer-complete-stream-seal-setup"):
            streams = []
            for name in ("stdout", "stderr"):
                path = out / ("collector." + name)
                canonical(path)
                streams.append(dict(name=name, path=str(path), physical=physical(path.lstat())))
            request = dict(schema="heptatorch.collector.outer-supervision.seal-request.v1",
                wrapper=wrapper_pin, streams=streams, output=str(out))
            request_fact = atomic_small(out / "complete-seal-request.json", request)
            command = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve(strict=True)),
                "--seal-request", request_fact["path"],
                "--seal-request-sha256", request_fact["identity"]["sha256"]]
        remaining = seconds - (time.monotonic() - start)
        need(remaining > 11, "remaining complete seal and cleanup budget")
        child_receipt = run_process(command, out, out / "seal-worker", process,
            remaining - 11, 9, phase="complete-stream-seal")
        result["complete_process"] = child_receipt
        remaining = seconds - (time.monotonic() - start)
        need(remaining > 0, "remaining complete seal manifest budget")
        with deadline(remaining, "outer-seal-manifest-readback"):
            error_path = out / "seal-worker-error.json"
            if error_path.exists():
                error_raw, error_fact = whole_small(error_path)
                result["complete_worker_error"] = dict(fact=error_fact, value=decode(error_raw))
            need(child_receipt["status"] == "ORIGINAL_PROCESS_COMPLETED"
                 and not child_receipt["complete_cleanup_errors"], "complete quiet seal worker")
            raw, fact = whole_small(out / "complete-stream-seal.json")
            manifest = decode(raw)
            need(set(manifest) == {"schema", "status", "complete_request", "complete_streams",
                                  "raw_bytes_changed", "full_PyTorch_qualification"},
                 "closed complete stream seal fields")
            need(manifest["schema"] == SEAL_SCHEMA
                 and manifest["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS"
                 and manifest["complete_request"] == request_fact
                 and manifest["raw_bytes_changed"] is False
                 and manifest["full_PyTorch_qualification"] is False,
                 "complete exact raw-stream seal")
            need(set(manifest["complete_streams"]) == {"stdout", "stderr"},
                 "both complete sealed streams")
            for name in ("stdout", "stderr"):
                row = manifest["complete_streams"][name]
                need(row["path"] == str(out / ("collector." + name))
                     and row["physical"] == physical(Path(row["path"]).lstat()),
                     "sealed raw stream remains the same file")
            result.update(status="COMPLETE_ORIGINAL_RAW_STREAMS",
                          complete_manifest=dict(fact=fact, value=manifest))
    except BaseException as error:
        result.update(status="FAIL_COMPLETE_STREAM_SEAL", complete_error=error_value(error))
    result["elapsed_seconds"] = time.monotonic() - start
    return result


def option(command, name):
    need(command.count(name) == 1, "one original command option " + name)
    position = command.index(name)
    need(position + 1 < len(command), "complete original command option " + name)
    return command[position + 1]


def load_context(args):
    root = canonical(args.repository, directory=True)
    cwd = canonical(args.cwd, directory=True)
    input_path = (root / PREFIX / "fixed-input.json" if args.input is None
                  else Path(args.input).absolute())
    input_path = canonical(input_path)
    need(root in input_path.parents, "fixed outer input inside the actual repository")
    input_raw, input_fact = whole_small(input_path)
    need(identity(input_raw)["sha256"] == args.input_sha256, "exact fixed outer input SHA256")
    value = decode(input_raw)
    need(set(value) == {"schema", "limits", "original_process", "wrapper",
                        "collectors", "claim_boundary"}, "closed fixed outer input fields")
    need(value["schema"] == INPUT_SCHEMA and value["limits"] == LIMITS
         and value["original_process"] == DONOR, "original supervisor and fixed outer budgets")
    wrapper_raw, wrapper_fact = whole_small(root / value["wrapper"]["path"], value["wrapper"])
    need(Path(__file__).resolve(strict=True) == root / value["wrapper"]["path"],
         "execute the exact fixed wrapper")
    donor_raw, donor_fact = whole_small(root / DONOR["path"], DONOR)
    command = list(args.command)
    need(command and command[0] == "--", "explicit original argv separator")
    command = command[1:]
    need(len(command) >= 6 and command[1:4] == ["-I", "-S", "-B"]
         and command[5] == "collect", "unchanged isolated original collect invocation")
    original_script = canonical(cwd / command[4])
    need(type(value["collectors"]) is list and len(value["collectors"]) > 0,
         "nonempty explicit fixed collector population")
    need(all(set(row) == {"key", "driver", "fixture", "fixture_argument",
                         "fixture_path_argument", "child_timeouts_seconds"} for row in value["collectors"]),
         "closed original collector binding fields")
    need(len({row["key"] for row in value["collectors"]}) == len(value["collectors"])
         and len({row["driver"]["path"] for row in value["collectors"]}) == len(value["collectors"]),
         "unique explicit collector keys and source paths")
    matches = [row for row in value["collectors"]
               if original_script == root / row["driver"]["path"]]
    need(len(matches) == 1, "one explicitly fixed original collector")
    selected = matches[0]
    timeouts = selected["child_timeouts_seconds"]
    need(type(timeouts) is list and len(timeouts) in (2, 3)
         and all(type(seconds) is int and seconds == 600 for seconds in timeouts),
         "explicit original two or three 600-second children")
    whole_small(original_script, selected["driver"])
    whole_small(root / selected["fixture"]["path"], selected["fixture"])
    need(canonical(cwd / option(command, "--repository"), directory=True) == root,
         "same actual repository passed to original collector")
    expected_flag = selected["fixture_argument"]
    need(expected_flag in ("--input-sha256", "--fixture-sha256"), "explicit original fixture SHA option")
    need(option(command, expected_flag) == selected["fixture"]["sha256"],
         "unchanged complete original fixture identity")
    path_option = selected["fixture_path_argument"]
    need(path_option in (None, "--input"), "explicit original fixture path option")
    if path_option is not None:
        need(canonical(cwd / option(command, path_option)) == root / selected["fixture"]["path"],
             "exact original collector input")
    original_output = (cwd / option(command, "--output")).absolute()
    outer_output = args.output.absolute()
    canonical(original_output.parent, directory=True)
    canonical(outer_output.parent, directory=True)
    need(original_output != outer_output and original_output not in outer_output.parents
         and outer_output not in original_output.parents, "disjoint sibling output scopes")
    process = original_process(donor_raw, root / DONOR["path"])
    context = dict(complete_input=input_fact, complete_wrapper=wrapper_fact,
        complete_original_supervisor=donor_fact, selected_collector=selected,
        original_collector_output=str(original_output), original_argv=command,
        no_original_case_or_guard_changes=True, original_child_timeouts_seconds=list(timeouts))
    sources = [(name, raw, fact) for name, raw, fact in (
        ("run_bounded_collector.py", wrapper_raw, wrapper_fact),
        ("fixed-input.json", input_raw, input_fact),
        ("original-current-runtime-process.py", donor_raw, donor_fact))]
    return process, command, cwd, outer_output, value, context, sources


def copy_sources(output, sources):
    directory = output / "actual-execution-sources"
    need(not directory.exists(), "fresh complete source-copy directory")
    directory.mkdir()
    facts = {}
    for name, raw, original_fact in sources:
        path = directory / name
        with path.open("xb", buffering=0) as stream:
            need(stream.write(raw) == len(raw), "complete actual source copy")
            os.fsync(stream.fileno())
        readback, fact = whole_small(path, original_fact["identity"])
        need(readback == raw, "whole actual source copy equals original")
        facts[name] = dict(original=original_fact, copy=fact)
    atomic_small(directory / "complete-source-copies.json", facts)
    return facts


def run(args):
    global CREATED_OUTPUT
    started = time.monotonic()
    with deadline(LIMITS["execution_seconds"], "outer-input-preflight"):
        out = args.output.absolute()
        canonical(out.parent, directory=True)
        need(not out.exists() and not out.is_symlink(), "fresh outer preflight directory")
        out.mkdir()
        CREATED_OUTPUT = out
        atomic_small(out / "phase-progress.json", dict(schema=REPORT_SCHEMA,
            phase="fixed-input-preflight", status="ENTERED", argv=list(args.command),
            fixed_limits=LIMITS, full_PyTorch_qualification=False))
        process, command, cwd, out, fixed, context, sources = load_context(args)
    remaining = LIMITS["execution_seconds"] - (time.monotonic() - started)
    need(remaining > 0, "remaining original collector budget")
    receipt = run_process(command, cwd, out, process, remaining, LIMITS["cleanup_seconds"],
        phase="original-collector", fixed_context=context, sources=sources, precreated=True)
    receipt["fixed_limits"] = LIMITS
    receipt["elapsed_before_seal_seconds"] = time.monotonic() - started
    seal_started = time.monotonic()
    # Reserve two seconds inside the fixed 60-second seal phase for the last
    # small receipt; full stdout/stderr never flow through the parent console.
    seal = seal_output(out, process, fixed["wrapper"], LIMITS["seal_seconds"] - 2)
    receipt["complete_stream_sealing"] = seal
    good = (receipt["status"] == "ORIGINAL_PROCESS_COMPLETED"
            and receipt["complete_cleanup_errors"] == []
            and seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS")
    receipt["status"] = ("PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"
                         if good else "FAIL_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION")
    receipt["elapsed_seconds"] = time.monotonic() - started
    remaining = LIMITS["seal_seconds"] - (time.monotonic() - seal_started)
    need(remaining > 0, "remaining final receipt budget within fixed seal limit")
    with deadline(remaining, "outer-final-small-receipt"):
        atomic_small(out / "outer-receipt.json", receipt)
        atomic_small(out / "phase-progress.json", receipt)
    if good:
        return 0
    if receipt["timed_out"]:
        return 124
    code = receipt.get("exit_code")
    return code if type(code) is int and 1 <= code <= 125 else 1


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated unoptimized CPython 3.12 -I -S -B")
    def terminate(signum, frame):
        raise InterruptedError("outer process received SIGTERM")
    signal.signal(signal.SIGTERM, terminate)
    if "--seal-request" in sys.argv[1:]:
        parser = argparse.ArgumentParser(allow_abbrev=False)
        parser.add_argument("--seal-request", type=Path, required=True)
        parser.add_argument("--seal-request-sha256", required=True)
        args = parser.parse_args()
        seal_worker(args.seal_request, args.seal_request_sha256)
        return 0
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cwd", type=Path, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    return run(parser.parse_args())


if __name__ == "__main__":
    # Never block on a live console write or Python's final console flush.
    final_deadline = time.monotonic() + sum(LIMITS.values())
    try:
        exit_code = main()
    except BaseException as error:
        exit_code = 1
        if CREATED_OUTPUT is not None:
            try:
                remaining = final_deadline - time.monotonic()
                if remaining > 0:
                    with deadline(min(2, remaining), "outer-top-level-error-retention"):
                        atomic_small(CREATED_OUTPUT / ERROR_FILE_NAME,
                            dict(schema=REPORT_SCHEMA, status="FAIL_OUTER_EXCEPTION",
                                 complete_error=error_value(error),
                                 full_PyTorch_qualification=False))
            except BaseException:
                pass
    os._exit(exit_code)
