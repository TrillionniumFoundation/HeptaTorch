#!/usr/bin/env python3
"""Capture a pinned native candidate against the unchanged view/edge observers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys

SOURCES = {
    "observe.py": {"bytes": 12734, "sha256": "871e25b275505d1abc12ff3bb3a936dfd9a286df25c38b133163205e8f9be7ce"},
    "observe_controls.py": {"bytes": 8167, "sha256": "666a88b5f23ea1cfc9e565b12fa85e373e04232be87b0dba0be7844571bce620"},
    "run.py": {"bytes": 7026, "sha256": "20e4dfdc238da27a5bcd5ad767067d6307fe050867c99265abe8162ada8a3dc3"},
}


def main():
    p = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    p.add_argument("--sources", type=Path, required=True)
    p.add_argument("--profile", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert sys.version_info[:2] == (3, 12) and not args.output.exists()
    spec = importlib.util.spec_from_file_location("fixed_no_grad_capture", args.sources / "run.py")
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    assert base.pin((args.sources / "run.py").read_bytes()) == SOURCES["run.py"]
    output, inputs = args.output.absolute(), {}
    profile_raw = base.read(args.profile, inputs)
    profile = json.loads(profile_raw)
    assert profile["schema"] == "heptatorch.no-grad-native-profile.v1"
    suite = profile["suite"]
    assert suite in ("view32", "controls24")
    source = base.read(Path(__file__), inputs)
    base.save(output / "source" / "run_variant.py", source)
    base.save(output / "profile.json", profile_raw)
    for name, expected in SOURCES.items():
        base.save(output / "source" / name, base.read(args.sources / name, inputs, expected))
    binary = Path(profile["binary"])
    native = base.read(binary, inputs, profile["native"])
    bindings = Path(profile["bindings"])
    modules = profile["modules"]
    assert len(modules) == 13 and {path.name for path in (bindings / "heptatorch").glob("*.py")} == set(modules)
    for name, expected in modules.items():
        assert Path(name).name == name and name.endswith(".py")
        base.save(output / "client" / "heptatorch" / name, base.read(bindings / "heptatorch" / name, inputs, expected))
    base.read(Path(sys.executable), inputs)
    script_name = "observe.py" if suite == "view32" else "observe_controls.py"
    script = str(output / "source" / script_name)
    extra = [] if suite == "view32" else ["--observer", str(output / "source" / "observe.py")]
    reference_record = profile.get("reference")
    reference_output = output / "reference" / "results.json"
    if reference_record is not None:
        reference = base.read(Path(reference_record["path"]), inputs, reference_record)
        value = json.loads(reference)
        assert value["backend"] == "torch" and value["source"] == SOURCES[script_name]
        assert value["torch_version"] == "2.15.0+cpu" and value["torch_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        base.save(reference_output, reference)
    for path in sorted(output.rglob("*")):
        if path.is_file():
            base.read(path, inputs)
    base.save(output / "inputs-before.json", inputs)
    native_command = [sys.executable, "-I", "-S", "-B", script, *extra, "--backend", "native",
                      "--bindings", str(output / "client"), "--binary", str(binary.resolve(strict=True)),
                      "--expected-sha256", profile["native"]["sha256"], "--output", str(output / "candidate")]
    requests = [("native", native_command)]
    if reference_record is None:
        requests.insert(0, ("reference", [sys.executable, "-I", "-B", script, *extra, "--backend", "torch",
                                        "--output", str(output / "reference")]))
    with ThreadPoolExecutor(max_workers=len(requests)) as pool:
        futures = [pool.submit(base.run_step, output, name, command) for name, command in requests]
        steps = [future.result() for future in futures]
    comparison = None
    if all(row["exit_code"] == 0 and not row["timed_out"] and row["stderr"]["bytes"] == 0 for row in steps):
        command = [sys.executable, "-I", "-S", "-B", script, *extra,
                   "--reference", str(reference_output), "--candidate", str(output / "candidate" / "results.json"),
                   "--output", str(output / "comparison")]
        steps.append(base.run_step(output, "comparison", command))
        if (output / "comparison" / "report.json").is_file():
            comparison = json.loads((output / "comparison" / "report.json").read_bytes())
    for path, expected in list(inputs.items()):
        base.read(Path(path), inputs, expected)
    base.save(output / "inputs-after.json", inputs)
    status = "PASS" if comparison is not None and comparison["status"] == "PASS" else "FAIL"
    report = {"schema": "heptatorch.no-grad-native-variant.capture.v1", "status": status,
              "suite": suite, "cases": 32 if suite == "view32" else 24,
              "profile": base.pin(profile_raw), "sources": SOURCES, "controller": base.pin(source),
              "native": base.pin(native), "modules": modules, "steps": steps,
              "all_input_identities_unchanged": True, "actual_native_executed": True,
              "actual_reference_executed": reference_record is None,
              "reference_results": base.pin(reference_output.read_bytes()) if reference_output.exists() else None,
              "exact_matching_observations": comparison["matching_observations"] if comparison else None,
              "lifecycle_failures": comparison["lifecycle_failures"] if comparison else None,
              "comparison": base.pin((output / "comparison" / "report.json").read_bytes()) if comparison else None,
              "old_counterexample_0016_identity_recovered": False, "full_pytorch_rewrite_complete": False}
    base.save(output / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
