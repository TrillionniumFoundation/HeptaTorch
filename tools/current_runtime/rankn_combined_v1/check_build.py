#!/usr/bin/env python3
"""Bind complete combined cold builds using the original immutable byte reader.

Only the fixed production profile, builder identity and linker input capacity are
adapted. The original build/source/object/stream/stack predicates execute intact.
A retained copy does not count as a second cold compilation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE_SHA256 = "31b4678097a2be2c47095c3ad481022ac37e91486017203c9011dd7517538152"
ORIGINAL = "tests/rankn_float_arithmetic_v1/check_build.py"
ORIGINAL_SHA256 = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"
BUILDER = "tools/current_runtime/linker_input32_v1/portable.py"
BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
LINKER_SHA256 = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"


def reader(repo_root=ROOT):
    root = Path(repo_root).resolve(strict=True)
    path = root / ORIGINAL
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise AssertionError("complete original cold-build reader identity")
    original = types.ModuleType("unified_original_build_reader")
    original.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), original.__dict__)
    original.ROOT = root
    original.PRODUCTION = HERE
    original.PROFILE_SHA256 = PROFILE_SHA256
    original.BUILDER = BUILDER
    original.BUILDER_SHA256 = BUILDER_SHA256
    original.TOOLS = dict(original.TOOLS, linker=("stack-linker-session", LINKER_SHA256))
    original.LIMITS = dict(original.LIMITS, link_bytes=33554432)

    def profile(inputs):
        inputs.bind(path, ORIGINAL_SHA256)
        value = original.document(inputs.bind(HERE / "profile.json", PROFILE_SHA256))
        original.need(value["schema"] == "heptatorch.rankn-combined.profile.v1"
                      and value["functions"] == 1877 and value["units"] == 34
                      and value["complete_parent_inverse"] is True
                      and value["complete_secondary_parent_inverse"] is True
                      and value["complete_base_inverse"] is True
                      and value["runtime_qualified"] is False
                      and value["full_pytorch_rewrite_complete"] is False,
                      "fixed complete combined production profile")
        inputs.bind(HERE / "compose.py", value["composer_sha256"])
        for name, digest in value["hia_sources"].items():
            inputs.bind(HERE / name, digest)
        inputs.bind(root / BUILDER, BUILDER_SHA256)
        inputs.bind(root / original.INSPECTOR, original.INSPECTOR_SHA256)
        return value

    original.profile = profile
    return original


def bind_build(report_path, binary, repo_root=ROOT):
    return reader(repo_root).bind_build(report_path, binary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--first", type=Path)
    parser.add_argument("--second", type=Path)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    original = reader(args.repo_root)
    if args.first is not None or args.second is not None:
        original.need(args.first is not None and args.second is not None
                      and args.build_report is None and args.binary is None,
                      "two original cold builds, or one retained build")
        result = original.check_cold_pair(args.first, args.second)
    else:
        original.need(args.build_report is not None and args.binary is not None,
                      "complete retained build and actual native image required")
        result = original.bind_build(args.build_report, args.binary)
        result["status"] = "PASS_COMPLETE_RETAINED_BUILD_BYTES"
    result["original_reader_sha256"] = ORIGINAL_SHA256
    result["original_build_predicates_reused"] = True
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "status", "original_reader_sha256", "original_build_predicates_reused")}, sort_keys=True))


if __name__ == "__main__":
    main()

