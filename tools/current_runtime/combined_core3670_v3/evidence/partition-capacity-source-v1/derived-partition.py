#!/usr/bin/env python3
"""Partition complete HIA source into reproducible, independently compiled units."""

import argparse
import importlib.util
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("current_runtime_build", HERE / "build_portable.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def partition(runtime, rng, owners, prefix):
    units, report = _CAPACITY_PACK(runtime, rng, owners, prefix, build, _ORIGINAL_PARTITION)
    _CAPACITY_REPORT.clear()
    _CAPACITY_REPORT.update(report)
    _CAPACITY_REPORT['complete_original_partition_source_inverse'] = True
    _CAPACITY_REPORT['partition_derivation'] = _CAPACITY_DERIVATION
    return units


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--rng", type=Path, default=HERE.parent / "source/units/rng03.hepta")
    parser.add_argument("--owners", type=Path, default=HERE / "owners.hepta")
    parser.add_argument("--name", required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--expected-build", type=Path, help="Require every old source/object/ELF pin when reproducing a known build.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build.require(re.fullmatch(build.NAME, args.prefix.encode("ascii")), "invalid module prefix")
    inputs = {p.resolve(): build.read_file(p.resolve())
              for p in (Path(__file__), HERE / "build_portable.py", args.runtime, args.rng, args.owners)}
    inputs.update(_CAPACITY_INPUTS)
    runtime, rng, owners = [inputs[p.resolve()] for p in (args.runtime, args.rng, args.owners)]
    build.require(build.sha(rng) == build.SUPPORT["rng03"], "RNG support pin mismatch")
    build.require(build.sha(owners) == build.SUPPORT["owners"], "owner support pin mismatch")
    units = partition(runtime, rng, owners, args.prefix)
    parsed = build.parse_source(runtime)
    manifest = {"schema": "heptatorch.complete-runtime-source.v1", "name": args.name,
                "runtime": {"path": "runtime.hepta", "sha256": build.sha(runtime),
                            **{k: parsed[k] for k in ("functions", "blocks", "instructions")}},
                "units": [{"name": name, "path": f"units/{name}.hepta", "sha256": build.sha(raw)}
                          for name, raw in units]}
    if args.expected_build:
        old_raw = build.read_file(args.expected_build.resolve())
        inputs[args.expected_build.resolve()] = old_raw
        old = json.loads(old_raw, object_pairs_hook=build.unique_object)
        build.require(old["status"] in {"PASS", "PASS_NATIVE_BUILD_ONLY"} and old["compiler_sha256"] == build.COMPILER
                      and old["linker_sha256"] == build.LINKER and old["link_exit"] == 0,
                      "expected build must be a successful build with the same native tools")
        build.require(old["source_sha256"] == build.sha(runtime), "expected aggregate source mismatch")
        build.require(len(old["units"]) == len(units), "expected unit count mismatch")
        for expected, entry in zip(old["units"], manifest["units"]):
            build.require(expected["name"] == entry["name"] and expected["source_sha256"] == entry["sha256"],
                          "repartitioned source mismatch: " + entry["name"])
            entry["expected_object_sha256"] = build.digest(expected["object_sha256"])
        manifest["expected_native_sha256"] = build.digest(old["native_sha256"])
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "units").mkdir()
    (out / "runtime.hepta").write_bytes(runtime)
    for name, raw in units:
        (out / "units" / (name + ".hepta")).write_bytes(raw)
    (out / "manifest.json").write_bytes(build.json_bytes(manifest))
    _, _, summary = build.check_sources(manifest, out, build.read_file)
    for path, raw in inputs.items():
        build.require(build.read_file(path) == raw, "partition input changed: " + str(path))
    report = {"schema": "heptatorch.complete-runtime-partition.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
              **summary, "manifest_sha256": build.sha((out / "manifest.json").read_bytes()),
              "compiler_executed": False, "runtime_executed": False,
              "original_unit_pins_reproduced": bool(args.expected_build),
              "inputs": {str(p): build.sha(raw) for p, raw in inputs.items()}}
    report["partition_capacity"] = _CAPACITY_REPORT
    (out / "partition.json").write_bytes(build.json_bytes(report))
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "functions", "units_planned", "original_unit_pins_reproduced")}))


if __name__ == "__main__":
    main()
