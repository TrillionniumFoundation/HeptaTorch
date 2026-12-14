#!/usr/bin/env python3
"""Bind clone1888 with every original cold-build predicate and a full parent inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE_SHA256 = "8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2"
ORIGINAL = "tests/rankn_float_arithmetic_v1/check_build.py"
ORIGINAL_SHA256 = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"
BUILDER = "tools/current_runtime/linker_input32_v1/portable.py"
BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
LINKER_SHA256 = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
ADDED = (
    "rankn_clone_common_previous_command", "rankn_clone_common_command",
    "rankn_clone_common_emit_response", "rankn_clone_common_tensor",
    "rankn_clone_common_fill", "rankn_clone_common_store",
    "rankn_clone_common_available", "rankn_clone_common_layout",
    "rankn_clone_common_compare", "rankn_clone_common_permutation",
    "rankn_clone_common_reorder",
)


def reader(repo_root=ROOT):
    root = Path(repo_root).resolve(strict=True)
    path = root / ORIGINAL
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise AssertionError("complete original cold-build reader identity")
    original = types.ModuleType("clone1888_original_build_reader")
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
        original.need(value["schema"] == "heptatorch.rankn-clone-common.profile.v1"
                      and value["functions"] == 1888 and value["units"] == 35
                      and value["parent_functions"] == 1877 and value["added_functions"] == len(ADDED)
                      and value["complete_parent_inverse"] is True
                      and value["unchanged_parent_functions"] == 1876
                      and value["opcode"] == 185 and value["protocol_version"] == 1
                      and value["implementation_revision"] == 2
                      and value["bool_storage_normalization"] == "nonzero byte to 1; zero to 0"
                      and value["non_bool_storage_bits_preserved"] is True
                      and value["input_dtypes"] == {"0":"F32","1":"Bool","2":"I64","4":"F64","5":"F16","6":"BF16"}
                      and value["gradients_supported"] is False
                      and value["parent_native_acceptance_inherited"] is False
                      and value["unpublished_1667_candidate_recovered"] is False
                      and value["runtime_qualified"] is False
                      and value["full_pytorch_rewrite_complete"] is False,
                      "fixed complete clone1888 production profile")
        inputs.bind(HERE / "compose.py", value["composer_sha256"])
        for field in ("hia_sources", "support_sources"):
            for name, digest in value[field].items():
                inputs.bind(HERE / name, digest)
        inputs.bind(root / BUILDER, BUILDER_SHA256)
        inputs.bind(root / original.INSPECTOR, original.INSPECTOR_SHA256)
        return value

    original.profile = profile
    complete_original_bind = original._bind_build

    def bind_with_parent_inverse(report_path, binary):
        result, report, fixed, inputs = complete_original_bind(report_path, binary)
        runtime = inputs.bind(Path(report_path).absolute().parent / "runtime.hepta", fixed["source_sha256"])
        tail = b"".join(inputs.bind(HERE / "added" / (name + ".hepta")) for name in ADDED)
        before = inputs.bind(HERE / "before/command.hepta")
        after = inputs.bind(HERE / "after/command.hepta")
        original.need(runtime.endswith(tail), "complete ordered eleven-function successor tail")
        prefix = runtime[:-len(tail)]
        original.need(prefix.count(after) == 1, "one complete successor dispatcher")
        restored = prefix.replace(after, before, 1)
        original.need(original.sha(restored) == fixed["parent_source_sha256"]
                      and len(original.functions(restored)) == 1877,
                      "entire actual aggregate restores the fixed common1877 parent bytes")
        fallback = inputs.bind(HERE / "added/rankn_clone_common_previous_command.hepta")
        original.need(fallback == before.replace(b"fn command(", b"fn rankn_clone_common_previous_command(", 1),
                      "whole common dispatcher retained without changed protocol routes")
        result["complete_common1877_inverse"] = True
        result["parent_native_acceptance_inherited"] = False
        inputs.recheck()
        return result, report, fixed, inputs

    original._bind_build = bind_with_parent_inverse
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
