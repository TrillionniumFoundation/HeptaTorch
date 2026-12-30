#!/usr/bin/env python3
"""Prepare the exact inspection-client v2 source from a restored R54 candidate."""
import argparse
import ast
import ctypes
import hashlib
import json
import os
from pathlib import Path
import sys
import types

INDEX_PIN = {"bytes": 20161, "sha256": "9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b"}
LOADER_PIN = {"bytes": 13138, "sha256": "d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"}
PATCH_PIN = {"bytes": 418678, "sha256": "fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"}
CANDIDATE_PIN = {"bytes": 199341, "sha256": "71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"}
CHANGED_MEMBER = "client14/heptatorch/_tensor.py"
PATCH_MEMBER = "r54_c8fd_graph_inspection_client_v2/prepared/WHOLE_TENSOR_INVERSE.v2.json"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def patch_client(original, patch):
    require(original == patch["original_utf8"].encode()
            and identity(original) == patch["original"], "complete original client differs")
    value = original
    positions = []
    steps = patch["ordered_whole_source_steps"]
    require(len(steps) == 4, "the exact four client edits are required")
    for step in steps:
        before, after = step["before"].encode(), step["after"].encode()
        require(before and value.count(before) == 1 and identity(value) == step["input"],
                "unique complete client edit input required")
        at = value.index(before)
        positions.append(at)
        value = value[:at] + after + value[at + len(before):]
        require(identity(value) == step["output"], "complete client edit output differs")
    candidate = value
    require(candidate == patch["candidate_utf8"].encode()
            and identity(candidate) == patch["candidate"] == CANDIDATE_PIN,
            "exact v2 client endpoint required")
    for step, at in reversed(list(zip(steps, positions))):
        before, after = step["before"].encode(), step["after"].encode()
        require(value[at:at + len(after)] == after, "complete reverse span differs")
        value = value[:at] + before + value[at + len(after):]
        require(identity(value) == step["input"], "complete reverse client identity differs")
    require(value == original, "entire original client must be recovered")
    return candidate

def inventory(root, expected, loader):
    root = loader.clean(root)
    require(root.is_dir(), "source directory required")
    found = set()
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlinked source member refused")
        if path.is_file():
            found.add(path.relative_to(root).as_posix())
        else:
            require(path.is_dir(), "special source entry refused")
    require(found == set(expected), "closed complete source membership differs")

def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def write_new(root, name, raw, loader):
    path = loader.clean(root / name)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fchmod(stream.fileno(), 0o400)
        os.fsync(stream.fileno())
    require(loader.read_regular(path) == raw and path.stat().st_nlink == 1,
            "complete new file readback differs")
    sync_directory(path.parent)

