#!/usr/bin/env python3
"""Materialize the complete frozen inputs for a fresh portable joint3836 build."""
import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLD_PATH = "tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3"
SOURCE_PATH = "tools/current_runtime/combined_scalar67_ad3836_v1/source-package"
INDEX = dict(bytes=624246, sha256="12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3")
RESTORER = dict(bytes=4302, sha256="46d87c633b9d48099d27e1fbb3873f437a03eef458d422125cbf27fee5191e72")
SOURCE_LOCK = dict(bytes=6642, sha256="85669a995eb81f688ee532f1d162ae4d097ed92978286a71a53db399d60c95bd")
SUPERVISOR = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
PARENT = dict(bytes=12464498, sha256="73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859")
STEP = dict(bytes=12532492, sha256="bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406")
COMPILER = dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
LINKER = dict(bytes=450560, sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
BAD = ("timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
       "terminated_process_groups", "running_descendants_after_cleanup")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return tuple(getattr(info, key) for key in (
        "st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns"))


def ordinary(path):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and not path.is_symlink() and info.st_nlink == 1,
         "ordinary single-link input: " + str(path))
    return info


def stable_read(path, expected=None):
    before = ordinary(path)
    raw = path.read_bytes()
    need(physical(before) == physical(ordinary(path)) and len(raw) == before.st_size,
         "stable whole input: " + str(path))
    if expected is not None:
        need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")},
             "complete pinned input: " + str(path))
    return raw


