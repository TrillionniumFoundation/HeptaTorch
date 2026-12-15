#!/usr/bin/env python3
"""Bind exact unfold2102 to both current2096 parents and compare every cold artifact."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
SOURCE_SHA = "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae"
ELF_SHA = "2ecb889eba65eaac72a1bbd371130d692aec9835792e7f29691fd183b12ec060"
PARENT_SOURCE_SHA = "b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54"
PARENT_ELF_SHA = "d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4"
PREFIX = "hiaunfold227"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def reader():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "complete fixed original artifact predicate")
    edits = (
        ('report["units_planned"] == 36', 'report["units_planned"] == 38', 1),
        ('"complete fresh declared-profile, 36-unit native build receipt"',
         '"complete fresh declared-profile, 38-unit native build receipt"', 1),
        ('range(34)', 'range(36)', 1),
        ('len(report["processes"]) == 37', 'len(report["processes"]) == 39', 1),
        ('struct.pack("<3Q", 36, 4, 0)', 'struct.pack("<3Q", 38, 4, 0)', 1),
        ('units=36', 'units=38', 2),
    )
    derived = original
    for before, after, count in edits:
        need(derived.count(before.encode()) == count, "exact original count context")
        derived = derived.replace(before.encode(), after.encode())
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after.encode()) == count, "exact inverse count context")
        inverse = inverse.replace(after.encode(), before.encode())
    need(inverse == original and ORIGINAL.read_bytes() == original, "whole original reader inverse")
    module = types.ModuleType("unfold2102_original_complete_artifact_reader")
    module.__file__ = str(ORIGINAL)
    exec(compile(derived, str(ORIGINAL) + ":explicit38", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    proof = dict(original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived),
        whole_original_source_inverse=True, original_units=36, selected_units=38,
        selected_functions=2102, selected_opcode=227, selected_prefix=PREFIX,
        all_original_stream_object_tool_inode_and_byte_comparisons_preserved=True)
    return module, proof


def admit(directory, parent, module):
    directory, parent = Path(directory).resolve(strict=True), Path(parent).resolve(strict=True)
    read, identity = module.read, module.identity
    parent_binding = module.bind(parent, 2096, "hiarepeat")
    need(parent_binding["source_sha256"] == PARENT_SOURCE_SHA
         and parent_binding["native_sha256"] == PARENT_ELF_SHA
         and len(parent_binding["artifacts"]) == 120, "complete current2096 parent image")
    current = module.bind(directory, 2102, PREFIX)
    need(current["source_sha256"] == SOURCE_SHA and current["native_sha256"] == ELF_SHA
         and len(current["artifacts"]) == 120, "complete explicitly selected2102 image")
    report = json.loads(read(directory / "build.json"))
    admission_path = directory.parent / "composed/source-admission.json"
    candidate_path = directory.parent / "candidate.json"
    admission, candidate = json.loads(read(admission_path)), json.loads(read(candidate_path))
    need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
         and admission["opcode"] == 227 and admission["functions"] == 2102
         and admission["parent_functions"] == 2096
         and admission["source_sha256"] == SOURCE_SHA
         and admission["parent_source_sha256"] == PARENT_SOURCE_SHA
         and admission["complete_parent_inverse"] is True
         and admission["unchanged_parent_functions"] == 2095
         and admission["changed_parent_functions"] == ["command"], "complete exact parent source admission")
    need(candidate["status"] == "PASS_NATIVE_BUILD_ONLY"
         and candidate["functions"] == 2102 and candidate["units"] == 38
         and candidate["source_sha256"] == SOURCE_SHA and candidate["native_sha256"] == ELF_SHA
         and candidate["source_admission"] == admission
         and Path(candidate["actual_build"]).resolve(strict=True) == directory / "build.json"
         and candidate["actual_build_sha256"] == current["build_report"]["sha256"],
         "entire candidate receipt bound to this source admission and actual build")
    external = {}
    for inventory in (report["inputs"], admission["input_files"]):
        for name, recorded in inventory.items():
            actual = identity(read(Path(name)))
            need(actual == recorded, "whole external source/tool input: " + name)
            external[name] = actual
    for name, digest in candidate["source_and_tools"].items():
        actual = identity(read(Path(name)))
        need(actual["sha256"] == digest, "complete candidate source/tool input: " + name)
        external[name] = actual
    parent_source = parent.parent / "composed/aggregate.hepta"
    need(read(parent_source) == read(parent / "runtime.hepta"), "actual parent ELF uses the same whole source")
    compose = load(ROOT / "tools/current_runtime/rankn_unfold_v1/compose.py", "unfold2102_source_inverse")
    rebuilt, derived_admission = compose.compose(parent_source)
    need(rebuilt == read(directory / "runtime.hepta") == read(directory.parent / "composed/aggregate.hepta")
         and derived_admission == admission, "recomputed complete parent inverse and unchanged helper bodies")
    return dict(parent=parent_binding, current=current, external_inputs=external,
                source_admission=identity(read(admission_path)), candidate=identity(read(candidate_path)),
                complete_parent_source_inverse_recomputed=True)


def check(first, second, first_parent=None, second_parent=None):
    first, second = Path(first).resolve(strict=True), Path(second).resolve(strict=True)
    evidence = first.parent.parent
    first_parent = evidence / "repeat-cold1/native" if first_parent is None else Path(first_parent)
    second_parent = evidence / "repeat-cold2/native" if second_parent is None else Path(second_parent)
    module, proof = reader()
    before = [admit(first, first_parent, module), admit(second, second_parent, module)]
    result = module.check(first, second, 2102, PREFIX)
    need(result["units"] == 38 and result["compared_files"] == 120, "all complete2102 artifacts")
    need([admit(first, first_parent, module), admit(second, second_parent, module)] == before,
         "both complete current builds, parent images and all external inputs unchanged")
    result.update(schema="heptatorch.unfold2102.complete-cold-pair.v1", profile="unfold227-over-layout2096",
        opcode=227, prefix=PREFIX, current_source_parent_admissions=before,
        original_reader_unit_adaptation=proof, complete_external_build_input_custody_rechecked=True,
        complete_original_regression_executed=False, original44_AD_regression_executed=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("first-parent", "second-parent"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new cold pair receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = check(args.first, args.second, args.first_parent, args.second_parent)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_UNFOLD2102_COMPLETE_COLD_PAIR",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "units", "compared_files",
        "source_sha256", "native_sha256", "native_executed", "original44_AD_regression_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
