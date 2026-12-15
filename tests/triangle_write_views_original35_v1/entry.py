#!/usr/bin/env python3
"""Select the exact2350 image before loading unchanged historical gate code."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import image

LEGACY = "1ced35371cf8743bf359098524ce52abf9c1eebe417f03e85c8fa66a44fe0773"
LEGACY_READ = "c2ee7a2636c086a8ceb8a826e14d68661b0c82b9751117a60f3fc1351e95be54"
SUM_SOURCE = "fb3c52d1742a1965114cd22e278d86507454ca32a0ef75ed8a09b067402e387a"
SUM_READ = "d9d553a2f13d4533c01192fdbb3c9ad98a2f2c4d842b69accf482c52ee747159"


def derive_sum_source():
    raw = image.base.read(image.SUM32 / "source.py", SUM_SOURCE)
    body, proof = image.base.edited(raw, [
        (b"image_identity_bound_by_complete_default_chain=True",
         b"image_identity_bound_by_complete_default_chain=False,\n"
         b"        image_identity_bound_by_complete_provided_parent=True", 1,
         "describe the actually executed provided2330 admission without claiming the default parent rebuild"),
        (b"driver.admit_sources(args, checks, inputs, 2322)",
         b"driver.admit_sources(args, checks, inputs, 2350)", 1,
         "prepare the same source-only Owner adapter for the actual2350 function identity"),
    ], allowed_functions={"original_gate", "prepare"})
    proof.update(schema="heptatorch.write-views2350.original-sum32-source-admission-inverse.v1",
        actual_functions=2350, accepted_parent_mode=image.MODE,
        numerical_owner_error_or_case_predicates_modified=False,
        original_reference_population_modified=False, inherited_PASS_transferred=False)
    return body, proof


def derive_sum_reader():
    raw = image.base.read(image.SUM32 / "read.py", SUM_READ)
    body, proof = image.base.edited(raw, [
        (b"admission = ci_admission.install(args.admission_config)",
         b"admission = EXACT_IMAGE_ADMISSION", 1,
         "use the explicit already-installed exact2350 admission"),
        (b'source = admission.module(source_raw, source_path, "sum32_pure_original_sources")',
         b'source = EXACT_SUM32_SOURCE(args.admission_config, source_path, source_raw)', 1,
         "use the wholly inverted provided-parent source admission metadata"),
        (b"driver.admit_sources(original_args, derived, inputs, 2322)",
         b"driver.admit_sources(original_args, derived, inputs, 2350)", 1,
         "reproduce the exact same2350 Owner observer bytes as the native driver"),
        (b"owner.bind_profile(admission.SOURCE, admission.IMAGE, 2322)",
         b"owner.bind_profile(admission.SOURCE, admission.IMAGE, 2350)", 1,
         "bind the actual2350 Owner profile without changing its assertions"),
        (b"heptatorch.integrated2322.original-sum32.complete-owner-replay.v1",
         b"heptatorch.write-views2350.original-sum32.complete-owner-replay.v1", 1,
         "identify the new same-image pure replay separately from frozen2322 records"),
    ], allowed_functions={"main"})
    proof.update(schema="heptatorch.write-views2350.original-sum32-pure-image-inverse.v1",
        actual_functions=2350, source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        original_cases=32, original_reference_events=626,
        original_numerical_owner_error_case_or_population_predicates_modified=False,
        complete_original_pure_reader_recovered=True, inherited_PASS_transferred=False)
    return body, proof


def planned(group):
    body, proof = image.derive()
    result = {"exact2350-derived-profile.py": body,
              "exact2350-profile-inverse.json": image.json_bytes(proof)}
    if group == "sum32":
        for stem, function in (("sum32-image-source", derive_sum_source),
                               ("sum32-image-read", derive_sum_reader)):
            body, proof = function()
            result[stem + ".py"] = body
            result[stem + "-inverse.json"] = image.json_bytes(proof)
    return result


def checked_derivation(config_path, name, raw):
    config = json.loads(image.base.read(config_path))
    pin = config["executed_derivations"][name]
    path = Path(pin["path"]).resolve(strict=True)
    image.base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
        and image.base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")}
        and image.base.read(path, pin["sha256"]) == raw
        and config["producers"][str(path)] == image.base.identity(raw),
        "complete regenerated executable derivation is bound in the native inputs: " + name)
    return raw


def load_sum_source(config_path, source_path=None, source_raw=None):
    path = image.SUM32 / "source.py"
    raw = image.base.read(path, SUM_SOURCE)
    if source_path is not None:
        image.base.need(Path(source_path).resolve(strict=True) == path and source_raw == raw,
                        "whole frozen original Sum32 source selected by the pure reader")
    body, proof = derive_sum_source()
    checked_derivation(config_path, "sum32-image-source.py", body)
    checked_derivation(config_path, "sum32-image-source-inverse.json", image.json_bytes(proof))
    return image.base.module(body, path, "provided2350_original_sum32_sources")


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--driver", choices=("native76", "read76", "native32", "read32"), required=True)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    admission = image.install(args.admission_config)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "isolated unoptimized original gate, no site or bytecode writes")
    if args.driver in ("native76", "read76"):
        name, pin = ("legacy76_explicit.py", LEGACY) if args.driver == "native76" else ("legacy76_read.py", LEGACY_READ)
        path = image.COMMON / name
        driver = admission.module(admission.read(path, pin), path, "provided2350_" + args.driver)
        sys.argv = [str(path), "--admission-config", str(args.admission_config)] + rest
    elif args.driver == "native32":
        source = load_sum_source(args.admission_config)
        driver, profile = source.setup(args.admission_config)
        sys.argv = [str(profile.repository / "tests/current_runtime_legacy/sum32.py")] + rest
    else:
        body, proof = derive_sum_reader()
        checked_derivation(args.admission_config, "sum32-image-read.py", body)
        checked_derivation(args.admission_config, "sum32-image-read-inverse.json", image.json_bytes(proof))
        path = image.SUM32 / "read.py"
        driver = admission.module(body, path, "provided2350_original_sum32_complete_pure_reader",
            dict(EXACT_IMAGE_ADMISSION=admission, EXACT_SUM32_SOURCE=load_sum_source))
        sys.argv = [str(path), "--admission-config", str(args.admission_config)] + rest
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
