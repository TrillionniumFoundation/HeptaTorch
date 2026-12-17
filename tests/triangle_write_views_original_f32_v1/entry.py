#!/usr/bin/env python3
"""Run the unchanged F32 gate with the independently admitted exact2350 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"
IMAGE_PIN = "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
spec = importlib.util.spec_from_file_location("exact2350_f32_image_admission", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
image.base.read(IMAGE_PATH, IMAGE_PIN)
F32 = "aa651981efd9e8478b2097d3657471d67d2e84ca57c613be95f2b0a02ebf54b7"
REPLAY = "19f4cb9c6ceab4a0d652b2046901bec630b778696bca2eefd6946bbb6c0ede47"


def derive_native():
    raw = image.base.read(image.COMMON / "f32.py", F32)
    before = b'return admission.module(driver, Path(__file__).resolve(), "integrated2322_original_f32_driver",'
    after = b'return admission.module(driver, EXACT2350_ENTRY, "exact2350_original_f32_driver",'
    body, proof = image.base.edited(raw, [(before, after, 1,
        "propagate the exact2350 admission to every unchanged original native worker")],
        allowed_functions={"setup"})
    proof.update(schema="heptatorch.write-views2350.original-f32-worker-admission-inverse.v1",
        complete_frozen2322_file_recovered=True, original_numerical_owner_error_or_case_predicates_modified=False,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, actual_functions=2350,
        accepted_parent_mode=image.MODE, inherited_PASS_transferred=False)
    return body, proof


def derive_replay():
    raw = image.base.read(image.COMMON / "f32_replay.py", REPLAY)
    body, proof = image.base.edited(raw, [
        (b"require(FUNCTIONS == 2322 and UNITS == 42 and sha(source800) == ORIGINAL800_SOURCE",
         b"require(FUNCTIONS == 2350 and UNITS == 42 and sha(source800) == ORIGINAL800_SOURCE", 1,
         "bind the actual2350 build count while preserving the complete original800 source inverse"),
        (b"PASS_COMPLETE_ORIGINAL_F32_17_2322_QUALIFICATION_AND_OWNER_REPLAY",
         b"PASS_COMPLETE_ORIGINAL_F32_17_2350_QUALIFICATION_AND_OWNER_REPLAY", 1,
         "label the separate actual2350 pure result"),
    ], allowed_functions={"qualifier", "main"})
    proof.update(schema="heptatorch.write-views2350.original-f32-pure-admission-inverse.v1",
        complete_frozen2322_file_recovered=True, original_numerical_owner_error_or_case_predicates_modified=False,
        original_complete_owner_replay_function_unchanged=True, original_cases=17,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, actual_functions=2350,
        accepted_parent_mode=image.MODE, inherited_PASS_transferred=False)
    return body, proof


def planned():
    rows = {}
    for name, make in (("exact2350-derived-profile", image.derive),
                       ("f32-image-worker", derive_native), ("f32-image-read", derive_replay)):
        body, proof = make()
        rows[name + ".py"] = body
        proof_name = "exact2350-profile-inverse.json" if name == "exact2350-derived-profile" else name + "-inverse.json"
        rows[proof_name] = image.json_bytes(proof)
    return rows


def checked(config, name, raw):
    entry = config["executed_derivations"][name]
    path = Path(entry["path"]).resolve(strict=True)
    image.base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
        and image.base.identity(raw) == {key: entry[key] for key in ("bytes", "sha256")}
        and config["producers"][str(path)] == image.base.identity(raw)
        and image.base.read(path, entry["sha256"]) == raw,
        "whole regenerated executed F32 admission bytes are bound: " + name)


def install(config_path):
    admission = image.install(config_path)
    config = json.loads(admission.read(config_path))
    body, proof = derive_native()
    checked(config, "f32-image-worker.py", body)
    checked(config, "f32-image-worker-inverse.json", image.json_bytes(proof))
    module = admission.module(body, image.COMMON / "f32.py", "f32",
                              dict(EXACT2350_ENTRY=Path(__file__).resolve()))
    return admission, module


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--pure", action="store_true")
    args, rest = parser.parse_known_args()
    admission, driver = install(args.admission_config)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "isolated unoptimized original F32 execution")
    if args.pure:
        config = json.loads(admission.read(args.admission_config))
        body, proof = derive_replay()
        checked(config, "f32-image-read.py", body)
        checked(config, "f32-image-read-inverse.json", image.json_bytes(proof))
        driver = admission.module(body, image.COMMON / "f32_replay.py", "exact2350_original_f32_pure")
    sys.argv = [str(Path(__file__).resolve()), "--admission-config", str(args.admission_config)] + rest
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
