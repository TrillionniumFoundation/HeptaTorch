#!/usr/bin/env python3
"""Parameterized same-job portable power controller; no acquisition or fake origin.

Preparation uses two independent process trees. Each preparation branch and
every original phase retain their original complete supervisor receipts. Only
the real current consumer parents receive the current public GitHub context.
"""
import argparse
import contextlib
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

PREFIX = "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/"
FIXED = json.loads(r'''{"base_workflow":{"blob_sha":"04d8c458f6de2ba2481d7a2c1b1f770ea1b4160e","bytes":21565,"path":"tools/current_operator_profile_v1/workflow.py","sha256":"01d5b926bea1c47deaf9a11082beaac55d6ad753f3db17a56722a912f139bc19"},"collector":{"path":"continuation/i64_tensor_power_v1/portable-private-import-functional-v1/run_functional.py","blob_sha":"b51672a18c278ef685ebea07442e3206b3eddb62","bytes":29494,"sha256":"60db4dad57089c8a6e3ecd4c1ab66dc90fc69c608f061b84532092ffa4fd3992"},"common":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/common.py","blob_sha":"25b4e00a48eea22b06d83030c3d609793e1d5f9a","bytes":16402,"sha256":"6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"},"consumer":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/consume_oracle.py","blob_sha":"8e2f00a3b96960d4c5bd74cbebd21f9613371277","bytes":41088,"sha256":"1703b4eeae1452ec9ffbebdae4b951fee16c7aba7128ebe0a195702de26ff00f"},"consumer_input":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/input.json","blob_sha":"dd2faa43470f90edf634f1100146e6b63f27bf53","bytes":13035,"sha256":"e5ec9a002c4bcf4e8a1515b03052963e1d233ebd393bbcccf49c4f6923aaf61f"},"emitter":{"blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"path":"continuation/retained_r46_hardsigmoid_source_v1/helpers/emit_complete_outputs.py","sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"},"functional_input":{"path":"continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json","blob_sha":"26fd14e08cc0dcb335cf53fab7003512ce3eff20","bytes":68963,"sha256":"dd4eb7676b58478e44581910f7eeeb5c939b03c2910a6568cea313554d47ac87"},"profile":{"path":"continuation/integrated_root_seed_profile_v1/build.py","blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"},"profile_input":{"path":"continuation/integrated_root_seed_profile_v1/input.json","blob_sha":"e76afc035407fe730a994985db8dc502dd8d6b36","bytes":141269,"sha256":"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"utility":{"blob_sha":"1452edb24d63ff07afc7d3bce3c0616a6f0a91ad","bytes":19278,"path":"continuation/public_heaviside_i64_v1/apply_client.py","sha256":"fa0ad6349ebebb50e853cb7403b7957c790eff8d2e1ffe0b30750b65c371ff89"}}''')
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
SCHEMA = "heptatorch.portable-power.actual-controller.v1"
PASS = "PASS_COMPLETE_ACTUAL_PORTABLE_POWER37_CONTROLLER"
FAIL = "FAIL_ACTUAL_PORTABLE_POWER37_CONTROLLER"
BASE3 = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")
CONTEXT_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
                "GITHUB_JOB", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_ACTOR",
                "GITHUB_EVENT_NAME", "GITHUB_SERVER_URL")
CURRENT_ENV = CONTEXT_KEYS + ("GITHUB_WORKSPACE", "RUNNER_TEMP")
CAPS = dict(hia=4200, portable_run=4200, portable_read=2400,
            functional_run=7800, functional_read=4200)
BRANCH_CAPS = dict(hia=4320, portable=6720)
CONTROLLER_SECONDS = 18900
GRACE_SECONDS = 30
LIMIT = 64 << 20

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def plain(value):
    path = Path(value).absolute()
    need(path.resolve() == path and all(not p.is_symlink() for p in (path, *path.parents)),
         "canonical path without symlink ancestors")
    return path

def small(path, expected=None, limit=LIMIT):
    path = plain(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "bounded complete regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(opened, k)
         == getattr(after, k) == getattr(path.lstat(), k) for k in keys), "stable complete file")
    actual = identity(raw)
    if expected is not None:
        need(all(type(expected[k]) is type(actual[k]) and expected[k] == actual[k]
                 for k in ("blob_sha", "bytes", "sha256")), "complete fixed file identity")
    return raw

def write_new(path, value):
    path = plain(path)
    need(path.parent.is_dir() and not path.exists(), "fresh output file")
    raw = encode(value)
    need(len(raw) <= LIMIT, "bounded complete controller report")
    with path.open("xb") as stream:
        stream.write(raw)
    os.chmod(path, 0o600)
    need(small(path) == raw, "whole controller output readback")
    return dict(path=str(path), **identity(raw))

