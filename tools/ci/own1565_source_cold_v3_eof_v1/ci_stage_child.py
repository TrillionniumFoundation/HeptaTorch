#!/usr/bin/env python3
"""Witness actual systemd/cgroup limits, then run one exact independent CI child."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import traceback
import types

_COMMON_SHA = "0d734d24f8f7f56bfe4efdcf12b5c5612331fc107256a2708998e998150f95f3"
_common_path = Path(__file__).with_name("ci_common.py")
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(_common_raw, str(_common_path), "exec"), C.__dict__)

def cgroup(expected_memory):
    text = C.proc_text("/proc/self/cgroup").decode()
    rows = [line.split(":", 2) for line in text.splitlines()]
    C.need(len(rows) == 1 and rows[0][:2] == ["0", ""], "single unified cgroup-v2 membership")
    name = rows[0][2]
    C.need(name.startswith("/") and ".." not in Path(name).parts, "canonical actual cgroup path")
    root = Path("/sys/fs/cgroup") / name.lstrip("/")
    files = {key: C.proc_text(root / key, 1048576).decode()
             for key in ("cpu.max", "memory.max", "memory.swap.max", "memory.events",
                         "memory.current", "cpu.stat", "cgroup.procs")}
    C.need(files["cpu.max"].strip().split() == ["100000", "100000"], "actual one-CPU100 quota")
    C.need(files["memory.max"].strip() == str(expected_memory), "actual unchanged memory maximum")
    C.need(files["memory.swap.max"].strip() == "0", "explicit independent CI swap policy")
    return dict(path=str(root), membership=text, files=files)

def events(observation):
    return {line.split()[0]: int(line.split()[1])
            for line in observation["files"]["memory.events"].splitlines()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--python-sha256", required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    output = C.fresh_directory(args.receipt)
    state = dict(schema="heptatorch.own1565.independent-ci-child.v1", status="BEFORE_CHILD",
                 wrapper_pid=os.getpid(), wrapper_uid=os.getuid(), wrapper_gid=os.getgid(),
                 child_started=False, original_H_replayed=False)
    try:
        raw, request_pin = C.regular(args.request, {"sha256": args.request_sha256}, keep=True, single_link=True)
        request = C.decode(raw)
        C.need(request["schema"] in ("heptatorch.own1565.independent-ci-source-command.v1",
                                    "heptatorch.own1565.independent-ci-cold-command.v1"),
               "independent CI command schema")
        source = request["schema"].endswith("source-command.v1")
        memory = 4294967296 if source else 17179869184
        seconds = 600 if source else 3600
        C.need(request["cpu_quota_percent"] == 100 and request["memory_max_bytes"] == memory
               and request["timeout_seconds"] == seconds and request["env"] == {},
               "unmodified SOURCE/cold limits and empty child environment")
        C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
               and sys.flags.optimize == 0 and sys.version_info[:2] == (3, 12),
               "same isolated independent CPython3.12 wrapper")
        actual_python = Path(sys.executable).resolve(strict=True)
        state["python"] = C.regular(actual_python, {"sha256": args.python_sha256})
        C.need(Path(request["executable"]) == actual_python
               and request["args"][:3] == ["-I", "-S", "-B"],
               "same witnessed interpreter and flags for exact child")
        stdin = sys.stdin.buffer.read(1048577)
        C.need(len(stdin) <= 1048576 and stdin == request["stdin"].encode(),
               "entire exact child stdin with original1MiB cap")
        state.update(request=request_pin, exact_argv=[request["executable"], *request["args"]],
                     exact_stdin=C.pin(stdin), before=cgroup(memory))
        C.save(output, "before.json", state)
        process = subprocess.Popen(state["exact_argv"], cwd=request["cwd"], env={},
                                   stdin=subprocess.PIPE, stdout=None, stderr=None,
                                   close_fds=True)
        state.update(child_started=True, child_pid=process.pid)
        C.save(output, "first.json", state)
        timed_out = False
        try:
            process.communicate(input=stdin, timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            process.kill()
            process.communicate()
        state.update(child_exit_code=process.returncode, timed_out=timed_out, after=cgroup(memory))
        before_events, after_events = events(state["before"]), events(state["after"])
        C.need(set(before_events) == set(after_events), "complete memory event schema")
        state["memory_event_delta"] = {key: after_events[key] - before_events[key] for key in before_events}
        C.need(not timed_out and process.returncode == 0, "one original independent child terminal0")
        C.need(state["before"]["path"] == state["after"]["path"]
               and state["memory_event_delta"].get("oom", 0) == 0
               and state["memory_event_delta"].get("oom_kill", 0) == 0,
               "same bounded cgroup and no OOM outcome")
        remaining = set(map(int, state["after"]["files"]["cgroup.procs"].split()))
        C.need(remaining == {os.getpid()}, "no remaining SOURCE/compiler descendants")
        state["status"] = "PASS_ONE_INDEPENDENT_CI_CHILD"
        C.save(output, "terminal.json", state)
        return 0
    except BaseException as exc:
        state.update(status="FAIL_OR_UNCONFIRMED_INDEPENDENT_CI_CHILD",
                     error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        C.save(output, "failure.json", state)
        print(state["traceback"], file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
