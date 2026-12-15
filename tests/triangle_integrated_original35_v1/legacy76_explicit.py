#!/usr/bin/env python3
"""Execute all original76 comparisons through the frozen1177 getter ABI.

The independently retained unadapted2322 run remains FAIL. This execution
changes actual getter request words only, using the existing byte-invertible
1177 observer adapter; every original expected value and predicate is retained.
"""
import argparse
import ast
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission

LEGACY_WRAPPER = "5f2c8929c541450e85afd91b2a769852125fdf1e7b58f2811e38ce71cf4e3357"
ORIGINAL = "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"
ADAPTER = "de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"


def setup(config):
    path = Path(__file__).resolve().with_name("legacy76.py")
    raw = admission.read(path, LEGACY_WRAPPER)
    legacy = admission.module(raw, path, "integrated2322_original76_unadapted_admission")
    profile = legacy.IntegratedProfile(config)
    path = profile.repository / "tests/current_runtime_legacy/run.py"
    raw = admission.read(path, ORIGINAL)
    adapter_path = profile.repository / "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py"
    adapter_raw = admission.read(adapter_path, ADAPTER)
    adapter = admission.module(adapter_raw, adapter_path, "frozen1177_explicit_getter_adapter")
    before_profile = b'''_profile_path = ROOT / "tools/current_runtime/qualification.py"
_profile_spec = importlib.util.spec_from_file_location("current_runtime_qualification", _profile_path)
current_profile = importlib.util.module_from_spec(_profile_spec)
_profile_spec.loader.exec_module(current_profile)'''
    before_call = b"        configuration, frozen, dependencies, observer = frozen_sources(out, bind)"
    extra_call = b"        configuration, frozen, dependencies, observer = EXPLICIT_GETTER.apply(configuration, frozen, dependencies, observer, out, bind)"
    derived, proof = admission.edited(raw, [
        (before_profile, b"current_profile = INTEGRATED_PROFILE", 1,
         "select complete2322 admission and whole original800 source inverse"),
        (before_call, before_call + b"\n" + extra_call, 1,
         "invoke frozen1177 actual getter request adapter after unchanged original reader admission")
    ], allowed_functions={"main"})
    # The sole inserted main statement is removed for a full structural equality
    # proof. All existing comparisons, counts, error handling and execution order
    # therefore retain exactly their original AST as well as their original bytes.
    old_main = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    new_main = next(n for n in ast.parse(derived).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    for node in ast.walk(new_main):
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                setattr(node, field, [item for item in value if not (
                    isinstance(item, ast.Assign) and isinstance(item.value, ast.Call) and
                    isinstance(item.value.func, ast.Attribute) and
                    isinstance(item.value.func.value, ast.Name) and item.value.func.value.id == "EXPLICIT_GETTER")])
    admission.need(ast.dump(old_main, include_attributes=False) == ast.dump(new_main, include_attributes=False),
                   "all original main statements and predicates structurally unchanged")
    proof.update(original_main_ast_after_removing_only_adapter_call_identical=True,
        frozen_adapter_sha256=ADAPTER, original_case_population=[26, 32, 14, 4],
        actual_getter_request_mode=1, metadata_request_mode=0,
        assertions_or_expected_values_changed=False,
        previous_unadapted_failure_reclassified=False)
    profile.retain("legacy76-explicit-original-coordinator.py", derived)
    profile.retain("legacy76-explicit-coordinator-inverse.json", (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())
    profile.retain("legacy76-explicit-frozen-adapter.py", adapter_raw)
    return admission.module(derived, path, "integrated2322_original76_explicit_coordinator",
        dict(INTEGRATED_PROFILE=profile, EXPLICIT_GETTER=adapter)), profile


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    args, rest = parser.parse_known_args()
    sys.argv = [str(Path(__file__).resolve())] + rest
    original, profile = setup(args.admission_config)
    return original.main()


if __name__ == "__main__":
    raise SystemExit(main())