def module(root, pin, name):
    path = root / pin["path"]
    raw = small(path, pin)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def bootstrap(repository, input_path, input_sha256):
    root = plain(repository)
    need(Path.cwd() == root and root.is_dir(), "actual checkout cwd")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0
         and sys.platform == "linux" and os.uname().machine == "x86_64",
         "actual isolated CPython3.12 Linux x86_64")
    input_path = plain(input_path)
    need(input_path == root / PREFIX / "workflow-input.json", "explicit controller input path")
    raw = small(input_path)
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "externally fixed controller input")
    W = json.loads(raw)
    need(W["schema"] == SCHEMA and W["fixed"] == FIXED and W["profile"] == PROFILE,
         "exact original programs and profile")
    rows = W["files"]
    need(type(rows) is list and [p["path"] for p in rows] == sorted({p["path"] for p in rows}),
         "unique sorted complete runtime")
    need(len(rows) == W["file_count"] and sum(p["bytes"] for p in rows) == W["file_bytes"]
         and sum(p["path"].endswith(".py") for p in rows) == W["python_count"],
         "exact runtime census")
    for pin in rows:
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "complete runtime descriptor")
        need(not Path(pin["path"]).is_absolute() and ".." not in Path(pin["path"]).parts,
             "relative runtime path")
        small(root / pin["path"], pin)
    by_path = {p["path"]: p for p in rows}
    need(by_path[str(Path(__file__).relative_to(root))] == W["programs"]["controller"],
         "actual fixed controller body")
    F = json.loads(small(root / FIXED["functional_input"]["path"], FIXED["functional_input"]))
    need(all(by_path[p["path"]] == p for p in F["files"])
         and by_path[FIXED["functional_input"]["path"]] == FIXED["functional_input"],
         "all original 159 runtime files and complete collector input preserved")
    need(F["case_count"] == 37 and F["primary_calls"] == 111
         and F["outer_seconds"] == 7800 and F["read_seconds"] == 4200
         and F["budgets"]["required_prior_portable_initial_read_seconds"] == 2400,
         "unchanged finite workload and initial full-read prerequisite")
    PI = json.loads(small(root / FIXED["profile_input"]["path"], FIXED["profile_input"]))
    need(W["retained_commit"] == PI["retained_commit"]
         and W["retained_files"] == PI["retained_files"], "original complete retained dependency contract")
    need(W["phase_caps"] == CAPS and W["branch_caps"] == BRANCH_CAPS
         and W["controller_seconds"] == CONTROLLER_SECONDS and W["grace_seconds"] == GRACE_SECONDS,
         "exact original phase and explicit new envelope budgets")
    A = module(root, FIXED["utility"], "_portable_power_controller_utility")
    S = module(root, FIXED["supervisor"], "_portable_power_original_supervisor")
    B = module(root, FIXED["profile"], "_portable_power_original_profile")
    C = module(root, FIXED["consumer"], "_portable_power_original_consumer")
    M = module(root, FIXED["common"], "_portable_power_original_common")
    CI = json.loads(small(root / FIXED["consumer_input"]["path"], FIXED["consumer_input"]))
    return dict(root=root, W=W, F=F, A=A, S=S, B=B, C=C, M=M, CI=CI,
                input_pin=dict(path=str(input_path), **identity(raw)))

def current_paths(X):
    root, M, CI = X["root"], X["M"], X["CI"]
    job = {k: os.environ.get(k) for k in CONTEXT_KEYS}
    need(all(type(v) is str and v for v in job.values()), "all ten real current GitHub fields")
    runner = plain(os.environ["RUNNER_TEMP"])
    suffix = job["GITHUB_RUN_ID"] + "-" + job["GITHUB_RUN_ATTEMPT"]
    oracle = runner / (CI["consumer_scope"] + "-" + suffix)
    context = M.consumer_context(root, oracle, CI, "read" if oracle.exists() else "run")
    need(context == job, "exact real portable consumer context")
    paths = dict(controller=runner / ("heptatorch-i64-power-portable-actual-" + suffix),
                 profile=runner / ("heptatorch-i64-power-integrated-profile-" + suffix),
                 oracle=oracle, collector=runner / ("heptatorch-i64-power-portable-values-" + suffix))
    need(all(p.parent == runner and not p.is_relative_to(root) for p in paths.values())
         and len(set(paths.values())) == 4, "four disjoint actual run/attempt output roots")
    env = dict(BASE3)
    env.update({k: os.environ[k] for k in CURRENT_ENV})
    need(set(env) == set(BASE3) | set(CURRENT_ENV), "only original base and real public current environment")
    return paths, job, env

