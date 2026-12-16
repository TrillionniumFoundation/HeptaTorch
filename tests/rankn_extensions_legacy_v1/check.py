#!/usr/bin/env python3
"""Check complete successor source inverses against a retained real build proof.

This performs no native or Torch execution and restores no reference archive.
The full group runner independently invokes the fresh build rechecker before
and after its original native gate and complete pure replay.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry

image, base = entry.image, entry.base


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = base.read(path, expected)
        pin = base.identity(raw)
        base.need(self.rows.setdefault(str(path), pin) == pin, "all complete check inputs remain unchanged")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("original-repository", "build-report", "build-recheck", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated enabled assertions")
    original, outer, proof_path = (getattr(args, name).resolve(strict=True)
                                   for name in ("original_repository", "build_report", "build_recheck"))
    output = args.output.resolve()
    base.need(not output.is_relative_to(original) and not output.is_relative_to(outer.parent),
              "new small proof outside all original sources and builds")
    output.mkdir(parents=True, exist_ok=False)
    (output / "derivations").mkdir()
    inputs = Inputs()
    report = dict(schema="heptatorch.extensions2506.legacy-source-check.v1", status="RUNNING",
                  native_executed=False, Torch_executed=False, reference_archives_restored=False,
                  original_numerical_population_executed=False, fresh_build_rechecker_executed=False,
                  runtime_qualified=False, all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        before = {str(path): base.identity(inputs.bind(path)) for path in image.producer_paths()}
        proof = json.loads(inputs.bind(proof_path))
        contract = image.validate(proof, outer, inputs.bind)
        planned = entry.planned(original)
        derivations, producers = {}, dict(before)
        for name, raw in planned.items():
            path = output / "derivations" / name
            if path.suffix == ".py":
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            path.write_bytes(raw)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(raw))
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
                      original_repository=str(original), build_directory=str(outer.parent / "native"),
                      derivations_directory=str(output / "derivations"), producers=producers,
                      executed_derivations=derivations, original_profiles=dict(historical=entry.HISTORICAL),
                      outer_build_report=dict(path=str(outer), **base.identity(inputs.bind(outer))),
                      complete_build_recheck=dict(path=str(proof_path), **base.identity(inputs.bind(proof_path))),
                      check_scope="source and retained actual build inputs only; no numerical qualification")
        config_path = output / "config.json"
        config_path.write_bytes(image.json_bytes(config))
        inputs.bind(config_path)
        admission, profile, historical, driver = entry.install(config_path)
        native_report = profile.build_directory / "build.json"
        built = profile.admit_build(profile.build_directory, inputs.bind,
                                    base.sha(inputs.bind(native_report)))
        source = inputs.bind(profile.build_directory / "runtime.hepta", image.SOURCE)
        restored, inverse = profile.restore_800(source, inputs.bind)
        base.need(base.sha(restored) == admission.ANCESTOR and inverse["whole_inverse_exact"] is True
                  and inverse["complete_successor_roundtrip"] is True
                  and len(inverse["unchanged_functions"]) == 715
                  and len(inverse["modified_functions"]) == 85
                  and len(inverse["added_functions"]) == 1706
                  and inverse["removed_functions"] == [], "whole actual2506-to800 inverse and roundtrip")
        original_final = entry.final_qualifier(profile, historical, driver)
        base.need(callable(original_final.qualify_historical) and built["functions"] == 2506
                  and len(built["units"]) == 45, "all actual native identity and original final-qualifier interfaces")
        for path, pin in tuple(inputs.rows.items()):
            inputs.bind(path, pin["sha256"])
        base.need({str(path): base.identity(inputs.bind(path)) for path in image.producer_paths()} == before,
                  "entire legacy producer set unchanged after checks")
        report.update(status="PASS_COMPLETE_LEGACY2506_SOURCE_AND_ACTUAL_BUILD_BINDING_ONLY",
                      source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                      functions=2506, units=45, existing_complete_build_proof=base.identity(inputs.bind(proof_path)),
                      complete_build_contract=contract, complete_actual_to_original800_inverse=inverse,
                      derivations=derivations, all_bound_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_LEGACY2506_SOURCE_CHECK", traceback=traceback.format_exc())
    report["inputs"] = inputs.rows
    (output / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "Torch_executed")}
                     | ({"traceback": report["traceback"]} if "traceback" in report else {})))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
