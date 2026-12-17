#!/usr/bin/env python3
"""Admit strict2662 while retaining the entire original Half logical gate."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_successor
IMAGE_PATH = Path("/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py")
IMAGE_SHA = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec = importlib.util.spec_from_file_location("half_logical_exact2662_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
PINS = {
    "tests/half_logical/__init__.py": "4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb",
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/half_logical/reference.py": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528",
    "tests/half_logical/run.py": "f358bc08f4d35ad48c16ebd024f2341fb4bde8a8f58cab2746635912a0fc7199",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
}
NEW_PROFILE = b'''def profile(repository, build, build_sha, inputs):
    result = EXACT_PROFILE.admit_build(build, inputs.bind, build_sha)
    require(result['source_sha256'] == EXACT_PROFILE.SOURCE
            and result['native_sha256'] == EXACT_PROFILE.IMAGE
            and result['functions'] == 2662 and len(result['units']) == 51,
            'complete actual strict2662 paired source/ELF/product/process admission')
    for file in sorted((repository / 'tests/half_logical').glob('*.py')):
        inputs.bind(file)
    return result
'''


def derive(repository):
    path = Path(repository) / "tests/half_logical/run.py"
    raw = base.read(path, PINS["tests/half_logical/run.py"])
    body, proof = base.edited(raw, [(base.function_span(raw, "profile"), NEW_PROFILE.rstrip(b"\n"), 1,
        "select complete common2662 image admission only"),
        (b"ROOT = Path(__file__).resolve().parents[2]", b"ROOT = EXACT_PROFILE.repository", 1,
        "explicit actual producer repository for the physical derived driver")], allowed_functions={"profile"})
    for name in ("qualify", "main"):
        base.need(base.function_span(body, name) == base.function_span(raw, name),
                  "entire original native/pure gate function remains byte-identical: " + name)
    proof.update(original_path="tests/half_logical/run.py", actual_source_sha256=image.SOURCE,
        actual_native_sha256=image.IMAGE, original_cases_values_controls_Owner_and_error_predicates_unchanged=True,
        original_264_reference_and_12_transactions_unchanged=True,
        original_native_reference_and_transport_modules_unchanged=True, previous_PASS_transferred=False)
    return body, proof


def planned(repository):
    body, proof = image.derive()
    result = {"exact2662-derived-profile.py": body, "exact2662-profile-inverse.json": image.json_bytes(proof)}
    body, proof = derive(repository)
    result.update({"half-logical-original-run.py": body, "half-logical-original-run-inverse.json": image.json_bytes(proof)})
    return result


def install(config_path):
    verify_successor.verify()
    admission = image.install(config_path)
    profile = admission.Profile(config_path)
    config = profile.config
    for name, raw in planned(profile.repository).items():
        pin = config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
            and base.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
            and base.read(path, pin["sha256"]) == raw
            and config["producers"][str(path)] == base.identity(raw), "whole regenerated original Half admission source")
        profile.retain(name, raw)
    folder = profile.repository / "tests/half_logical"
    package = base.module(base.read(folder / "__init__.py", PINS["tests/half_logical/__init__.py"]),
        folder / "__init__.py", "half_logical", dict(__path__=[str(folder)], __package__="half_logical"))
    reference = base.module(base.read(folder / "reference.py", PINS["tests/half_logical/reference.py"]),
        folder / "reference.py", "half_logical.reference", dict(__package__="half_logical"))
    package.reference = reference
    native = base.module(base.read(folder / "native.py", PINS["tests/half_logical/native.py"]),
        folder / "native.py", "half_logical.native", dict(__package__="half_logical"))
    package.native = native
    driver = base.module(derive(profile.repository)[0], Path(config["executed_derivations"]["half-logical-original-run.py"]["path"]), "half_logical.run",
        dict(EXACT_PROFILE=profile, __package__="half_logical"))
    package.run = driver
    return admission, profile, driver, reference, native


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, driver, reference, native = install(args.admission_config)
    inputs = driver.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    sys.argv = [str(driver.__file__)] + rest
    result = driver.main()
    inputs.recheck()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
