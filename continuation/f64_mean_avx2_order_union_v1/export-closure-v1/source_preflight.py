#!/usr/bin/env python3
"""Whole-file custody and actual compile of every pinned Python SOURCE input."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import types


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {name: pin[name] for name in ("blob_sha", "bytes", "sha256")}


def stable_read(root, relative, expected=None):
    pure = PurePosixPath(relative)
    need(type(relative) is str and relative and not pure.is_absolute() and
         str(pure) == relative and all(part not in ("", ".", "..") for part in pure.parts),
         "one canonical repository-relative input")
    path = root.joinpath(*pure.parts)
    current = root
    for part in pure.parts:
        current = current / part
        need(not current.is_symlink(), "no input symlink")
    need(path.resolve(strict=True) == path and root in path.parents, "input remains in repository")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular input inode")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "entire declared input size")
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole input and EOF")
        after = os.fstat(stream.fileno())
    final = path.stat(follow_symlinks=False)
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(tuple(getattr(before, k) for k in fields) == tuple(getattr(after, k) for k in fields) ==
         tuple(getattr(final, k) for k in fields), "input stable through complete read")
    if expected is not None:
        need(identity(raw) == wanted(expected), "whole three-field input identity: " + relative)
    return raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and root.is_dir() and not root.is_symlink(),
         "canonical repository root")
    manifest_raw = stable_read(root, args.manifest)
    need(hashlib.sha256(manifest_raw).hexdigest() == args.manifest_sha256, "fixed checkout manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.f64-mean-avx2-order-union.source-checkout-input.v1",
         "exact successor SOURCE checkout schema")
    entries = [manifest["program"]] + manifest["files"]
    need(len(entries) == len({pin["path"] for pin in entries}), "unique physical SOURCE paths")
    need(root / manifest["program"]["path"] == Path(__file__).absolute(),
         "this exact complete preflight program")
    checked, compiled = [], []
    for pin in entries:
        raw = stable_read(root, pin["path"], pin)
        checked.append(dict(path=pin["path"], **identity(raw)))
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(dict(path=pin["path"], **identity(raw)))
    need(len(checked) == manifest["physical_file_count_including_program"] and
         len(compiled) == manifest["complete_Python_compile_count_including_program"],
         "all declared whole inputs and Python bodies compiled")
    source_program = manifest["source_program"]
    source_input = manifest["source_input"]
    by_path = {pin["path"]: pin for pin in entries}
    need(by_path[source_program["path"]] == source_program and
         by_path[source_input["path"]] == source_input,
         "actual source checker and input are checked whole roles")
    gate_pin = manifest["gate_program"]
    build_fixture_pin = manifest["build_fixture"]
    need(by_path[gate_pin["path"]] == gate_pin and
         by_path[build_fixture_pin["path"]] == build_fixture_pin,
         "gate and complete fixture are whole checked source roles")
    gate_raw = stable_read(root, gate_pin["path"], gate_pin)
    gate = types.ModuleType("mean_order_actual_source_gate_input")
    gate.__file__ = str(root / gate_pin["path"])
    exec(compile(gate_raw, gate.__file__, "exec", dont_inherit=True, optimize=0), gate.__dict__)
    actual_fixture_pin = dict(build_fixture_pin, path=gate.PREFIX + "fixture-input.json")
    fixture_raw, fixture_fact = gate.fixed(root, actual_fixture_pin)
    need(actual_fixture_pin == build_fixture_pin,
         "the actual gate PREFIX opens the exact successor build fixture")
    fixture = gate.decode(fixture_raw)
    need(fixture["schema"] == "heptatorch.f64-mean-avx2-order-union.native-fixture-input.v1"
         and fixture["programs"]["gate"] == gate_pin
         and gate_pin["path"] == gate.PREFIX + "gate.py"
         and fixture["programs"]["build"]["path"] == gate.PREFIX + "build.py",
         "actual gate fixture, own executable and child phase targets")
    gate.fixed(root, gate_pin)
    gate.fixed(root, fixture["programs"]["build"])
    wrong = dict(actual_fixture_pin, sha256="0" * 64)
    try:
        gate.fixed(root, wrong)
    except AssertionError as error:
        rejected = str(error)
        need("whole source three identities" in rejected, "original gate digest guard rejected")
    else:
        raise ValueError("original gate accepted the wrong complete fixture digest")
    gate_input = dict(program=gate_pin, fixture=actual_fixture_pin,
                      child_program=fixture["programs"]["build"],
                      actual_original_functions=["fixed", "physical", "decode"],
                      correct_fixture_loaded=True, wrong_digest_refused=True,
                      refusal=rejected, gate_main_called=False,
                      boundary="main enters build supervision; SOURCE calls only original read-only input helpers")
    report = dict(schema="heptatorch.f64-mean-avx2-order-union.actual-source-preflight.v1",
                  status="PASS_ACTUAL_CPYTHON_COMPILE_AND_GATE_INPUT_ONLY",
                  manifest=dict(path=args.manifest, **identity(manifest_raw)),
                  source_program=source_program, source_input=source_input,
                  actual_gate_source_input_control=gate_input,
                  checked_file_count=len(checked), compiled_Python_count=len(compiled),
                  checked_files=checked, compiled_Python=compiled,
                  actual_CPython=True, HIA_compiler_executed=False,
                  native_executed=False, Torch_executed=False)
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists(),
         "fresh canonical preflight output")
    with output.open("xb") as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(dict(status=report["status"], checked_files=len(checked),
                          compiled_Python=len(compiled), native_executed=False,
                          Torch_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
