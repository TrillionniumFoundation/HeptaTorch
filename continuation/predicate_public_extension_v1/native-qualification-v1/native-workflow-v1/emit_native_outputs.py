#!/usr/bin/env python3
"""Emit complete five-predicate SOURCE/native/joint files with the unchanged bounded emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import stat
import sys
import types

FIXED_EMITTER = json.loads(r'''{"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}''')
SELF_PATH = "continuation/predicate_public_extension_v1/native-qualification-v1/native-workflow-v1/emit_native_outputs.py"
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
    assert I["schema"] == "heptatorch.public4019-unified-native.checkout-input.v1"
    registry = {pin["path"]: pin for pin in I["files"]}
    assert len(registry) == len(I["files"])
    assert registry[FIXED_EMITTER["path"]] == FIXED_EMITTER
    own = registry[SELF_PATH]
    assert own["path"] == SELF_PATH and Path(__file__).absolute() == root / SELF_PATH
    assert identity(whole(root / SELF_PATH)) == {key: own[key] for key in ("blob_sha", "bytes", "sha256")}
    source = whole(root / FIXED_EMITTER["path"])
    assert identity(source) == {key: FIXED_EMITTER[key] for key in ("blob_sha", "bytes", "sha256")}
    module = types.ModuleType("predicate_fixed_complete_file_emitter")
    module.__file__ = str(root / FIXED_EMITTER["path"])
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    assert module.LIMIT == 2 * 1024 * 1024 and module.PREFIX == "OWNED_LEAF"
    output = scope / "post-stop-evidence"
    output.mkdir(exist_ok=False)
    roles = [
        ("five-complete-joint-gate", "five-operation-joint/gate.json"),
        ("five-joint-stderr", "five-joint.stderr"),
        ("five-joint-exit", "five-joint-exit.json"),
        ("candidate-build-stderr", "candidate-build.stderr"),
        ("owner-source-stderr", "owner-source.stderr"),
        ("complete-checkout-stderr", "complete-checkout.stderr"),
        ("candidate-source-stderr", "candidate-source.stderr"),
        ("admission-source-stderr", "admission-source.stderr"),
        ("admission-source-exit", "admission-source-exit.json"),
        ("owner-source-exit", "owner-source-exit.json"),
        ("complete-checkout-report", "complete-checkout-readback.json"),
        ("complete-build-report", "native/build/result.json"),
        ("current-owner-source-report", "owner-source/source-report.json"),
        ("current-admission-source-report", "admission-source/source-report.json"),
        ("five-complete-joint-report", "five-operation-joint/report.json"),
        ("candidate-build-stdout", "candidate-build.stdout"),
        ("owner-source-stdout", "owner-source.stdout"),
        ("candidate-source-stdout", "candidate-source.stdout"),
        ("admission-source-stdout", "admission-source.stdout"),
        ("five-joint-stdout", "five-joint.stdout"),
    ]
    for operation in ("isnan", "isinf", "isposinf", "isneginf", "signbit"):
        local = [
            ("joint-gate", "joint/gate.json"),
            ("preflight-gate", "native-preflight/gate.json"),
            ("joint-stderr", "joint.stderr"),
            ("preflight-stderr", "native-preflight.stderr"),
            ("outer-launch-stderr", "outer-launch.stderr"),
            ("outer-launch-stdout", "outer-launch.stdout"),
            ("outer-top-level-error", "outer/outer-top-level-error.json"),
            ("native-exit", "native-exit.json"),
            ("joint-exit", "joint-exit.json"),
            ("preflight-exit", "native-preflight-exit.json"),
            ("admission-gate", "source-preflight/admission-gate.json"),
            ("finite-source-gate", "source-preflight/source-gate.json"),
            ("finite-source-stderr", "source.stderr"),
            ("finite-source-exit", "source-exit.json"),
            ("outer-receipt", "outer/outer-receipt.json"),
            ("outer-execution", "outer/execution-receipt.json"),
            ("outer-phase", "outer/phase-progress.json"),
            ("outer-seal", "outer/complete-stream-seal.json"),
            ("outer-stdout", "outer/collector.stdout"),
            ("outer-stderr", "outer/collector.stderr"),
            ("comparison-native-a-reference", "qualification/comparison-native-a-reference.json"),
            ("comparison-native-b-reference", "qualification/comparison-native-b-reference.json"),
            ("comparison-native-cold-consistency", "qualification/comparison-native-cold-consistency.json"),
            ("complete-joint-report", "joint/report.json"),
            ("preflight-report", "native-preflight/source-report.json"),
            ("finite-source-report", "source-preflight/source-report.json"),
            ("collection", "qualification/collection-report.json"),
            ("preflight-stdout", "native-preflight.stdout"),
            ("joint-stdout", "joint.stdout"),
            ("finite-source-stdout", "source.stdout"),
        ]
        for name in ("torch", "native-a", "native-b"):
            local.extend([
                (name+"-process", "qualification/process-result-"+name+".json"),
                (name+"-runner", "qualification/processes/"+name+"/runner.json"),
                (name+"-stdout", "qualification/processes/"+name+"/runner.stdout"),
                (name+"-stderr", "qualification/processes/"+name+"/runner.stderr"),
                (name+"-child", "qualification/children/"+name+"/child-report.json"),
                (name+"-suite", "qualification/children/"+name+"/suite-report.json"),
            ])
        roles.extend((operation+"-"+name, operation+"/"+relative) for name,relative in local)
    assert len(roles) == 260 and len({role for role,path in roles}) == len({path for role,path in roles}) == 260
    index = module.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    assert index["actual_console_bytes"] <= 2 * 1024 * 1024
    assert index["partial_JSON_payload_emitted"] is False
    module.save(output / "console-index.json",
                (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    assert whole(root / FIXED_EMITTER["path"]) == source
    assert whole(args.input) == raw


if __name__ == "__main__":
    main()
