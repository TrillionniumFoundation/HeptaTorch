#!/usr/bin/env python3
"""One-time exact source transplant from the committed R54 archive and full edits.

This prepares ordinary production files. It never compiles or runs a native image.
"""
import argparse
import ast
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import types

ENTRY_PIN = {'bytes': 11424, 'sha256': '7bc1307f494267d7a8331b8d1cbfacb251fbd0da4311e769ba05827b8cd5e336'}
PLAN_PIN = {'bytes': 1953586, 'sha256': '7b0acde69b35860a6a9ed8c43f159c9fa75dace931344fa1859007227fdd08b2'}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def regular(path, maximum):
    need(all(not p.is_symlink() for p in (path, *path.parents)), "symlink input refused")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_size <= maximum, "bounded regular input required")
        raw = stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
    need(len(raw) <= maximum and version(before) == version(after) == version(path.lstat()),
         "input changed during complete read")
    return raw, version(after)


def packed(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def safe(root, name):
    p = PurePosixPath(name)
    need(p.parts and not p.is_absolute() and str(p) == name and ".." not in p.parts and "\\" not in name,
         "canonical relative member required")
    return root.joinpath(*p.parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--install-missing", action="store_true", help="create only absent fixed source members under runtime/current110")
    args = parser.parse_args(argv)
    repository = Path(os.path.abspath(args.repository))
    output = Path(os.path.abspath(args.output))
    staging = output.with_name(output.name + ".source-staging")
    need(not output.exists() and not staging.exists(), "fresh output and staging required")
    need(repository != output and output not in repository.parents, "output cannot replace repository")
    need(all(not p.is_symlink() for p in (output, staging, *output.parents)), "ordinary output path required")
    inputs = {}
    def consume(name, pin=None, maximum=None):
        path = safe(repository, name)
        raw, v = regular(path, pin["bytes"] if pin else maximum)
        if pin:
            need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}, "input identity differs: " + name)
        need(name not in inputs or inputs[name] == (raw, v), "duplicate changed input")
        inputs[name] = (raw, v)
        return raw
    entry_path = "tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io.py"
    entry_raw = consume(entry_path, ENTRY_PIN)
    E = types.ModuleType("_current110_source_owned_entry")
    E.__file__ = str(repository / entry_path)
    exec(compile(entry_raw, E.__file__, "exec"), E.__dict__)
    plan = E.parse(consume("runtime/current110_capacity_souget_physical_u8_bulk_io/SOURCE_TRANSPLANT.json", PLAN_PIN))
    need(plan["schema"] == "heptatorch.current110.source-transplant.v1", "exact transplant schema required")
    profile_raw = consume(plan["target_profile"]["path"], plan["target_profile"])
    need(identity(profile_raw) == E.EXPECTED_PROFILE, "entry and target profile differ")
    profile = E.parse(profile_raw)
    base_index = E.parse(consume(plan["base_index"]["path"], plan["base_index"]))
    need(base_index["files"] == plan["base_files"] and profile["files"] == plan["final_files"],
         "complete original and final populations differ")

    archive_pin = {k: plan["base_archive"][k] for k in ("bytes", "sha256")}
    encoded_bytes = 4 * ((archive_pin["bytes"] + 2) // 3) + 1
    names = ["runtime/current110_r54/SOURCE.tar.xz.base64.%03d" % i
             for i in range((encoded_bytes + 999999) // 1000000)]
    need(plan["base_archive_parts"] == names, "complete original archive parts required")
    parts = [consume(name, maximum=1000000) for name in names]
    need(all(len(raw) == min(1000000, encoded_bytes - i * 1000000) for i, raw in enumerate(parts)),
         "archive part lengths differ")
    encoded = b"".join(parts)
    need(encoded.endswith(b"\n"), "canonical archive envelope required")
    archive = base64.b64decode(encoded[:-1], validate=True)
    need(base64.b64encode(archive) + b"\n" == encoded and identity(archive) == archive_pin,
         "original complete archive identity differs")
    decoder = lzma.LZMADecompressor()
    tar_raw = decoder.decompress(archive, max_length=67108865)
    need(len(tar_raw) <= 67108864 and decoder.eof and not decoder.unused_data,
         "one complete bounded XZ stream required")
    original = {}
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode="r:") as source:
        for member in source:
            safe(output, member.name)
            need(member.isfile() and not member.sparse and member.name not in original
                 and member.name in plan["base_files"], "ordinary unique declared archive member required")
            pin = plan["base_files"][member.name]
            need(member.size == pin["bytes"], "archive member size differs")
            with source.extractfile(member) as stream:
                raw = stream.read(pin["bytes"] + 1)
            need(identity(raw) == pin, "complete original member differs: " + member.name)
            original[member.name] = raw
    need(set(original) == set(plan["base_files"]) and len(original) == 110, "complete original110 required")
    current = dict(original)
    operations = plan["operations"]
    for i, step in enumerate(operations):
        path, offset = step["path"], step["offset"]
        need(path in current and type(offset) is int and offset >= 0, "declared whole-file edit required")
        before = current[path]
        old, new = step["old_utf8"].encode(), step["new_utf8"].encode()
        need(identity(before) == step["before"] and before[offset:offset + len(old)] == old,
             "whole forward input or exact edit bytes differ: " + str(i))
        after = before[:offset] + new + before[offset + len(old):]
        need(identity(after) == step["after"], "complete forward output differs: " + str(i))
        need(after[:offset] + old + after[offset + len(new):] == before, "immediate whole inverse differs")
        current[path] = after
    need(set(current) == set(profile["files"]) and all(identity(raw) == profile["files"][name]
         for name, raw in current.items()), "complete final110 differs from b21a")
    changed = sorted(name for name in current if current[name] != original[name])
    need(len(changed) == plan["changed_files"] == 16 and len(current) - len(changed) == plan["unchanged_files"] == 94,
         "exact16 changed and94 unchanged members required")
    reverse = dict(current)
    for i, step in reversed(list(enumerate(operations))):
        path, offset = step["path"], step["offset"]
        raw = reverse[path]
        old, new = step["old_utf8"].encode(), step["new_utf8"].encode()
        need(identity(raw) == step["after"] and raw[offset:offset + len(new)] == new,
             "whole reverse input differs: " + str(i))
        raw = raw[:offset] + old + raw[offset + len(new):]
        need(identity(raw) == step["before"], "whole reverse output differs: " + str(i))
        reverse[path] = raw
    need(reverse == original, "complete110 whole inverse differs from original archive")
    payload = dict(current)
    payload["PROFILE.json"] = profile_raw
    for role in ("builder", "stack_inspector"):
        row = profile[role]
        payload[row["path"]] = consume("runtime/current110_capacity_souget_physical_u8_bulk_io/" + row["path"], row)
    ast_count = 0
    for name, raw in payload.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
            compile(raw, name, "exec")
            ast_count += 1
    for name, (before, v) in inputs.items():
        after, av = regular(safe(repository, name), len(before))
        need(after == before and av == v, "source input changed before publication: " + name)

    output.parent.mkdir(parents=True, exist_ok=True)
    staging.mkdir()
    for name, raw in sorted(payload.items()):
        target = safe(staging, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(regular(target, len(raw))[0] == raw, "complete written member readback differs")
    source_check = E.check(E.load(staging))
    need(source_check["status"] == "PASS_COMPLETE110_SOURCE_ONLY" and source_check["native_tools_executed"] is False,
         "original complete source check required")
    for name, (before, v) in inputs.items():
        after, av = regular(safe(repository, name), len(before))
        need(after == before and av == v, "source input changed after staging: " + name)
    for directory in [p for p in staging.rglob("*") if p.is_dir()] + [staging]:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    rename = libc.renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(staging), -100, os.fsencode(output), 1):
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(output))
    rows = []
    for name, raw in sorted(payload.items()):
        need(regular(safe(output, name), len(raw))[0] == raw, "published whole member differs")
        rows.append({"path": "runtime/current110_capacity_souget_physical_u8_bulk_io/" + name, **identity(raw),
                     "git_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                     "Git_created": False})

    installed = []
    canonical_check = None
    if args.install_missing:
        destination = repository / "runtime/current110_capacity_souget_physical_u8_bulk_io"
        need(destination.is_dir() and not destination.is_symlink(), "existing fixed profile directory required")
        for name, raw in current.items():
            target = safe(destination, name)
            need(all(not p.is_symlink() for p in (target, *target.parents)), "symlink destination refused")
            if target.exists():
                need(regular(target, len(raw))[0] == raw, "existing production source differs: " + name)
        # This optional checkout fill never replaces a pre-existing file. The
        # complete atomic package above is retained if a later filesystem error occurs.
        for name, raw in sorted(current.items()):
            target = safe(destination, name)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
                with os.fdopen(fd, "wb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                installed.append(name)
            need(regular(target, len(raw))[0] == raw, "installed production whole source differs")
        canonical_check = E.check(E.load(destination))
        comparable_check = dict(canonical_check)
        comparable_check["ignored_generated_bytecode_caches"] = source_check["ignored_generated_bytecode_caches"]
        need(comparable_check == source_check, "canonical and staged complete source checks differ")
    report = {"schema": "heptatorch.current110.source-transplant-actual.v1",
              "status": "PASS_COMPLETE110_PRODUCTION_SOURCE_MATERIALIZED_ONLY",
              "base_archive": archive_pin, "profile": E.EXPECTED_PROFILE,
              "whole_source_files": 110, "whole_source_bytes": sum(map(len, current.values())),
              "changed_source_files": changed, "unchanged_source_files": 94,
              "complete_forward_steps": len(operations), "complete_reverse_steps": len(operations),
              "complete_reverse_equals_original110": True, "python_AST_and_compile": ast_count,
              "original_complete_source_check": source_check,
              "files": rows, "inputs": {name: identity(raw) for name, (raw, _) in inputs.items()},
              "all_inputs_unchanged": True, "create_only_atomic_package_publication": True,
              "canonical_complete_source_check": canonical_check,
              "canonical_checkout_checked": bool(args.install_missing),
              "canonical_checkout_new_members": installed, "canonical_existing_files_overwritten": False,
              "native_tools_executed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    with (output / "SOURCE_TRANSPLANT_REPORT.json").open("xb") as stream:
        stream.write(packed(report))
        stream.flush()
        os.fsync(stream.fileno())
    for directory in (output, output.parent):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    print(json.dumps({"status": report["status"], "output": str(output), "source_files": 110,
                      "whole_forward_and_reverse_steps": len(operations),
                      "native_tools_executed": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error_type": type(error).__name__, "error": str(error)},
                         sort_keys=True), file=sys.stderr)
        raise SystemExit(1)
