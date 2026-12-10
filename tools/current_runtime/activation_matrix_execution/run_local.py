#!/usr/bin/env python3
"""Record a real local invocation of the unchanged activation-matrix supervisor."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNNER = "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = path.resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "complete regular process input")
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
         == (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),
         "process input unchanged while reading")
    return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode))


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("spec","output","process-output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--expected-spec-sha256",required=True)
    parser.add_argument("--expected-wrapper-sha256",required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized local process wrapper")
    args.spec = args.spec.resolve(strict=True)
    args.output = args.output.resolve()
    args.process_output = args.process_output.resolve()
    need(not args.output.exists() and not args.process_output.exists()
         and args.output != args.process_output
         and not args.process_output.is_relative_to(args.output)
         and not args.output.is_relative_to(args.process_output),
         "fresh separate raw evidence and local process directories")
    runner = ROOT / "tools/current_runtime/activation_matrix_execution/run.py"
    source = Path(__file__).resolve()
    inputs = dict(wrapper=identity(source),python=identity(Path(sys.executable)),
                  runner=identity(runner),spec=identity(args.spec))
    need(inputs["runner"]["sha256"] == RUNNER
         and inputs["wrapper"]["sha256"] == args.expected_wrapper_sha256
         and inputs["spec"]["sha256"] == args.expected_spec_sha256,
         "actual frozen local wrapper, original supervisor and execution spec")
    spec = json.loads(args.spec.read_bytes())
    timeout = spec["timeout_seconds"] + 600
    need(type(timeout) is int and 601 <= timeout <= 173400, "bounded outer process deadline")
    command = [sys.executable,"-I","-S","-B",str(runner),"--spec",str(args.spec),
               "--expected-spec-sha256",args.expected_spec_sha256,
               "--expected-supervisor-sha256",RUNNER,"--output",str(args.output)]
    args.process_output.mkdir(parents=True)
    for role, row in inputs.items():
        target = args.process_output / (role + ".bin")
        target.write_bytes(Path(row["path"]).read_bytes())
        target.chmod(0o400)
    intent = dict(schema="heptatorch.activation-matrix.local-process-intent.v1",
        run_id=str(uuid.uuid4()),argv=command,cwd=str(ROOT),environment=dict(PATH="/bin:/usr/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8"),
        inputs=inputs,timeout_seconds=timeout,wrapper_pid=os.getpid(),started=False,
        stdout_EOF=False,stderr_EOF=False)
    write_json(args.process_output / "intent.json",intent)
    started = time.monotonic()
    child = subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env=intent["environment"])
    timed_out = False
    try:
        stdout,stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid,signal.SIGTERM)
        try:
            stdout,stderr = child.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL)
            stdout,stderr = child.communicate()
    (args.process_output / "stdout.log").write_bytes(stdout)
    (args.process_output / "stderr.log").write_bytes(stderr)
    unchanged = all(identity(Path(row["path"])) == row for row in inputs.values())
    process = dict(intent,schema="heptatorch.activation-matrix.local-process.v1",started=True,
        state="exited",pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
        forced_cleanup=timed_out,seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,
        stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),
        all_inputs_unchanged=unchanged,intent_sha256=sha((args.process_output/"intent.json").read_bytes()),
        created_after_child_exit=True,remote_supervisor_claimed=False)
    write_json(args.process_output / "process.json",process)
    print(json.dumps({key:process[key] for key in
                     ("run_id","pid","exit_code","timed_out","stdout_EOF","stderr_EOF")}),flush=True)
    need(child.returncode == 0 and not timed_out and unchanged,
         "actual local supervisor failed; complete streams and original status retained")


if __name__ == "__main__":
    main()
