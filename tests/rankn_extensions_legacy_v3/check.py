#!/usr/bin/env python3
"""Check full original76 source inverses and getter wiring without native execution."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding

image, base = binding.image, binding.utility
HISTORICAL = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = base.read(path, expected)
        pin = base.identity(raw)
        base.need(self.rows.setdefault(str(path), pin) == pin, "complete source input stays unchanged")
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
              "separate small source proof outside sources and actual native build")
    output.mkdir(parents=True, exist_ok=False)
    for name in ("derivations", "frozen-readers"):
        (output / name).mkdir()
    inputs = Inputs()
    report = dict(schema="heptatorch.extensions2537.original76-source-check.v3", status="RUNNING",
                  native_executed=False, Torch_executed=False, reference_archives_restored=False,
                  fresh_complete_build_reader_executed=False, numerical_population_executed=False,
                  runtime_qualified=False, all35_groups_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        before = {str(path): base.identity(inputs.bind(path)) for path in binding.source_paths()}
        derivations, producers = {}, dict(before)
        for name, raw in binding.planned().items():
            path = output / "derivations" / name
            if path.suffix == ".py":
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            path.write_bytes(raw)
            pin = base.identity(inputs.bind(path))
            producers[str(path)] = pin
            derivations[name] = dict(path=str(path), **pin)
        build = (outer.parent / "native").resolve(strict=True)
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
                      original76_admission=binding.KIND,
                      original_repository=str(original), build_directory=str(build),
                      derivations_directory=str(output / "derivations"), producers=producers,
                      executed_derivations=derivations, original_profiles=dict(historical=HISTORICAL),
                      check_scope="source identities and complete inverse only; no native build or runtime qualification")
        config_path = output / "config.json"
        config_path.write_bytes(image.json_bytes(config))
        inputs.bind(config_path)
        admission = binding.install(config_path)
        explicit_path = binding.COMMON / "legacy76_explicit.py"
        explicit = admission.module(inputs.bind(explicit_path, binding.ORIGINAL_PINS[explicit_path.name]),
                                    explicit_path, "original76_source_only_explicit_driver")
        driver, profile = explicit.setup(config_path)
        top = json.loads(inputs.bind(outer))
        native = json.loads(inputs.bind(build / "build.json"))
        source = inputs.bind(build / "runtime.hepta", image.SOURCE)
        elf = inputs.bind(build / "heptatorch", image.IMAGE)
        base.need(top["schema"] == "heptatorch.rankn-extensions.build.v6"
                  and top["functions"] == native["functions"] == driver.FUNCTIONS == 2537
                  and top["units"] == len(native["units"]) == native["units_planned"] == driver.UNITS == 45
                  and len(native["processes"]) == 46
                  and top["source"] == base.identity(source) and top["native"] == base.identity(elf)
                  and native["source_sha256"] == driver.SOURCE_SHA == image.SOURCE
                  and native["native_sha256"] == driver.NATIVE_SHA == image.IMAGE,
                  "actual source, ELF and declared build dimensions; full admission remains a separate gate")
        restored, inverse = profile.restore_800(source, inputs.bind)
        base.need(base.sha(restored) == admission.ANCESTOR and inverse["whole_inverse_exact"] is True
                  and inverse["complete_successor_roundtrip"] is True
                  and len(inverse["unchanged_functions"]) == 715
                  and len(inverse["modified_functions"]) == 85
                  and len(inverse["added_functions"]) == 1737
                  and inverse["removed_functions"] == [], "complete2537-to800 inverse and successor round trip")
        configuration, frozen, dependencies, observer = driver.frozen_sources(output / "frozen-readers", inputs.bind)
        configuration, executed, dependencies, observer = driver.EXPLICIT_GETTER.apply(
            configuration, frozen, dependencies, observer, output / "frozen-readers", inputs.bind)
        getter = json.loads(inputs.bind(output / "frozen-readers/explicit-gradfn-observers/derivation.json"))
        base.need(getter["complete_original_file_inverse"] is True
                  and getter["comparisons_and_expectations_byte_unchanged"] is True
                  and getter["grad_fn_mode"] == 1 and getter["metadata_mode"] == 0
                  and getter["original_case_denominators"] == [26, 32, 14, 4]
                  and sum(sum(edit["count"] for edit in row["edits"]
                              if edit["reason"] == "actual recorded grad_fn getter")
                          for row in getter["readers"].values()) == 5,
                  "all five exact existing actual-grad_fn query sites and unchanged original expectations")
        adapter = driver.EXPLICIT_GETTER
        original_support = inputs.bind(output / "frozen-readers/explicit-gradfn-observers/original/replay_direct_view14.py")
        actual_support = inputs.bind(dependencies["replay_direct_view14.py"])
        changed = actual_support.replace(adapter.AFTER, b"self.n.one(13, token, 0)", 1)
        try:
            adapter.verify_generated("support", original_support, changed, getter["readers"]["support"])
        except ValueError as error:
            wrong_mode = dict(status="REJECTED", error=str(error), source_written=False, native_executed=False)
        else:
            raise ValueError("the unchanged full getter adapter admitted a changed query mode")
        reader_path = binding.COMMON / "legacy76_read.py"
        reader_raw = inputs.bind(reader_path, binding.ORIGINAL_PINS[reader_path.name])
        reader = admission.module(reader_raw, reader_path, "original76_source_only_complete_captured_reader")
        qualifier, qualifier_source = reader.exact_qualifier(original, inputs)
        base.need(callable(qualifier.qualify_legacy) and callable(reader.complete_case)
                  and reader.ORIGINAL_FAILURE == "8157ac0629144f9595eeb88a967467cdddab4b317c23b52db6b3d4dd50eff2e6"
                  and reader.POPULATION == [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)],
                  "entire captured-Owner reader, original final qualifier and historical failure branch")
        unused, f32_profile = sys.modules["f32"].setup(config_path)
        base.need(f32_profile.SOURCE == image.SOURCE and f32_profile.IMAGE == image.IMAGE,
                  "the unchanged original Owner structural reader uses the same image profile")
        profile.bind_producers(inputs.bind)
        for path, pin in tuple(inputs.rows.items()):
            inputs.bind(path, pin["sha256"])
        base.need({str(path): base.identity(inputs.bind(path)) for path in binding.source_paths()} == before,
                  "all complete new and preceding producers remain unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL76_2537_SOURCE_INVERSES_AND_IMPORTS_ONLY",
                      source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=2537, units=45,
                      derivations=derivations, complete_actual_to_original800_inverse=inverse,
                      original_final_qualifier_source=qualifier_source,
                      unchanged_complete_captured_reader=base.identity(reader_raw),
                      complete_getter_adapter_proof=getter, wrong_query_mode_control=wrong_mode,
                      per_frame_two_endpoint_capture_claimed=False,
                      missing_intermediate_Owner_states_reconstructed=False,
                      historical_unadapted_FAIL15_reclassified=False,
                      all_bound_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_ORIGINAL76_2537_SOURCE_CHECK", traceback=traceback.format_exc())
    report["inputs"] = inputs.rows
    (output / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "Torch_executed")}
                     | ({"traceback": report["traceback"]} if "traceback" in report else {})))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
