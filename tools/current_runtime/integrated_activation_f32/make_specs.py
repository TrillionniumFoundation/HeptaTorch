#!/usr/bin/env python3
"""Freeze fresh execution specs for the complete1027 activation matrices."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4"
FAMILIES = {
    "softplus": ("softplus_cpu_f32", 2984, 2216),
    "silu": ("silu_fma_f32", 820, 772),
    "composition": ("integrated_activation_f32", 450, 450),
}
CLEAN = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
             ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
             MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def role(path):
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-pair", "oracle-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--components", nargs="+", choices=tuple(FAMILIES), default=list(FAMILIES))
    args = parser.parse_args()
    pair = args.build_pair.resolve(strict=True)
    output = args.output.resolve()
    if output.exists() or output.is_relative_to(ROOT):
        raise ValueError("fresh external execution directory required")
    builds = [pair / name for name in ("native-1", "native-2")]
    receipts = [json.loads((path / "build.json").read_bytes()) for path in builds]
    for item in receipts:
        if not (item["status"] == "PASS_NATIVE_BUILD_ONLY" and item["source_sha256"] == SOURCE
                and item["functions"] == 1027 and item["objects_reused"] is False):
            raise ValueError("actual newly compiled complete1027 image required")
    if any(receipts[0][key] != receipts[1][key] for key in ("source_sha256", "native_sha256", "units")):
        raise ValueError("both actual complete builds must agree")
    output.mkdir(parents=True)
    specs = output / "specs"
    specs.mkdir()
    for component in args.components:
        folder, cases, backwards = FAMILIES[component]
        worker = HERE / ("qualify_" + component + ".py")
        live = output / component
        argv = [str(args.oracle_python.absolute()), "-I", "-B", str(worker),
                "--build", str(builds[0]), "--second-build", str(builds[1]),
                "--expected-first-build-sha256", sha(builds[0] / "build.json"),
                "--expected-second-build-sha256", sha(builds[1] / "build.json"),
                "--expected-qualifier-sha256", sha(worker), "--output", str(live / "qualification"),
                "--oracle-lock", str(args.oracle_lock.absolute())]
        case_path = HERE.parent / folder / ("composition_cases.py" if component == "composition" else "cases.py")
        preloads = [case_path, HERE.parent / "parameterized_elu_layout_f32/cases.py"]
        additional = []
        if component == "composition":
            preloads.extend([HERE.parent / "softplus_cpu_f32/qualify_main.py",
                             HERE.parent / "canonical1009_activations/qualify_composition.py"])
        else:
            preloads.append(HERE / "derive_main.py")
            additional.extend([HERE.parent / folder / "qualify_main.py",
                               HERE.parent / folder / "oracle-contract.json"])
        spec = dict(schema="heptatorch.activation-matrix.execution-spec.v1",
            label="integrated1027-" + component, kind="main", argv=argv,
            environment=dict(CLEAN, TORCHINDUCTOR_CACHE_DIR=str(live / "qualification/torchinductor-cache")),
            timeout_seconds=7200, qualifier=role(worker), qualifier_sha_argument="--expected-qualifier-sha256",
            source_callback=role(HERE / "project.py"), preload_sources=[role(path) for path in preloads],
            additional_sources=[role(path) for path in additional],
            builds=[dict(directory=str(path), sha256=sha(path / "build.json")) for path in builds],
            source_sha256=SOURCE, native_sha256=receipts[0]["native_sha256"], functions=1027,
            expected_report_fields=dict(schema="heptatorch.integrated-activations-f32." + component + ".strict-main-matrix.v1",
                status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=cases, first_backwards=backwards))
        path = specs / (component + ".json")
        path.write_text(json.dumps(spec, sort_keys=True, indent=2) + "\n")
        print(json.dumps(dict(component=component, spec=str(path), spec_sha256=sha(path), output=str(live),
                              actual_execution_completed=False)), flush=True)


if __name__ == "__main__":
    main()
