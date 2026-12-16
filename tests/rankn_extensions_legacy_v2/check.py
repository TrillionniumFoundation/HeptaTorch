#!/usr/bin/env python3
"""Check complete F32 adapter inverses and the actual2537-to800 source round trip.

This small check executes neither native code nor Torch, restores no fixtures,
and does not replace the full independent before/after build admission.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry

image, base = entry.image, entry.image.base
HISTORICAL = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = base.read(path, expected)
        pin = base.identity(raw)
        base.need(self.rows.setdefault(str(path), pin) == pin, "whole check input remains unchanged")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated original assertions enabled")
    original, outer = args.original_repository.resolve(strict=True), args.build_report.resolve(strict=True)
    output = args.output.resolve()
    base.need(not output.is_relative_to(original) and not output.is_relative_to(outer.parent),
              "new small source proof outside the actual sources and native build")
    output.mkdir(parents=True, exist_ok=False)
    (output / "derivations").mkdir()
    inputs = Inputs()
    report = dict(schema="heptatorch.extensions2537.original-f32-source-check.v2", status="RUNNING",
                  native_executed=False, Torch_executed=False, reference_archives_restored=False,
                  fresh_complete_build_reader_executed=False, numerical_population_executed=False,
                  runtime_qualified=False, all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        before = {str(path): base.identity(inputs.bind(path)) for path in image.producer_paths()}
        planned, derivations, producers = entry.planned(), {}, dict(before)
        for name, raw in planned.items():
            path = output / "derivations" / name
            if path.suffix == ".py":
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            path.write_bytes(raw)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(raw))
        build = (outer.parent / "native").resolve(strict=True)
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
                      original_repository=str(original), build_directory=str(build),
                      derivations_directory=str(output / "derivations"), producers=producers,
                      executed_derivations=derivations, original_profiles=dict(historical=HISTORICAL),
                      check_scope="source identities and complete inverse only; no native build or runtime qualification")
        config_path = output / "config.json"
        config_path.write_bytes(image.json_bytes(config))
        inputs.bind(config_path)
        admission, f32 = entry.install(config_path)
        driver, profile = f32.setup(config_path)
        top = json.loads(inputs.bind(outer))
        native = json.loads(inputs.bind(build / "build.json"))
        source = inputs.bind(build / "runtime.hepta", image.SOURCE)
        elf = inputs.bind(build / "heptatorch", image.IMAGE)
        base.need(top["schema"] == "heptatorch.rankn-extensions.build.v6"
                  and top["functions"] == native["functions"] == image.FUNCTIONS == 2537
                  and top["units"] == len(native["units"]) == native["units_planned"] == 45
                  and len(native["processes"]) == 46
                  and top["source"] == base.identity(source) and top["native"] == base.identity(elf)
                  and native["source_sha256"] == image.SOURCE and native["native_sha256"] == image.IMAGE,
                  "actual source, ELF and declared build dimensions only; complete admission is a separate gate")
        restored, inverse = profile.restore_800(source, inputs.bind)
        base.need(base.sha(restored) == admission.ANCESTOR and inverse["whole_inverse_exact"] is True
                  and inverse["complete_successor_roundtrip"] is True
                  and len(inverse["unchanged_functions"]) == 715
                  and len(inverse["modified_functions"]) == 85
                  and len(inverse["added_functions"]) == 1737
                  and inverse["removed_functions"] == [], "complete2537-to800 inverse and successor round trip")
        body, unused = entry.derive_replay()
        original_replay = inputs.bind(image.COMMON / "f32_replay.py", entry.REPLAY)
        base.need(base.function_span(body, "complete_owner_replay")
                  == base.function_span(original_replay, "complete_owner_replay"),
                  "every byte of the complete original Owner replay function is retained")
        replay = admission.module(body, image.COMMON / "f32_replay.py", "legacy2537_source_only_replay")
        final, final_inverse = replay.qualifier(profile)
        base.need(final.FUNCTIONS == 2537 and final.UNITS == 45
                  and callable(final.qualify_f32) and callable(driver.main),
                  "original numerical and final-qualifier entrypoints bind the actual function and unit dimensions")
        profile.bind_producers(inputs.bind)
        for path, pin in tuple(inputs.rows.items()):
            inputs.bind(path, pin["sha256"])
        base.need({str(path): base.identity(inputs.bind(path)) for path in image.producer_paths()} == before,
                  "complete new and preceding producer population unchanged")
        report.update(status="PASS_COMPLETE_F32_2537_SOURCE_INVERSES_AND_IMPORTS_ONLY",
                      source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=2537, units=45,
                      derivations=derivations, complete_actual_to_original800_inverse=inverse,
                      original_final_qualifier_inverse=final_inverse,
                      complete_original_owner_replay_bytes_unchanged=True,
                      all_bound_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_F32_2537_SOURCE_CHECK", traceback=traceback.format_exc())
    report["inputs"] = inputs.rows
    (output / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "Torch_executed")}
                     | ({"traceback": report["traceback"]} if "traceback" in report else {})))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
