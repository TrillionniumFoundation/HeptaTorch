#!/usr/bin/env python3
"""Execute the entire original76 reader with a separately proved2322 admission."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission

ORIGINAL = "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"


class IntegratedProfile(admission.Profile):
    def admit_build(self, directory, bind, expected=None):
        built = super().admit_build(directory, bind, expected)
        old, proof = self.restore_800(bind(self.build_directory / "runtime.hepta", self.SOURCE), bind)
        self.retain("legacy76-integrated-to-original800.json", (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())
        self.bind_producers(bind)
        return built


def setup(config):
    profile = IntegratedProfile(config)
    path = profile.repository / "tests/current_runtime_legacy/run.py"
    raw = admission.read(path, ORIGINAL)
    before = b'''_profile_path = ROOT / "tools/current_runtime/qualification.py"
_profile_spec = importlib.util.spec_from_file_location("current_runtime_qualification", _profile_path)
current_profile = importlib.util.module_from_spec(_profile_spec)
_profile_spec.loader.exec_module(current_profile)'''
    after = b"current_profile = INTEGRATED_PROFILE"
    derived, proof = admission.edited(raw, [(before, after, 1,
        "select strict2322 build admission; every original function and class remains unchanged")], allowed_functions=set())
    profile.retain("legacy76-original-coordinator.py", derived)
    profile.retain("legacy76-coordinator-inverse.json", (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())
    return admission.module(derived, path, "integrated2322_original76_coordinator", dict(INTEGRATED_PROFILE=profile)), profile


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    sys.argv = [str(Path(__file__).resolve())] + rest
    original, profile = setup(args.admission_config)
    return original.main()


if __name__ == "__main__":
    raise SystemExit(main())
