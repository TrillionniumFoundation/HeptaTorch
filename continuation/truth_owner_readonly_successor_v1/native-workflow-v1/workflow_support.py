"""Fixed current inputs and exact stopped-phase receipts for the truth Owner successor."""
import hashlib
import json
import os
from pathlib import Path
import sys
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}
PREFIX = "continuation/truth_owner_readonly_successor_v1/native-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")


def bootstrap(repository):
    root = Path(repository)
    if (not root.is_absolute() or root.resolve(strict=True) != root or Path.cwd() != root
            or sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12)
            or not __debug__ or sys.flags.isolated != 1 or sys.flags.no_site != 1
            or not sys.dont_write_bytecode or "truth_common" in sys.modules):
        raise ValueError("fresh exact CPython 3.12 -I -S -B and canonical repository cwd")
    path = root / COMMON["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: COMMON[key] for key in actual}:
        raise ValueError("whole original truth custody module")
    C = types.ModuleType("truth_common")
    C.__file__ = str(path)
    sys.modules[C.__name__] = C
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    C.physical(path, COMMON)
    return C, root


def json_file(C, path, pin=None):
    raw, fact = C.physical(path, pin, track=False)
    return C.decode(raw), fact


def document(C, root, pin):
    raw, fact = C.physical(root / pin["path"], pin)
    return C.decode(raw)


def context(C, root, inputs):
    value = {key: os.environ[key] for key in PUBLIC_FIELDS}
    C.need(all(type(v) is str and v and "\0" not in v for v in value.values())
           and value["GITHUB_ACTIONS"] == "true"
           and value["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and value["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and value["GITHUB_WORKFLOW"] == inputs["workflow_name"]
           and value["GITHUB_JOB"] in ("source", "native")
           and len(value["GITHUB_SHA"]) == 40
           and all(c in "0123456789abcdef" for c in value["GITHUB_SHA"])
           and value["GITHUB_RUN_ID"].isdigit() and value["GITHUB_RUN_ATTEMPT"].isdigit(),
           "exact real current public GitHub job context")
    C.need(C.physical(root / ".git/HEAD")[0] == (value["GITHUB_SHA"] + "\n").encode(),
           "exact current detached checkout")
    return value


def inputs(C, root, input_path, sha256, role, program):
    path = Path(input_path)
    C.need(path == root / PREFIX / "workflow-input.json", "exact current workflow input path")
    raw, own = C.physical(path)
    C.need(C.identity(raw)["sha256"] == sha256, "complete explicit workflow input SHA256")
    value = C.decode(raw)
    C.need(value["schema"] == "heptatorch.truth-owner-readonly.workflow-input.v1"
           and value["self_path"] == PREFIX + "workflow-input.json",
           "exact independent truth Owner workflow schema")
    registry, compiled = {}, []
    for pin in value["files"]:
        C.checked_pin(pin)
        C.need(pin["path"] not in registry, "one exact fixed current source identity per path")
        body, fact = C.physical(root / pin["path"], pin)
        registry[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    C.need(len(registry) == value["complete_input_files"]
           and len(compiled) == value["complete_python_files"]
           and sum(pin["bytes"] for pin in value["files"]) == value["full_file_bytes"],
           "complete fixed source and Python populations")
    for pin in list(value["programs"].values()) + list(value["inputs"].values()):
        C.need(pin == registry.get(pin["path"]), "every complete executable and input role bound")
    C.need(value["programs"][role]["path"] == str(Path(program).relative_to(root)),
           "actual fixed entry program")
    public = context(C, root, value)
    return value, own, public, compiled


def load(C, root, pin, name):
    return C.load_module(name, root / pin["path"], pin)


def phase(C, outer, root, output, label, argv, timeout):
    directory = output / "supervision" / label
    returned = outer.supervise_parent(argv, directory, timeout, cwd=root)
    return read_phase(C, outer, directory, argv, timeout, returned)


def read_phase(C, outer, directory, argv, timeout, returned=None):
    saved, fact = json_file(C, directory / "runner.json")
    C.need((returned is None or saved == returned) and saved["argv"] == argv
           and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"] == timeout
           and saved["started"] is True and type(saved["exit_code"]) is int and saved["exit_code"] == 0
           and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
           and saved["forced_cleanup"] is False and not saved.get("timed_out", False)
           and not saved.get("execution_error") and saved["cleanup_errors"] == []
           and saved["running_descendants_after_cleanup"] == []
           and saved["terminated_process_groups"] == [] and saved["stderr_mirrored"] is False,
           "whole exact successful original process-tree receipt")
    streams = {}
    for name in ("stdout", "stderr"):
        raw, stream = C.physical(directory / ("runner." + name), track=False)
        C.need(stream["identity"]["bytes"] == saved[name + "_bytes"]
               and stream["identity"]["sha256"] == saved[name + "_sha256"],
               "complete original stdout and stderr bytes")
        if name == "stderr":
            C.need(raw == b"", "complete successful stderr is empty")
        streams[name] = stream
    table = outer.process_table()
    for row in saved["tracked_processes"]:
        now = table.get(row["pid"])
        C.need(now is None or now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X"),
               "all original owned process incarnations remain stopped")
    return {"receipt": {"fact": fact, "value": saved}, "streams": streams}


def output_tree(C, directory):
    files, directories = {}, []
    for path in sorted(directory.rglob("*")):
        C.need(not path.is_symlink(), "no symbolic output member")
        name = path.relative_to(directory).as_posix()
        if path.is_file():
            files[name] = C.physical(path, track=False)[1]
        else:
            C.need(path.is_dir(), "ordinary output member")
            directories.append(name)
    return {"root": str(directory), "files": files, "directories": directories}


def command(root, program, pin, output, extras=()):
    return [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(root / program["path"]), "--repository", str(root),
            "--input", str(root / pin["path"]), "--input-sha256", pin["sha256"],
            "--output", str(output), *extras]
