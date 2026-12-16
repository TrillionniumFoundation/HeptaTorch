#!/usr/bin/env python3
"""Check full Sum32 source inverses and image wiring without executing tensors."""
import argparse
import io
import json
from pathlib import Path
import sys
import tarfile
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding

image, base = binding.image, binding.utility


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
              "small independent source proof outside sources and the actual native build")
    output.mkdir(parents=True, exist_ok=False)
    (output / "derivations").mkdir()
    inputs = Inputs()
    report = dict(schema="heptatorch.extensions2537.original-sum32.source-check.v4", status="RUNNING",
                  native_executed=False, Torch_executed=False, compiler_executed=False,
                  reference_archives_restored=False, full_reference_admission_executed=False,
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
                      sum32_admission=binding.KIND, original_repository=str(original),
                      build_directory=str(build), derivations_directory=str(output / "derivations"),
                      producers=producers, executed_derivations=derivations, original_profiles={},
                      check_scope="source identities and complete inverse only; no build or runtime qualification")
        config_path = output / "config.json"
        config_path.write_bytes(image.json_bytes(config))
        inputs.bind(config_path)
        admission = binding.install(config_path)
        source_path = HERE / "source.py"
        source = admission.module(inputs.bind(source_path), source_path, "sum32_actual2537_source_only")
        driver, profile = source.setup(config_path)
        helper = driver.INTEGRATED_HELPER
        top = json.loads(inputs.bind(outer))
        native = json.loads(inputs.bind(build / "build.json"))
        runtime = inputs.bind(build / "runtime.hepta", image.SOURCE)
        elf = inputs.bind(build / "heptatorch", image.IMAGE)
        base.need(top["schema"] == "heptatorch.rankn-extensions.build.v6"
                  and top["functions"] == native["functions"] == helper.FUNCTIONS == 2537
                  and top["units"] == len(native["units"]) == native["units_planned"] == helper.UNITS == 45
                  and len(native["processes"]) == 46
                  and top["source"] == base.identity(runtime) and top["native"] == base.identity(elf)
                  and native["source_sha256"] == helper.SOURCE_SHA == image.SOURCE
                  and native["native_sha256"] == helper.NATIVE_SHA == image.IMAGE,
                  "actual source, ELF and build dimensions; full admission remains a separate gate")
        restored, inverse = profile.restore_800(runtime, inputs.bind)
        base.need(base.sha(restored) == admission.ANCESTOR and inverse["whole_inverse_exact"] is True
                  and inverse["complete_successor_roundtrip"] is True
                  and len(inverse["unchanged_functions"]) == 715
                  and len(inverse["modified_functions"]) == 85
                  and len(inverse["added_functions"]) == 1737
                  and inverse["removed_functions"] == [], "complete2537-to800 inverse and successor round trip")
        gate, gate_body, gate_proof = source.original_gate(original, inputs.bind)
        base.need(gate.IMAGE == image.IMAGE and callable(gate.qualify_sum32)
                  and gate.SUM32_REFERENCE == driver.REFERENCE_SHA == source.REFERENCE
                  and gate_proof["every_selected_function_byte_identical"] is True,
                  "complete original final qualifier and fixed reference see the actual image")
        (output / "original-fixture-final-functions.py").write_bytes(gate_body)
        source.dump(output / "original-fixture-final-functions.json", gate_proof)
        original_driver = inputs.bind(original / "tests/current_runtime_legacy/sum32.py", source.WORKER)
        derived_driver, worker_inverse = source.derive_worker(original, inputs.bind)
        for name in ("admit_sources", "admit_reference", "derived", "package", "recover_integral"):
            base.need(base.function_span(original_driver, name) == base.function_span(derived_driver, name),
                      "complete original source/reference/Owner constructor unchanged: " + name)
        archive_path = original / gate.SHARED_ARCHIVE
        archive_raw = inputs.bind(archive_path, gate.SHARED_ARCHIVE_SHA)
        manifest = json.loads(inputs.bind(archive_path.with_name("manifest.json"), gate.SHARED_MANIFEST_SHA))
        base.need(manifest["archive"] == dict(path=archive_path.name, **base.identity(archive_raw))
                  and len(archive_raw) == 536900 and manifest["file_count"] == len(manifest["files"]) == 113
                  and manifest["payload_bytes"] == 47548385,
                  "complete sealed fixture identity without restoring reference files")
        names = ("original32-source/replay_original_sum32.py", "reference32-source/case-contract.json",
                 "parent-native32-source/vendor/replay_direct_view14.py")
        selected = {}
        with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:xz") as packet:
            for member in packet:
                if member.name not in names:
                    continue
                base.need(member.isfile() and member.name not in selected and member.size <= 1 << 20,
                          "unique bounded original source member")
                raw = packet.extractfile(member).read()
                pin = manifest["files"][member.name]
                base.need(base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")}
                          and member.mode == pin["mode"], "sealed full source member and mode")
                selected[member.name] = raw
        base.need(set(selected) == set(names), "all three complete original source members were found")
        cases_raw = selected[names[0]]
        start, end = b"\ndef case_class(", b"\ndef unchanged_inputs("
        cases = cases_raw[cases_raw.index(start):cases_raw.index(end)]
        base.need(len(cases) == 27544 and base.sha(cases) == driver.CASE_SHA,
                  "all27544 original SumCase bytes, without evaluating tensor arithmetic")
        contract = json.loads(selected[names[1]])
        base.need(len(contract["cases"]) == 32
                  and [row["index"] for row in contract["cases"]] == list(range(32)),
                  "all original32 contract indices")
        getter = binding.getter()
        explicit_parent, getter_inverse = getter.derive(selected[names[2]], inputs.bind)
        fixed = getter.adapter(inputs.bind)
        base.need(getter_inverse["getter_calls"] == 2 and getter_inverse["grad_fn_mode"] == 1
                  and getter_inverse["metadata_mode"] == 0
                  and explicit_parent.count(fixed.AFTER) == 2,
                  "both actual Sum32 parent grad_fn observations use the existing explicit mode")
        changed = explicit_parent.replace(fixed.AFTER, b"self.n.one(13, token, 0)", 1)
        try:
            fixed.verify_generated("support", selected[names[2]], changed,
                                   getter_inverse["whole_original_support_inverse"])
        except ValueError as error:
            wrong_mode = dict(status="REJECTED", error=str(error), source_written=False,
                              native_executed=False)
        else:
            raise ValueError("the unchanged complete getter adapter admitted a changed query mode")
        (output / "exact-original-parent.py").write_bytes(selected[names[2]])
        (output / "explicit-gradfn-parent.py").write_bytes(explicit_parent)
        source.dump(output / "explicit-gradfn-parent-inverse.json", getter_inverse)
        for name in ("worker.py", "read.py", "suite.py"):
            path = HERE / name
            module = admission.module(inputs.bind(path), path, "sum32_source_only_" + path.stem)
            base.need(callable(module.main), "whole actual wrapper imports without running: " + name)
            if name == "suite.py":
                base.need(Path(module.source.__file__).resolve() == source_path
                          and module.admission.IMAGE == image.IMAGE,
                          "the outer suite loads this entire exact2537 source wrapper")
        profile.bind_producers(inputs.bind)
        for path, pin in tuple(inputs.rows.items()):
            inputs.bind(path, pin["sha256"])
        base.need({str(path): base.identity(inputs.bind(path)) for path in binding.source_paths()} == before,
                  "all complete current and predecessor producers remain unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL_SUM32_2537_SOURCE_INVERSES_AND_IMPORTS_ONLY",
                      source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=2537, units=45,
                      cases=32, reference_events=626, derivations=derivations,
                      complete_actual_to_original800_inverse=inverse,
                      original_final_qualifier_source=gate_proof,
                      complete_original_worker_inverse=worker_inverse,
                      complete_original_SumCase=base.identity(cases),
                      complete_existing_gradfn_adapter=getter_inverse,
                      wrong_gradfn_mode_control=wrong_mode,
                      source_members_inspected_without_restoration={name: base.identity(raw)
                                                                  for name, raw in selected.items()},
                      whole_shared_fixture=dict(files=113, bytes=47548385),
                      fixed_reference=manifest["files"]["reference32/actual.json"],
                      both_complete_endpoints_required_by_original_reader=True,
                      all_bound_inputs_unchanged=True)
    except BaseException:
        report.update(status="FAIL_ORIGINAL_SUM32_2537_SOURCE_CHECK", traceback=traceback.format_exc())
    report["inputs"] = inputs.rows
    (output / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "Torch_executed")}
                     | ({"traceback": report["traceback"]} if "traceback" in report else {})))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
