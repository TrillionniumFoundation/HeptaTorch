#!/usr/bin/env python3
"""Require all five fixed native extension suites to bind the same complete image."""
import argparse
import hashlib
import json
from pathlib import Path


def read(path):
    raw = path.read_bytes()
    return json.loads(raw), {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "rounding", "join", "arg-reduce", "to-copy", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--legacy-f64", type=Path,
                   help="required when the build includes the legacy F64 repair")
    a = p.parse_args()
    build, build_id = read(a.build)
    rounding, rounding_id = read(a.rounding)
    join, join_id = read(a.join)
    arg, arg_id = read(a.arg_reduce)
    copy, copy_id = read(a.to_copy)
    if build.get("status") != "PASS_NATIVE_BUILD_ONLY" or not build.get("native_application_built"):
        raise ValueError("successful combined native build required")
    if rounding.get("status") != "PASS_NATIVE_ACTUAL_TORCH_ROUNDING":
        raise ValueError("complete rounding differential must pass")
    if join.get("status") != "PASS_NATIVE_JOIN_PROMOTION":
        raise ValueError("complete join promotion differential must pass")
    if (build.get("schema") != "heptatorch.rankn-extensions.build.v2"
            or build.get("functions") != 2455
            or build.get("requested_features") != ["rounding", "join_promotion", "legacy_f64_rounding",
                "readonly_validation", "arg_reduce", "to_copy"]):
        raise ValueError("complete fixed cumulative2455 feature profile required")
    if (arg.get("status") != "PASS_NATIVE_ACTUAL_TORCH_ARG_REDUCE"
            or not arg.get("actual_torch_comparison")
            or (arg.get("cases"), arg.get("calls"), arg.get("success_calls"), arg.get("error_calls"),
                arg.get("compared_indices")) != (766, 7242, 6906, 336, 17568)
            or (arg.get("retained_views"), arg.get("requires_grad_inputs"), arg.get("protocol_refusals"),
                arg.get("allocation_refusals"), arg.get("smaller_recovery_calls")) != (15, 3, 21, 2, 8)):
        raise ValueError("complete fixed argmin/argmax differential and controls required")
    if (copy.get("status") != "PASS_NATIVE_TO_COPY"
            or (copy.get("cases"), copy.get("errors"), copy.get("copied_elements"),
                copy.get("all_ordered_dtype_pairs"), copy.get("exhaustive_16bit_cases"))
                != (1738, 0, 1614518, 36, 24)
            or (copy.get("controls"), copy.get("lifetime_cases"), copy.get("actual_allocation_failures"),
                copy.get("recovery_cases")) != (54, 6, 6, 6)
            or copy.get("memory_formats") != ["preserve", "contiguous"]
            or copy.get("reference_sha256") != "ca60f310ce3001cc4728f609db466f0e3e63283ad28a4571d70db35f8f70ebd3"):
        raise ValueError("complete fixed actual six-dtype copying differential and controls required")
    source = build["source"]["sha256"]
    native = build["native"]["sha256"]
    suites = [("rounding", rounding), ("join", join), ("arg_reduce", arg), ("to_copy", copy)]
    legacy_id = None
    if bool(build.get("legacy_f64_rounding")) != bool(a.legacy_f64):
        raise ValueError("legacy F64 differential must match the selected build stages")
    if a.legacy_f64:
        legacy, legacy_id = read(a.legacy_f64)
        if (legacy.get("status") != "PASS_NATIVE_ACTUAL_TORCH_LEGACY_F64"
                or not legacy.get("actual_torch_comparison")
                or (legacy.get("cases"), legacy.get("calls"), legacy.get("compared_elements"))
                != (92, 368, 68960)
                or (legacy.get("protocol_refusals"), legacy.get("stale_input_rollbacks")) != (12, 92)
                or legacy["build"].get("legacy_f64_nan_repair") is not True):
            raise ValueError("complete legacy F64 differential must pass")
        suites.append(("legacy_f64", legacy))
    for name, result in suites:
        if result["build"]["source_sha256"] != source or result["build"]["native_sha256"] != native:
            raise ValueError(name + " was executed on a different source or executable")
        if not result.get("native_executed") or not result["build"].get("cold_build"):
            raise ValueError(name + " requires actual execution of a fresh native build")
    if (rounding.get("cases"), rounding.get("retained_views"), rounding.get("unary_calls")) != (322, 12, 2004):
        raise ValueError("complete fixed rounding population required")
    if (join.get("cases"), join.get("successes"), join.get("errors")) != (658, 591, 67):
        raise ValueError("complete fixed join population required")
    if (rounding.get("protocol_refusals"), rounding.get("allocation_refusals")) != (78, 6):
        raise ValueError("complete rounding refusal controls required")
    if (join.get("controls"), join.get("lifetime_cases"), join.get("actual_allocation_failures")) != (37, 6, 6):
        raise ValueError("complete join refusal and lifetime controls required")
    for relative, expected in (("aggregate.hepta", source), ("native/heptatorch", native)):
        with (a.build.parent / relative).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("combined build product changed: " + relative)
    for path, expected in build["inputs"].items():
        raw = Path(path).read_bytes()
        if {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} != expected:
            raise ValueError("complete cumulative build input changed: " + path)
    native_report, native_report_id = read(a.build.parent / "native/build.json")
    for name, suite in suites:
        if (suite["build"].get("report_sha256") != native_report_id["sha256"]
                or suite["build"].get("objects") != 44 or suite["build"].get("functions") != 2455):
            raise ValueError("complete fresh44-unit image binding differs: " + name)
    result = {
        "schema": "heptatorch.rankn-extensions.same-image.v2",
        "status": "PASS_FIVE_SAME_IMAGE_EXTENSION_DIFFERENTIALS",
        "source_sha256": source, "native_sha256": native,
        "functions": build["functions"],
        "build_report": build_id, "rounding_report": rounding_id, "join_report": join_id,
        "arg_reduce_report": arg_id, "to_copy_report": copy_id, "native_build_report": native_report_id,
        "arg_reduce_cases": 766, "arg_reduce_calls": 7242, "arg_reduce_indices": 17568,
        "to_copy_cases": 1738, "to_copy_elements": 1614518, "to_copy_dtype_pairs": 36,
        "actual_allocation_failures_across_suites": 20, "native_objects": 44,
        "unchanged_all3292_graph_regression": False, "runtime_qualified": False,
        "legacy_f64_report": legacy_id,
        "legacy_f64_cases": 92 if legacy_id else 0,
        "legacy_f64_calls": 368 if legacy_id else 0,
        "rounding_cases": 322, "rounding_retained_views": 12, "rounding_unary_calls": 2004,
        "join_cases": 658, "same_source_and_executable": True,
        "canonical_default_changed": False,
        "complete_original35_regression": False,
        "full_pytorch_rewrite_complete": False,
    }
    with a.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