def write_new(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    need(stable_read(path) == raw and stat.S_IMODE(path.lstat().st_mode) == mode,
         "complete new materialization: " + str(path))


def save(path, value):
    write_new(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def relative(name):
    path = Path(name)
    need(not path.is_absolute() and path.parts and ".." not in path.parts and "\\" not in name,
         "closed relative member")
    return path


def prepare(repository, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with python3 -I -S -B")
    need(sys.version_info >= (3, 11), "Python 3.11 or newer")
    os.umask(0o022)
    repository = repository.resolve(strict=True)
    output = output.absolute()
    need(not output.exists() and not output.is_symlink(), "choose a new output directory")
    cold_package = repository / COLD_PATH
    source_package = repository / SOURCE_PATH
    inputs = {}

    def remember(path, expected=None):
        raw = stable_read(path, expected)
        key = str(path)
        actual = dict(**pin(raw), physical=list(physical(path.lstat())))
        if key in inputs:
            need(inputs[key] == actual, "same complete repository input throughout")
        inputs[key] = actual
        return raw

    index_raw = remember(cold_package / "archive-index.json", INDEX)
    index = json.loads(index_raw)
    need(index["file_count"] == len(index["files"]) == 1225 and index["blob_count"] == 465,
         "complete original cold population")
    need(sum(row["bytes"] for row in index["files"]) == index["materialized_bytes"] == 319770636,
         "complete original cold byte census")
    remember(cold_package / "restore.py", RESTORER)
    for part in index["parts"]:
        remember(cold_package / relative(part["path"]), part["encoded"])
    lock_raw = remember(source_package / "source-lock.json", SOURCE_LOCK)
    lock = json.loads(lock_raw)
    need(len(lock["files"]) == len({row["path"] for row in lock["files"]}) == 35,
         "complete original 35 members plus source lock")
    source_rows = lock["files"] + [dict(path="source-lock.json", **SOURCE_LOCK, mode=0o644)]
    source_bytes = {}
    for row in source_rows:
        need(row["mode"] == 0o644, "unchanged original source mode")
        source_bytes[row["path"]] = remember(source_package / relative(row["path"]), row)

    output.mkdir(parents=True)
    stages = []
    try:
        package = output / "package"
        for row in source_rows:
            write_new(package / relative(row["path"]), source_bytes[row["path"]], row["mode"])
        need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}
             == set(source_bytes), "exact copied source closure")
        process_path = package / "basis-process.py"
        stable_read(process_path, SUPERVISOR)
        spec = importlib.util.spec_from_file_location("joint3836_original_process", process_path)
        process = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = process
        spec.loader.exec_module(process)
        control = output / "restore-control"
        control.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(cold_package / "restore.py"),
                "--package", str(cold_package), "--output", str(output / "archive")]
        save(control / "request-intent.json", dict(argv=argv, cwd=str(output), timeout_seconds=1200))
        terminal = process.execute(argv, control, 1200, cwd=output, mirror_stderr=False)
        save(control / "terminal.json", terminal)
        stages.append(dict(name="complete-cold-restoration", terminal=terminal))
        need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"]
             and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0,
             "complete successful original restoration terminal")
        need(not any(terminal.get(key) for key in BAD), "restoration completed without forced cleanup")
        restoration = json.loads(stable_read(output / "archive/report.json"))
        need(restoration["status"] == "PASS_ACTUAL_COMPLETE_ARCHIVE_REASSEMBLY"
             and restoration["files"] == 1225 and restoration["paired_products"] == 66
             and restoration["materialized_bytes"] == 319770636, "entire original restore report")

        mappings = [
            (Path("/run/heptatorch-optimizer-step64-workbench-v1"), output / "step67"),
            (Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base"),
             output / "build-basis"),
            (Path("/run/heptatorch-scalar66-powcompat3811-v1"), output / "parent3811"),
        ]
        copied = []
        for row in index["files"]:
            original = Path(row["original_path"])
            targets = [new / original.relative_to(old)
                       for old, new in mappings if original.is_relative_to(old)]
            need(len(targets) == 1 and ".." not in original.parts, "one explicit original path mapping")
            target = targets[0]
            raw = stable_read(output / "archive/original" / relative(row["path"]), row)
            write_new(target, raw, row["mode"])
            copied.append(dict(path=target.relative_to(output).as_posix(), **pin(raw), mode=row["mode"]))
        need(len(copied) == 1225 and sum(row["bytes"] for row in copied) == 319770636,
             "all complete cold originals materialized")
        write_new(output / "step67/complete-native-archive-v1/archive-index.json", index_raw)
        fixed = package / "basis/step67/fixed-torch"
        fixed_names = ("adam.py", "adamw.py", "optimizer.py", "LICENSE", "origin.json")
        for name in fixed_names:
            write_new(output / "step67/fixed-torch" / name, stable_read(fixed / name))
        selected = {
            "parent": (output / "parent3811/source-v2/aggregate.hepta", PARENT),
            "actual_step": (output / "step67/source-v3/aggregate.hepta", STEP),
            "compiler": (output / "build-basis/inputs/toolchain/stack-module-compiler", COMPILER),
            "linker": (output / "build-basis/inputs/toolchain/stack-linker-session", LINKER),
        }
        for name, (path, expected) in selected.items():
            stable_read(path, expected)
            if name in ("compiler", "linker"):
                need(os.access(path, os.X_OK), "original executable compiler/linker mode")
        for path, expected in inputs.items():
            remember(Path(path), expected)
        for row in copied:
            path = output / row["path"]
            stable_read(path, row)
            need(stat.S_IMODE(path.lstat().st_mode) == row["mode"], "original modes after restoration")
        paths = {name: str(path) for name, (path, _) in selected.items()}
        paths.update(source_package=str(package), build_basis=str(output / "build-basis"),
                     step_root=str(output / "step67"), cold_root=str(output / "archive"))
        report = dict(
            schema="heptatorch.joint3836.portable-inputs.v1",
            status="PASS_ALL_COMPLETE_PORTABLE_INPUTS_MATERIALIZED",
            source_lock=SOURCE_LOCK, archive_index=INDEX, files=1225, materialized_bytes=319770636,
            source_package_files=36, copied_files=copied, repository_inputs=inputs, paths=paths,
            stages=stages, all_whole_bytes_and_modes_rechecked=True,
            repository_files_modified=False, original_inodes_claimed=False,
            restored_files_are_new_physical_objects=True,
            compiler_executed=False, HIA_native_executed=False, Torch_executed=False,
            full_PyTorch_rewrite_complete=False)
        save(output / "report.json", report)
        return report
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_PORTABLE_INPUT_PREPARATION",
             error=traceback.format_exc(), stages=stages))
        raise


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=HERE.parents[3])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = prepare(args.repository, args.output)
    print(json.dumps({key: report[key] for key in (
        "status", "files", "materialized_bytes", "source_package_files", "paths")}, sort_keys=True),
        flush=True)


if __name__ == "__main__":
    main()
