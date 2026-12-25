#!/usr/bin/env python3
"""Direct API adapter for five fixed SOURCE CLI success outputs.

The five original programs, their bind/run/read implementations, all physical
REPORT files and independent report checks stay unchanged. Only the returned
success stdout object changes: report={fact,value} becomes report=fact.
All other fields are retained and encoded by the original bound encoder.

This module does not redirect stdout/stderr, run another main, catch failures,
truncate streams, modify reports, or authorize any build or numeric result.
The calling Q must admit this complete program in its fixed runtime union.
"""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

SPECS = [
    {
        "role": "source",
        "program": {
            "path": "continuation/main_f32_current86_source_union_v1/apply_source.py",
            "blob_sha": "07feb5757ad443c497bc509b30634f490b1c97ec",
            "bytes": 18853,
            "sha256": "605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa"
        },
        "input": {
            "path": "continuation/main_f32_current86_source_union_v1/input.json",
            "blob_sha": "3570f6e4a4577d31395a2f18e6134b565acba7cf",
            "bytes": 68745,
            "sha256": "d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"
        },
        "binding_slots": 4,
        "encoder_index": 1,
        "previous": [
            "recovery_output"
        ],
        "run_function": "run_source",
        "read_function": "read_source",
        "status": "PASS_COMPLETE_STOPPED_SOURCE_COMPOSITION_READBACK"
    },
    {
        "role": "client",
        "program": {
            "path": "continuation/main_f32_current86_client_union_v1/apply_client.py",
            "blob_sha": "fa708a57ff52e7897d77f76e3021e5c0c3068055",
            "bytes": 19404,
            "sha256": "7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"
        },
        "input": {
            "path": "continuation/main_f32_current86_client_union_v1/input.json",
            "blob_sha": "2f50cf40daf1f3c8bb488aee540c26561b4e5212",
            "bytes": 73022,
            "sha256": "af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf"
        },
        "binding_slots": 7,
        "encoder_index": 2,
        "previous": [
            "recovery_output",
            "source_output"
        ],
        "run_function": "run_client",
        "read_function": "read_client",
        "status": "PASS_COMPLETE_STOPPED_PUBLIC_SOURCE_READBACK"
    },
    {
        "role": "adamw",
        "program": {
            "path": "continuation/main_f32_current86_adamw_v1/apply_source.py",
            "blob_sha": "3cc772816e5d6bdc13f97868ebba5372498ad0d0",
            "bytes": 27015,
            "sha256": "83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"
        },
        "input": {
            "path": "continuation/main_f32_current86_adamw_v1/input.json",
            "blob_sha": "dd845b5c9781571f0ccb07d673c034a4bab5f561",
            "bytes": 90232,
            "sha256": "557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af"
        },
        "binding_slots": 6,
        "encoder_index": 2,
        "previous": [
            "recovery_output",
            "source_output",
            "client_output"
        ],
        "run_function": "run_source",
        "read_function": "read_source",
        "status": "PASS_COMPLETE_STOPPED_ADAMW_PUBLIC_SOURCE_READBACK"
    },
    {
        "role": "fourteen",
        "program": {
            "path": "continuation/main_f32_current86_fourteen_forward_v1/apply_source.py",
            "blob_sha": "29bc75d0b02361b19c1da62e22ecd16caa1441f4",
            "bytes": 25726,
            "sha256": "892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"
        },
        "input": {
            "path": "continuation/main_f32_current86_fourteen_forward_v1/input.json",
            "blob_sha": "948708d4aa556cb277717aa5f7e1b1067186a310",
            "bytes": 127531,
            "sha256": "e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c"
        },
        "binding_slots": 6,
        "encoder_index": 2,
        "previous": [
            "recovery_output",
            "source_output",
            "client_output",
            "adamw_output"
        ],
        "run_function": "run_source",
        "read_function": "read_source",
        "status": "PASS_COMPLETE_STOPPED_FOURTEEN_FORWARD_PUBLIC_SOURCE_READBACK"
    },
    {
        "role": "conv",
        "program": {
            "path": "continuation/main_f32_current86_conv_pair_v1/apply_source.py",
            "blob_sha": "9dea68c5feca74221d97c73ff7fb2b1a7965de8f",
            "bytes": 33106,
            "sha256": "5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"
        },
        "input": {
            "path": "continuation/main_f32_current86_conv_pair_v1/input.json",
            "blob_sha": "94dcf6ee8bb0e09692a4560fb4c069ad2f94d410",
            "bytes": 140447,
            "sha256": "0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"
        },
        "binding_slots": 6,
        "encoder_index": 2,
        "previous": [
            "recovery_output",
            "source_output",
            "client_output",
            "adamw_output",
            "fourteen_output"
        ],
        "run_function": "run_source",
        "read_function": "read_source",
        "status": "PASS_COMPLETE_STOPPED_CONV_PAIR_PUBLIC_SOURCE_READBACK"
    }
]

