#!/usr/bin/env python3
"""Exercise complete source-control composition; grant no native qualification."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
OBSERVER = "362dcee9af9f509f04074107a9c297aa235a2ea365ac497912f5387faf9067d2"
INVENTORY = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
PREPARE = "7a551f2352545fe4ff94b2b31314dc14ab6f07ccb780c779f03d1b9cae5c468b"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor source controls: " + message)


def load(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run(output):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated -I -S -B source controls")
    output = output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh physical output")
    output.mkdir(parents=True)
    raw = (HERE / "profile.py").read_bytes()
    need(sha(raw) == PROFILE, "unchanged public physical admission implementation")
    common = load(HERE / "profile.py", raw, "successor_source_controls_physical")
    inputs = common.Inputs()
    inputs.bind(HERE / "profile.py", PROFILE)
    inputs.bind(Path(__file__).resolve())
    observer = json.loads(inputs.bind(HERE / "frozen-observer-inputs.json", OBSERVER))
    for relative, expected in observer.items():
        inputs.bind(ROOT / relative, expected)
    metadata = ROOT / "tools/current_runtime/canonical972_admission/metadata"
    inventory = json.loads(inputs.bind(metadata / "original-inputs.json", INVENTORY))
    need((inventory["original_group_count"], inventory["original_case_count"],
          inventory["additional_f64_view_cases"], inventory["additional_f64_view_sessions"])
         == (35, 16365, 1124, 1175), "unchanged complete observer denominators")
    originals = {relative: inputs.bind(ROOT / relative, pin)
                 for relative, pin in inventory["original_files"].items()}
    need(len(originals) == 205, "all original observer inputs")
    preparer_path = metadata / "prepare.py"
    preparer = load(preparer_path, inputs.bind(preparer_path, observer[str(preparer_path.relative_to(ROOT))]),
                    "successor_source_controls_original_preparer")
    rewrite = load(metadata / "rewrite.py", inputs.bind(metadata / "rewrite.py", REWRITE),
                   "successor_source_controls_original_rewrite")
    controls = load(HERE / "control_sources.py", inputs.bind(HERE / "control_sources.py"),
                    "successor_source_controls_actual_composer")
    rows = []

    def refuse(label, operation):
        try:
            operation()
        except (ValueError, AssertionError, KeyError, OSError) as exc:
            rows.append(dict(control=label, rejected=True, exception_type=type(exc).__name__,
                             reason=str(exc)))
        else:
            raise AssertionError("actual production source gate accepted control: " + label)

    # Counts here exercise source recipe parameters only; they are never used
    # as an actual build/profile receipt or credited as source ancestry.
    recipe_parameters = dict(functions=1009, units=21)
    derived, records, extras, proof = controls.apply(
        dict(originals), dict(files={}), preparer, rewrite, ROOT, inputs, observer, recipe_parameters)
    preparer.verify_derivations(originals, derived, records)
    need(len(records["files"]) == 20 and len(extras) == 10, "complete source successor composition inventory")
    for relative in sorted(records["files"]):
        changed = dict(derived)
        changed[relative] = changed[relative] + b"\n"
        refuse("alter-complete-derived-file:" + relative,
               lambda changed=changed: preparer.verify_derivations(originals, changed, records))
    first_relative = sorted(records["files"])[0]
    bad = copy.deepcopy(records)
    bad["files"][first_relative]["stages"].pop()
    refuse("remove-complete-recorded-stage",
           lambda: preparer.verify_derivations(originals, derived, bad))
    bad_anchor = copy.deepcopy(records)
    bad_anchor["files"][first_relative]["stages"][0]["replacements"][0]["before"] += "\n"
    refuse("alter-recorded-inverse-anchor",
           lambda: preparer.verify_derivations(originals, derived, bad_anchor))
    missing = dict(derived)
    missing.pop(next(iter(missing)))
    refuse("remove-original-observer-input",
           lambda: preparer.verify_derivations(originals, missing, records))
    inserted = dict(derived)
    inserted["tests/unregistered_observer.py"] = b"pass\n"
    refuse("insert-unregistered-observer-input",
           lambda: preparer.verify_derivations(originals, inserted, records))
    old_preflight = inputs.bind(ROOT / "tools/current_runtime/canonical972_admission/preflight972.py",
                               observer["tools/current_runtime/canonical972_admission/preflight972.py"])
    preflight_stage = proof["original_preflight_derivation"]
    preflight_rows = [(row["label"], row["before"], row["after"])
                      for row in preflight_stage["replacements"]]
    refuse("omit-nested-source-definition-from-whitelist",
           lambda: controls.derive(rewrite, old_preflight, preflight_rows, ["main"]))
    complete = inputs.bind(HERE / "prepare_complete.py")
    old_prepare = inputs.bind(HERE / "prepare.py", PREPARE)
    complete_proof = json.loads(inputs.bind(HERE / "prepare-complete-derivation.json"))
    need(complete_proof["original_sha256"] == PREPARE
         and complete_proof["derived_sha256"] == sha(complete)
         and complete_proof["whole_file_inverse_exact"] is True, "complete preparation source identities")
    constructed, reconstructed_proof = rewrite.derive(old_prepare, complete_proof["replacements"], ["prepare"])
    need(constructed == complete and reconstructed_proof == complete_proof,
         "independent whole preparation source reconstruction and inverse")
    for index in range(len(complete_proof["replacements"])):
        bad_rows = copy.deepcopy(complete_proof["replacements"])
        bad_rows[index]["before"] += "\n# absent source anchor\n"
        refuse("alter-complete-preparation-source-anchor:" + str(index),
               lambda bad_rows=bad_rows: rewrite.derive(old_prepare, bad_rows, ["prepare"]))
    inputs.recheck()
    result = dict(schema="heptatorch.successor.original35-source-controls.v1",
        status="PASS_SOURCE_RECIPE_AND_INVERSE_CONTROLS_ONLY",
        original_observer_inputs=205, derived_control_files=20, extra_source_files=10,
        original_group_count=35, original_case_count=16365,
        mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        controls=len(rows), rejected=sum(row["rejected"] for row in rows), rows=rows,
        control_composition=proof, complete_prepare_source_proof=complete_proof,
        bound_inputs=inputs.records, recipe_parameters=recipe_parameters,
        recipe_parameters_are_actual_build_profile=False, actual_build_admission_performed=False,
        source_ancestry_admission_performed=False, native_execution_performed=False,
        Torch_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (output / "report.json").open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key:result[key] for key in ("status", "controls", "rejected",
          "original_observer_inputs", "derived_control_files", "extra_source_files")}, sort_keys=True), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.output)


if __name__ == "__main__":
    main()
