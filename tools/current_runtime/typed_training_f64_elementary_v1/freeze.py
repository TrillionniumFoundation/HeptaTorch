#!/usr/bin/env python3
"""Freeze and admit the complete typed-training F64 elementary source from its exact native parent."""
import argparse
import json
from pathlib import Path
import importlib.util

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=here.parents[2])
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repository.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=False)
    composer = module(here / "compose.py", "typed_f64_elementary_freeze_composer")
    emitter = module(here / "emit.py", "typed_f64_elementary_freeze_emitter")
    builder = module(here / "build.py", "typed_f64_elementary_freeze_builder")
    ident, read, need = composer.identity, composer.read, composer.need
    own_before = {name: read(here / name) for name in ("emit.py", "compose.py", "build.py", "freeze.py")}
    parent = read(args.parent, emitter.PARENT)
    source, kernels, emission = emitter.generate(parent, repo)
    common = composer.module(repo / composer.COMMON, "typed_f64_elementary_freeze_original_checker")
    checker = composer.module(repo / common.CHECKER, "typed_f64_elementary_freeze_original_functions")
    old, bodies = composer.functions(parent), composer.functions(source)
    allowed = checker.external(old)
    roots = sorted(composer.functions(kernels))
    dependencies, external = composer.closure(bodies, roots, allowed)
    parent_roots = sorted(set(emission["changed_functions"]) | {
        "f64ad_geometry", "f64clone_leaf_valid", "f64clone_previous_f64ad_node_valid",
        "f64clone_gradient_copy", "f64ad_assign", "rankn_half_arithmetic_fill",
        "gradient_binding", "gradient_reference_retain", "gradient_reference_release",
        "gradient_unbind", "tensor_row_release", "gradient_audit", "finish_command"})
    parent_dependencies, parent_external = composer.closure(old, parent_roots, allowed)
    producers = {
        emitter.DSL, composer.COMMON, common.CHECKER, common.BLOCKS,
        common.ROUTES, common.READONLY, common.CONTRACT, composer.STRICT_PARSER, builder.ORIGINAL,
        "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
        "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
        "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
        "tools/current_runtime/linker_image16_v1/portable.py"}
    pins = {p: ident(read(repo / p)) for p in sorted(producers)}
    def encode(value):
        return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    def install(name, raw):
        path = here / name
        if path.exists():
            need(read(path) == raw, "generated file absent or whole identical: " + name)
        else:
            with path.open("xb") as stream:
                stream.write(raw)
    install("kernels.hepta", kernels)
    emission_raw = encode(emission)
    install("emission.json", emission_raw)
    effective, driver = builder.derive(repo)
    install("build-derivation.json", encode(driver))
    lock = dict(schema="heptatorch.typed-training-f64-elementary.source-lock.v1",
        parent_source=ident(parent), source=ident(source), functions=len(bodies),
        kernels=ident(kernels), emission=ident(emission_raw),
        emitter=ident(own_before["emit.py"]), builder=ident(own_before["build.py"]),
        changed_functions=emission["changed_functions"], added_functions=emission["added_functions"],
        original_bodies=emission["original_bodies"], replacement_bodies=emission["replacement_bodies"],
        actual_dependency_closure=dependencies, actual_external_closure=external,
        parent_dependency_roots=parent_roots, parent_dependency_closure=parent_dependencies,
        parent_external_closure=parent_external, producer_files=pins,
        scope=emission["scope"], native_executed=False)
    install("source-lock.json", encode(lock))
    admitted, report = composer.compose(args.parent, composer.PARENT, repo)
    need(admitted == source and read(args.parent) == parent, "whole fixed parent and admitted source")
    for name, raw in own_before.items():
        need(read(here / name) == raw, "entire own source unchanged: " + name)
    for name in composer.OWN:
        (args.output / name).write_bytes(read(here / name))
    proof = encode(report)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_bytes(proof)
    result = dict(schema="heptatorch.typed-training-f64-elementary.source.v1",
        status=report["status"], source=ident(source), source_admission=ident(proof),
        functions=len(bodies), changed_functions=emission["changed_functions"],
        added_functions=emission["added_functions"], complete_inputs=len(report["inputs"]),
        actual_native_dependencies=len(dependencies), parent_native_dependencies=len(parent_dependencies),
        whole_parent_inverse=True, all_other_functions_unchanged=True,
        strict_native_envelope=report["complete_source_proof"]["complete_strict_native_envelope"],
        corruptions=len(report["corruption_controls"]), all_inputs_unchanged=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / "result.json").write_bytes(encode(result))
    print(json.dumps(result, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
