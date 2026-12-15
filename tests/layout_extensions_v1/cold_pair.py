#!/usr/bin/env python3
"""Compare all artifacts of two fresh admitted expand/repeat HIA builds."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import types

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PREFIX = "hiarepeat"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def reader(units):
    original = ORIGINAL.read_bytes()
    need(digest(original) == ORIGINAL_SHA, "complete fixed original artifact reader")
    need(3 <= units <= 64, "bounded native linker unit population")
    edits = (
        ('report["units_planned"] == 36', f'report["units_planned"] == {units}', 1),
        ('"complete fresh declared-profile, 36-unit native build receipt"',
         f'"complete fresh declared-profile, {units}-unit native build receipt"', 1),
        ('range(34)', f'range({units - 2})', 1),
        ('len(report["processes"]) == 37', f'len(report["processes"]) == {units + 1}', 1),
        ('struct.pack("<3Q", 36, 4, 0)', f'struct.pack("<3Q", {units}, 4, 0)', 1),
        ('units=36', f'units={units}', 2),
    )
    source = original
    for before, after, count in edits:
        need(source.count(before.encode()) == count, "exact original unit-count context")
        source = source.replace(before.encode(), after.encode())
    inverse = source
    for before, after, count in reversed(edits):
        need(inverse.count(after.encode()) == count, "exact inverse unit-count context")
        inverse = inverse.replace(after.encode(), before.encode())
    need(inverse == original and ORIGINAL.read_bytes() == original, "complete original-reader inverse")
    module = types.ModuleType("layout_original_artifact_reader")
    module.__file__ = str(ORIGINAL)
    exec(compile(source, str(ORIGINAL) + ":layout-unit-counts", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    proof = dict(original_sha256=ORIGINAL_SHA, derived_sha256=digest(source),
        complete_original_reader_inverse=True, original_units=36, selected_units=units,
        all_original_stream_object_tool_inode_and_byte_comparisons_preserved=True)
    return module, proof


def check(first, second):
    first, second = Path(first).resolve(strict=True), Path(second).resolve(strict=True)
    reports = [json.loads((p / "build.json").read_bytes()) for p in (first, second)]
    admissions = [json.loads((p.parent / "composed/source-admission.json").read_bytes())
                  for p in (first, second)]
    functions = admissions[0]["functions"]
    need(type(functions) is int and 2019 < functions <= 4096, "bounded admitted function population")
    for directory, admission, report in zip((first, second), admissions, reports):
        candidate = json.loads((directory.parent / "candidate.json").read_bytes())
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["complete_parent_inverse"] is True
             and admission["opcode"] == 226
             and admission["functions"] == report["functions"] == candidate["functions"] == functions
             and admission["source_sha256"] == report["source_sha256"] == candidate["source_sha256"]
             and candidate["native_sha256"] == report["native_sha256"]
             and candidate["source_admission_sha256"] == digest(
                 (directory.parent / "composed/source-admission.json").read_bytes()),
             "whole current source admission bound to the native build")
    need(reports[0]["units_planned"] == reports[1]["units_planned"], "matching selected unit counts")
    module, proof = reader(reports[0]["units_planned"])
    def external_inputs():
        result = {}
        for directory, report in zip((first, second), reports):
            runtime = module.read(directory / "runtime.hepta")
            need(len(re.findall(rb"^fn ", runtime, re.M)) == functions
                 and b"fn rankn_expand225_command(" in runtime
                 and b"fn rankn_repeat226_offset(" in runtime, "admitted combined source and both handlers")
            for name, expected in report["inputs"].items():
                actual = module.identity(module.read(Path(name)))
                need(actual == expected, "complete external native build input: " + name)
                result[name] = actual
        return result
    before = external_inputs()
    result = module.check(first, second, functions, PREFIX)
    need(external_inputs() == before, "all complete external inputs unchanged")
    result.update(schema="heptatorch.layout-extensions.cold-pair.v1", profile="expand225-repeat226",
                  source_admissions=[module.identity(module.read(p.parent / "composed/source-admission.json"))
                                     for p in (first, second)],
                  candidate_receipts=[module.identity(module.read(p.parent / "candidate.json"))
                                      for p in (first, second)],
                  original_reader_unit_adaptation=proof,
                  complete_external_build_input_custody_rechecked=True,
                  complete_original_regression_executed=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    need(not args.output.exists(), "new result path")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = check(args.first, args.second)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_LAYOUT_COLD_PAIR",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "compared_artifacts"}, sort_keys=True))


if __name__ == "__main__":
    main()
