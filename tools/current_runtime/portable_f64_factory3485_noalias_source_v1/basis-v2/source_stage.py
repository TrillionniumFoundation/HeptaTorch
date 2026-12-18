"""Fixed source custody and original bounded stages for factory3485."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback
HERE=Path(__file__).resolve().parent
PROFILE="SOURCE_DERIVED3485_F64_FACTORY60029_SOURCE_ONLY"
COLD_PROFILE="SOURCE_DERIVED_FRESH_COLD_3485_F64_FACTORY60029"
BASE={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
PARENT={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
SOURCE={"bytes":11574785,"sha256":"97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"}
PARENT_LOCK="939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"
PARENT_CUSTODY={"bytes":6107,"sha256":"901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
E891_LOCK="2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828"
STATUS="PASS_COMPLETE_PORTABLE3485_FACTORY_SOURCE_ONLY"
CODE_FILES={"common.py","source.py","support.py","replay.py","fixed-inputs.json"}
FALSE_FLAGS=("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete")
PRODUCER_OUTPUTS={"aggregate.hepta","aggregate.hepta.gz","complete-delta.hepta","source-admission.json","source-gates.json","function-provenance.json"}
def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def parent_custody(directory):
    directory = Path(directory)
    path = directory / "custody.py"
    need(directory.is_absolute() and directory.resolve(strict=True) == directory, "canonical parent consumer")
    raw = path.read_bytes()
    need(pin(raw) == PARENT_CUSTODY and not path.is_symlink(), "whole unchanged parent custody before import")
    spec = importlib.util.spec_from_file_location("e891_original_parent_custody", path)
    K = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    K.read(path, PARENT_CUSTODY, 0o644)
    _, inputs = K.bootstrap(directory, PARENT_LOCK)
    return K, inputs


def immutable(K, rows):
    for name, row in rows.items():
        need(K.same(K.read(Path(row["path"]), row, row["mode"])[1], row), "complete bytes, mode and physical identity unchanged: " + name)


def child_limits():
    resource.setrlimit(resource.RLIMIT_AS, (4 * (1 << 30), 4 * (1 << 30)))
    resource.setrlimit(resource.RLIMIT_CPU, (1200, 1200))
    if hasattr(os, "sched_getaffinity"):
        available = os.sched_getaffinity(0)
        need(bool(available), "one actual available CPU")
        os.sched_setaffinity(0, {min(available)})


def stage(K, argv, cwd, directory, timeout=1200):
    """Only callers' fixed Python source stages; native tooling has no entry here."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    need(type(timeout) is int and timeout == 1200, "unchanged original source/partition deadline")
    need(argv[:4] == [sys.executable, "-I", "-S", "-B"], "fixed isolated Python source process")
    request = {"argv": argv, "cwd": str(cwd), "timeout_seconds": timeout, "cleanup_timeout_seconds": 15, "address_space_limit_bytes": 4 * (1 << 30), "cpu_affinity_count": 1, "cpu_time_limit_seconds": 1200, "file_creation_umask": 0o022}
    K.save(directory / "request.json", request)
    start = time.monotonic()
    child = None
    stdout = stderr = b""
    terminal = {"argv": argv, "pid": None, "exit_code": None, "started": False, "timed_out": False, "stdout_EOF": False, "stderr_EOF": False, "kill_requested": False, "kill_succeeded": False, "cleanup_completed": False}
    error = None
    try:
        child = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True, preexec_fn=child_limits, umask=0o022)
        terminal.update(started=True, pid=child.pid)
        try:
            stdout, stderr = child.communicate(timeout=timeout)
            terminal.update(stdout_EOF=True, stderr_EOF=True, cleanup_completed=True)
        except subprocess.TimeoutExpired as first:
            terminal["timed_out"] = True
            stdout, stderr = first.output or b"", first.stderr or b""
            K.save(directory / "timeout-initial.stdout", stdout)
            K.save(directory / "timeout-initial.stderr", stderr)
            terminal["kill_requested"] = True
            try:
                os.killpg(child.pid, signal.SIGKILL)
                terminal["kill_succeeded"] = True
            except BaseException:
                terminal["kill_error"] = traceback.format_exc()
            try:
                stdout, stderr = child.communicate(timeout=15)
                terminal.update(stdout_EOF=True, stderr_EOF=True, cleanup_completed=True)
            except subprocess.TimeoutExpired as final:
                stdout, stderr = final.output or stdout, final.stderr or stderr
                K.save(directory / "cleanup-timeout.stdout", stdout)
                K.save(directory / "cleanup-timeout.stderr", stderr)
                raise
        terminal["exit_code"] = child.returncode
    except BaseException:
        error = traceback.format_exc()
        terminal["execution_error"] = error
        if child is not None:
            terminal["exit_code"] = child.poll()
    finally:
        terminal["elapsed_seconds"] = time.monotonic() - start
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            need(type(raw) is bytes, "complete original binary stream or available prefix")
            terminal[name] = K.save(directory / name, raw)
        K.save(directory / "terminal.json", terminal)
    need(error is None and terminal["exit_code"] == 0 and type(terminal["exit_code"]) is int and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["timed_out"] is False and stderr == b"", "complete source child exit, original deadline and dual EOF")
    return terminal


