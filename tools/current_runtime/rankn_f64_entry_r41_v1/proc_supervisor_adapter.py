"""Explicit /proc/stat child enumeration for the pinned r39 Linux supervisor.

Only its two children-path constructors change. PID ownership, pidfd identity,
subreaper activation, WNOWAIT/reaping, deadlines and cleanup remain the complete
original implementation. An unavailable or unreadable identity fails closed.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time
import types


ORIGINAL = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
OLD = b'Path("/proc/self/task/%d/children" % os.getpid())'
NEW = b'_ProcChildren(os.getpid())'
SCHEMA = "heptatorch.explicit-proc-stat-supervisor-adapter.r41.v1"


def need(value, message):
    if not value:
        raise RuntimeError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    raw = json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())


class _ProcChildren:
    """A children-file equivalent that may enumerate only the calling process."""

    def __init__(self, owner_pid, identity):
        need(type(owner_pid) is int and owner_pid == os.getpid(),
             "proc enumeration requires the actual calling owner")
        self.owner_pid = owner_pid
        self.identity = identity
        self.owner_start = identity(owner_pid)["start_time_ticks"]

    def _owner(self):
        need(os.getpid() == self.owner_pid
             and self.identity(self.owner_pid)["start_time_ticks"] == self.owner_start,
             "proc enumeration owner identity changed")

    def read_text(self, encoding):
        need(encoding == "ascii", "only the original ASCII children interface is accepted")
        self._owner()
        children = []
        with os.scandir("/proc") as entries:
            for entry in entries:
                name = entry.name
                if not name.isascii() or not name.isdecimal() or str(int(name)) != name:
                    continue
                pid = int(name)
                try:
                    row = self.identity(pid)
                except (FileNotFoundError, ProcessLookupError):
                    # Unrelated processes may exit between enumeration and stat.
                    # Owned, unreaped children remain live tasks or zombies.
                    # The unchanged final waitid(ECHILD) remains mandatory.
                    continue
                need(row["pid"] == pid, "proc enumeration PID identity differs")
                if row["ppid"] == self.owner_pid:
                    children.append(pid)
        self._owner()
        need(len(children) == len(set(children)), "duplicate proc child identity")
        return " ".join(map(str, sorted(children))) + ("\n" if children else "")


def prepare(source_path, original):
    """Load a reversible two-site adaptation, without changing the source file."""
    need(pin(original) == ORIGINAL, "whole fixed original supervisor required")
    need(original.count(OLD) == 2 and NEW not in original,
         "exactly two original children-path constructors")
    adapted = original.replace(OLD, NEW)
    need(adapted.count(NEW) == 2 and adapted.replace(NEW, OLD) == original,
         "complete original supervisor inverse")
    metadata = {"schema": SCHEMA, "selection": "explicit --supervisor-children proc-stat",
                "original_source": pin(original), "executed_source": pin(adapted),
                "original_source_file_modified": False,
                "executed_supervisor_source_is_original_bytes": False,
                "whole_original_source_inverse_verified": True,
                "replacement_occurrences": 2,
                "enumeration": "/proc/<pid>/stat PPID equals the calling owner",
                "signal_scope": "unchanged verified direct or adopted children via pidfd",
                "final_cleanup_gate": "unchanged waitid P_ALL to ECHILD"}
    module = types.ModuleType("explicit_proc_stat_owned_supervisor")
    module.__file__ = str(source_path)
    module._ProcChildren = lambda owner: _ProcChildren(owner, module._identity)
    exec(compile(adapted, str(source_path) + "[explicit-proc-stat-adapter]", "exec"), module.__dict__)
    original_supervise = module.supervise

    def supervise(argv, stdout_file_handle, stderr_file_handle, timeout_seconds):
        receipt = original_supervise(argv, stdout_file_handle, stderr_file_handle, timeout_seconds)
        # Retain the complete original framed receipt, with an explicit outer
        # declaration of the implementation used for every actual phase.
        receipt["process_enumeration_adapter"] = dict(metadata)
        return receipt

    module.supervise = supervise
    module._adapter_sources = (original, adapted)
    module._adapter_metadata = metadata
    return module, dict(metadata)


CONTROL_SOURCE = r'''import json
import os
from pathlib import Path
import sys
import time

def identity(name):
    pid = os.getpid()
    raw = Path("/proc/%d/stat" % pid).read_bytes()
    fields = raw[raw.rfind(b")") + 2:].split()
    return {"name": name, "pid": pid, "start_time_ticks": fields[19].decode("ascii"),
            "process_group": int(fields[2]), "session": int(fields[3])}

def pause():
    while True:
        time.sleep(60)

kind = sys.argv[1]
rows = [identity("root")]
if kind in ("timeout_tree", "orphan_descendants"):
    read_fd, write_fd = os.pipe()
    child = os.fork()
    if child == 0:
        os.close(read_fd)
        os.setsid()
        if kind == "orphan_descendants":
            grandchild = os.fork()
            if grandchild == 0:
                os.setsid()
                os.write(write_fd, json.dumps(identity("grandchild")).encode() + b"\n")
                os.close(write_fd)
                pause()
        os.write(write_fd, json.dumps(identity("child")).encode() + b"\n")
        os.close(write_fd)
        pause()
    os.close(write_fd)
    with os.fdopen(read_fd, "rb") as source:
        rows.extend(json.loads(line) for line in source)
    assert len(rows) == (3 if kind == "orphan_descendants" else 2)
print(json.dumps({"kind": kind, "processes": rows}, sort_keys=True), flush=True)
if kind == "normal":
    print("normal-control-stderr", file=sys.stderr, flush=True)
elif kind == "timeout_tree":
    pause()
elif kind == "nonzero":
    sys.exit(7)
elif kind == "blocking":
    pause()
elif kind.startswith("fast_"):
    os._exit(0)
'''


class _RaiseAfterSpawn:
    """Inject one synchronous error after a real child exists, before claim."""

    def __init__(self, subprocess_module):
        self.subprocess_module = subprocess_module
        self.DEVNULL = subprocess_module.DEVNULL
        self.retained = []

    def Popen(self, *args, **kwargs):
        process = self.subprocess_module.Popen(*args, **kwargs)
        # Retaining the object prevents its destructor from reaping the child.
        self.retained.append(process)
        raise RuntimeError("explicit adapter control: exception after owned spawn")


def _no_owned_children(supervisor):
    need(supervisor._ProcChildren(os.getpid()).read_text("ascii").split() == [],
         "control caller has residual directly owned children")
    try:
        event = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
    except ChildProcessError:
        return {"proc_direct_children": [], "waitid": "ECHILD"}
    raise RuntimeError("control caller did not reach waitid ECHILD: " + repr(event))


def _verify_receipt(supervisor, receipt):
    for key in ("cleanup_complete", "all_owned_children_reaped", "supervisor_reaped",
                "all_child_stream_descriptors_closed", "receipt_pipe_eof",
                "receipt_framed_complete", "receipt_payload_identity_validated"):
        need(receipt.get(key) is True, "adapter control requires " + key)
    need(receipt["supervisor_exit_code"] == 0 and receipt["remaining"] == []
         and receipt["parent_exceptions"] == [] and not receipt["interrupted"],
         "complete noninterrupted control terminal state")
    need(receipt["process_enumeration_adapter"] == supervisor._adapter_metadata,
         "every control receipt identifies the actual adapter")
    owner = receipt["supervisor_pid"]
    identity = receipt["supervisor_identity_seen_by_parent"]
    need(identity["pid"] == owner and identity["ppid"] == os.getpid(),
         "control supervisor identity bound to caller")
    need(receipt.get("subreaper_verified") is True, "control subreaper was activated")
    identities = {(owner, identity["start_time_ticks"])}
    for row in receipt["processes"]:
        current = row["identity"]
        key = (current["pid"], current["start_time_ticks"])
        need(key not in identities, "unique owned control identities")
        identities.add(key)
        need(current["ppid"] == row["verified_owner_pid"] == owner
             and row["pidfd_identity_verified"] is True and row["reaped"] is True,
             "every owned child verified by PPID/start-time/pidfd and reaped")
        need(type(row["wait_status"]) is int
             and os.waitstatus_to_exitcode(row["wait_status"]) == row["exit_code"],
             "actual wait status agrees with owned-child exit code")
        need(all(item["via"] == "pidfd" and item["number"] in (signal.SIGSTOP, signal.SIGKILL)
                 for item in row["signals_sent"]), "only verified pidfd cleanup signals")
    for pid, started in identities:
        try:
            current = supervisor._identity(pid)
        except (FileNotFoundError, ProcessLookupError):
            continue
        need(current["start_time_ticks"] != started, "owned control identity remains in proc")
    return _no_owned_children(supervisor)


def qualify(supervisor, output):
    """Exercise normal, timeout, adopted descendants and exception cleanup."""
    need(not output.exists() and output.parent.is_dir(), "fresh adapter-control output")
    before = _no_owned_children(supervisor)
    output.mkdir(mode=0o700)
    original, adapted = supervisor._adapter_sources
    for name, raw in (("original-supervisor.py", original), ("executed-supervisor.py", adapted),
                      ("control.py", CONTROL_SOURCE.encode())):
        with (output / name).open("xb") as handle:
            handle.write(raw)
        (output / name).chmod(0o400)
    save(output / "source-inverse.json", {
        **supervisor._adapter_metadata, "old": OLD.decode(), "new": NEW.decode(),
        "inverse_reconstructs_all_original_bytes": adapted.replace(NEW, OLD) == original,
        "adapter_source": pin(Path(__file__).read_bytes()),
        "control_source": pin(CONTROL_SOURCE.encode())})
    report = {"schema": "heptatorch.proc-stat-supervisor-controls.r41.v1", "status": "RUNNING",
              "automatic_retry": False, "before": before, "cases": [],
              "supervisor": supervisor._adapter_metadata}
    cases = ["normal", "timeout_tree", "orphan_descendants", "fast_0", "fast_1", "fast_2", "fast_3",
             "nonzero", "launch_failure", "exception_after_spawn"]
    started = time.monotonic()
    try:
        for name in cases:
            argv = [sys.executable, "-I", "-S", "-B", str(output / "control.py"), name]
            if name == "launch_failure":
                argv = [str(output / "absent-executable")]
            elif name == "exception_after_spawn":
                argv[-1] = "blocking"
            timeout = 1.0 if name == "timeout_tree" else 5.0
            request = {"argv": argv, "timeout_seconds": timeout, "environment": {"PATH": ""},
                       "automatic_retry": False, "injected_after_spawn_exception": name == "exception_after_spawn"}
            save(output / (name + "-request.json"), request)
            real_subprocess = supervisor.subprocess
            try:
                if name == "exception_after_spawn":
                    supervisor.subprocess = _RaiseAfterSpawn(real_subprocess)
                with (output / (name + ".stdout")).open("xb") as stdout:
                    with (output / (name + ".stderr")).open("xb") as stderr:
                        receipt = supervisor.supervise(argv, stdout, stderr, timeout)
                        stdout.flush()
                        stderr.flush()
                        os.fsync(stdout.fileno())
                        os.fsync(stderr.fileno())
            finally:
                supervisor.subprocess = real_subprocess
            save(output / (name + "-receipt.json"), receipt)
            checked = _verify_receipt(supervisor, receipt)
            stdout = (output / (name + ".stdout")).read_bytes()
            stderr = (output / (name + ".stderr")).read_bytes()
            if name not in ("launch_failure", "exception_after_spawn"):
                manifest = json.loads(stdout)
                need(manifest["kind"] == name, "control program completed its actual setup")
                declared = {(row["pid"], row["start_time_ticks"]) for row in manifest["processes"]}
                owned = {(row["identity"]["pid"], row["identity"]["start_time_ticks"])
                         for row in receipt["processes"]}
                need(declared == owned, "every independently declared child identity tracked and reaped")
                manifest_by_pid = {row["pid"]: row for row in manifest["processes"]}
                need(all(all(row["identity"][key] == manifest_by_pid[row["identity"]["pid"]][key]
                             for key in ("process_group", "session")) for row in receipt["processes"]),
                     "independent session and process-group identities match the actual owned processes")
                need(len({row["session"] for row in manifest["processes"]}) == len(declared),
                     "every controlled descendant has its own session")
                need(stderr == (b"normal-control-stderr\n" if name == "normal" else b""),
                     "both complete control streams")
                need(receipt["errors"] == [], "no unexpected control supervisor exception")
            if name == "timeout_tree":
                need(receipt["status"] == "FAIL" and receipt["timed_out"] is True
                     and len(receipt["processes"]) == 2
                     and any(row["adopted_descendant"] for row in receipt["processes"])
                     and all(row["exit_code"] == -signal.SIGKILL for row in receipt["processes"]),
                     "timeout after spawn kills and reaps root and adopted child")
            elif name == "orphan_descendants":
                need(receipt["status"] == "FAIL" and receipt["exit_code"] == 0
                     and receipt["residual_descendants_at_program_exit"] is True
                     and len(receipt["processes"]) == 3
                     and sum(row["adopted_descendant"] for row in receipt["processes"]) == 2,
                     "orphan child and grandchild adopted, identified, killed and reaped")
            elif name == "nonzero":
                need(receipt["status"] == "FAIL" and receipt["exit_code"] == 7
                     and len(receipt["processes"]) == 1, "nonzero child fails without residue")
            elif name == "launch_failure":
                need(receipt["status"] == "FAIL" and receipt["started"] is False
                     and receipt["processes"] == []
                     and any(row["type"] == "FileNotFoundError" for row in receipt["errors"]),
                     "failed exec retains its exception and reaches ECHILD")
            elif name == "exception_after_spawn":
                need(receipt["status"] == "FAIL" and receipt["started"] is False
                     and len(receipt["processes"]) == 1
                     and receipt["processes"][0]["exit_code"] == -signal.SIGKILL
                     and any("exception after owned spawn" in row["message"] for row in receipt["errors"]),
                     "exception before initial claim still identifies and reaps the created child")
            else:
                need(receipt["status"] == "PASS" and receipt["exit_code"] == 0
                     and receipt["timed_out"] is False and len(receipt["processes"]) == 1,
                     "normal and rapid exits fully observed and reaped")
            report["cases"].append({"name": name, "status": "PASS", "actual_supervisor_status": receipt["status"],
                                    "owned_processes": len(receipt["processes"]), "after": checked,
                                    "stdout": pin(stdout), "stderr": pin(stderr)})
        report.update(status="PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS", case_count=len(cases),
                      after=_no_owned_children(supervisor), elapsed_seconds=time.monotonic() - started)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), error_type=type(error).__name__,
                      elapsed_seconds=time.monotonic() - started)
        raise
    finally:
        save(output / "report.json", report)
    return report
