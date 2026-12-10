"""Validate an actual local outer process without claiming a remote supervisor."""
from pathlib import Path
import json


def validate(args, lib, seal, spec, root, runner_sha, wrapper_sha, need, sha):
    directory = args.outer_terminal_status.absolute().parent
    terminal = lib.jsonfile(args.outer_terminal_status,args.expected_outer_terminal_sha256)
    intent = lib.jsonfile(directory / "intent.json",terminal["intent_sha256"])
    need(terminal["schema"] == "heptatorch.activation-matrix.local-process.v1"
         and intent["schema"] == "heptatorch.activation-matrix.local-process-intent.v1"
         and terminal["run_id"] == args.expected_outer_run_id == intent["run_id"]
         and terminal["state"] == "exited" and type(terminal["exit_code"]) is int
         and terminal["exit_code"] == 0 and terminal["timed_out"] is False
         and terminal["forced_cleanup"] is False and terminal["stdout_EOF"] is True
         and terminal["stderr_EOF"] is True and terminal["all_inputs_unchanged"] is True
         and terminal["created_after_child_exit"] is True and terminal["remote_supervisor_claimed"] is False,
         "actual successful local outer process; no remote job status is invented")
    need(intent["started"] is False and intent["stdout_EOF"] is False and intent["stderr_EOF"] is False
         and terminal["started"] is True
         and all(terminal[key] == value for key,value in intent.items()
                 if key not in ("schema","started","stdout_EOF","stderr_EOF")),
         "same complete prelaunch intent and post-exit local process")
    here = root / "tools/current_runtime/activation_matrix_execution"
    argv = terminal["argv"]
    expected_args = {"--spec":str(args.spec.absolute()),"--expected-spec-sha256":seal["spec_sha256"],
        "--expected-supervisor-sha256":runner_sha,"--output":str(args.directory.absolute())}
    need(len(argv) == 13 and argv[1:4] == ["-I","-S","-B"] and argv[4] == str(here / "run.py")
         and dict(zip(argv[5::2],argv[6::2])) == expected_args and len(set(argv[5::2])) == 4
         and terminal["cwd"] == str(root)
         and terminal["environment"] == dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
         and terminal["timeout_seconds"] == spec["timeout_seconds"]+600,
         "actual unchanged supervisor invocation, exact local environment and bounded deadline")
    worker_intent = lib.jsonfile(args.directory.absolute() / "execution/intent.json",seal["intent_sha256"])
    need(type(terminal["pid"]) is int and terminal["pid"] > 0
         and terminal["pid"] == worker_intent["supervisor"]["pid"]
         and terminal["wrapper_pid"] == worker_intent["supervisor"]["ppid"],
         "local wrapper, original supervisor and recorded reference belong to the same process chain")
    inputs = terminal["inputs"]
    need(set(inputs) == {"wrapper","python","runner","spec"}, "complete local process input roles")
    expected_paths = dict(wrapper=str(here / "run_local.py"),runner=str(here / "run.py"),
                          spec=str(args.spec.absolute()),python=str(Path(argv[0]).resolve(strict=True)))
    for role,row in inputs.items():
        need(set(row) == {"path","bytes","sha256","mode"} and row["path"] == expected_paths[role],
             "one complete actual local process identity")
        raw = lib.read(Path(row["path"]),row["sha256"])
        snapshot = directory / (role + ".bin")
        need(lib.FILES[row["path"]] == {key:row[key] for key in ("bytes","sha256","mode")}
             and lib.read(snapshot,row["sha256"]) == raw and lib.FILES[str(snapshot)]["mode"] == 0o400,
             "complete immutable local launch input snapshot and unchanged source entity")
    need(inputs["wrapper"]["sha256"] == wrapper_sha and inputs["runner"]["sha256"] == runner_sha
         and inputs["spec"]["sha256"] == seal["spec_sha256"]
         and inputs["python"] == worker_intent["supervisor"]["python"],
         "frozen original supervisor, local wrapper and complete interpreter identity")
    streams = {}
    for name,path,digest in (("stdout",args.outer_stdout,args.expected_outer_stdout_sha256),
                             ("stderr",args.outer_stderr,args.expected_outer_stderr_sha256)):
        need(path.absolute() == directory / (name + ".log"), "exact original local output stream path")
        raw = lib.read(path.absolute(),digest)
        need(len(raw) == terminal[name+"_bytes"] and sha(raw) == terminal[name+"_sha256"],
             "complete real local stdout and stderr through EOF")
        streams[name] = dict(bytes=len(raw),sha256=sha(raw))
        if name == "stdout":
            need([json.loads(line) for line in raw.decode().splitlines()] == [
                dict(stage=spec["label"],status="STARTING_FROZEN_WORKER",
                     oracle_lock_owned_by_child=True,timeout_includes_lock_wait=True),
                {key:seal[key] for key in ("status","label","source_sha256","native_sha256",
                                         "actual_child_pid","actual_child_exit_code")}],
                 "actual original supervisor reached both complete success records")
        else:
            need(raw == b"", "successful local supervisor stderr is empty")
    expected_files = {"intent.json","process.json","stdout.log","stderr.log"}
    expected_files.update(role + ".bin" for role in inputs)
    need(args.outer_terminal_status.name == "process.json"
         and {path.name for path in directory.iterdir()} == expected_files
         and all(path.is_file() and not path.is_symlink() for path in directory.iterdir()),
         "complete closed original local process envelope")
    return dict(run_id=terminal["run_id"],pid=terminal["pid"],wrapper_pid=terminal["wrapper_pid"],
        terminal_sha256=args.expected_outer_terminal_sha256,streams=streams,exit_code=0,
        original_remote_supervisor_claimed=False,failed_historical_runs_reclassified=False)