def context_command(env, argv):
    return ["/usr/bin/env", "-i", *(k + "=" + env[k] for k in sorted(env)), *map(str, argv)]

def load_launch(X, launch_path, launch_sha256):
    path = plain(launch_path)
    raw = small(path, limit=1 << 20)
    need(hashlib.sha256(raw).hexdigest() == launch_sha256, "fixed complete launch contract")
    L = json.loads(raw)
    paths, job, env = current_paths(X)
    need(L["schema"] == SCHEMA + ".launch" and L["current_context"] == job
         and L["current_environment"] == env and L["repository"] == str(X["root"])
         and L["input"] == X["input_pin"] and L["paths"] == {k: str(v) for k, v in paths.items()}
         and path == paths["controller"] / "launch.json", "same current parent/child launch")
    need(paths["controller"].is_dir(), "existing independent controller directory")
    return L, paths, env

def original_command(X, L, mode):
    root = X["root"]
    paths = {k: Path(v) for k, v in L["paths"].items()}
    python = str(Path(sys.executable).resolve())
    if mode == "hia":
        pin, ip = FIXED["profile"], FIXED["profile_input"]
        return [python, "-I", "-S", "-B", str(root / pin["path"]), "--mode", "build",
                "--profile", PROFILE, "--repository", str(root), "--input", str(root / ip["path"]),
                "--input-sha256", ip["sha256"], "--output", str(paths["profile"]),
                "--retained-root", L["retained_root"]]
    if mode in ("portable_run", "portable_read"):
        pin, ip = FIXED["consumer"], FIXED["consumer_input"]
        argv = [python, "-I", "-S", "-B", str(root / pin["path"]),
                "run" if mode == "portable_run" else "read",
                "--repository", str(root), "--input", str(root / ip["path"]),
                "--input-sha256", ip["sha256"], "--origin", L["origin"]["path"],
                "--origin-sha256", L["origin"]["sha256"], "--producer-checkout", L["producer_checkout"],
                "--artifact-root", L["artifact_root"], "--artifact-archive", L["artifact_archive"],
                "--output", str(paths["oracle"])]
        if mode == "portable_read":
            argv += ["--read-output", str(paths["controller"] / "installation-readback.json")]
    else:
        need(mode in ("functional_run", "functional_read"), "fixed original phase")
        pin, ip = FIXED["collector"], FIXED["functional_input"]
        binding = paths["controller"] / "oracle-binding.json"
        argv = [python, "-I", "-S", "-B", str(root / pin["path"]),
                "--mode", "run" if mode == "functional_run" else "read",
                "--repository", str(root), "--input", str(root / ip["path"]),
                "--input-sha256", ip["sha256"], "--oracle-binding", str(binding),
                "--oracle-binding-sha256", identity(small(binding))["sha256"],
                "--profile-root", str(paths["profile"]), "--output", str(paths["collector"])]
        if mode == "functional_read":
            argv += ["--read-output", str(paths["controller"] / "functional-readback.json")]
    return context_command(L["current_environment"], argv)

def phase(X, L, name, directory):
    A, B, S = X["A"], X["B"], X["S"]
    argv, seconds = original_command(X, L, name), CAPS[name]
    record = dict(name=name, argv=argv, seconds=seconds, stopped=False, successful=False)
    custody = A.Custody()
    try:
        result = B.run_process(A, custody, S, argv, directory, seconds, X["root"], {0, 1}, False)
        record["terminal"] = B.stopped(A, custody, S, directory, argv, seconds,
                                     result["value"], {0, 1}, False)
        record["stopped"] = True
        record["exit_code"] = result["value"]["exit_code"]
        stdout = custody.read(directory / "runner.stdout", limit=LIMIT)
        record["summary"] = A.decode(stdout) if stdout else None
        record["successful"] = (record["exit_code"] == 0 and result["value"]["stderr_bytes"] == 0)
    except BaseException as error:
        record["failure"] = dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc())
        raise
    finally:
        # Original receipts/streams remain even when their strict stopped reader rejects.
        if directory.is_dir():
            write_new(directory / "phase-record.json", record)
    return record

def file_pin(X, path, limit):
    fact = X["M"].Custody().fact(path, limit=limit)
    return {k: fact[k] for k in ("path", "blob_sha", "bytes", "sha256")}

