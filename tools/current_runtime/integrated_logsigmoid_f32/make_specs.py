#!/usr/bin/env python3
"""Freeze complete single-image1036 component and mixed-graph execution specs."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"
RUNNER = "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65"
FAMILIES = {"softplus": ("softplus_cpu_f32", 2984, 2216),
            "silu": ("silu_fma_f32", 820, 772),
            "logsigmoid": ("logsigmoid_f32", 2376, 1192),
            "composition": ("integrated_logsigmoid_f32", 804, 804)}
RESOURCES = ("lifecycle", "backward-resource")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def role(path):
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(path))


def constants(path):
    return {node.targets[0].id: ast.literal_eval(node.value) for node in ast.parse(path.read_bytes()).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-pair", "oracle-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--components", nargs="+", choices=tuple(FAMILIES) + RESOURCES,
                        default=list(FAMILIES) + list(RESOURCES))
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated enabled source-only execution-spec generation")
    pair = args.build_pair.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists() and not output.is_relative_to(ROOT), "fresh external matrix destination")
    cold = json.loads((pair / "report.json").read_bytes())
    need(cold["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and cold["source_sha256"] == SOURCE
         and cold["functions"] == 1036 and cold["objects_reused"] is False,
         "actual complete1036 two-cold receipt")
    builds = [pair / name for name in ("native-1", "native-2")]
    for index, directory in enumerate(builds):
        raw = (directory / "build.json").read_bytes()
        row = json.loads(raw)
        need(hashlib.sha256(raw).hexdigest() == cold["build_sha256"][index]
             and row["status"] == "PASS_NATIVE_BUILD_ONLY" and row["functions"] == 1036
             and row["source_sha256"] == SOURCE and row["native_sha256"] == cold["native_sha256"]
             and row["objects_reused"] is False, "each original actual1036 cold build")
    runner_path = HERE.parent / "activation_matrix_execution/run.py"
    need(sha(runner_path) == RUNNER, "unchanged full original matrix supervisor")
    module_spec = importlib.util.spec_from_file_location("integrated1036_original_spec_validator", runner_path)
    runner = importlib.util.module_from_spec(module_spec)
    sys.modules[module_spec.name] = runner
    exec(compile(runner_path.read_bytes(), str(runner_path), "exec", dont_inherit=True, optimize=0), runner.__dict__)
    (output / "specs").mkdir(parents=True)
    for component in args.components:
        resource = component in RESOURCES
        folder, count, backwards = ("logsigmoid_f32", None, None) if resource else FAMILIES[component]
        worker = HERE / ("qualify_" + component.replace("-", "_") + ".py")
        main_worker = HERE / "qualify_logsigmoid.py" if resource else worker
        fixed = constants(main_worker)
        need(fixed["SOURCE"] == SOURCE and fixed["IMAGE"] == cold["native_sha256"]
             and fixed["PROJECT"] == sha(HERE / "project.py"), "worker frozen to the actual1036 source and ELF")
        if resource:
            need(constants(worker)["MAIN"] == sha(main_worker), "resource observer admits the complete frozen main")
        live = output / component
        argv = [str(args.oracle_python.absolute()), "-I", "-B", str(worker),
            "--build", str(builds[0]), "--second-build", str(builds[1]),
            "--expected-first-build-sha256", sha(builds[0] / "build.json"),
            "--expected-second-build-sha256", sha(builds[1] / "build.json"),
            "--expected-qualifier-sha256", sha(main_worker), "--oracle-lock", str(args.oracle_lock.resolve()),
            "--output", str(live / "qualification")]
        own_flag = "--expected-resource-qualifier-sha256" if resource else "--expected-qualifier-sha256"
        if resource:
            argv.extend((own_flag, sha(worker)))
        cases = HERE.parent / folder / ("composition_cases.py" if component == "composition" else "cases.py")
        preloads = [cases, HERE.parent / "parameterized_elu_layout_f32/cases.py"]
        additional = []
        if resource:
            derivation = json.loads((HERE / "resource-derivation.json").read_bytes())
            need(derivation["source_sha256"] == SOURCE and derivation["native_sha256"] == cold["native_sha256"]
                 and derivation["derivation_sha256"] == sha(HERE / "derive_resources.py"),
                 "complete resource derivation matches this actual image")
            generated = next(row for row in derivation["files"] if row["name"] == worker.name)
            need(generated["derived_sha256"] == sha(worker)
                 and generated["complete_original_byte_inverse"] is True
                 and generated["main_sha256"] == sha(main_worker), "whole original resource observer inverse")
            preloads = [cases]
            for item in derivation["required_preload_sources"][worker.name]:
                path = ROOT / item["path"]
                need(role(path) == item, "actual complete resource preload identity")
                preloads.append(path)
            additional.extend([HERE.parent / "logsigmoid_f32/qualify_main.py",
                               HERE.parent / "parameterized_elu_layout_f32/cases.py"])
        elif component == "composition":
            preloads.extend([HERE.parent / "softplus_cpu_f32/qualify_main.py",
                             HERE.parent / "canonical1009_activations/qualify_composition.py",
                             HERE / "derive_composition.py"])
            additional.extend([HERE.parent / "integrated_activation_f32/composition_cases.py",
                               HERE.parent / "integrated_activation_f32/qualify_composition.py"])
        else:
            preloads.append(HERE / "derive_main.py")
            additional.extend([HERE.parent / folder / "qualify_main.py",
                               HERE.parent / folder / "oracle-contract.json"])
        expected = dict(schema="heptatorch.integrated-logsigmoid-f32." + component + ".strict-main-matrix.v1",
            status="PASS_STRICT_MAIN_MATRIX_ONLY", functions=1036, cases=count, first_backwards=backwards)
        if component == "composition":
            expected.update(original_exact_compositions=180, preserved_previous_cases=450, logsigmoid_cases=354)
        if component == "logsigmoid":
            expected.update(direct_leaf_cases=928, zero_classification_and_sign_exact=True)
        if resource:
            expected = dict(schema="heptatorch.integrated-logsigmoid-f32." + component + ".v1",
                            functions=1036)
            if component == "lifecycle":
                expected.update(schema="heptatorch.integrated-logsigmoid-f32.lifecycle-resource.v1",
                                status="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY",
                                lifecycle_cases=29, real_forward_resource_cases=1,
                                additional_transactional_saved_free_controls=3, partial_saved_free_controls=3)
            else:
                expected.update(status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM")
        spec = dict(schema=runner.SPEC_SCHEMA, label="integrated1036-" + component,
            kind=component if resource else "main", argv=argv,
            environment=dict(runner.CLEAN, TORCHINDUCTOR_CACHE_DIR=str(live / "qualification/torchinductor-cache")),
            timeout_seconds=7200, qualifier=role(worker), qualifier_sha_argument=own_flag,
            source_callback=role(HERE / "project.py"), preload_sources=[role(path) for path in preloads],
            additional_sources=[role(path) for path in additional],
            builds=[dict(directory=str(path), sha256=sha(path / "build.json")) for path in builds],
            source_sha256=SOURCE, native_sha256=cold["native_sha256"], functions=1036,
            expected_report_fields=expected)
        runner.validate_spec(spec, live)
        path = output / "specs" / (component + ".json")
        with path.open("x") as stream:
            json.dump(spec, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
        print(json.dumps(dict(component=component, spec=str(path), spec_sha256=sha(path), output=str(live),
                              native_executed=False, Torch_executed=False)), flush=True)


if __name__ == "__main__":
    main()
