#!/usr/bin/env python3
"""Original complete process and source-copy helpers for the actual typed2877 auxiliary entry."""
import argparse
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = ROOT / "tests/typed_triangle_scoped_complete2487_v1/program.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "e3e193791540fba96bd92612e5dff66f48a1b3fedb21b5f512e363e616d92ae5":
    raise ValueError("complete unchanged typed3104 numerical and physical program")
_spec = importlib.util.spec_from_file_location("typed3104_complete_actual_program", _path)
program = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), program.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("typed3104 complete program changed during import")
need = program.need
admission = program.admission.load(HERE / "native_admission.py",
    "typed2877_complete_auxiliary_admission","c6d89188179283e9648120a12144ec62ebf18203c86528f3c3cb162055ebca25")
canonical, identity = program.canonical, admission.reference.identity

import os
import stat


def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2440 native file")
    state, count = hashlib.sha256(), 0
    with executable.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "actual process executable is an ordinary file")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and count == before.st_size,
         "entire actual process ELF identity stable throughout read")
    actual = dict(bytes=count, sha256=state.hexdigest())
    need(actual == identity(binary) and actual["sha256"] == session.binary_sha256,
         "every byte of the actual mapped executable equals the fully admitted cold image")
    maps = (Path("/proc") / str(session.pid) / "maps").read_bytes()
    limits = (Path("/proc") / str(session.pid) / "limits").read_bytes()
    need(str(binary).encode() in maps, "selected exact native file is mapped in this actual process")
    for name, raw in (("maps", maps), ("limits", limits)):
        (run.output / (label + "." + name)).write_bytes(raw)
    return dict(pid=session.pid, frame=run.calls, stdin_open=True, process_alive=True,
        selected_executable=selected, actual_proc_exe=actual,
        original_transport_executable_sha256=session.binary_sha256,
        actual_proc_file_stat={key:getattr(before,key) for key in fields},
        maps=admission.reference.byte_identity(maps), limits=admission.reference.byte_identity(limits))


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


def source_copies(output, build):
    need(set(build["complete_producers"]) == {path.relative_to(ROOT).as_posix()
            for path in admission.producer_paths()}, "entire exact producer population")
    for relative, expected in build["complete_producers"].items():
        path = ROOT / relative
        raw = path.read_bytes()
        need(admission.reference.byte_identity(raw) == expected, "complete producer source retained unchanged")
        target = output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return build["complete_producers"]


def start(binary, directory, execution_state):
    run = program.Runner.__new__(program.Runner)
    try:
        program.Runner.__init__(run, binary, directory, owner_cas=True)
    except BaseException:
        session = getattr(run, "session", None)
        responses = getattr(session, "frames", 0) if session is not None else 0
        if responses > 0:
            execution_state["native_executed"] = True
            execution_state["failed_initialization_complete_transport_responses"] = responses
            execution_state["failed_initialization_call_validation_completed"] = False
        try:
            if session is not None:
                run.finish()
        except BaseException as exc:
            execution_state.setdefault("constructor_cleanup_errors", []).append(repr(exc))
        raise
    execution_state["native_executed"] = True
    execution_state["verified_original_empty_initialize_completed"] = True
    return run