def preparation_branch(X, launch_path, launch_sha256, branch):
    L, paths, env = load_launch(X, launch_path, launch_sha256)
    need(branch in BRANCH_CAPS and os.environ == env, "explicit isolated branch and exact current environment")
    directory = paths["controller"] / "branches" / branch
    report = dict(schema=SCHEMA + ".preparation", branch=branch, status="FAIL_PREPARATION",
                  current_context=L["current_context"], phases=[], complete=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False)
    code = 1
    try:
        if branch == "hia":
            row = phase(X, L, "hia", directory / "hia-process")
            report["phases"].append(row)
            need(row["successful"], "original integrated HIA preparation succeeded")
            value = row["summary"]
            need(value["status"] == X["B"].READ_STATUS and value["profile"] == PROFILE
                 and Path(value["binary"]["path"]).is_relative_to(paths["profile"])
                 and Path(value["client_root"]).is_relative_to(paths["profile"]),
                 "actual complete integrated two-cold profile result")
            report["profile_summary"] = value
        else:
            row = phase(X, L, "portable_run", directory / "portable-run-process")
            report["phases"].append(row)
            need(row["successful"] and row["summary"]["status"] == X["C"].PASS
                 and row["summary"]["actual_Torch_executed"] is True
                 and row["summary"]["exact_source_oracle_qualification"] is True
                 and row["summary"]["portable_installed_oracle_qualification"] is True,
                 "actual portable installation and identity succeeded")
            report_pin = file_pin(X, paths["oracle"] / "REPORT.json", 512 << 20)
            need({k: report_pin[k] for k in ("blob_sha", "bytes", "sha256")}
                 == row["summary"]["report"], "complete actual portable report identity")
            read = phase(X, L, "portable_read", directory / "portable-read-process")
            report["phases"].append(read)
            need(read["successful"] and read["summary"]["status"] == X["C"].READ_PASS
                 and read["summary"]["exact_source_oracle_qualification"] is True
                 and read["summary"]["portable_installed_oracle_qualification"] is True,
                 "mandatory actual initial complete portable read succeeded")
            read_pin = file_pin(X, paths["controller"] / "installation-readback.json", 512 << 20)
            need({k: read_pin[k] for k in ("blob_sha", "bytes", "sha256")}
                 == read["summary"]["complete_readback"], "whole actual independent readback identity")
            report["installation_report"] = report_pin
            report["installation_readback"] = read_pin
        report["status"], report["complete"] = "PASS_COMPLETE_PREPARATION", True
        code = 0
    except BaseException as error:
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc())
    finally:
        pin = write_new(directory / "REPORT.json", report)
    print(encode(dict(status=report["status"], report=pin)).decode(), end="", flush=True)
    return code

def self_command(X, L, launch_path, launch_sha256, mode, branch):
    return [str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--mode", mode, "--repository", str(X["root"]),
            "--input", X["input_pin"]["path"], "--input-sha256", X["input_pin"]["sha256"],
            "--launch", str(launch_path), "--launch-sha256", launch_sha256, "--branch", branch]

