#!/usr/bin/env python3
"""Preserve the entire2345 coordinator and append the immutable original legacy221 population."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPPORT_SHA = "9fde9342e5a4d8f3ba60618bd59b8a0a0333f0ec20dd6cb644007a60a19b1e0d"
PARENT_PATH = "tests/nested_options_logical_v1/inherit.py"
PARENT_SHA = "e11c67983c167fc51beb67a9cefcc6d395b32542d01b5d4e615425a617ea073e"
PARENT_BODY_SHA = "c51b89418ef7389a942a0dfeaf315b56ab53218dc7020038bbd8a66ed07ccb3b"
DERIVED_SHA = "8f24049e53ab25e3ba7950145dcbff97df75b69951fae513cad47bf93ac56c1d"
EDITS = [
    [
        "\"\"\"Execute every original nested/training/layout/AD gate and both complete logical populations on one image.\"\"\"",
        "\"\"\"Execute every complete2345 population plus all original legacy221 depth32/64/65 cases on one image.\"\"\"",
        1
    ],
    [
        "heptatorch.nested-options-logical.same-image.v1",
        "heptatorch.combined-legacy221.all-populations.v1",
        1
    ],
    [
        "        copied = inputs.json(manifest)\n",
        "        for name in (\"driver.py\", \"integration.py\", \"run.py\", \"prepare.py\", \"support.py\",\n                     \"build_bridge.py\", \"source-lock.json\", \"README.md\"):\n            inputs.read(_LEGACY_HERE / name)\n        copied = inputs.json(manifest)\n",
        1
    ],
    [
        "        report[\"logical_integration\"] = logical_result\n",
        "        report[\"logical_integration\"] = logical_result\n        legacy = load(_LEGACY_HERE / \"integration.py\", \"complete_original_legacy221_all148\")\n        legacy_result = legacy.execute(stage, inputs, application, prefix, manifest, wheel, binary,\n                                       baseline, references, native, output)\n        report[\"legacy221_integration\"] = legacy_result\n        report.update(original2345_native_cases=14456, original2345_fresh_reference_cases=13777,\n                      additional_original_legacy221_native_cases=148,\n                      additional_original_legacy221_fresh_reference_cases=148)\n",
        1
    ],
    [
        "        required |= training.REQUIRED | integration.REQUIRED | logical.REQUIRED\n",
        "        required |= training.REQUIRED | integration.REQUIRED | logical.REQUIRED | legacy.REQUIRED\n",
        1
    ],
    [
        "native_case_total_excluding_controls=14456,",
        "native_case_total_excluding_controls=14604,",
        1
    ],
    [
        "fresh_reference_cases=13777, native_controls_executed=True)",
        "fresh_reference_cases=13925, native_controls_executed=True)",
        1
    ],
    [
        "PASS_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_ALL_POPULATIONS",
        "PASS_CURRENT2345_WITH_ALL_ORIGINAL_LEGACY221_POPULATIONS",
        1
    ],
    [
        "FAIL_NESTED_OPTIONS_LOGICAL_SAME_IMAGE_POPULATIONS",
        "FAIL_CURRENT2345_WITH_ORIGINAL_LEGACY221_POPULATIONS",
        1
    ]
]


def helper():
    path = HERE / "support.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SUPPORT_SHA
    spec = importlib.util.spec_from_file_location("combined_legacy221_driver_support", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive():
    h = helper()
    previous = h.load(ROOT / PARENT_PATH, "combined_legacy221_complete_parent", PARENT_SHA)
    original, parent, parent_proof = previous.derive("run.py")
    h.need(h.identity(parent) == dict(bytes=33599, sha256=PARENT_BODY_SHA),
           "whole original54-stage receiving coordinator")
    derived, inverse = h.derive(parent, EDITS)
    h.need(h.identity(derived) == dict(bytes=34397, sha256=DERIVED_SHA),
           "whole explicit57-stage successor coordinator")
    ast.parse(derived)
    proof = dict(schema="heptatorch.combined-legacy221.complete-entry-inverse.v1",
        status="PASS_COMPLETE2345_PLUS_LEGACY148_ENTRY_SOURCE_INVERSE_ONLY",
        original=parent_proof, original54_stage_body=h.identity(parent), derived57_stage_body=h.identity(derived),
        additional_source_inverse=inverse, whole_original_source_inverse=True,
        complete_original54_stages_preserved=True, all_original_numerical_owner_and_custody_predicates_preserved=True,
        additional_original_legacy221_cases=148, old_runtime_qualification_transferred=False,
        native_executed=False, full_pytorch_rewrite_complete=False)
    return previous, original, parent, derived, parent_proof, proof


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args, rest = parser.parse_known_args()
    h = helper()
    h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated asserted Python -I -S -B")
    previous, original, parent, derived, parent_proof, proof = derive()
    own = h.read(Path(__file__).resolve())
    if args.source_only:
        h.need(not rest, "source-only complete-entry preflight has no runtime arguments")
        files = {p.name for p in HERE.glob("*.py")}
        expected = {"support.py", "build_bridge.py", "prepare.py", "run.py", "integration.py", "driver.py"}
        h.need(files == expected, "every new Python entry parsed")
        for name in sorted(files):
            ast.parse(h.read(HERE / name), filename=str(HERE / name))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        h.dump(args.output, proof)
        print(json.dumps(dict(status=proof["status"], original_required_stages=54,
                             derived_required_stages=57, source_only=True, native_executed=False)))
        return
    location = ROOT / "tests/nested_options_logical_v1/run.py"
    predecessor = h.read(location)
    value = types.ModuleType("combined_legacy221_preserved_complete2345")
    # Preserve every original HERE-dependent producer and binding path.
    value.__file__ = str(location)
    value._LEGACY_HERE = HERE
    value._LOGICAL_SOURCE_PROOF = parent_proof
    value._NESTED_SOURCE_PROOF = parent_proof["original_to_nested2330"]
    exec(compile(derived, str(location) + ":whole-plus-original-legacy148", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    value.main()
    h.need(h.read(Path(__file__).resolve()) == own and h.read(location) == predecessor
           and derive()[5] == proof, "complete parent, successor, all receiving inverse ledgers and inputs unchanged")
    parent_proof.update(producer=dict(path=str(location), **h.identity(predecessor)),
                        helper=dict(path=str(ROOT / PARENT_PATH), **h.identity(h.read(ROOT / PARENT_PATH))))
    h.dump(args.output / "inherited-entry-admission.json", parent_proof)
    proof.update(executed_entry=h.identity(own), complete_parent_coordinator=h.identity(parent),
                 complete_executed_coordinator=h.identity(derived))
    h.dump(args.output / "legacy221-complete-entry-admission.json", proof)
    with (args.output / "original2345-complete-coordinator.py").open("xb") as stream:
        stream.write(parent)
    with (args.output / "legacy221-complete-coordinator.py").open("xb") as stream:
        stream.write(derived)


if __name__ == "__main__":
    main()
