#!/usr/bin/env python3
"""Run one new H stage through the caller's real user service manager."""
import argparse
import ast
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import signal
import stat
import subprocess
import sys
import time
import traceback

PREFIX = "tools/current_runtime/current110_final_scalar_bulk_shared_v1_h"
MANIFEST = PREFIX + "/COMPLETE_DERIVATIONS.json"
MANIFEST_PIN = (12861, "2b35a356f203295a454cf3ada07c47651dd4efe3e172d2126bd8cb6f96c594fe")
DRIVER = "tools/current_runtime/current110_final_scalar_bulk_shared_v1_h_ci.py"
SUPERVISOR = "tools/current_runtime/current110_final_scalar_bulk_shared_v1_h_supervised65.py"
SUPERVISOR_PIN = (21944, "da745a8537b231eccc0ee5f52770e57f42b256bbe8c971cf2777cdc3b00d456e")
EXPECTED = {
    "source": "PASS_COMPLETE110_SOURCE_ONLY",
    "toolchain": "PASS_NEW_EXACT_TOOLCHAIN_BUILD",
    "native": "PASS_INDEPENDENT_NATIVE_BUILD_ONLY",
    "machine": "PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY",
}
MEMORY_MAX = 4294967296
WALL_SECONDS = 600
MANAGER_WAIT_SECONDS = 640

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def plain(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink refused")
    return path

def whole(path, expected=None):
    path = plain(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        a = os.fstat(fd)
        need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "single-link regular file required")
        pieces = []
        while True:
            piece = os.read(fd, 65536)
            if not piece:
                break
            pieces.append(piece)
        raw = b"".join(pieces)
        b = os.fstat(fd)
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        version = lambda s: [getattr(s, f) for f in fields]
        need(version(a) == version(b) == version(path.lstat()), "input changed during full read")
        need(len(raw) == a.st_size, "whole EOF required")
        if expected is not None:
            need((len(raw), pin(raw)["sha256"]) == tuple(expected), "whole input pin differs")
        return raw, {"path": str(path), **pin(raw), "version": version(b), "EOF": True}
    finally:
        os.close(fd)

def parse(raw):
    def pairs(values):
        result = {}
        for k, v in values:
            need(k not in result, "duplicate JSON key")
            result[k] = v
        return result
    def constant(value):
        raise ValueError("nonfinite JSON " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    actual, row = whole(path)
    need(actual == raw, "saved output readback differs")
    return row

def replay(before, after, row):
    need(pin(before) == {k: row["before"][k] for k in ("bytes", "sha256")}
         and blob_sha(before) == row["before"]["sha"], "complete original controller identity")
    need(pin(after) == {k: row["after"][k] for k in ("bytes", "sha256")}
         and blob_sha(after) == row["after"]["sha"], "complete H controller identity")
    value = before.decode("ascii")
    for e in row["edits"]:
        i, a, b = e["offset"], e["before_utf8"], e["after_utf8"]
        need(type(i) is int and i >= 0 and value[i:i + len(a)] == a,
             "exact original sequential edit span")
        value = value[:i] + b + value[i + len(a):]
    need(value.encode("ascii") == after, "whole forward controller relation")
    for e in reversed(row["edits"]):
        i, a, b = e["offset"], e["before_utf8"], e["after_utf8"]
        need(value[i:i + len(b)] == b, "exact inverse edit span")
        value = value[:i] + a + value[i + len(b):]
    need(value.encode("ascii") == before, "whole inverse controller relation")
    for path, raw in ((row["original_path"], before), (row["path"], after)):
        ast.parse(raw, filename=path)
        compile(raw, path, "exec", dont_inherit=True, optimize=0)
    return {"role": row["role"], "original": pin(before), "derived": pin(after),
            "edits": len(row["edits"]), "whole_forward_equal": True,
            "whole_inverse_equal": True, "both_python_sources_compile": True}

def check_variants(repo, head):
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}
    watched = []
    def committed(relative, expected=None):
        need(not relative.startswith("/") and ".." not in Path(relative).parts,
             "repository-relative input required")
        raw, row = whole(repo / relative, expected)
        git = subprocess.run(["/usr/bin/git", "--no-replace-objects", "-C", str(repo),
                              "cat-file", "blob", head + ":" + relative],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
                             env=environment, check=False)
        need(git.returncode == 0 and git.stderr == b"" and git.stdout == raw,
             "same-head whole committed controller differs")
        row.update({"commit_path": relative, "git_blob_sha": blob_sha(raw),
                    "whole_committed_bytes_equal": True})
        watched.append((repo / relative, raw, row))
        return raw
    manifest = parse(committed(MANIFEST, MANIFEST_PIN))
    need(manifest["schema"] == "heptatorch.final-source.independent-H-original-four-stage-derivations.v1"
         and len(manifest["files"]) == 3
         and {r["role"] for r in manifest["files"]} == {"supervisor", "machine", "driver"},
         "complete exact three-controller derivation manifest")
    checked = []
    for row in manifest["files"]:
        before = committed(row["original_path"], (row["before"]["bytes"], row["before"]["sha256"]))
        after = committed(row["path"], (row["after"]["bytes"], row["after"]["sha256"]))
        checked.append(replay(before, after, row))
    need(sum(r["edits"] for r in checked) == 45, "all 45 exact original-bound edits")
    committed(PREFIX + "/RUN_H_STAGE.py")
    return checked, watched

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("stage", choices=tuple(EXPECTED))
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--head", required=True)
    p.add_argument("--output-root", required=True, type=Path)
    p.add_argument("--capture", required=True, type=Path)
    p.add_argument("--run-id", required=True)
    p.add_argument("--attempt", required=True)
    args = p.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled Python required")
    need(re.fullmatch("[0-9a-f]{40}", args.head) and re.fullmatch("[0-9]+", args.run_id)
         and re.fullmatch("[0-9]+", args.attempt), "fixed head and numeric run identity")
    repo, output, capture = map(plain, (args.repo, args.output_root, args.capture))
    need(repo.is_dir() and repo != output and repo not in output.parents and output not in repo.parents,
         "stage outputs outside repository")
    need(capture != output and capture not in output.parents and output not in capture.parents
         and capture != repo and capture not in repo.parents and repo not in capture.parents
         and not capture.exists(), "fresh independent launcher capture")
    capture.mkdir(parents=True, exist_ok=False)
    unit = "heptatorch-current110-h-" + args.stage + "-" + args.run_id + "-" + args.attempt
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C",
                   "XDG_RUNTIME_DIR": "/run/user/" + str(os.geteuid())}
    report = {"schema": "heptatorch.current110.new-H-stage-launch.v1", "status": "FAIL",
              "head": args.head, "stage": args.stage, "unit": unit,
              "execution_origin": "new-independent-H-execution",
              "original_H_job_completion_claimed": False, "GitHub_execution_claimed": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
              "inner_service_limits": {"memory_max_bytes": MEMORY_MAX, "wall_seconds": WALL_SECONDS,
                                       "nice": 19 if args.stage in ("toolchain", "machine") else 0,
                                       "CPU_quota": None},
              "manager_bookkeeping_timeout_seconds": MANAGER_WAIT_SECONDS,
              "error": None}
    save(capture / "REQUEST.json", report)
    process = None
    launched = False
    start = time.monotonic()
    try:
        actual = subprocess.run(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
                                capture_output=True, timeout=10, env=environment, check=False)
        need(actual.returncode == 0 and actual.stderr == b"" and
             actual.stdout.decode().strip() == args.head, "fixed checkout HEAD differs")
        checked, watched = check_variants(repo, args.head)
        report["complete_derivations"] = checked
        report["whole_inputs"] = [r for _, _, r in watched]
        stage_output = output / args.stage
        need(not stage_output.exists(), "stage output already exists; never relaunch unknown work")
        query = ["/usr/bin/systemctl", "--user", "show", unit, "--property=LoadState"]
        check = subprocess.run(query, capture_output=True, timeout=10, env=environment, check=False)
        report["prior_unit"] = {"argv": query, "exit_code": check.returncode,
                               "stdout": check.stdout.decode(), "stderr": check.stderr.decode()}
        need(check.returncode == 0 and check.stdout == b"LoadState=not-found\n"
             and check.stderr == b"", "owned unit already exists or manager query failed")
        output.mkdir(parents=True, exist_ok=True)
        nice = report["inner_service_limits"]["nice"]
        command = ["/usr/bin/systemd-run", "--user", "--unit=" + unit, "--service-type=exec",
                   "--wait", "--pipe", "--collect", "--quiet",
                   "--property=MemoryMax=4294967296", "--property=MemoryAccounting=yes",
                   "--property=RuntimeMaxSec=600s", "--property=TimeoutStopSec=5s",
                   "--property=KillMode=control-group", "--property=LimitCPU=infinity",
                   "--property=Nice=" + str(nice), "--property=User=" + pwd.getpwuid(os.geteuid()).pw_name,
                   "--property=Group=" + grp.getgrgid(os.getegid()).gr_name,
                   "--property=WorkingDirectory=" + str(repo),
                   "/usr/bin/python3", "-I", "-S", "-B", str(repo / DRIVER), args.stage,
                   "--unit", unit, "--repo", str(repo), "--head", args.head,
                   "--output", str(stage_output)]
        if args.stage == "native":
            command += ["--toolchain", str(output / "toolchain/build"), "--supervisor", str(repo / SUPERVISOR),
                        "--supervisor-bytes", str(SUPERVISOR_PIN[0]),
                        "--supervisor-sha256", SUPERVISOR_PIN[1]]
        elif args.stage == "machine":
            command += ["--native-report", str(output / "native/result/REPORT.json")]
        report["manager_argv"] = command
        report["manager_environment"] = environment
        save(capture / "LAUNCH.json", report)
        with (capture / "manager.stdout").open("xb") as so, (capture / "manager.stderr").open("xb") as se:
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=so, stderr=se,
                                       cwd=repo, env=environment, start_new_session=True)
            launched = True
            try:
                code = process.wait(timeout=MANAGER_WAIT_SECONDS)
                report["manager_timed_out"] = False
            except subprocess.TimeoutExpired:
                report["manager_timed_out"] = True
                stop = subprocess.run(["/usr/bin/systemctl", "--user", "stop", unit],
                                      capture_output=True, timeout=20, env=environment, check=False)
                report["owned_unit_stop"] = {"exit_code": stop.returncode,
                                             "stdout": stop.stdout.decode(), "stderr": stop.stderr.decode()}
                try:
                    code = process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    code = process.wait(timeout=10)
            report["manager_exit_code"] = code
        report["manager_stdout"] = whole(capture / "manager.stdout")[1]
        report["manager_stderr"] = whole(capture / "manager.stderr")[1]
        report["manager_reaped"] = True
        need(not report["manager_timed_out"] and code == 0, "new H service did not complete successfully")
        stage_raw, stage_row = whole(stage_output / "REPORT.json")
        stage = parse(stage_raw)
        report["complete_stage_report"] = stage_row
        report["stage_report"] = stage
        need(stage["schema"] == "heptatorch.current110.independent-h-stage.v1"
             and stage["head"] == args.head and stage["stage"] == args.stage
             and stage["status"] == EXPECTED[args.stage] and stage["all_watched_inputs_unchanged"] is True
             and stage["runtime_qualified"] is False and stage["full_pytorch_rewrite_complete"] is False,
             "whole independent actual H stage report")
        need(stage["limits"]["aggregate_memory_max_bytes"] == MEMORY_MAX
             and stage["limits"]["runtime_max_seconds"] == WALL_SECONDS
             and stage["limits"]["nice"] == nice and stage["limits"]["service_CPU_quota"] is None,
             "original inner stage resource limits")
        for path, before, row in watched:
            after, current = whole(path, (row["bytes"], row["sha256"]))
            need(before == after and current["version"] == row["version"], "controller changed after execution")
        report["all_controller_versions_unchanged"] = True
        report["status"] = "PASS_NEW_H_" + args.stage.upper() + "_STAGE_ONLY"
    except BaseException:
        report["error"] = traceback.format_exc()
        if launched and process is not None and process.poll() is None:
            try:
                stop = subprocess.run(["/usr/bin/systemctl", "--user", "stop", unit],
                                      capture_output=True, timeout=20, env=environment, check=False)
                report["exception_owned_unit_stop"] = {"exit_code": stop.returncode,
                    "stdout": stop.stdout.decode(), "stderr": stop.stderr.decode()}
                process.wait(timeout=15)
            except BaseException:
                report["cleanup_error"] = traceback.format_exc()
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=10)
        for name in ("manager.stdout", "manager.stderr"):
            if (capture / name).exists():
                report[name.replace(".", "_")] = whole(capture / name)[1]
    report["elapsed_seconds"] = time.monotonic() - start
    report_pin = save(capture / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "stage": args.stage,
                      "report": report_pin, "native_stage_launch_attempted": args.stage == "native" and launched,
                      "runtime_qualified": False}, sort_keys=True))
    if report["error"]:
        print(report["error"], file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
