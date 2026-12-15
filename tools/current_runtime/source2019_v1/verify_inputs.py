#!/usr/bin/env python3
"""Verify a fresh fixed source build and controls for its complete input binding."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    spec = importlib.util.spec_from_file_location("source2019_input_bindings", HERE / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report_path = args.build_directory / "report.json"
    report = json.loads(report_path.read_bytes())
    assert report["status"] in ("PASS_COMPLETE_SOURCE_BUILD_ONLY", "PASS_NATIVE_BUILD_ONLY")
    assert report["functions"] == 2019 and report["source"] == dict(
        bytes=6327497, sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
    assert report["all_inputs_unchanged"] and report["all_bound_constructor_package_censuses_unchanged"]
    module.InputBindings(dict(report["inputs"]), dict(report["constructor_packages"])).recheck()
    assert module.identity(args.build_directory / "aggregate.hepta") == report["source"]
    assert str(HERE / "build.py") in report["inputs"]
    assert module.identity(HERE / "build.py") == report["inputs"][str(HERE / "build.py")]
    pipeline = json.loads((HERE.parent / "rankn_source_pipeline_v1/manifest.json").read_bytes())
    assert report["pipeline_repository_inputs_bound"] == len(pipeline["repository_inputs"])
    for relative, expected in pipeline["repository_inputs"].items():
        assert report["inputs"][str(ROOT / relative)] == {k: expected[k] for k in ("bytes", "sha256")}
    constructors = {str(Path(row["argv"][4]).parent) for row in report["processes"] if row["stage"] != "native"}
    assert constructors <= set(report["constructor_packages"])

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    original = HERE.parent / "rankn_as_strided_vjp_base_overlap_v1/admit.hepta"
    raw = original.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "f4010d421593ba36b406fb5de987cec00ec83f02e1f4543667d14e5f132c8125"
    controls = []
    for mode in ("changed_kernel", "missing_kernel", "additional_kernel", "changed_rebind"):
        folder = output / mode
        folder.mkdir()
        kernel = folder / "admit.hepta"
        kernel.write_bytes(raw)
        inputs, packages = {}, {}
        binding = module.InputBindings(inputs, packages)
        binding.package(folder)
        binding.recheck()
        original_bindings = json.loads(json.dumps(inputs))
        if mode in ("changed_kernel", "changed_rebind"):
            kernel.write_bytes(raw[:-1] + b" ")
        elif mode == "missing_kernel":
            kernel.unlink()
        else:
            (folder / "unreported.hepta").write_bytes(raw)
        error = None
        try:
            if mode == "changed_rebind":
                binding.bind(kernel)
            else:
                binding.recheck()
        except ValueError as exc:
            error = str(exc)
        assert error is not None, mode
        assert inputs == original_bindings, "failed checks must not overwrite a prior identity"
        controls.append(dict(mode=mode, status="PASS_REJECTED_INPUT_CHANGE", message=error,
                             original_bindings=original_bindings))

    observed = dict(schema="heptatorch.source2019.input-bindings-observed.v1",
        status="PASS_FIXED_SOURCE_AND_COMPLETE_DECLARED_INPUT_CHECKS",
        source=report["source"], complete_build_report=dict(path=str(report_path), **module.identity(report_path)),
        coordinator=dict(path=str(HERE / "build.py"), **module.identity(HERE / "build.py")),
        verification_producer=dict(path=str(Path(__file__).resolve()), **module.identity(Path(__file__).resolve())),
        bound_inputs=len(report["inputs"]), constructor_packages=len(report["constructor_packages"]),
        pipeline_repository_inputs=report["pipeline_repository_inputs_bound"],
        all_complete_bound_inputs_rechecked=True, every_direct_constructor_package_bound=True,
        negative_controls=controls, original_kernel=dict(path=str(original), **module.identity(original)),
        source_constructors_modified=False, native_application_built=report["native_application_built"],
        runtime_qualified=False, all_transitive_constructor_inputs_discovered=False)
    (output / "report.json").write_text(json.dumps(observed, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: observed[k] for k in ("status", "bound_inputs", "constructor_packages", "pipeline_repository_inputs")}), flush=True)


if __name__ == "__main__":
    main()