def publish(staging, target):
    libc = ctypes.CDLL(None, use_errno=True)
    rename = libc.renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    require(rename(-100, os.fsencode(staging), -100, os.fsencode(target), 1) == 0,
            "atomic no-replace publication failed; staging retained")
    sync_directory(target.parent)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base", type=Path, required=True,
                        help="the candidate directory produced by make r54-source")
    parser.add_argument("--output", type=Path, required=True,
                        help="a fresh output directory; source preparation only")
    args = parser.parse_args(argv)
    staging = None
    try:
        require(sys.version_info >= (3, 12) and not sys.flags.optimize,
                "Python 3.12 or newer with assertions enabled is required")
        require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                "run this entry with python3 -I -S -B")
        repository = Path(__file__).resolve().parents[2]
        loader_path = Path(__file__).with_name("r50.py").absolute()
        require(not any(p.is_symlink() for p in (loader_path, *loader_path.parents)),
                "ordinary original loader required")
        loader_raw = loader_path.read_bytes()
        require(identity(loader_raw) == LOADER_PIN, "original loader identity differs")
        loader = types.ModuleType("_inspection_v2_original_loader")
        loader.__file__ = str(loader_path)
        exec(compile(loader_raw, str(loader_path), "exec"), loader.__dict__)
        index_path = repository / "runtime/current110_r54/SOURCE_INDEX.json"
        patch_path = repository / "tools/current_runtime" / PATCH_MEMBER
        index_raw, patch_raw = loader.read_regular(index_path), loader.read_regular(patch_path)
        require(identity(index_raw) == INDEX_PIN and identity(patch_raw) == PATCH_PIN,
                "fixed source index or complete patch identity differs")
        index, patch = loader.parse(index_raw), loader.parse(patch_raw)
        original_pins = index["files"]
        require(len(original_pins) == 110, "complete110 source index required")
        base, target = loader.clean(args.base), loader.clean(args.output)
        staging = loader.clean(target.with_name(target.name + ".staging"))
        for path in (target, staging):
            require(path != base and base not in path.parents and path not in base.parents,
                    "output and staging must be outside the base source tree")
            require(not os.path.lexists(path), "output and staging must be fresh")
        require(target.parent.is_dir() and target.parent == staging.parent,
                "existing ordinary output parent required")
        inventory(base, original_pins, loader)
        originals = {}
        for name, pin in sorted(original_pins.items()):
            loader.relative_name(name)
            raw = loader.read_regular(base / name)
            require(identity(raw) == pin, "original source member differs: " + name)
            originals[name] = raw
        payloads = dict(originals)
        payloads[CHANGED_MEMBER] = patch_client(originals[CHANGED_MEMBER], patch)
        changed = [name for name in payloads if payloads[name] != originals[name]]
        require(changed == [CHANGED_MEMBER], "exactly one changed source member required")
        syntax = []
        for name, raw in sorted(payloads.items()):
            if name.endswith(".py"):
                ast.parse(raw, filename=name)
                compile(raw, name, "exec")
                syntax.append(name)
        require(len(syntax) == 43 and sum(map(len, payloads.values())) == 32996973,
                "complete candidate byte and Python populations differ")
        after_pins = {name: identity(raw) for name, raw in sorted(payloads.items())}
        relation = {
            "schema": "heptatorch.r54.inspection-v2.portable-source-relation.v1",
            "original_index": identity(index_raw), "whole_client_inverse": identity(patch_raw),
            "members": [{"name": name, "before": original_pins[name], "after": after_pins[name],
                         "byte_equal": originals[name] == payloads[name]}
                        for name in sorted(payloads)],
            "source_members": 110, "unchanged_members": 109, "changed_members": changed,
            "complete_forward_and_reverse_client_bytes": True,
        }
        prepared = {
            "schema": "heptatorch.r54.inspection-v2.prepared-source-index.v1",
            "files": after_pins, "source_members": 110, "source_bytes": 32996973,
            "parent_index": identity(index_raw), "patch": identity(patch_raw),
            "full_SOURCE_admission": None, "cold_native": None,
            "original32": None, "original3043": None,
        }
        report = {
            "schema": "heptatorch.r54.inspection-v2.portable-source-report.v1",
            "status": "PREPARED_ONLY_UNQUALIFIED", "base": str(base), "output": str(target),
            "source_members": 110, "source_bytes": 32996973, "unchanged_members": 109,
            "changed_members": changed, "python_syntax_members": len(syntax),
            "original_loader": identity(loader_raw), "original_index": identity(index_raw),
            "whole_client_inverse": identity(patch_raw), "candidate_client": CANDIDATE_PIN,
            "all110_originals_whole_read_before_and_after": True,
            "all110_outputs_whole_read_before_publication": True,
            "atomic_publication": "renameat2 RENAME_NOREPLACE",
            "native_processes": 0, "full_SOURCE_admission": None, "cold_native": None,
            "original32": None, "original3043": None, "full_pytorch_rewrite_complete": False,
        }
        files = {"candidate/" + name: raw for name, raw in payloads.items()}
        files.update({"PREPARED_SOURCE_INDEX.json": encoded(prepared),
                      "SOURCE_RELATION.json": encoded(relation), "REPORT.json": encoded(report)})
        staging.mkdir(mode=0o700)
        sync_directory(staging.parent)
        for name, raw in sorted(files.items()):
            write_new(staging, name, raw, loader)
        inventory(base, original_pins, loader)
        require(all(loader.read_regular(base / name) == raw for name, raw in originals.items()),
                "original source changed during preparation")
        require(loader.read_regular(index_path) == index_raw
                and loader.read_regular(patch_path) == patch_raw
                and loader.read_regular(loader_path) == loader_raw,
                "original fixed preparation inputs changed")
        inventory(staging, files, loader)
        for name, raw in files.items():
            require(loader.read_regular(staging / name) == raw, "whole staged output differs")
        for directory in sorted((p for p in staging.rglob("*") if p.is_dir()),
                                key=lambda p: len(p.parts), reverse=True):
            sync_directory(directory)
        sync_directory(staging)
        publish(staging, target)
        print(json.dumps({"status": report["status"], "source_members": 110,
                          "unchanged_members": 109, "changed_members": changed,
                          "output": str(target), "report": identity(files["REPORT.json"])},
                         sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error),
                          "staging_retained": bool(staging is not None and staging.is_dir())},
                         sort_keys=True), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
