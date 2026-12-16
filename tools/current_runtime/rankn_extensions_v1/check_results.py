#!/usr/bin/env python3
"""Require both extension suites to have run on the same fresh HIA image."""
import argparse
import hashlib
import json
from pathlib import Path


def read(path):
    raw = path.read_bytes()
    return json.loads(raw), {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "rounding", "join", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--legacy-f64", type=Path,
                   help="required when the build includes the legacy F64 repair")
    a = p.parse_args()
    build, build_id = read(a.build)
    rounding, rounding_id = read(a.rounding)
    join, join_id = read(a.join)
    if build.get("status") != "PASS_NATIVE_BUILD_ONLY" or not build.get("native_application_built"):
        raise ValueError("successful combined native build required")
    if rounding.get("status") != "PASS_NATIVE_ACTUAL_TORCH_ROUNDING":
        raise ValueError("complete rounding differential must pass")
    if join.get("status") != "PASS_NATIVE_JOIN_PROMOTION":
        raise ValueError("complete join promotion differential must pass")
    source = build["source"]["sha256"]
    native = build["native"]["sha256"]
    suites = [("rounding", rounding), ("join", join)]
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
    result = {
        "schema": "heptatorch.rankn-extensions.same-image.v1",
        "status": "PASS_SAME_IMAGE_EXTENSION_DIFFERENTIALS",
        "source_sha256": source, "native_sha256": native,
        "functions": build["functions"],
        "build_report": build_id, "rounding_report": rounding_id, "join_report": join_id,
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