def monitor_branch(X, launch_path, launch_sha256, branch):
    L, paths, env = load_launch(X, launch_path, launch_sha256)
    need(branch in BRANCH_CAPS and os.environ == env, "explicit isolated monitor current environment")
    directory = paths["controller"] / "branches" / branch
    argv = context_command(env, self_command(X, L, launch_path, launch_sha256, "branch", branch))
    result = dict(schema=SCHEMA + ".monitor", branch=branch, complete=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False)
    code = 1
    try:
        custody = X["A"].Custody()
        observed = X["B"].run_process(X["A"], custody, X["S"], argv,
            directory / "outer-process", BRANCH_CAPS[branch], X["root"], {0, 1}, False)
        result["terminal"] = X["B"].stopped(X["A"], custody, X["S"],
            directory / "outer-process", argv, BRANCH_CAPS[branch], observed["value"], {0, 1}, False)
        result["branch_report"] = dict(path=str(directory / "REPORT.json"),
                                      **identity(small(directory / "REPORT.json")))
        result["branch_value"] = json.loads(small(directory / "REPORT.json"))
        result["complete"] = (observed["value"]["exit_code"] == 0
                              and observed["value"]["stderr_bytes"] == 0
                              and result["branch_value"]["complete"] is True)
        code = 0 if result["complete"] else 1
    except BaseException as error:
        result["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc())
    finally:
        pin = write_new(directory / "monitor-report.json", result)
    print(encode(dict(complete=result["complete"], report=pin)).decode(), end="", flush=True)
    return code

def stopped_monitor(S, job):
    tree = job["tree"]
    current = S.process_table()
    rows = [dict(pid=pid, **row) for pid, row in sorted(tree.known.items())]
    stopped = all(pid not in current or current[pid]["start_ticks"] != row["start_ticks"]
                  or current[pid]["state"] in ("Z", "X") for pid, row in tree.known.items())
    need(any(row["pid"] == job["child"].pid for row in rows), "actual monitor start-time identity")
    return dict(argv=job["argv"], pid=job["child"].pid, exit_code=job["child"].returncode,
                timeout_seconds=job["seconds"], tracked_processes=rows,
                termination_method="exact-PID-starttime-and-pidfd-signals",
                cleanup_errors=list(tree.cleanup_errors),
                terminated_process_groups=sorted(tree.terminated_groups),
                all_exact_incarnations_stopped=stopped,
                stdout=dict(path=str(job["stdout_path"]), **identity(small(job["stdout_path"]))),
                stderr=dict(path=str(job["stderr_path"]), **identity(small(job["stderr_path"]))))

def prepare_parallel(X, L, launch_path, launch_sha256):
    """Two OS supervisor processes; no threads, shared alarms, or redirected globals."""
    S = X["S"]
    parent = Path(L["paths"]["controller"]) / "branches"
    parent.mkdir(mode=0o700)
    jobs, records, primary = [], {}, None
    try:
        for name in ("hia", "portable"):
            directory = parent / name
            directory.mkdir(mode=0o700)
            stdout_path, stderr_path = directory / "monitor.stdout", directory / "monitor.stderr"
            stdout, stderr = stdout_path.open("xb"), stderr_path.open("xb")
            argv = self_command(X, L, launch_path, launch_sha256, "monitor", name)
            job = dict(name=name, argv=argv, directory=directory, stdout_path=stdout_path,
                       stderr_path=stderr_path, stdout=stdout, stderr=stderr,
                       seconds=BRANCH_CAPS[name] + GRACE_SECONDS, started=time.monotonic(),
                       child=None, tree=None)
            jobs.append(job)
            job["child"] = subprocess.Popen(argv, cwd=X["root"], env=L["current_environment"],
                stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, start_new_session=True)
            job["tree"] = S.ProcessTree(job["child"].pid)
        while True:
            all_done = True
            for job in jobs:
                job["tree"].track()
                if job["child"].poll() is None:
                    all_done = False
                    need(time.monotonic() - job["started"] < job["seconds"],
                         "preparation monitor exceeded explicit original envelope and grace")
            if all_done:
                break
            time.sleep(0.05)
    except BaseException as error:
        primary = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        cleanup_end = time.monotonic() + GRACE_SECONDS
        for job in jobs:
            tree, child = job["tree"], job["child"]
            try:
                if child is not None and tree is None:
                    tree = job["tree"] = S.ProcessTree(child.pid)
                if tree is not None and tree.running():
                    tree.stop()
                if child is not None:
                    child.wait(timeout=max(0.01, cleanup_end - time.monotonic()))
            except BaseException as error:
                job["cleanup_failure"] = dict(type=type(error).__name__, message=str(error))
            finally:
                job["stdout"].close()
                job["stderr"].close()
        for job in jobs:
            try:
                need(job["tree"] is not None and job["child"] is not None, "monitor really started")
                value = stopped_monitor(S, job)
                value["primary_failure"] = primary
                if "cleanup_failure" in job:
                    value["cleanup_failure"] = job["cleanup_failure"]
                records[job["name"]] = value
            except BaseException as error:
                records[job["name"]] = dict(stopped=False, error=dict(type=type(error).__name__,
                                                                       message=str(error)))
            write_new(job["directory"] / "monitor-process.json", records[job["name"]])
        write_new(parent / "complete-parallel-preparation.json",
                  dict(schema=SCHEMA + ".parallel", original_branches=records, primary_failure=primary))
    need(primary is None and len(records) == 2, "both preparation monitors completed without controller failure")
    results = {}
    for job in jobs:
        r = records[job["name"]]
        need(r["all_exact_incarnations_stopped"] is True and r["exit_code"] == 0
             and r["cleanup_errors"] == [] and r["terminated_process_groups"] == []
             and r["stderr"]["bytes"] == 0 and "cleanup_failure" not in r,
             "complete clean preparation monitor stop")
        raw = small(job["directory"] / "monitor-report.json")
        result = json.loads(raw)
        need(result["complete"] is True and result["branch_value"]["complete"] is True,
             "both complete original preparation branches passed")
        terminal = result["terminal"]
        argv = context_command(L["current_environment"],
            self_command(X, L, launch_path, launch_sha256, "branch", job["name"]))
        X["B"].stopped(X["A"], X["A"].Custody(), S, job["directory"] / "outer-process",
                      argv, BRANCH_CAPS[job["name"]], terminal["value"], {0}, True)
        need(result["branch_report"] == dict(path=str(job["directory"] / "REPORT.json"),
             **identity(small(job["directory"] / "REPORT.json"))), "complete fixed branch report")
        need(result["branch_value"] == json.loads(small(job["directory"] / "REPORT.json")),
             "whole branch return and original report")
        for phase_record in result["branch_value"]["phases"]:
            name = phase_record["name"]
            folder = dict(hia="hia-process", portable_run="portable-run-process",
                          portable_read="portable-read-process")[name]
            X["B"].stopped(X["A"], X["A"].Custody(), S, job["directory"] / folder,
                          original_command(X, L, name), CAPS[name],
                          phase_record["terminal"]["value"], {0}, True)
        results[job["name"]] = dict(monitor=r, full_monitor_report=result)
    return results

def resource_observation(directory):
    disk = os.statvfs(directory)
    return dict(cpu_count=os.cpu_count(), affinity_cpus=sorted(os.sched_getaffinity(0)),
                meminfo=Path("/proc/meminfo").read_text(), load_average=list(os.getloadavg()),
                available_bytes=disk.f_bavail * disk.f_frsize, observed_only=True,
                peak_parallel_memory_or_disk_not_prequalified=True)

def create_launch(X, args):
    paths, job, env = current_paths(X)
    need(plain(args.output) == paths["controller"] and all(not p.exists() for p in paths.values()),
         "all four exact current output roots are fresh")
    origin = plain(args.origin)
    raw = small(origin, limit=64 << 20)
    need(hashlib.sha256(raw).hexdigest() == args.origin_sha256, "external actual origin SHA256")
    protected = dict(retained_root=plain(args.retained_root), producer_checkout=plain(args.producer_checkout),
                     artifact_root=plain(args.artifact_root), artifact_archive=plain(args.artifact_archive))
    need(all(protected[k].is_dir() for k in ("retained_root", "producer_checkout", "artifact_root"))
         and protected["artifact_archive"].is_file(), "real supplied checkouts and original artifact")
    roots = [X["root"], protected["retained_root"], protected["producer_checkout"], protected["artifact_root"]]
    need(all(a != b and not a.is_relative_to(b) and not b.is_relative_to(a)
             for i, a in enumerate(roots) for b in roots[i + 1:]), "four independent input directory domains")
    for p in paths.values():
        need(all(p != q and not p.is_relative_to(q) and not q.is_relative_to(p)
                 for q in roots + [origin, protected["artifact_archive"]]), "no original input modified by outputs")
    paths["controller"].mkdir(mode=0o700)
    launch = dict(schema=SCHEMA + ".launch", repository=str(X["root"]), input=X["input_pin"],
        current_context=job, current_environment=env, paths={k: str(v) for k, v in paths.items()},
        origin=dict(path=str(origin), **identity(raw)), **{k: str(v) for k, v in protected.items()})
    pin = write_new(paths["controller"] / "launch.json", launch)
    return launch, paths, pin

def make_binding(X, L, prepared):
    branch = prepared["portable"]["full_monitor_report"]["branch_value"]
    need(branch["complete"] is True and [r["name"] for r in branch["phases"]]
         == ["portable_run", "portable_read"], "real initial run then complete read")
    value = dict(schema="heptatorch.i64-tensor-power.portable-oracle-binding.v1",
        source_commit=X["F"]["source_commit"], portable_input=FIXED["consumer_input"],
        origin=L["origin"], producer_checkout=L["producer_checkout"],
        artifact_root=L["artifact_root"], artifact_archive=L["artifact_archive"],
        installation_root=L["paths"]["oracle"],
        installation_report=branch["installation_report"], installation_readback=branch["installation_readback"])
    for name, expected in (("installation_report", Path(L["paths"]["oracle"]) / "REPORT.json"),
                           ("installation_readback", Path(L["paths"]["controller"]) / "installation-readback.json")):
        pin = value[name]
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and Path(pin["path"]) == expected,
             "explicit complete actual four-field read/report pin")
    pin = write_new(Path(L["paths"]["controller"]) / "oracle-binding.json", value)
    return dict(value=value, pin=pin)

