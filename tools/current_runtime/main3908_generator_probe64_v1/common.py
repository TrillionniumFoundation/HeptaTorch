"""Source-only helpers for the fixed main3908 Owner/probe composition."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

NS = "tools/current_runtime/main3908_generator_probe64_v1"
PARENT = "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size",
          "st_mtime_ns", "st_ctime_ns", "st_nlink")
COUNTERS = {"child_process_attempts": 0, "Torch_import_attempts": 0,
            "network_connection_attempts": 0}


def need(value, reason):
    if not value:
        raise ValueError("main3908 generator probe64 source: " + reason)


def audit(event, arguments):
    if event.startswith(("subprocess.", "os.exec", "os.spawn")) or event in (
            "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp"):
        COUNTERS["child_process_attempts"] += 1
        raise RuntimeError("source-only preflight cannot start a child process")
    if event == "import" and str(arguments[0]).split(".")[0] == "torch":
        COUNTERS["Torch_import_attempts"] += 1
        raise RuntimeError("source-only preflight cannot import Torch")
    if event in ("socket.connect", "socket.connect_ex"):
        COUNTERS["network_connection_attempts"] += 1
        raise RuntimeError("source-only preflight cannot connect to the network")


def identity(raw):
    need(type(raw) is bytes, "identity requires complete bytes")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    need(type(raw) is bytes, "Git identity requires complete bytes")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def physical(value):
    return {key: str(getattr(value, key)) for key in FIELDS}


def read(path, pin=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical complete file path " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "regular single-link input " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    states = [physical(value) for value in (before, opened, closed, path.lstat())]
    need(all(value == states[0] for value in states) and len(raw) == before.st_size,
         "complete file stayed physically unchanged " + str(path))
    if pin is not None:
        need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
             "complete fixed bytes " + str(path))
        expected_git = pin.get("blob_sha", pin.get("blob"))
        if expected_git is not None:
            need(git_blob(raw) == expected_git, "complete Git blob " + str(path))
    return raw, states[0]


def relative(root, name):
    need(type(name) is str and name and "\\" not in name,
         "nonempty POSIX relative path")
    item = PurePosixPath(name)
    need(not item.is_absolute() and str(item) == name
         and all(part not in ("", ".", "..") for part in item.parts),
         "normalized relative path " + name)
    path = root
    for part in item.parts:
        path = path / part
        need(not path.is_symlink(), "no symlink path " + name)
    return path


def write_bytes(path, raw):
    need(type(raw) is bytes, "output requires bytes")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    received, state = read(path)
    need(received == raw, "whole output readback " + str(path))
    return {"identity": identity(raw), "physical": state}


def write(path, value):
    raw = encode(value)
    write_bytes(path, raw)
    return raw


def load_module(raw, path, name):
    need(type(raw) is bytes and path.suffix == ".py", "pinned Python module")
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module


def environment():
    fields = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
              "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")
    return {key: os.environ[key] for key in fields}


def runtime_boundary():
    return {
        "qualification": "HOLD",
        "native_qualified": False,
        "compiler_executed": False,
        "linker_executed": False,
        "HIA_executed": False,
        "Torch_executed": False,
        "actual_object_bytes": None,
        "actual_image": None,
        "actual_ELF_relocations": None,
        "actual_stack": None,
        "original_generator131_qualified": False,
        "original64_cold_objects_reused_or_modified": False,
        "required_future_probe_protocol": "HIASTKR1",
        "future_image16_probe_tool_qualification": "HOLD",
        "HIACGS01_launcher_is_not_a_probe_ABI": True,
        "original_probe_compile_required": True,
        "original11_compile_ledger_preserved": True,
        "original71_tool_probe_ledger_preserved": True,
        "joint_compile_requires_separate_preparation_ledger": True,
        "reordered_service_uses_original64_objects": True,
    }
