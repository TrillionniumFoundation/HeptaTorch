#!/usr/bin/env python3
"""Admit exact2350 for the complete frozen Bool27 and Integral24 readers."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"
IMAGE_PIN = "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
spec = importlib.util.spec_from_file_location("exact2350_historical_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_PIN)
F32 = "aa651981efd9e8478b2097d3657471d67d2e84ca57c613be95f2b0a02ebf54b7"
OWNER_REPLAY = "19f4cb9c6ceab4a0d652b2046901bec630b778696bca2eefd6946bbb6c0ede47"
HISTORICAL = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
DRIVER = "36c1309130b4cd0b4529880d68ffc21cbdab6ff27a739edc040169337c41406d"
FINAL = "fbf7fb0eef2d0436cce8a0ba01113b8ae5bede307c2c059dbf6ef722c6514b61"


def proof_fields(proof):
    proof.update(source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=2350, units=42,
                 original_cases_expected_values_and_numeric_predicates_modified=False,
                 original_expected_dtype_failures_reclassified=False, previous_PASS_transferred=False)
    return proof


def derive_profile(repository):
    path = Path(repository) / "tests/current_runtime_historical/profile.py"
    raw = base.read(path, HISTORICAL)
    before = (b"_profile_spec = importlib.util.spec_from_file_location('historical_current_profile', ROOT/'tools/current_runtime/qualification.py')\n"
              b"_profile = importlib.util.module_from_spec(_profile_spec)\n_profile_spec.loader.exec_module(_profile)")
    edits = [(before, b"_profile = INTEGRATED_PROFILE", 1, "strict exact2350 image admission"),
        (b"    fusion=load_module(root/'tests/sum_f32_review/fusion_support.py','historical_fusion_support')",
         b"    fusion=INTEGRATED_FUSION_SUPPORT", 1,
         "reuse the fully inverted support: exact2350-to800 then every original source proof"),
        (b"    if config['suite']=='bool27':",
         b"    if OWNER_PREPARATION_ONLY:\n        return observer_hook, native, proof\n"
         b"    if config['suite']=='bool27':", 1,
         "pure reader may obtain the identical original observer before any original main executes")]
    body, proof = base.edited(raw, edits, allowed_functions={"execute_worker"})
    return body, proof_fields(proof)


def derive_driver(repository):
    path = Path(repository) / "tests/current_runtime_historical/run.py"
    raw = base.read(path, DRIVER)
    body, proof = base.edited(raw, [
        (b"str(Path(__file__).resolve()),'--internal-worker',",
         b"str(EXACT_ENTRY),'--admission-config',str(ADMISSION_CONFIG_PATH),'--internal-worker',", 1,
         "propagate explicit image admission to the original internal worker"),
        (b"report['cold_units']==15", b"report['cold_units']==ACTUAL_UNITS", 1,
         "bind actual42 cold units separately from every original Bool value predicate"),
        (b"report['native_units']==15", b"report['native_units']==ACTUAL_UNITS", 1,
         "bind actual42 cold units separately from every original Integral value predicate"),
    ], allowed_functions={"main", "qualify_bool", "qualify_integral"})
    return body, proof_fields(proof)


def derive_qualifier(repository):
    path = Path(repository) / "tests/current_runtime_admission.py"
    raw = base.read(path, FINAL)
    before = (b'_profile_path = Path(__file__).resolve().parents[1] / "tools/current_runtime/qualification.py"\n'
              b'_profile_spec = importlib.util.spec_from_file_location("current_runtime_report_profile", _profile_path)\n'
              b'current_profile = importlib.util.module_from_spec(_profile_spec)\n'
              b'_profile_spec.loader.exec_module(current_profile)')
    body, proof = base.edited(raw, [
        (before, b"current_profile = INTEGRATED_PROFILE", 1, "exact actual image identity"),
        (b"    profile = load('current_runtime_historical_profile', directory / 'profile.py')",
         b"    inputs.bind(directory / 'profile.py', HISTORICAL_PROFILE_SHA)\n"
         b"    profile = INTEGRATED_HISTORICAL_PROFILE", 1, "the completely inverted current-image profile"),
        (b"        return load('current_runtime_historical_report_reader', directory / 'run.py')",
         b"        inputs.bind(directory / 'run.py', HISTORICAL_DRIVER_SHA)\n"
         b"        return INTEGRATED_HISTORICAL_DRIVER", 1, "same original reader with only actual build metadata admitted"),
    ], allowed_functions={"historical_reader"})
    base.need(base.function_span(body, "qualify_historical") == base.function_span(raw, "qualify_historical"),
              "the entire original final historical qualifier remains byte-identical")
    proof_fields(proof)["complete_original_qualify_historical_byte_identical"] = True
    return body, proof


def derive_owner_reader():
    original = base.read(image.COMMON / "f32_replay.py", OWNER_REPLAY)
    raw = base.function_span(original, "complete_owner_replay")
    before = (b'    support = sys.modules["fusion_support"]\n'
              b'    native, native_support, adapter = support.load_reader(reader)\n'
              b'    observer, owner, owner_proof = adapter.make_observer(profile.repository, inputs, admission.SOURCE, admission.IMAGE)\n'
              b'    history = support.load(profile.repository / "tests/current_runtime_historical/run.py", "f32_complete_owner_raw_reader")')
    after = (b'    observer, owner, owner_proof = HISTORICAL_OBSERVER(profile.repository, inputs, admission.SOURCE, admission.IMAGE)\n'
             b'    history = HISTORICAL_DRIVER')
    body, proof = base.edited(raw, [
        (before, after, 1, "select the identical original Bool/Integral observer hook used by the native gate"),
        (b"len(transport_paths) == 33", b"len(transport_paths) == EXPECTED_SESSIONS", 1,
         "explicit full Bool36 or Integral29 child denominator"),
    ], allowed_functions={"complete_owner_replay"})
    proof.update(original_complete_module=base.identity(original), original_complete_function=base.identity(raw),
                 full_owner_decode_frame_checks_raw_joins_and_endpoint_loops_unchanged=True,
                 original_numeric_gate_reexecuted_separately=True)
    return body, proof_fields(proof)


def planned(repository):
    rows = {}
    for name, make in (("exact2350-derived-profile", image.derive),
                       ("historical2350-profile", lambda: derive_profile(repository)),
                       ("historical2350-driver", lambda: derive_driver(repository)),
                       ("historical2350-final", lambda: derive_qualifier(repository)),
                       ("historical2350-owner-reader", derive_owner_reader)):
        body, proof = make()
        rows[name + ".py"] = body
        proof_name = "exact2350-profile-inverse.json" if name == "exact2350-derived-profile" else name + "-inverse.json"
        rows[proof_name] = image.json_bytes(proof)
    return rows


def checked(config, name, body):
    row = config["executed_derivations"][name]
    path = Path(row["path"]).resolve(strict=True)
    base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
        and base.identity(body) == {key: row[key] for key in ("bytes", "sha256")}
        and config["producers"][str(path)] == base.identity(body)
        and base.read(path, row["sha256"]) == body,
        "whole regenerated historical admission is independently bound: " + name)


def install(config_path, owner_only=False):
    admission = image.install(config_path)
    config = json.loads(admission.read(config_path))
    f32 = admission.module(base.read(image.COMMON / "f32.py", F32), image.COMMON / "f32.py", "f32")
    unused, profile = f32.setup(config_path)
    for name, body in planned(profile.repository).items():
        checked(config, name, body)
        profile.retain(name, body)
    profile_body, unused = derive_profile(profile.repository)
    historical = admission.module(profile_body, profile.repository / "tests/current_runtime_historical/profile.py",
        "profile", dict(INTEGRATED_PROFILE=profile, INTEGRATED_FUSION_SUPPORT=sys.modules["fusion_support"],
                        OWNER_PREPARATION_ONLY=owner_only))
    driver_body, unused = derive_driver(profile.repository)
    driver = admission.module(driver_body, profile.repository / "tests/current_runtime_historical/run.py",
        "exact2350_original_historical_driver", dict(EXACT_ENTRY=Path(__file__).resolve(),
            ADMISSION_CONFIG_PATH=profile.config_path, ACTUAL_UNITS=profile.UNITS))
    return admission, profile, historical, driver


def final_qualifier(profile, historical, driver):
    body, unused = derive_qualifier(profile.repository)
    sys.path.insert(0, str(profile.repository / "tests"))
    return base.module(body, profile.repository / "tests/current_runtime_admission.py",
        "exact2350_original_historical_final_qualifier", dict(INTEGRATED_PROFILE=profile,
            HISTORICAL_PROFILE_SHA=HISTORICAL, HISTORICAL_DRIVER_SHA=DRIVER,
            INTEGRATED_HISTORICAL_PROFILE=historical, INTEGRATED_HISTORICAL_DRIVER=driver))


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    admission, profile, historical, driver = install(args.admission_config)
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated unoptimized complete original historical gate")
    if len(rest) == 3 and rest[0] == "--internal-worker":
        raw = admission.read(rest[1], rest[2])
        config = json.loads(raw)
        for name, pin in config["adapter_sources"].items():
            admission.read(profile.repository / "tests/current_runtime_historical" / name, pin)
        return historical.execute_worker(config)
    sys.argv = [str(profile.repository / "tests/current_runtime_historical/run.py")] + rest
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
