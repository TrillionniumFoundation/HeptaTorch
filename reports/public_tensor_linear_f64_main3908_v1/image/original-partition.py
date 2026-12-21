#!/usr/bin/env python3
"""Reproduce repaired expf in64 explicitly ordered units under every original source and packing bound."""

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

PLAN_PATH = HERE / "complete-plan.json"
PLAN_RAW = build.read_file(PLAN_PATH)
build.require(len(PLAN_RAW) == 2450178 and build.sha(PLAN_RAW) == "f71882f351677de661ef18d80545b4955df25fb0687d4cac9a73f078ad045ff3",
              "whole frozen explicit-forwarder3908 complete64 emitted source plan")
PLAN = json.loads(PLAN_RAW, object_pairs_hook=build.unique_object)
build.require(PLAN["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
              and PLAN["source"] == {"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
              and PLAN["complete_function_count"] == 3908 and PLAN["units_planned"] == 64
              and PLAN["total_native_defined_functions"] == 3936
              and PLAN["unchanged_original_builder_limits"] == build.LIMITS,
              "fixed complete source and every original builder limit")


def partition(runtime, rng, owners, prefix):
    core = build.parse_source(runtime)["definitions"]
    support = build.parse_source(rng, unit=True)
    external = set(support["exports"])
    ordered, done, active = [], set(), set()

    def visit(name):
        if name in external:
            return
        build.require(name in core and name not in active, "missing or cyclic function: " + name)
        if name in done:
            return
        active.add(name)
        for called in sorted(set(build.CALL.findall(core[name]))):
            visit(called.decode("ascii"))
        active.remove(name)
        done.add(name)
        ordered.append(name)

    for name in core:
        visit(name)
    build.require(dict(bytes=len(runtime), sha256=build.sha(runtime)) == PLAN["source"]
                  and prefix == PLAN["prefix"]
                  and ordered == PLAN["whole_original_topological_function_order"],
                  "whole source and original complete topology before frozen grouping")
    frozen = PLAN["complete_grouping"]["complete_groups"]
    build.require(isinstance(frozen, list) and len(frozen) == 62
                  and all(isinstance(group, list) and group for group in frozen),
                  "complete sixty-two nonempty frozen groups")
    groups = [list(group) for group in frozen]
    core_order = PLAN["fixed_core_unit_order"]
    expected_order = ([f"{prefix}_{i:02d}" for i in range(19)] + [f"{prefix}_61"]
                      + [f"{prefix}_{i:02d}" for i in range(19, 61)])
    build.require(core_order == expected_order and len(set(core_order)) == 62
                  and core_order == [row["name"] for row in PLAN["unit_roster"][1:-1]],
                  "fixed complete module-name order preserves all62 names and original DAG direction")
    assigned, positions = {}, {name: i for i, name in enumerate(ordered)}
    for index, names in enumerate(groups):
        build.require(len(names) <= 65 and all(isinstance(name, str) and name in core for name in names),
                      "original function group bound and complete known members")
        build.require(len(set(names)) == len(names)
                      and names == sorted(names, key=positions.__getitem__),
                      "unique original topology within each frozen group")
        ni = sum(core[name].count(b" = ") for name in names)
        nb = sum(len(re.findall(rb"^block ", core[name], re.M)) for name in names)
        called = {value.decode("ascii") for name in names for value in build.CALL.findall(core[name])}
        build.require(ni <= 3600 and nb <= 1000
                      and len(set(names) | called) <= build.LIMITS["functions"],
                      "all unchanged original packing and signature limits")
        for name in names:
            build.require(name not in assigned, "each complete function assigned once")
            assigned[name] = index
    build.require(set(assigned) == set(core) and len(assigned) == 3908,
                  "entire candidate function population without omission or duplication")
    build.require(len(groups) + 2 <= build.LIMITS["objects"],
                  "complete partition exceeds the original native object limit")
    for name, index in assigned.items():
        for called in build.CALL.findall(core[name]):
            callee = called.decode("ascii")
            build.require(callee in external or assigned[callee] <= index,
                          "complete module dependency points to a later unit")
    units = [("rng03", rng)]
    for i, names in enumerate(groups):
        calls = {callee.decode("ascii") for name in names for callee in build.CALL.findall(core[name])}
        declarations = []
        for name in sorted(calls - set(names)):
            body = support["definitions"][name] if name in external else core[name]
            declarations.append(re.sub(rb" entry\(\w+\)$", b" external()", body.split(b"\n")[0]) + b"\n")
        module = core_order[i]
        source = (f"hia-asm.v1 hepta.hia.program.v8 {module}\nexports({','.join(names)})\n".encode()
                  + b"".join(declarations) + b"".join(core[name] for name in names))
        units.append((module, source))
    units.append(("owners", owners))
    return units


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--rng", type=Path, default=HERE / "units/rng03.hepta")
    parser.add_argument("--owners", type=Path, default=HERE / "units/owners.hepta")
    parser.add_argument("--name", required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--expected-build", type=Path, help="Require every old source/object/ELF pin when reproducing a known build.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build.require(re.fullmatch(build.NAME, args.prefix.encode("ascii")), "invalid module prefix")
    inputs = {p.resolve(): build.read_file(p.resolve())
              for p in (Path(__file__), HERE / "build_portable.py", PLAN_PATH, args.runtime, args.rng, args.owners)}
    runtime, rng, owners = [inputs[p.resolve()] for p in (args.runtime, args.rng, args.owners)]
    build.require(inputs[PLAN_PATH.resolve()] == PLAN_RAW, "same complete frozen plan physical input")
    build.require(build.sha(rng) == build.SUPPORT["rng03"], "RNG support pin mismatch")
    build.require(build.sha(owners) == build.SUPPORT["owners"], "owner support pin mismatch")
    units = partition(runtime, rng, owners, args.prefix)
    parsed = build.parse_source(runtime)
    manifest = {"schema": "heptatorch.complete-runtime-source.v1", "name": args.name,
                "runtime": {"path": "runtime.hepta", "sha256": build.sha(runtime),
                            **{k: parsed[k] for k in ("functions", "blocks", "instructions")}},
                "units": [{"name": name, "path": f"units/{name}.hepta", "sha256": build.sha(raw)}
                          for name, raw in units]}
    build.require(manifest == PLAN["manifest"]
                  and build.json_bytes(manifest) == PLAN["manifest_raw"].encode("ascii"),
                  "complete emitted affinity manifest equals frozen complete plan")
    build.require(len(units) == len(PLAN["unit_roster"]) == 64,
                  "every original support and current core unit emitted")
    total_calls, external_calls, total_definitions = 0, 0, 0
    for (name, raw), wanted in zip(units, PLAN["unit_roster"]):
        parsed_unit = build.parse_source(raw, unit=True)
        imports = {key: [[value.decode("ascii") for value in part] for part in signature]
                   for key, signature in parsed_unit["imports"].items()}
        actual = dict(name=name, path="units/" + name + ".hepta",
                      source=dict(bytes=len(raw), sha256=build.sha(raw)),
                      functions=parsed_unit["functions"], signatures=len(parsed_unit["signatures"]),
                      blocks=parsed_unit["blocks"], instructions=parsed_unit["instructions"],
                      exports=parsed_unit["exports"], imports=imports,
                      complete_defined_function_order=list(parsed_unit["definitions"]))
        build.require(actual == wanted, "whole actual unit ABI body order and cost: " + name)
        total_definitions += parsed_unit["functions"]
        for body in parsed_unit["definitions"].values():
            calls = build.CALL.findall(body)
            build.require(len(calls) == body.count(b" = call("), "all source calls consumed")
            total_calls += len(calls)
            external_calls += sum(value.decode("ascii") not in parsed_unit["definitions"] for value in calls)
    original_global_prediction_accepted = external_calls < 32768
    build.require(total_definitions == 3936 and total_calls == 43561
                  and external_calls == 32729 and original_global_prediction_accepted
                  and PLAN["source_call_prediction"]["all_calls"] == total_calls
                  and PLAN["source_call_prediction"]["external_calls"] == external_calls
                  and PLAN["source_call_prediction"]["original_strict_threshold"] == 32768
                  and PLAN["source_call_prediction"]["original_global_prediction_accepted"] is True,
                  "whole source census satisfies the unchanged strict original global prediction")
    build.require(PLAN["native_linker_requirement"]["qualification"] == "HOLD"
                  and PLAN["native_linker_requirement"]["actual_binary_identity"] is None
                  and PLAN["native_linker_requirement"]["actual_full_native_receipt_required"] is True,
                  "source plan carries no unreceived native identity or native qualification")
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
              "frozen_complete_plan": {"bytes":len(PLAN_RAW), "sha256":build.sha(PLAN_RAW)},
              "all_frozen_unit_identities_and_ABIs_reparsed": True,
              "complete_source_call_sites": total_calls,
              "predicted_external_source_call_sites": external_calls,
              "original_global_prediction_accepted": original_global_prediction_accepted,
              "streamed_linker_native_qualification": "HOLD",
              "actual_ELF_relocation_rows_received": False,
              "inputs": {str(p): build.sha(raw) for p, raw in inputs.items()}}
    (out / "partition.json").write_bytes(build.json_bytes(report))
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "functions", "units_planned", "original_unit_pins_reproduced")}))


if __name__ == "__main__":
    main()
