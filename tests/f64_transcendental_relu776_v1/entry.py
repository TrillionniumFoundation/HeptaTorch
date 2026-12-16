#!/usr/bin/env python3
"""Run the unchanged fifteen-unary776 driver with full paired2448 image admission."""
import argparse
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admission as image
BASIS_PATH = HERE.parent / "triangle_write_views_typedrelu776_unary15_successor_v1/entry.py"
BASIS_SHA = "8de2e7f22f41c324a13fb4acdc5b306a3d92c99801fc87c20e4cd003814d7a9c"
UNARY_SHA = "95f4d7e064b64a076820a19a7115e89c4a5ea008096f2fd75684bad4d1eeb749"
image.need(image.identity(BASIS_PATH.read_bytes())["sha256"] == BASIS_SHA, "whole original unary15 gate producer")
spec = importlib.util.spec_from_file_location("f64_2448_retained_unary15_basis", BASIS_PATH)
basis = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = basis
spec.loader.exec_module(basis)
base = basis.base
PINS = basis.PINS

def planned(repository):
    body, proof = basis.derive(repository)
    result = dict(schema="heptatorch.f64-transcendental-2448.retained-unary15-driver.v1",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        complete_predecessor_driver_bytes_unchanged=True,
        numerical_source_modified_for_2448=False, previous_PASS_transferred=False,
        original_failure_reclassified=False,
        complete_original_basis=dict(path=str(BASIS_PATH), **base.identity(base.read(BASIS_PATH, BASIS_SHA))),
        retained_driver=base.identity(body), source_derivation=proof,
        image_admission="all original2448 paired products, processes and complete2436 source inverse")
    return {"retained-unary15-driver.py": body, "retained-unary15-driver-inverse.json": image.json_bytes(result)}

def install(config_path):
    profile = image.Profile(config_path)
    for name, raw in planned(profile.repository).items():
        profile.retain(name, raw)
    for relative, pin in PINS.items():
        base.read(profile.repository / relative, pin)
    sys.path.insert(0, str(profile.repository / "tests"))
    numeric_folder = profile.repository / "tests/numeric_predicates"
    numeric = base.module(base.read(numeric_folder / "__init__.py", PINS["tests/numeric_predicates/__init__.py"]),
        numeric_folder / "__init__.py", "numeric_predicates",
        dict(__path__=[str(numeric_folder)], __package__="numeric_predicates"))
    for name in ("cases", "evidence", "native", "run"):
        component = base.module(base.read(numeric_folder / (name + ".py"), PINS["tests/numeric_predicates/" + name + ".py"]),
            numeric_folder / (name + ".py"), "numeric_predicates." + name, dict(__package__="numeric_predicates"))
        setattr(numeric, name, component)
    folder = profile.repository / "tests/typed_relu"
    package = base.module(base.read(folder / "__init__.py", PINS["tests/typed_relu/__init__.py"]),
        folder / "__init__.py", "typed_relu", dict(__path__=[str(folder)], __package__="typed_relu"))
    package.cases = base.module(base.read(folder / "cases.py", PINS["tests/typed_relu/cases.py"]),
        folder / "cases.py", "typed_relu.cases", dict(__package__="typed_relu"))
    unary_path = BASIS_PATH.with_name("unary_controls.py")
    unary_controls = base.module(base.read(unary_path, UNARY_SHA), unary_path, "typed_relu_unary_controls")
    def admit(build, bind, build_sha=None):
        result = profile.admit_build(build, bind, build_sha)
        for relative, pin in PINS.items():
            bind(profile.repository / relative, pin)
        bind(BASIS_PATH, BASIS_SHA)
        bind(unary_path, UNARY_SHA)
        return result
    driver = base.module(basis.derive(profile.repository)[0], folder / "run.py", "typed_relu.run",
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit), unary_controls=unary_controls,
             __package__="typed_relu"))
    package.run = driver
    return image, profile, driver, package, numeric.native

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all unchanged Typed_ReLU predicates enabled with isolated host imports")
    admission, profile, driver, reference, native = install(args.admission_config)
    inputs = driver.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    sys.argv = [str(driver.__file__)] + rest
    result = driver.main()
    inputs.recheck()
    return result

if __name__ == "__main__":
    raise SystemExit(main())
