#!/usr/bin/env python3
"""Make a fresh independent standalone reference prefix from ordinary byte inputs.

The source directory supplies current bytes only. No historical reference PASS
or historical inode identity is inherited. The unchanged complete wheel
custodian validates the new prefix after every file has been copied and read
back. Torch operations and native HIA programs are never executed here.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

ENVIRONMENT = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
CUSTODIAN = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
EMPTY = hashlib.sha256(b"").hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def fingerprint(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical input file: " + str(path))
    h, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            count += len(block)
            h.update(block)
    need(fingerprint(before) == fingerprint(path.lstat()) and count == before.st_size,
         "file stable throughout whole byte read: " + str(path))
    return dict(path=str(path), bytes=count, sha256=h.hexdigest(),
                mode=stat.S_IMODE(before.st_mode), device=before.st_dev,
                inode=before.st_ino, nlink=before.st_nlink,
                mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)



def complete_wheel(source, repository, output, evidence, copied):
    """Restore missing official members; retain every original byte/mode gate."""
    import types
    import zipfile
    def load(relative, expected, name):
        path = repository / relative
        raw = path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == expected, "unchanged original custodian")
        module = types.ModuleType(name)
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        return module
    custody = load("tests/pinned_reference_custody.py", CUSTODIAN, "original_member_custody")
    environment = load("tests/rankn_float_copysign_v1/reference_environment.py",
                       ENVIRONMENT, "original_member_mapper")
    wheel = source / "pytorch-reference-wheel.whl"
    before = identity(wheel)
    def bind(path, expected=None):
        selected = wheel if Path(path) == repository / custody.WHEEL_ARCHIVE_PATH else Path(path)
        payload = selected.read_bytes()
        need(expected is None or hashlib.sha256(payload).hexdigest() == expected, "fixed anchor input")
        return payload
    anchor = custody.wheel_anchor(repository, bind)
    members = custody.immutable_members(anchor)
    need(len(members) == 12567, "all original immutable members")
    pool = evidence / "official-wheel-materialization"
    pool.mkdir(exist_ok=False)
    materialized, observations = {}, {}
    with zipfile.ZipFile(wheel) as archive:
        need(len(archive.namelist()) == len(set(archive.namelist())), "unique official archive entries")
        for name, expected in sorted(members.items()):
            info = archive.getinfo(name)
            need(not info.is_dir() and info.file_size == expected["bytes"]
                 and stat.S_IMODE(info.external_attr >> 16) == expected["mode"],
                 "original independent member metadata")
            mode = custody.installed_mode(expected)
            new = environment.mapped(output, name)
            need(new.resolve() == new and new.is_relative_to(output), "ordinary mapped member")
            relative = new.relative_to(output).as_posix()
            missing = not new.exists()
            saved = pool / name if missing else None
            if saved is not None:
                need(saved.resolve() == saved and saved.is_relative_to(pool), "bounded materialized member")
                saved.parent.mkdir(parents=True, exist_ok=True)
            target = saved.open("xb") if saved is not None else None
            state, count = hashlib.sha256(), 0
            try:
                with archive.open(info) as incoming:
                    while block := incoming.read(1024 * 1024):
                        count += len(block)
                        state.update(block)
                        if target is not None:
                            target.write(block)
            finally:
                if target is not None:
                    target.close()
            need(count == expected["bytes"] and state.hexdigest() == expected["sha256"],
                 "complete member equals independent official anchor")
            if missing:
                saved.chmod(mode)
                record = identity(saved)
                need(record["bytes"] == expected["bytes"] and record["sha256"] == expected["sha256"]
                     and record["mode"] == mode and record["nlink"] == 1, "materialized whole-member readback")
                new.parent.mkdir(parents=True, exist_ok=True)
                with saved.open("rb") as incoming, new.open("xb") as target:
                    while block := incoming.read(1024 * 1024):
                        target.write(block)
                new.chmod(mode)
                actual = identity(new)
                need(actual["bytes"] == record["bytes"] and actual["sha256"] == record["sha256"]
                     and actual["mode"] == record["mode"] and actual["nlink"] == 1
                     and (actual["device"], actual["inode"]) != (record["device"], record["inode"]),
                     "independent copied official member")
                need(relative not in copied, "only absent official members restored")
                copied[relative] = dict(source=str(saved), source_device=record["device"],
                    source_inode=record["inode"], source_mode=record["mode"], bytes=record["bytes"],
                    sha256=record["sha256"], mode=actual["mode"])
                materialized[str(saved)] = record
            else:
                actual = identity(new)
            need(actual["bytes"] == expected["bytes"] and actual["sha256"] == expected["sha256"]
                 and actual["mode"] == mode, "every final official member exactly matches bytes/mode")
            observations[name] = dict(bytes=actual["bytes"], sha256=actual["sha256"],
                installed_mode=actual["mode"], restored_from_fixed_wheel=missing, path=str(new))
    need(identity(wheel) == before and len(observations) == 12567, "complete stable official carrier")
    (evidence / "official-wheel-reconstruction.json").write_bytes(encoded(dict(
        schema="heptatorch.fresh-private-prefix.official-member-reconstruction.v1",
        complete_wheel=before, original_custodian_sha256=CUSTODIAN,
        official_member_anchor_sha256=ANCHOR, complete_immutable_members=len(observations),
        observations=observations, materialized_source_files=materialized,
        restored_missing_members=len(materialized), existing_members_not_modified=True,
        original_prefix_not_modified=True, torch_executed=False, native_executed=False)))
    return materialized


CHILD = r'''
import fcntl, hashlib, importlib.util, json, site, sys
from pathlib import Path
prefix, repository, manifest, report = map(Path, sys.argv[1:])
assert sys.flags.isolated and sys.flags.dont_write_bytecode
assert not sys.flags.no_site and not sys.flags.optimize and __debug__
assert sys.version_info[:2] == (3, 12) and sys.platform == "linux"
assert Path(sys.executable).resolve(strict=True) == prefix / "bin/python3.12"
assert Path(sys.prefix).resolve(strict=True) == Path(sys.base_prefix).resolve(strict=True) == prefix
assert all(Path(p).resolve().is_relative_to(prefix) for p in sys.path)
assert "torch" not in sys.modules
torch_spec = importlib.util.find_spec("torch")
assert torch_spec is not None and Path(torch_spec.origin).resolve() == prefix / "lib/python3.12/site-packages/torch/__init__.py"
assert all(Path(p).resolve().is_relative_to(prefix) for p in torch_spec.submodule_search_locations)
source = repository / "tests/rankn_float_copysign_v1/reference_environment.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
assert hashlib.sha256((repository / "tests/pinned_reference_custody.py").read_bytes()).hexdigest() == "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
assert hashlib.sha256((repository / "compatibility/pytorch-official-wheel-members.json").read_bytes()).hexdigest() == "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
spec = importlib.util.spec_from_file_location("new_independent_reference_original_custodian", source)
module = importlib.util.module_from_spec(spec)
exec(compile(raw, str(source), "exec", dont_inherit=True, optimize=0), module.__dict__)
with (prefix / "strict-oracle.lock").open("rb") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    result = module.verify(prefix, prefix / "pytorch-reference-wheel.whl", manifest)
assert "torch" not in sys.modules
result.update(schema="heptatorch.fresh-private-prefix.original-custody.v1",
              python=sys.executable, python_version=sys.version, prefix=sys.prefix,
              base_prefix=sys.base_prefix, sys_path=sys.path, site_packages=site.getsitepackages(),
              torch_discoverable=True, torch_origin=torch_spec.origin,
              historical_reference_PASS_transferred=False, torch_executed=False,
              native_executed=False)
with report.open("xb") as stream:
    stream.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
print(json.dumps({k:result[k] for k in ("status", "prefix", "wheel_members", "wheel_member_bytes",
    "installation_files", "copied_dependency_and_python_files", "torch_executed", "native_executed")}, sort_keys=True))
'''


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.platform == "linux"
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "run under CPython 3.12 -I -S -B")
    source = args.source_prefix.absolute()
    repository = args.repository.absolute()
    output, evidence = args.output.absolute(), args.evidence.absolute()
    need(source.resolve(strict=True) == source and source.is_dir(), "ordinary source prefix")
    need(repository.resolve(strict=True) == repository and repository.is_dir(), "ordinary repository")
    need(Path(sys.executable).resolve(strict=True) == source / "bin/python3.12",
         "the declared source CPython actually executes preparation")
    need(Path(sys.prefix).resolve(strict=True) == source == Path(sys.base_prefix).resolve(strict=True)
         and not (source / "pyvenv.cfg").exists(), "complete standalone source interpreter")
    for selected in (output, evidence):
        need(selected.resolve() == selected and not selected.exists(), "new canonical destination")
        need(not selected.is_relative_to(source) and not source.is_relative_to(selected),
             "source and destinations disjoint")
    need(not evidence.is_relative_to(output) and not output.is_relative_to(evidence),
         "mutable reports outside immutable private prefix")
    pins = {
        "tests/rankn_float_copysign_v1/reference_environment.py": ENVIRONMENT,
        "tests/pinned_reference_custody.py": CUSTODIAN,
        "compatibility/pytorch-official-wheel-members.json": ANCHOR,
    }
    source_pins = {name: identity(repository / name) for name in pins}
    need(all(source_pins[name]["sha256"] == expected for name, expected in pins.items()),
         "unchanged entire original custodian and official wheel anchor")
    wheel = identity(source / "pytorch-reference-wheel.whl")
    need(wheel["sha256"] == WHEEL and wheel["bytes"] == 209530490, "entire fixed official wheel")
    output.mkdir(parents=True, exist_ok=False)
    evidence.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    status = dict(schema="heptatorch.fresh-private-prefix.copy.v1", status="RUNNING",
        source_prefix=str(source), output_prefix=str(output), source_inputs=source_pins,
        source_contract="current stable whole-file bytes; no historical custody receipt inherited",
        historical_reference_PASS_transferred=False, torch_executed=False, native_executed=False)
    copied, source_rows, skipped, directories = {}, {}, [], []
    process = dict(started=False, exit_code=None, stdout_EOF=False, stderr_EOF=False,
                   timeout_seconds=900, timed_out=False)
    def save():
        (evidence / "report.json").write_bytes(encoded(status))
    save()
    try:
        for directory, subdirs, files in os.walk(source):
            directory = Path(directory)
            need(directory.resolve(strict=True) == directory and not directory.is_symlink(),
                 "ordinary source directory")
            subdirs.sort()
            files.sort()
            directories.append(dict(path=str(directory), relative=str(directory.relative_to(source)),
                                    mode=stat.S_IMODE(directory.stat().st_mode)))
            for name in subdirs:
                need(not (directory / name).is_symlink(), "source directory links are not copied")
            for name in files:
                old = directory / name
                old_id = identity(old)
                relative = old.relative_to(source).as_posix()
                source_rows[relative] = old_id
                if name.endswith((".pyc", ".pyo")) or "__pycache__" in old.relative_to(source).parts:
                    skipped.append(dict(path=relative, reason="bytecode cannot shadow copied Python source"))
                    continue
                if relative == "strict-oracle.lock":
                    need(old_id["bytes"] == 0 and old_id["sha256"] == EMPTY, "old lock is an empty ordinary file")
                    skipped.append(dict(path=relative, reason="new independent lock created"))
                    continue
                new = output / relative
                new.parent.mkdir(parents=True, exist_ok=True)
                state = hashlib.sha256()
                count = 0
                with old.open("rb") as incoming, new.open("xb") as target:
                    while block := incoming.read(1024 * 1024):
                        target.write(block)
                        state.update(block)
                        count += len(block)
                need(count == old_id["bytes"] and state.hexdigest() == old_id["sha256"]
                     and identity(old) == old_id, "source stable and complete during independent copy")
                new.chmod(old_id["mode"])
                actual = identity(new)
                need(actual["bytes"] == old_id["bytes"] and actual["sha256"] == old_id["sha256"]
                     and actual["mode"] == old_id["mode"] and actual["nlink"] == 1
                     and (actual["device"], actual["inode"]) != (old_id["device"], old_id["inode"]),
                     "independent complete byte/mode readback")
                copied[relative] = dict(source=str(old), source_device=old_id["device"],
                    source_inode=old_id["inode"], source_mode=old_id["mode"], bytes=old_id["bytes"],
                    sha256=old_id["sha256"], mode=actual["mode"])
        materialized = complete_wheel(source, repository, output, evidence, copied)
        (output / "strict-oracle.lock").touch(exist_ok=False)
        (output / "strict-oracle.lock").chmod(0o600)
        manifest = evidence / "copy-manifest.json"
        manifest.write_bytes(encoded(copied))
        (evidence / "source-input-inventory.json").write_bytes(encoded(dict(
            files=source_rows, directories=directories, explicitly_excluded=skipped)))
        actual_rows = {p.relative_to(output).as_posix(): identity(p)
                       for p in sorted(output.rglob("*")) if p.is_file()}
        need(set(actual_rows) == set(copied) | {"strict-oracle.lock"}, "complete new private file census")
        old_inodes = {(v["device"], v["inode"]) for v in (*source_rows.values(), *materialized.values())}
        new_inodes = {(v["device"], v["inode"]) for v in actual_rows.values()}
        need(len(new_inodes) == len(actual_rows) and not old_inodes.intersection(new_inodes),
             "all new private inodes unique and disjoint from every source inode")
        need(all(v["nlink"] == 1 for v in actual_rows.values()), "every private regular file singly linked")
        for relative, row in copied.items():
            actual = actual_rows[relative]
            need(all(actual[key] == row[key] for key in ("bytes", "sha256", "mode")),
                 "complete independent installed byte/mode inventory")
        before = evidence / "private-before.json"
        before.write_bytes(encoded(actual_rows))
        argv = [str(output / "bin/python3.12"), "-I", "-B", "-c", CHILD, str(output),
                str(repository), str(manifest), str(evidence / "custody.json")]
        process["argv"] = argv
        launched = time.monotonic()
        stdout = stderr = b""
        try:
            result = subprocess.run(argv, capture_output=True, timeout=900)
            stdout, stderr = result.stdout, result.stderr
            process.update(started=True, exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            process.update(started=True, timed_out=True, error=repr(error))
            raise
        finally:
            (evidence / "custody.stdout").write_bytes(stdout)
            (evidence / "custody.stderr").write_bytes(stderr)
            process.update(elapsed_seconds=time.monotonic()-launched, stdout_bytes=len(stdout),
                stderr_bytes=len(stderr), stdout_sha256=hashlib.sha256(stdout).hexdigest(),
                stderr_sha256=hashlib.sha256(stderr).hexdigest())
            (evidence / "custody.process.json").write_bytes(encoded(process))
        need(process["exit_code"] == 0 and not stderr and process["stdout_EOF"] and process["stderr_EOF"],
             "actual new CPython runs complete unchanged private custodian")
        source_after = {relative: identity(source / relative) for relative in source_rows}
        need(source_after == source_rows, "all original source byte entities remain unchanged")
        need(all(identity(Path(path)) == row for path, row in materialized.items()), "materialized sources unchanged")
        new_source_names = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
        need(new_source_names == set(source_rows), "complete source file population unchanged")
        after = {p.relative_to(output).as_posix(): identity(p)
                 for p in sorted(output.rglob("*")) if p.is_file()}
        need(after == actual_rows, "every actual new private file unchanged after custody")
        (evidence / "private-after.json").write_bytes(encoded(after))
        need(all(identity(repository / name) == row for name, row in source_pins.items()),
             "all fixed custodian inputs unchanged")
        status.update(status="PASS_FRESH_INDEPENDENT_PRIVATE_PREFIX_ONLY", copied_files=len(copied),
            private_files=len(after), copied_bytes=sum(v["bytes"] for v in copied.values()),
            source_files=len(source_rows), source_all_bytes_unchanged=True,
            restored_official_members=len(materialized), complete_official_members=12567,
            official_reconstruction=identity(evidence / "official-wheel-reconstruction.json"),
            private_all_bytes_modes_inodes_unchanged=True, all_new_inodes_independent=True,
            copy_manifest=identity(manifest), original_custody=identity(evidence / "custody.json"),
            source_inventory=identity(evidence / "source-input-inventory.json"),
            private_before=identity(before), private_after=identity(evidence / "private-after.json"),
            elapsed_seconds=time.monotonic()-start)
        save()
        print(json.dumps({key:status[key] for key in ("status", "output_prefix", "copied_files",
            "private_files", "copied_bytes", "torch_executed", "native_executed")}, sort_keys=True), flush=True)
    except BaseException as error:
        status.update(status="FAIL_FRESH_PRIVATE_PREFIX_PREPARATION", error=repr(error),
                      copied_files=len(copied), elapsed_seconds=time.monotonic()-start)
        save()
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source-prefix", "repository", "output", "evidence"):
        p.add_argument("--"+name, type=Path, required=True)
    run(p.parse_args())


if __name__ == "__main__":
    main()
