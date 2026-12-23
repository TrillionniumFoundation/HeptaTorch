#!/usr/bin/env python3
"""Physical source-only admission and rejection controls; never execute native or Torch."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repository, native = args.repository.resolve(), args.build_directory.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(repository / "tests/current_runtime_original35"))
    import binding
    import constructor_transition
    project = load(HERE / "project.py", "constructor933_controlled_projection")
    inputs = binding.Inputs()
    inputs.bind(Path(__file__).resolve())
    data = project.contract(inputs.bind)
    runtime_path = repository / "tools/current_runtime/canonical933_admission/runtime.py"
    runtime = project.load(runtime_path, inputs.bind(runtime_path), "constructor933_control_build")
    built, canonical, inverse = runtime.bind_actual_build(native, inputs)
    raw_build = inputs.bind(native / "build.json", project.BUILD)
    actual_raw = inputs.bind(native / "runtime.hepta", project.SOURCE)
    actual = project.parse_functions(actual_raw, 933)
    historical = project.parse_functions(canonical, 800)
    profile = json.loads(inputs.bind(repository / data["profile"]["relative"], project.PROFILE_SHA))
    names = tuple(data["constructor_names"])
    pins, positive = project.checked_transition(
        built, actual, profile["function_pins"], names, repository, native,
        inputs, constructor_transition.checked_transition)
    assert len(pins) == 20 and positive["selected_whole_bodies"] == 27
    observer_raw = inputs.bind(repository / project.TARGET, project.OBSERVER_SHA)
    derived, proof = project.apply(observer_raw)
    assert project.restore(derived, proof) == observer_raw
    (args.output / "observer-derived.py").write_bytes(derived)
    (args.output / "observer-derivation.json").write_text(
        json.dumps(proof, indent=2, sort_keys=True) + "\n")
    controls = []

    def reject(name, operation):
        try:
            operation()
        except (ValueError, AssertionError) as error:
            controls.append(dict(name=name, status="REJECTED", exception=type(error).__name__,
                                 message=str(error)))
        else:
            raise AssertionError("source admission accepted " + name)

    def altered_build(key, value):
        other = dict(built)
        other[key] = value
        return other

    for label, key, value in (
        ("unknown-actual-image", "native_sha256", "0" * 64),
        ("unknown-actual-source", "source_sha256", "0" * 64),
        ("wrong-actual-function-count", "functions", 800),
        ("wrong-actual-object-count", "units_planned", 15),
    ):
        reject(label, lambda key=key, value=value:
               project.fixed_build(altered_build(key, value), raw_build))
    reject("changed-build-json-bytes", lambda: project.fixed_build(built, raw_build + b"\n"))

    def admission_with_bodies(bodies):
        return project.checked_transition(built, bodies, profile["function_pins"], names,
                                          repository, native, inputs,
                                          constructor_transition.checked_transition)

    missing = dict(actual)
    del missing["linear"]
    reject("missing-passed-constructor-body", lambda: admission_with_bodies(missing))
    extra = dict(actual, unknown_constructor=b"unregistered body")
    reject("extra-passed-native-body", lambda: admission_with_bodies(extra))
    changed = dict(actual)
    changed["linear"] += b"\n"
    reject("changed-passed-constructor-body", lambda: admission_with_bodies(changed))

    def domain(a=actual, h=historical, p=profile["function_pins"], n=names):
        return project.semantic_domain(a, h, p, n, profile, data)

    reject("narrowed-constructor-domain", lambda: domain(n=names[:-1]))
    reject("reordered-constructor-domain", lambda: domain(n=tuple(reversed(names))))
    changed_pins = dict(profile["function_pins"], linear="0" * 64)
    reject("changed-published-constructor-pin", lambda: domain(p=changed_pins))
    extra_pins = dict(profile["function_pins"], unregistered_pin="0" * 64)
    reject("changed-complete-published-profile-domain", lambda: domain(p=extra_pins))
    missing_helper = dict(historical)
    del missing_helper["normalization_output_layout"]
    reject("missing-historical-layout-helper", lambda: domain(h=missing_helper))
    changed_helper = dict(actual)
    changed_helper["linear_bias_output_version"] += b"\n"
    reject("changed-actual-linear-version-helper", lambda: domain(a=changed_helper))
    changed_viewinfo = dict(actual)
    changed_viewinfo["to_view_base_release"] += b"\n"
    reject("changed-actual-viewinfo-release", lambda: domain(a=changed_viewinfo))
    both_actual, both_historical = dict(actual), dict(historical)
    both_actual["linear"] += b"\n"
    both_historical["linear"] = both_actual["linear"]
    reject("same-mutated-constructor-in-both-sources",
           lambda: domain(a=both_actual, h=both_historical))
    bad_inverse = dict(inverse, whole_source_inverse_exact=False)
    reject("incomplete-source-inverse", lambda: project.lineage(bad_inverse, canonical))
    reject("changed-restored-canonical-bytes", lambda: project.lineage(inverse, canonical + b"\n"))
    reject("mutated-observer-outside-admission-site",
           lambda: project.apply(observer_raw + b"\n"))
    reject("duplicated-observer-admission-site",
           lambda: project.apply(observer_raw + project.BEFORE.encode()))
    reject("mutated-derived-observer-outside-admission-site",
           lambda: project.restore(derived + b"\n", proof))
    wrong_proof = dict(proof, derived_sha256="0" * 64)
    reject("wrong-observer-derivation-receipt",
           lambda: project.restore(derived, wrong_proof))

    def false_original(*args, **kwargs):
        return {}, None

    reject("unregistered-original-transition-callable",
           lambda: project.checked_transition(
               built, actual, profile["function_pins"], names, repository, native,
               inputs, false_original))
    assert len(controls) == 23 and all(row["status"] == "REJECTED" for row in controls)
    unchanged = inputs.recheck()
    assert unchanged == [], unchanged
    report = dict(
        schema="heptatorch.canonical933-original35-constructor-source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", positive_source_admission=positive,
        source_refusal_controls=len(controls), controls=controls,
        observer_derivation=proof, source_inputs=inputs.records,
        all_inputs_unchanged=True, original_constructor_transition_unchanged=True,
        original_physical_domain_still_required=data["physical_domain"],
        current35_numeric_cases_executed=0, native_execution_performed=False,
        Torch_executed=False, numerical_qualification_transferred=False,
        qualification_requires_fresh_original35_native_reference_and_physical_observations=True,
    )
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    path = args.output / "report.json"
    path.write_bytes(raw)
    print(json.dumps(dict(status=report["status"], source_refusal_controls=len(controls),
                          selected_whole_bodies=27, actual_source_sha256=project.SOURCE,
                          actual_native_sha256=project.IMAGE, path=str(path),
                          bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                          native_execution_performed=False)), flush=True)


if __name__ == "__main__":
    main()
