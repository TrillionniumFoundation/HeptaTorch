#!/usr/bin/env python3
"""Emit complete stopped logical/tracked composition SOURCE files with the unchanged bounded emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import stat
import sys
import types

FIXED_EMITTER = json.loads(r'''{"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/emit_source_outputs.py"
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
    assert I["schema"] == "heptatorch.public-logical-reductions.tracked-owner-source-fixture.v1"
    assert I["programs"]["emitter"] == FIXED_EMITTER
    own = I["programs"]["post_stop_emitter"]
    assert own["path"] == SELF_PATH and Path(__file__).absolute() == root / SELF_PATH
    assert identity(whole(root / SELF_PATH)) == {key: own[key] for key in ("blob_sha", "bytes", "sha256")}
    source = whole(root / FIXED_EMITTER["path"])
    assert identity(source) == {key: FIXED_EMITTER[key] for key in ("blob_sha", "bytes", "sha256")}
    module = types.ModuleType("predicate_extension_fixed_complete_file_emitter")
    module.__file__ = str(root / FIXED_EMITTER["path"])
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    assert module.LIMIT == 2 * 1024 * 1024 and module.PREFIX == "OWNED_LEAF"
    output = scope / "post-stop-evidence"
    output.mkdir(exist_ok=False)
    roles = [
        ("logical-tracked-report-json-boundary-controls", "controls/report-json-boundary-controls/report.json"),
        ("logical-tracked-source-gate", "controls/gate-summary.json"),
        ("logical-tracked-source-report", "controls/source-report.json"),
        ("logical-tracked-source-stdout", "source.stdout"),
        ("logical-tracked-source-stderr", "source.stderr"),
        ("logical-tracked-source-exit", "source-exit.json"),
        ("same-job-tracked-source-gate", "controls/tracked-owner-source/gate-summary.json"),
        ("same-job-complete-tracked-source-report", "controls/tracked-owner-source/source-report.json"),
        ("logical-tracked-original-emitter-controls", "controls/emitter-source-controls/report.json"),
    ]
    index = module.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    assert index["actual_console_bytes"] <= 2 * 1024 * 1024
    assert index["partial_JSON_payload_emitted"] is False
    module.save(output / "console-index.json",
                (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    assert whole(root / FIXED_EMITTER["path"]) == source
    assert whole(args.input) == raw


if __name__ == "__main__":
    main()