def read_stage(K, directory, argv, cwd, recorded):
    directory = Path(directory)
    req = K.parse_json(K.read(directory / "request.json", mode=0o644)[0])
    term = K.parse_json(K.read(directory / "terminal.json", mode=0o644)[0])
    need(K.same(req, {"argv": argv, "cwd": str(cwd), "timeout_seconds": 1200, "cleanup_timeout_seconds": 15, "address_space_limit_bytes": 4 * (1 << 30), "cpu_affinity_count": 1, "cpu_time_limit_seconds": 1200, "file_creation_umask": 0o022}), "entire exact source command and original source budget")
    need(K.same(term, recorded) and term["argv"] == argv and type(term["pid"]) is int and term["pid"] > 0, "whole source terminal and original process")
    need(type(term["exit_code"]) is int and term["exit_code"] == 0 and all(term[k] is True for k in ("started", "stdout_EOF", "stderr_EOF", "cleanup_completed")) and all(term[k] is False for k in ("timed_out", "kill_requested", "kill_succeeded")), "actual successful source process")
    for name in ("stdout", "stderr"):
        raw, row = K.read(directory / name, term[name], 0o644)
        need(K.same(row, term[name]) and (name != "stderr" or raw == b""), "complete stream and unchanged physical identity")
    return {"request": req, "terminal": term}


def bootstrap(parent_consumer,expected_lock):
    K,old=parent_custody(parent_consumer)
    raw,row=K.read(HERE/"inputs.json",mode=0o644)
    need(type(expected_lock) is str and len(expected_lock)==64 and pin(raw)["sha256"]==expected_lock,"caller-fixed complete factory consumer lock")
    lock=K.parse_json(raw)
    need(lock["schema"]=="heptatorch.portable3485-factory.source-inputs.v1" and lock["profile"]==PROFILE,"independent source profile")
    need(K.same(lock["source"],SOURCE) and K.same(lock["parent"],PARENT) and K.same(lock["base"],BASE),"complete three-source chain")
    need(set(lock["files"])==CODE_FILES and lock["base_consumer_lock_sha256"]==PARENT_LOCK and lock["e891_consumer_lock_sha256"]==E891_LOCK,"all current and both fixed prior consumer closures")
    current={"inputs.json":row}
    for name,want in lock["files"].items():
        _,current[name]=K.read(HERE/name,want,0o644)
    return K,{"current":current,"base_consumer":old}

def fixed(K):
    data=K.parse_json(K.read(HERE/"fixed-inputs.json",mode=0o644)[0])
    need(data["schema"]=="heptatorch.factory3485.complete-fixed-inputs.v1" and K.same(data["source"],SOURCE),"fixed factory manifest")
    need(set(data["groups"])=={"producer","writers","e891_consumer"},"all exact input roles")
    for name,count in (("producer",9),("writers",4),("e891_consumer",5)):
        need(len(data["groups"][name])==count,"exact complete input count "+name)
    return data

def files(K,directory,role,exact=False):
    directory=Path(directory)
    need(directory.is_absolute() and directory.resolve(strict=True)==directory,"canonical source directory")
    expected=fixed(K)["groups"][role];rows={}
    for name,want in expected.items():
        need(Path(name).name==name,"flat original input")
        raw,rows[name]=K.read(directory/name,want,0o644)
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob"],"whole immutable original Git object")
    if exact:need(set(K.census(directory))==set(rows),"exact copied source population")
    return rows

def e891(K,directory,parent_consumer):
    rows=files(K,directory,"e891_consumer")
    E=K.load(Path(directory)/"common.py","factory3485_fixed_e891_common")
    PK,consumers=E.bootstrap(parent_consumer,E891_LOCK)
    S=K.load(Path(directory)/"source.py","factory3485_fixed_e891_source")
    immutable(K,rows)
    return E,PK,S,rows,consumers
