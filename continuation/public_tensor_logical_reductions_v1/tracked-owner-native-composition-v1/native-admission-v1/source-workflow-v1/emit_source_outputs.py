#!/usr/bin/env python3
"""Emit complete stopped canonical admission SOURCE with one unchanged bounded emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import stat
import sys
import types

FIXED_EMITTER = json.loads(r'''{"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/source-workflow-v1/emit_source_outputs.py"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path = Path(path).absolute()
    assert path.resolve(strict=True) == path and not path.is_symlink()
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= 1024 * 1024
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        assert all(getattr(opened, key) == getattr(before, key) for key in FIELDS)
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    assert len(raw) == before.st_size
    assert all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS)
    return raw


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--scope", type=Path, required=True)
    args = parser.parse_args()
    root, scope = args.repository.absolute(), args.scope.absolute()
    assert root.resolve(strict=True) == root and Path.cwd().resolve() == root
    assert scope.resolve(strict=True) == scope and not scope.is_symlink()
    raw = whole(args.input)
    assert identity(raw)["sha256"] == args.input_sha256
    I = json.loads(raw)
    assert I["schema"] == "heptatorch.public-logical.canonical-admission-source-workflow-input.v1"
    registry = {pin["path"]: pin for pin in I["files"]}
    assert len(registry) == len(I["files"])
    assert registry[FIXED_EMITTER["path"]] == FIXED_EMITTER
    own = registry[SELF_PATH]
    assert own["path"] == SELF_PATH and Path(__file__).absolute() == root / SELF_PATH
    assert identity(whole(root / SELF_PATH)) == {key: own[key] for key in ("blob_sha", "bytes", "sha256")}
    source = whole(root / FIXED_EMITTER["path"])
    assert identity(source) == {key: FIXED_EMITTER[key] for key in ("blob_sha", "bytes", "sha256")}
    module = types.ModuleType("isfinite_fixed_complete_file_emitter")
    module.__file__ = str(root / FIXED_EMITTER["path"])
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    assert module.LIMIT == 2 * 1024 * 1024 and module.PREFIX == "OWNED_LEAF"
    output = scope / "post-stop-evidence"
    output.mkdir(exist_ok=False)
    roles = [
        ("logical-canonical-source-report", "source-report.json"),
        ("logical-canonical-source-original-gate", "gate-summary.json"),
        ("logical-canonical-source-consumer-protocol", "source-consumer-protocol-report.json"),
        ("logical-canonical-source-tracked-report", "tracked-owner-source/source-report.json"),
        ("logical-canonical-source-tracked-summary", "tracked-owner-source/gate-summary.json"),
        ("logical-canonical-source-json-boundary", "report-json-boundary-controls/report.json"),
        ("logical-canonical-source-emitter-controls", "emitter-source-controls/report.json"),
        ("logical-canonical-source-postgate", "source-gate.json"),
        ("logical-canonical-source-stdout", "source.stdout"),
        ("logical-canonical-source-stderr", "source.stderr"),
        ("logical-canonical-source-exit", "source-exit.json"),
        ("logical-canonical-source-gate-stdout", "gate.stdout"),
        ("logical-canonical-source-gate-stderr", "gate.stderr"),
        ("logical-canonical-source-gate-exit", "gate-exit.json"),
        ("logical-canonical-source-tracked-main-graph", "tracked-owner-source/main-graph.json"),
        ("logical-canonical-source-tracked-probe-graph", "tracked-owner-source/probe-graph.json"),
        ("logical-canonical-source-tracked-owner-probe-inverse", "tracked-owner-source/owner-probe-inverse.json"),
        ("logical-canonical-source-tracked-original-probe-inverse", "tracked-owner-source/original-probe-inverse.json"),
        ("logical-canonical-source-tracked-structure-SSA", "tracked-owner-source/structure-SSA.json"),
        ("logical-canonical-source-tracked-typed-calls", "tracked-owner-source/typed-calls.json"),
        ("logical-current-finite-source-report", "finite-preflight/source-report.json"),
        ("logical-current-finite-source-gate", "finite-preflight/source-gate.json"),
        ("logical-current-finite-original55-report", "finite-preflight/original-f58/source-report.json"),
        ("logical-current-finite-original55-gate", "finite-preflight/original-f58/source-gate.json"),
        ("logical-current-finite-original-emitter-controls", "finite-preflight/original-f58/emitter-source-controls/report.json"),
        ("logical-current-finite-source-stdout", "finite-preflight.stdout"),
        ("logical-current-finite-source-stderr", "finite-preflight.stderr"),
        ("logical-current-finite-source-exit", "finite-source-exit.json"),
        ("logical-current-finite-postgate", "finite-source-postgate.json"),
        ("logical-current-finite-gate-stdout", "finite-gate.stdout"),
        ("logical-current-finite-gate-stderr", "finite-gate.stderr"),
        ("logical-current-finite-gate-exit", "finite-gate-exit.json"),
    ]
    assert I["complete_stopped_console_roles"] == [dict(role=name, path=path) for name, path in roles]
    assert len({name for name,path in roles}) == len(roles)
    index = module.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    assert index["actual_console_bytes"] <= 2 * 1024 * 1024
    assert index["partial_JSON_payload_emitted"] is False
    module.save(output / "console-index.json",
                (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    assert whole(root / FIXED_EMITTER["path"]) == source
    assert whole(args.input) == raw


if __name__ == "__main__":
    main()
