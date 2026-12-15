#!/usr/bin/env python3
"""Bind the complete default build, fresh actual reference and original native bytes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "6888d5222a0a430a0a68a7aef3b3ba2f32dadaa2fac44406f593348cb0a7d545"
NATIVE = "0fc22cbd83caa927ac38bf68eb82d3e012b5ef5d01847af8ec4ec6e4136e9840"
POPULATION = "bf45d63a6d34a23c38a039164742020b5d5ed6fe6fc02a033305933d7e6a480a"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated Python without site")
    application = args.application.resolve(strict=True)
    evidence = args.evidence.resolve(strict=True)
    inputs = {}

    def bind(path, expected=None):
        path = Path(path).absolute()
        need(path.is_file() and not path.is_symlink(), "ordinary complete input")
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields)
             and len(raw) == before.st_size, "input unchanged across complete read")
        current = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if expected is not None:
            need(all(current[key] == expected[key] for key in current), "complete expected input: " + str(path))
        need(inputs.setdefault(str(path), current) == current, "consistent full source identity")
        return raw

    def record(path):
        return json.loads(bind(path))

    bind(__file__)
    bind(ROOT / ".github/workflows/hia-strided-view.yml")
    top = record(application / "report.json")
    native = record(evidence / "strided-native/report.json")
    replay = record(evidence / "strided-replay/report.json")
    custody = record(evidence / "qualification.json")
    after = record(evidence / "strided-build-after.json")
    need(top["status"] == "PASS_STRIDED_VIEW_PAIRED_COLD_BUILD_ONLY"
         and top["parent_mode"] == "reconstructed_and_cold_built_2322"
         and top["functions"] == 2326 and top["native_sha256"] == NATIVE
         and top["source"]["sha256"] == SOURCE
         and top["complete_products_identical"] and top["complete_parent_inverse"]
         and top["all_inputs_unchanged"], "entire default history and two cold builds")
    need(native["status"] == "PASS_NATIVE_STRIDED_CONSTRUCTION216_AND_LIFETIME"
         and replay["status"] == "PASS_COMPLETE_STRIDED_CONSTRUCTION216_RAW_READBACK",
         "original complete native and pure gates")
    need(native["build"] == native["post_execution_build"] == replay["build"]
         and native["build"]["native_sha256"] == NATIVE
         and native["build"]["source_sha256"] == SOURCE
         and native["build"]["paired_build_report"] == inputs[str(application / "report.json")],
         "one exact native source and original paired build")
    need(native["cases"] == replay["cases"] == 216
         and native["population_sha256"] == POPULATION
         and native["full_actual_reference_population"] == 6660
         and native["reference"] == replay["reference"] == custody["reference"],
         "fixed population and the exact complete fresh actual reference bound by private custody")
    for key, value in (("frames", 2912), ("owner_observations", 3269), ("rollback_frames", 896)):
        need(native[key] == replay[key] == value, "complete original count: " + key)
    need(native["controls"] == replay["controls"]
         and native["controls"] == dict(header_handle_range_refusals=12, geometry_refusals=8,
              native_geometry_lifetime_cases=42, explicit_ad_refusals=12, native_out_of_memory_executed=False),
         "all original protocol, geometry, AD and lifetime controls")
    need(native["actual_torch_construction_comparison"] is True
         and native["actual_torch_executed_this_run"] is False
         and native["triangular_write_executed"] is False
         and replay["native_executed_by_reader"] is False
         and replay["torch_executed_by_reader"] is False,
         "fresh reference producer separated from native and pure execution")
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_WRITE6660_REFERENCE"
         and custody["cases"] == 6660 and custody["all_complete_inputs_unchanged"] is True
         and custody["original_reports_modified"] is False,
         "all fresh actual reference rows and complete private interpreter custody")
    need(after == native["build"]["complete_build_proof"],
         "all complete cold products and history unchanged through final readback")
    for proof in (after, custody):
        for section in ("inputs", "reports"):
            for filename, expected in proof.get(section, {}).items():
                bind(filename, expected)
    need(replay["complete_original_files"] == len(replay["original_inventory"]),
         "full native file inventory")
    for relative, expected in replay["original_inventory"].items():
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts, "contained original native path")
        bind(evidence / "strided-native" / path, expected)
    need(sum(row["bytes"] for row in replay["original_inventory"].values()) == replay["complete_original_bytes"],
         "complete original native byte count")
    for relative, digest in native["sources"].items():
        raw = bind(ROOT / relative)
        need(hashlib.sha256(raw).hexdigest() == digest, "entire original producer source")
    for filename, expected in list(inputs.items()):
        bind(filename, expected)
    result = dict(schema="heptatorch.strided-view2326.complete-private-ci.v1",
        status="PASS_COMPLETE_PRIVATE_STRIDED_CONSTRUCTION216_AND_LIFETIME_CI",
        native_sha256=NATIVE, source_sha256=SOURCE, functions=2326,
        actual_reference_cases=6660, actual_construction_cases=216,
        population_sha256=POPULATION, frames=2912, complete_owner_observations=3269,
        rollback_frames=896, complete_owner_bytes_read=replay["complete_owner_bytes_read"],
        complete_native_files=replay["complete_original_files"],
        complete_files_bound=len(inputs), inputs=inputs,
        full_default_parent_reconstruction=True, paired_cold_products_identical=True,
        actual_torch_reference_executed_this_ci=True, all_bound_original_bytes_unchanged=True,
        native_lifetime_scope="Recorded native chain, release, mutation, stale-handle and rollback controls",
        subsequent_lifetime_actual_torch_compared=False,
        triangular_write_executed=False, native_oom_qualified=False,
        full_original35_default_regression_qualified=False, full_pytorch_rewrite_complete=False,
        github_run_id=os.environ.get("GITHUB_RUN_ID"), github_sha=os.environ.get("GITHUB_SHA"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
