#!/usr/bin/env python3
"""Run the original F32 gate on integrated2322 with explicit admission inverses."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission

FUSION = "d40259dd324b3f97e5b2a96e241249acd15e9e13fdbfcfc5e75d8b5f88e7112c"
SUPPORT = "a6c9639e16d4ac030c86b63e177bc830b70745519be557915bfd7c1ee16a4084"


def setup(config_path):
    profile = admission.Profile(config_path)
    folder = profile.repository / "tests/sum_f32_review"
    historical_path = profile.repository / "tests/current_runtime_historical/profile.py"
    historical_raw = admission.read(historical_path, profile.config["original_profiles"]["historical"])
    before = b"_profile_spec = importlib.util.spec_from_file_location('historical_current_profile', ROOT/'tools/current_runtime/qualification.py')\n_profile = importlib.util.module_from_spec(_profile_spec)\n_profile_spec.loader.exec_module(_profile)"
    after = b"_profile = INTEGRATED_PROFILE"
    historical, historical_proof = admission.edited(historical_raw,
        [(before, after, 1, "select explicit2322 identity for untouched original raw-frame reader")], allowed_functions=set())
    profile.retain("historical-profile.py", historical)
    admission.module(historical, historical_path, "profile", dict(INTEGRATED_PROFILE=profile))
    raw = admission.read(folder / "fusion_support.py", SUPPORT)
    original_support = admission.load(folder / "fusion_support.py", "original800_fusion_support")
    edits = []
    edits.append((admission.function_span(raw, "current_profile"),
                  b"def current_profile():\n    return INTEGRATED_PROFILE", 1,
                  "select separately bound integrated2322 source and cold build"))
    edits.append((admission.function_span(raw, "source_inverse"),
                  b"def source_inverse(source, inputs, support):\n"
                  b"    restored, proof = INTEGRATED_PROFILE.restore_800(source, inputs.bind)\n"
                  b"    historical = ORIGINAL_SOURCE_INVERSE(restored, inputs, support)\n"
                  b"    return dict(schema='heptatorch.integrated2322.original-f32-source-proof.v1',\n"
                  b"                whole_inverse_exact=True, integrated_to_original800=proof,\n"
                  b"                original800_source_transition=historical,\n"
                  b"                source_sha256=INTEGRATED_PROFILE.SOURCE, runtime_qualification_transferred=False)", 1,
                  "prepend complete2322-to800 inverse, then execute every original source proof unchanged"))
    derived, support_proof = admission.edited(raw, edits, allowed_functions={"current_profile", "source_inverse"})
    profile.retain("fusion-support.py", derived)
    support = admission.module(derived, folder / "fusion_support.py", "fusion_support",
        dict(INTEGRATED_PROFILE=profile, ORIGINAL_SOURCE_INVERSE=original_support.source_inverse))
    raw = admission.read(folder / "fusion.py", FUSION)
    before = b"str(Path(__file__).resolve()), '--internal-worker',"
    after = b"str(Path(__file__).resolve()), '--admission-config', str(ADMISSION_CONFIG_PATH), '--internal-worker',"
    driver, driver_proof = admission.edited(raw, [(before, after, 1,
        "propagate explicit image admission configuration to the original worker")], allowed_functions={"main"})
    profile.retain("fusion-driver.py", driver)
    proof = dict(schema="heptatorch.integrated2322.original-f32-admission-derivation.v1",
                 historical_profile=historical_proof, fusion_support=support_proof, fusion_driver=driver_proof,
                 original12_reader_files_modified=False, numerical_owner_error_case_predicates_modified=False,
                 previous_native_PASS_transferred=False, whole_project_status="HOLD")
    profile.retain("derivation.json", (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())
    return admission.module(driver, Path(__file__).resolve(), "integrated2322_original_f32_driver",
                            dict(ADMISSION_CONFIG_PATH=profile.config_path)), profile


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    sys.argv = [str(Path(__file__).resolve())] + rest
    driver, profile = setup(args.admission_config)
    if len(sys.argv) == 4 and sys.argv[1] == "--internal-worker":
        return driver.worker(sys.argv[2], sys.argv[3])
    return driver.main()


if __name__ == "__main__":
    raise SystemExit(main())