def run_controller(X, args):
    L, paths, launch_pin = create_launch(X, args)
    report = dict(schema=SCHEMA, status=FAIL, complete=False, current_context=L["current_context"],
        launch=launch_pin, phases={}, preparation=None, failures=[],
        original_cases=37, original_primary_calls=111, native_numeric_qualification=False,
        full_PyTorch_qualification=False, actual_original_CPU_compilation=False,
        budgets=dict(original_phases=CAPS, new_branch_envelopes=BRANCH_CAPS,
                     controller=CONTROLLER_SECONDS, grace=GRACE_SECONDS),
        qualification_scope="Only the fixed 37 cases and 111 original public calls, after every original gate.",
        pending_actual_origin_cannot_be_replaced_by_a_fixture=True)
    code = 1
    try:
        report["resources_before"] = resource_observation(paths["controller"])
        with X["M"].deadline(CONTROLLER_SECONDS, "complete parallel preparation and original finite collector"):
            prepared = prepare_parallel(X, L, launch_pin["path"], launch_pin["sha256"])
            report["preparation"] = prepared
            report["binding"] = make_binding(X, L, prepared)
            phases = paths["controller"] / "functional-processes"
            phases.mkdir(mode=0o700)
            run = phase(X, L, "functional_run", phases / "run")
            report["phases"]["run"] = run
            need(run["stopped"] is True, "no later read after an unproven stop")
            if not run["successful"]:
                report["failures"].append(dict(stage="functional_run", original=run["summary"]))
            read = phase(X, L, "functional_read", phases / "read")
            report["phases"]["read"] = read
            if not read["successful"]:
                report["failures"].append(dict(stage="functional_read", original=read["summary"]))
            need(read["successful"], "original full collector read completed")
            read_pin = file_pin(X, paths["controller"] / "functional-readback.json", LIMIT)
            need(read["summary"]["readback"] == read_pin, "complete collector readback file identity")
            report["functional_readback"] = read_pin
            need(run["successful"]
                 and run["summary"]["status"] == "PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON"
                 and run["summary"]["actual_Torch_executed"] is True
                 and run["summary"]["actual_HIA_execution"] is True
                 and run["summary"]["native_numeric_qualification"] is True
                 and run["summary"]["full_PyTorch_qualification"] is False
                 and read["summary"]["status"] == "PASS_COMPLETE_PORTABLE_EXACT31A_POWER37_FUNCTIONAL_READBACK"
                 and read["summary"]["native_numeric_qualification"] is True
                 and read["summary"]["full_PyTorch_qualification"] is False,
                 "all original value/metadata/version/Owner/transport and complete-read gates")
            report["status"], report["complete"], report["native_numeric_qualification"] = PASS, True, True
            code = 0
    except BaseException as error:
        failure = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        report["failures"].append(dict(stage="controller", error=failure))
        report["primary_failure"] = report["failures"][0]
        write_new(paths["controller"] / "FAILURE.json",
                  dict(schema=SCHEMA + ".failure", primary=report["primary_failure"],
                       all_failures=report["failures"], original_outputs_retained=True,
                       native_numeric_qualification=False, full_PyTorch_qualification=False))
    finally:
        try:
            report["resources_after"] = resource_observation(paths["controller"])
        except BaseException as error:
            report["resource_retention_error"] = dict(type=type(error).__name__, message=str(error))
            report["status"], report["complete"], report["native_numeric_qualification"] = FAIL, False, False
            code = 1
        pin = write_new(paths["controller"] / "REPORT.json", report)
    print(encode(dict(status=report["status"], report=pin, complete=report["complete"],
                     native_numeric_qualification=report["native_numeric_qualification"],
                     full_PyTorch_qualification=False)).decode(), end="", flush=True)
    return code

