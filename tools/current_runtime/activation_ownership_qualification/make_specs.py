#!/usr/bin/env python3
"""Prepare all complete component gates for the unchanged execution supervisor."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNNER = "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65"


def load(path, name, digest=None):
    import hashlib
    raw = path.read_bytes()
    if digest is not None and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("whole frozen qualification helper")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("oracle-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--timeout-seconds", type=int, default=7200)
    args = parser.parse_args()
    d = load(HERE / "derive_components.py", "combined_execution_spec_derivation")
    d.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "isolated source-only CPython3.12 specs")
    generated, locked, components = d.generate_all(args.expected_contract_sha256)
    for (component, role), (raw, _) in generated.items():
        d.need(d.read(d.generated_path(component, role, components[component])) == raw,
               "every generated observer retains the complete original source inverse")
    actual = locked["actual"]
    output = args.output.resolve()
    d.need(not output.exists() and not output.is_relative_to(ROOT), "fresh external complete qualification destination")
    python = args.oracle_python.absolute()
    d.need(python.is_file() and args.oracle_lock.absolute().resolve() == args.oracle_lock.absolute(),
           "actual prepared reference interpreter and canonical shared oracle lock")
    runner = load(HERE.parent / "activation_matrix_execution/run.py", "combined_original_execution_spec_gate", RUNNER)
    output.mkdir(parents=True)
    (output / "specs").mkdir()
    specs = []

    def source_role(path):
        return dict(path=path.relative_to(ROOT).as_posix(), sha256=d.sha(d.read(path)))

    for key, role in (("logsigmoid", "main"), ("softsign", "main"), ("tanhshrink", "main"),
                      ("logsigmoid", "lifecycle"), ("logsigmoid", "backward_resource")):
        row = components[key]
        kind = "backward-resource" if role == "backward_resource" else role
        label = key + "-" + kind
        live = output / label
        worker = d.generated_path(key, role, row)
        main = d.generated_path(key, "main", row)
        qualifier = source_role(worker)
        own_flag = "--expected-qualifier-sha256" if role == "main" else "--expected-resource-qualifier-sha256"
        argv = [str(python), "-I", "-B", str(worker),
                "--build", locked["builds"][0]["directory"], "--second-build", locked["builds"][1]["directory"],
                "--expected-first-build-sha256", locked["builds"][0]["sha256"],
                "--expected-second-build-sha256", locked["builds"][1]["sha256"],
                "--expected-qualifier-sha256", source_role(main)["sha256"],
                "--output", str(live / "qualification"), "--oracle-lock", str(args.oracle_lock.absolute())]
        if role != "main":
            argv.extend((own_flag, qualifier["sha256"]))
        component_folder = HERE.parent / row["folder"]
        preloads = [source_role(component_folder / "cases.py")]
        if role != "main":
            preloads.append(source_role(main))
        additional = [source_role(HERE / name) for name in
                      ("derive_components.py", "qualification-contract.json", "component-observers.json")]
        additional.extend(source_role(component_folder / entry["file"]) for entry in row["roles"].values())
        additional.extend(source_role(component_folder / name) for name in row["data_inputs"] if name != "cases.py")
        additional.append(source_role(HERE.parent / "parameterized_elu_layout_f32/cases.py"))
        expected = dict(row[role + "_expected"])
        suffix = {"main": "strict-main-matrix.v1", "lifecycle": "lifecycle-resource.v1",
                  "backward_resource": "backward-resource.v1"}[role]
        expected.update(schema="heptatorch.integrated-activation1052." + key + "." + suffix,
                        functions=actual["functions"])
        if role == "main":
            expected.update(finite_relative_tolerance=2e-6, finite_absolute_tolerance=2e-7,
                            zero_classification_and_sign_exact=True)
        spec = dict(schema=runner.SPEC_SCHEMA, label="integrated1052-" + label, kind=kind,
            argv=argv, environment=dict(runner.CLEAN,
                TORCHINDUCTOR_CACHE_DIR=str(live / "qualification/torchinductor-cache")),
            timeout_seconds=args.timeout_seconds, qualifier=qualifier, qualifier_sha_argument=own_flag,
            source_callback=source_role(HERE / "admission.py"), preload_sources=preloads,
            additional_sources=additional, builds=locked["builds"], source_sha256=actual["source_sha256"],
            native_sha256=actual["native_sha256"], functions=actual["functions"], expected_report_fields=expected)
        runner.validate_spec(spec, live)
        raw = (json.dumps(spec, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        path = output / "specs" / (label + ".json")
        with path.open("xb") as stream:
            stream.write(raw)
        specs.append(dict(component=key, role=role, path=str(path), sha256=d.sha(raw),
                          output=str(live), process_output=str(output / (label + "-process"))))
    result = dict(schema="heptatorch.integrated-activation1052.execution-specs.v1",
        status="PASS_ALL_COMPLETE_EXECUTION_SPECS_ONLY", qualification_contract_sha256=args.expected_contract_sha256,
        actual=actual, specs=specs, all_three_complete_main_matrices=True,
        original_component_lifecycle_and_resource_gates_retained=True, native_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with (output / "specs.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], complete_gates=len(specs), output=str(output))), flush=True)


if __name__ == "__main__":
    main()
