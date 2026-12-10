#!/usr/bin/env python3
"""Bind an actual LogSigmoid cold pair to an unchanged strict execution supervisor."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNNER = "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def role(path):
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(path.read_bytes()))


def constants(path):
    tree = ast.parse(path.read_bytes())
    return {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Constant)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("main", "lifecycle", "backward-resource"), required=True)
    for name in ("pair", "python", "oracle-lock", "run-output", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=21600)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated source-only spec generation")
    pair = args.pair.resolve(strict=True)
    python = args.python.absolute()
    need(python.is_file(), "actual prepared strict oracle interpreter")
    output = args.run_output.resolve()
    need(not output.exists(), "fresh actual supervised execution destination")
    report = json.loads((pair / "report.json").read_bytes())
    need(report["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and report["functions"] == 1029
         and report["objects_reused"] is False and report["native_runtime_executed"] is False,
         "actual complete two-cold report before numerical execution")
    builds = []
    for index in (1, 2):
        directory = pair / ("native-" + str(index))
        raw = (directory / "build.json").read_bytes()
        row = json.loads(raw)
        need(sha(raw) == report["build_sha256"][index - 1]
             and row["status"] == "PASS_NATIVE_BUILD_ONLY"
             and row["functions"] == 1029 and row["source_sha256"] == report["source_sha256"]
             and row["native_sha256"] == report["native_sha256"],
             "each original actual cold receipt agrees with the complete pair")
        builds.append(dict(directory=str(directory), sha256=sha(raw)))
    main_path = HERE / "qualify_main.py"
    main_role = role(main_path)
    main_constants = constants(main_path)
    need(main_constants["SOURCE"] == report["source_sha256"]
         and main_constants["IMAGE"] == report["native_sha256"],
         "the actual main observer is frozen to this source and native image")
    names = {"main": "qualify_main.py", "lifecycle": "qualify_lifecycle.py",
             "backward-resource": "qualify_backward_resource.py"}
    qualifier_path = HERE / names[args.kind]
    qualifier = role(qualifier_path)
    own_flag = "--expected-qualifier-sha256" if args.kind == "main" else "--expected-resource-qualifier-sha256"
    argv = [str(python), "-I", "-B", str(qualifier_path),
            "--build", builds[0]["directory"], "--second-build", builds[1]["directory"],
            "--output", str(output / "qualification"), "--oracle-lock", str(args.oracle_lock.resolve()),
            "--expected-first-build-sha256", builds[0]["sha256"],
            "--expected-second-build-sha256", builds[1]["sha256"],
            "--expected-qualifier-sha256", main_role["sha256"]]
    preloads = [role(HERE / "cases.py")]
    if args.kind != "main":
        need(constants(qualifier_path)["MAIN"] == main_role["sha256"],
             "the resource observer admits the same complete frozen main source")
        argv.extend((own_flag, qualifier["sha256"]))
        preloads.append(main_role)
    expectations = {
        "main": dict(schema="heptatorch.logsigmoid-cpu-f32.strict-main-matrix.v1",
                     status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=2376, first_backwards=1192,
                     functions=1029, finite_relative_tolerance=2e-6, finite_absolute_tolerance=2e-7,
                     zero_classification_and_sign_exact=True, direct_leaf_cases=928),
        "lifecycle": dict(schema="heptatorch.logsigmoid-cpu-f32.lifecycle-resource.v1",
                          status="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY",
                          functions=1029, lifecycle_cases=29, real_forward_resource_cases=1,
                          additional_transactional_saved_free_controls=3, partial_saved_free_controls=3),
        "backward-resource": dict(schema="heptatorch.logsigmoid-cpu-f32.backward-resource.v1",
                                  status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM", functions=1029)}
    runner_path = HERE.parent / "activation_matrix_execution/run.py"
    runner_raw = runner_path.read_bytes()
    need(sha(runner_raw) == RUNNER, "unchanged complete original execution supervisor")
    module_spec = importlib.util.spec_from_file_location("logsigmoid_original_spec_validation", runner_path)
    runner = importlib.util.module_from_spec(module_spec)
    sys.modules[module_spec.name] = runner
    exec(compile(runner_raw, str(runner_path), "exec", dont_inherit=True, optimize=0), runner.__dict__)
    spec = dict(schema=runner.SPEC_SCHEMA, label="logsigmoid1029-" + args.kind, kind=args.kind,
        argv=argv, environment=dict(runner.CLEAN, TORCHINDUCTOR_CACHE_DIR=str(output / "qualification/torchinductor-cache")),
        timeout_seconds=args.timeout_seconds, qualifier=qualifier, qualifier_sha_argument=own_flag,
        source_callback=role(HERE / "project.py"), preload_sources=preloads,
        additional_sources=[role(HERE.parent / "parameterized_elu_layout_f32/cases.py")],
        builds=builds, source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
        functions=1029, expected_report_fields=expectations[args.kind])
    runner.validate_spec(spec, output)
    raw = (json.dumps(spec, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps(dict(status="PASS_EXECUTION_SPEC_ONLY", path=str(args.output.resolve()),
                         sha256=sha(raw), native_executed=False, Torch_executed=False)), flush=True)


if __name__ == "__main__":
    main()