def execute_controller(X, args):
    paths, job, env = current_paths(X)
    need(plain(args.output) == paths["controller"] and not paths["controller"].exists(),
         "explicit fresh actual controller output")
    directory = paths["controller"].with_name(paths["controller"].name + "-transport")
    need(not directory.exists(), "fresh independent outer supervisor directory")
    argv = [str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--mode", "run", "--repository", str(X["root"]), "--input", X["input_pin"]["path"],
            "--input-sha256", X["input_pin"]["sha256"], "--output", str(paths["controller"])]
    for name in ("origin", "origin_sha256", "producer_checkout", "artifact_root", "artifact_archive", "retained_root"):
        argv += ["--" + name.replace("_", "-"), getattr(args, name)]
    argv = context_command(env, argv)
    code, result = 1, dict(schema=SCHEMA + ".entry", current_context=job, complete=False,
                           native_numeric_qualification=False, full_PyTorch_qualification=False)
    try:
        with X["M"].deadline(CONTROLLER_SECONDS + GRACE_SECONDS, "bounded original controller supervision"):
            custody = X["A"].Custody()
            observed = X["B"].run_process(X["A"], custody, X["S"], argv, directory,
                                         CONTROLLER_SECONDS, X["root"], {0, 1}, False)
            result["terminal"] = X["B"].stopped(X["A"], custody, X["S"], directory, argv,
                                              CONTROLLER_SECONDS, observed["value"], {0, 1}, False)
            report_path = paths["controller"] / "REPORT.json"
            report_raw = small(report_path)
            report = json.loads(report_raw)
            summary = json.loads(small(directory / "runner.stdout"))
            result["controller_report"] = dict(path=str(report_path), **identity(report_raw))
            need(summary["report"] == result["controller_report"]
                 and summary["status"] == report["status"] and summary["complete"] == report["complete"],
                 "complete returned controller and saved report")
            result["complete"] = (observed["value"]["exit_code"] == 0
                                  and observed["value"]["stderr_bytes"] == 0
                                  and report["complete"] is True and report["status"] == PASS
                                  and report["native_numeric_qualification"] is True)
            result["native_numeric_qualification"] = result["complete"]
            code = 0 if result["complete"] else 1
    except BaseException as error:
        result["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc())
    finally:
        if directory.is_dir():
            result["entry_report"] = write_new(directory / "entry-report.json", result)
    print(encode(result).decode(), end="", flush=True)
    return code

def emit(X, output):
    paths, _, _ = current_paths(X)
    need(plain(output) == paths["controller"], "only the current actual controller output")
    E = module(X["root"], FIXED["emitter"], "_portable_power_original_emitter")
    BW = module(X["root"], FIXED["base_workflow"], "_portable_power_original_emission")
    evidence = paths["controller"].with_name(paths["controller"].name + "-emission")
    need(not evidence.exists(), "independent fresh emission directory")
    evidence.mkdir(mode=0o700)
    E.controls(evidence)
    roles = [("controller-report", paths["controller"] / "REPORT.json"),
             ("controller-failure", paths["controller"] / "FAILURE.json"),
             ("outer-entry", paths["controller"].with_name(paths["controller"].name + "-transport") / "entry-report.json"),
             ("parallel-preparation", paths["controller"] / "branches" / "complete-parallel-preparation.json"),
             ("oracle-binding", paths["controller"] / "oracle-binding.json"),
             ("functional-report", paths["collector"] / "REPORT.json"),
             ("functional-failure", paths["collector"] / "FAILURE.json")]
    for branch in ("hia", "portable"):
        base = paths["controller"] / "branches" / branch
        for name in ("REPORT.json", "monitor-report.json", "monitor-process.json",
                     "outer-process/runner.json", "outer-process/runner.stderr"):
            roles.append((branch + "-" + name.replace("/", "-"), base / name))
    for mode in ("run", "read"):
        base = paths["controller"] / "functional-processes" / mode
        for name in ("runner.json", "runner.stderr", "phase-record.json"):
            roles.append(("functional-" + mode + "-" + name, base / name))
    runner_temp = paths["controller"].parent
    pairs = [(role, p.relative_to(runner_temp).as_posix()) for role, p in roles]
    priority = [role for role, _ in pairs]
    index = BW.emit_priority(E, runner_temp, pairs, sys.stdout.buffer, priority)
    write_new(evidence / "console-index.json", index)
    return 0

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("execute", "run", "monitor", "branch", "emit"), required=True)
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    for name in ("output", "origin", "origin-sha256", "producer-checkout", "artifact-root",
                 "artifact-archive", "retained-root", "launch", "launch-sha256", "branch"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    def interrupted(signum, frame):
        raise InterruptedError("controller received " + signal.Signals(signum).name)
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    X = bootstrap(args.repository, args.input, args.input_sha256)
    if args.mode in ("execute", "run"):
        need(all(getattr(args, n) is not None for n in ("output", "origin", "origin_sha256",
             "producer_checkout", "artifact_root", "artifact_archive", "retained_root")),
             "all real original acquisition inputs are explicit")
        need(args.launch is None and args.launch_sha256 is None and args.branch is None,
             "no internal branch override from the manual entry")
        return execute_controller(X, args) if args.mode == "execute" else run_controller(X, args)
    if args.mode in ("monitor", "branch"):
        need(args.launch is not None and args.launch_sha256 is not None and args.branch in BRANCH_CAPS,
             "fixed internal preparation entry")
        return (monitor_branch if args.mode == "monitor" else preparation_branch)(
            X, args.launch, args.launch_sha256, args.branch)
    need(args.output is not None, "explicit emission scope")
    return emit(X, args.output)

if __name__ == "__main__":
    raise SystemExit(main())
