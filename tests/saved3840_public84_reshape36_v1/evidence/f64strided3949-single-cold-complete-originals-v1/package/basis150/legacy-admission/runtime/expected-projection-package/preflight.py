#!/usr/bin/env python3
"""Replay complete original source checks and capacity planning for the explicit800 projection."""
import argparse, contextlib, io, json, runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--canonical-source", type=Path, required=True)
    parser.add_argument("--expected-source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    import importlib.util
    spec = importlib.util.spec_from_file_location("retain800_adapter_preflight", HERE / "project.py")
    A = importlib.util.module_from_spec(spec); sys.modules[spec.name] = A; spec.loader.exec_module(A)
    lock = A.check_package(args.expected_source_lock_sha256)
    policy = json.loads(A.read(HERE / "policy.json"))
    out = args.output.absolute(); out.mkdir(parents=True, exist_ok=False)
    basis = args.basis.absolute()
    capacity = basis / "package/capacity/partition.py"
    builder = capacity.parent / "frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
    original_partition = builder.parent / "partition_portable.py"
    original_project = basis / "package/project.py"
    originals = {str(path): A.read(path) for path in (
        capacity, original_partition, builder, original_project,
        capacity.parent / "partition-inverse.json",
        builder.parent / "owners.hepta", builder.parent / "rng03.hepta")}
    A.check_pin(originals[str(capacity)], policy["capacity_partition"], "unchanged complete capacity planner")
    A.check_pin(originals[str(original_partition)], policy["original_partition"], "unchanged complete original partition")
    A.check_pin(originals[str(builder)], policy["original_builder"], "unchanged complete original builder")
    A.need(originals[str(original_project)] == A.read(HERE / "basis-project.py"), "entire original project copy equals actual parent producer")
    for copied, original in (
        ("basis-capacity-partition.py", capacity), ("basis-partition-portable.py", original_partition),
        ("basis-build-portable.py", builder)):
        A.need(A.read(HERE / copied) == originals[str(original)], "complete archived planner/checker source equals original producer")
    result = A.project(args.source, policy["source"]["sha256"], out / "projection",
                       builder, args.canonical_source, args.expected_source_lock_sha256)
    D = A.load_module("retain800_exact_dense_builder", builder)
    C = A.load_module("retain800_exact_grammar_checker", HERE / "basis-source-checker.py")
    S = A.load_module("retain800_exact_ssa_slot_checker", HERE / "basis-ssa-slot-checker.py")
    J = A.load_module("retain800_complete_original_joint_compose", HERE / "basis-joint-compose.py")
    math = {}
    for name, path in (
        ("full3836", args.source),
        ("original3630", out / "projection/original-project/aggregate.hepta"),
        ("retained800", out / "projection/aggregate.hepta")):
        raw = A.read(path)
        row = J.checked_math(raw, D, C, S)
        A.need(row["calls"] == raw.count(b" = call("), "every complete source call inspected")
        A.need(row["highest_ssa_slot"] <= policy["budgets"]["highest_ssa_slot"], "original2047 SSA slot capacity")
        math[name] = dict(source=A.pin(raw), **row)
    A.need(math["full3836"]["functions"] == policy["source"]["functions"]
           and math["original3630"]["functions"] == policy["original_projection"]["functions"],
           "entire original function populations")
    argv = ["--runtime", str(out / "projection/aggregate.hepta"),
            "--rng", str(builder.parent / "rng03.hepta"), "--owners", str(builder.parent / "owners.hepta"),
            "--name", "original35_joint3836_retain800_v1", "--prefix", "retain800v1",
            "--output", str(out / "partition")]
    previous = sys.argv; stdout, stderr = io.StringIO(), io.StringIO(); code = None
    sys.argv = [str(capacity), *argv]
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                runpy.run_path(str(capacity), run_name="__main__")
            except SystemExit as outcome:
                code = 0 if outcome.code is None else outcome.code
            else:
                code = 0
    finally:
        sys.argv = previous
        (out / "partition.stdout").write_text(stdout.getvalue())
        (out / "partition.stderr").write_text(stderr.getvalue())
    A.need(code == 0 and not stderr.getvalue(), "whole unchanged capacity main succeeded")
    partition = json.loads(A.read(out / "partition/partition.json"))
    manifest_raw = A.read(out / "partition/manifest.json"); manifest = json.loads(manifest_raw)
    cap = partition["partition_capacity"]
    A.need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
           and cap["status"] == "PASS_SOURCE_ONLY", "complete original capacity outcomes")
    A.need(partition["units_planned"] == cap["units"] == len(manifest["units"]) == policy["budgets"]["units"],
           "exact original31 unit count")
    A.need(cap["global_patch_capacity"] == policy["budgets"]["global_external_calls"]
           and cap["external_call_sites"] <= policy["budgets"]["global_external_calls"],
           "original32768 global patch capacity")
    A.need(cap["conservative_instruction_ceiling"] == policy["budgets"]["conservative_instructions_per_unit"]
           and max(row["instructions"] for row in cap["source_units"]) <= policy["budgets"]["conservative_instructions_per_unit"],
           "original7000 conservative per-unit instruction bound")
    A.need(cap["all_original_unit_limits_preserved"]
           and cap["original_unit_limits"] == D.LIMITS
           and cap["complete_original_partition_source_inverse"]
           and cap["partition_derivation"]["complete_original_file_inverse"],
           "every original planner limit and complete partition inverse")
    parsed = D.parse_source(A.read(out / "partition/runtime.hepta"))["definitions"]
    old800 = D.parse_source(A.read(args.canonical_source))["definitions"]
    A.need(len(old800) == 800 and set(old800) <= set(parsed),
           "every original800 definition present in actual selected partition input")
    A.need(A.read(out / "partition/runtime.hepta") == A.read(out / "projection/aggregate.hepta"),
           "actual partition input whole-equal explicitly retained projection")
    units = []
    for row in manifest["units"]:
        raw = A.read(out / "partition" / row["path"])
        unit = D.parse_source(raw, unit=True)
        for name, body in unit["definitions"].items():
            C.check_function(name, body)
        slots = S.inspect_source(raw, D, unit=True)
        highest = max(item["highest_ssa_slot"] for item in slots)
        A.need(highest <= policy["budgets"]["highest_ssa_slot"], "original SSA bound in every actual unit")
        units.append(dict(name=row["name"], source=A.pin(raw), highest_ssa_slot=highest,
                          functions=unit["functions"], signatures=len(unit["signatures"]),
                          blocks=unit["blocks"], instructions=unit["instructions"]))
    for path, raw in originals.items():
        A.need(A.read(Path(path)) == raw, "entire original producer input unchanged")
    A.need(A.check_package(args.expected_source_lock_sha256) == lock, "entire frozen adapter/checker package unchanged")
    A.need(J.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), "original pure-source audit has no attempts")
    report = dict(schema="heptatorch.original800.retain-projection-preflight.v1",
                  status="PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY",
                  source=result["source"], original_projection=result["original_projection"], projected=result["projected"],
                  functions=result["functions"], additional_roots=result["proof"]["additional_roots"],
                  added_functions=result["proof"]["added_core_functions"],
                  whole_source_checks=math, source_lock=lock,
                  projection_report=A.pin(A.read(out / "projection/report.json")),
                  inverse=A.pin(A.read(out / "projection/inverse.json")),
                  original_negative_controls=result["original_negative_controls"],
                  adapter_negative_controls=result["adapter_negative_controls"],
                  complete_two_layer_inverse=True, all_original800_in_actual_partition=True,
                  actual_partition_manifest=A.pin(manifest_raw), actual_partition_report=A.pin(A.read(out / "partition/partition.json")),
                  partition_capacity=cap, units=units,
                  original_partition_execution=dict(mode="complete_original_main_in_same_checked_process",
                       argv=[str(capacity), *argv], exit_code=code,
                       stdout=A.pin(stdout.getvalue().encode()), stderr=A.pin(stderr.getvalue().encode())),
                  unchanged_original_inputs={path: A.pin(raw) for path, raw in originals.items()},
                  unchanged_required_image_capacity_bytes=policy["budgets"]["image_bytes"],
                  image_capacity_checked=False, image_capacity_requires_new_dual_cold_build=True,
                  compiler_executed=False, linker_executed=False, native_executed=False,
                  Torch_executed=False, pure_source_audit=J.AUDIT,
                  original35_qualified=False, original_F64_1124_1175_qualified=False,
                  whole_pytorch_rewrite_complete=False)
    A.save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "source", "original_projection", "projected", "functions",
                                                  "additional_roots", "added_functions")}
                     | dict(units=cap["units"], external_call_sites=cap["external_call_sites"],
                            compiler_executed=False, native_executed=False, Torch_executed=False), sort_keys=True))

if __name__ == "__main__":
    main()