PREVIOUS_FIELDS = ("recovery_output", "source_output", "client_output",
                   "adamw_output", "fourteen_output")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read_original(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular fixed original program")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read(pin["bytes"] + 1)
        after = os.fstat(stream.fileno())
    current = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, key) == getattr(after, key) == getattr(current, key)
                    for key in fields),
            "complete stable regular original program")
    require(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "complete original program Git/size/SHA256")
    return raw


def select_original(args):
    repository = Path(args.repository).resolve(strict=True)
    program = Path(args.original_program)
    require(program.is_absolute(), "Q supplies an absolute original program path")
    matches = [spec for spec in SPECS
               if program == repository / spec["program"]["path"]]
    require(len(matches) == 1, "exactly one of the five fixed original programs")
    spec = matches[0]
    require(Path(args.input).resolve(strict=True) == repository / spec["input"]["path"]
            and args.input_sha256 == spec["input"]["sha256"],
            "original fixed input path and complete input SHA")
    for name in PREVIOUS_FIELDS:
        require((getattr(args, name) is not None) == (name in spec["previous"]),
                "exact original predecessor option: " + name)
    return spec, program


def load_original(path, raw, role):
    original = types.ModuleType("fixed_source_stdout_" + role)
    original.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0),
         original.__dict__)
    return original


def invoke_original(original, spec, args):
    # Keep the original CLI bind arguments, predecessor resolution and order.
    bound = original.bind(args.repository, args.input, args.input_sha256)
    require(type(bound) is tuple and len(bound) == spec["binding_slots"],
            "complete original bind tuple")
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in spec["previous"]]
    output = Path(args.output).resolve()
    require(args.mode in ("run", "read"), "original run/read mode")
    action = getattr(original, spec[args.mode + "_function"])
    result = action(*bound, *previous, output)
    return bound[spec["encoder_index"]], result


def success_summary(result, expected_status):
    require(type(result) is dict and result.get("status") == expected_status,
            "exact original successful readback status")
    report = result.get("report")
    require(type(report) is dict and set(report) == {"fact", "value"}
            and type(report["fact"]) is dict and type(report["value"]) is dict,
            "complete original report fact/value result")
    summary = dict(result)
    summary["report"] = report["fact"]
    return summary


def write_success(encoder, result, expected_status):
    # No output is captured or suppressed. Original noise precedes this write.
    # A failed API call, shape check, encoder or stdout write raises normally.
    sys.stdout.buffer.write(encoder.encode(success_summary(result, expected_status)))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("original_program")
    for name in ("repository", "input", "input-sha256", "recovery-output", "output"):
        parser.add_argument("--" + name, required=True)
    for name in ("source-output", "client-output", "adamw-output", "fourteen-output"):
        parser.add_argument("--" + name)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    spec, path = select_original(args)
    raw = read_original(path, spec["program"])
    original = load_original(path, raw, spec["role"])
    encoder, result = invoke_original(original, spec, args)
    write_success(encoder, result, spec["status"])


if __name__ == "__main__":
    main()
