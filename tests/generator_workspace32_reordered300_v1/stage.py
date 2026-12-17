#!/usr/bin/env python3
"""Restore the complete original source and derive only bounded ABI59 bindings."""
import argparse
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support as S
assert sys.path.pop(0) == str(HERE)

NAMES = ("admission.py", "processes.py", "run.py", "test_entry.py",
         "observe.py", "client.py", "probe.hia", "controls.py")


def derive(parent, inputs):
    parent = Path(parent)
    old_manifest = json.loads(inputs.bind(parent / "package-manifest.json", S.ORIGINAL_QUALIFIER))
    members = old_manifest["files"]
    result, proofs = {}, {}
    identities = (
        ("24011e3c861e3b0e77c6a25c07116375cded2225c1f05f42cd84aa1e4a139215", S.SOURCE),
        ("52e89b1cb6f4b859d3c9c2f5b528c8c22ddd983e21990a4a4dd5357625c3aba2", S.IMAGE),
        ("e6eca58702d42be6dedae69a402d829c60444f2f4d4283b33cf4fc0ccfe34961", S.MANIFEST),
        ("761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e", S.LINKER),
        ("0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7", S.RUNTIME_LINKER),
        ("aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16", S.OLD_LINKER),
    )
    for name in NAMES:
        original = inputs.bind(parent / name, members[name]["sha256"])
        changes, allowed = [], set()
        if name == "admission.py":
            changes = [(before, after, 1) for before, after in identities]
        elif name == "test_entry.py":
            changes = [(before, after, 1) for before, after in identities[-2:]]
        elif name == "run.py":
            changes = [("actual_current14", "actual_current51", 2)]
            allowed = {"entry59"}
        elif name == "processes.py":
            changes = [
                ("current14", "current51", 2),
                ("need(len(self.objects)==14,'full14 actual objects required by original entry qualification')",
                 "need(len(self.objects)==51,'full51 actual objects required by original entry qualification')", 1),
            ]
            allowed = {"ToolAudit"}
        if name.endswith(".py"):
            raw, proof = S.edited(original, changes, allowed)
        else:
            S.need(name == "probe.hia" and not changes and not allowed,
                   "only the complete unchanged original HIA probe uses byte identity")
            raw = original
            proof = dict(original=S.pin(original), derived=S.pin(raw), changes=[],
                         changed_function_ASTs=[], whole_original_inverse=True,
                         non_python_complete_bytes_unchanged=True)
        if name == "test_entry.py":
            S.need(S.sha(raw) == "a081b03d20749a7188f6f5e2285b284facb56abc19aaeef64f1d8c9f3932e748",
                   "same complete original59 expectation source as the actual local v2 run")
        result[name] = raw
        proofs[name] = proof
    S.need(all(result[name] == inputs.bind(parent / name) for name in
               ("observe.py", "client.py", "probe.hia", "controls.py")),
           "all original Owner, packet, probe and dispatcher source bytes preserved")
    return result, proofs, {name: members[name]["mode"] for name in NAMES}


def verify_stage(root, support, capsule, inputs):
    root = Path(root)
    with S.fixture_modules(support, inputs) as modules:
        original_proof = modules["current_runtime_generator_fixtures"].verify_qualifier740(
            root / "original740", inputs)
    files, proofs, modes = derive(root / "original740", inputs)
    report = json.loads(inputs.bind(root / "report.json"))
    S.need(report["status"] == "PASS_COMPLETE_ORIGINAL_SOURCE_AND_EXPLICIT_ABI59_SUCCESSOR"
           and report["source_inverse"] == proofs
           and report["original_qualifier_proof"] == original_proof,
           "fresh complete original source inverse equals its actual stage")
    members = {name: dict(S.pin(raw), mode=modes[name]) for name, raw in files.items()}
    S.fixed_members(root / "qualifier", members, inputs)
    for name, raw in files.items():
        S.need(inputs.bind(root / "qualifier" / name) == raw, "entire exact executed successor")
    S.need(report["capsule"] == S.capsule(capsule, inputs)
           and report["entry59_only"] is True and report["original131_qualified"] is False
           and report["historical_full20_source_lineage_replayed"] is False,
           "bounded stage and complete actual capsule")
    return report


def main():
    S.flags()
    sys.addaudithook(S.pure_audit)
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("support", "capsule", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.support, args.capsule = (p.resolve(strict=True) for p in (args.support, args.capsule))
    out = args.output.absolute()
    S.need(not out.exists(), "fresh separate source stage")
    out.mkdir(parents=True)
    inputs = S.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "support.py")
    capsule_proof = S.capsule(args.capsule, inputs)
    with S.fixture_modules(args.support, inputs) as modules:
        fixture = modules["current_runtime_generator_fixtures"]
        original = fixture.restore_qualifier740(args.support, out / "original740", inputs)
        original_proof = fixture.verify_qualifier740(original, inputs)
    files, proofs, modes = derive(original, inputs)
    target = out / "qualifier"
    target.mkdir()
    for name, raw in files.items():
        path = target / name
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(modes[name])
        S.need(inputs.bind(path) == raw, "whole executed source copy")
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    report = dict(schema="heptatorch.workspace32.common2662.abi59.source-stage.v2",
        status="PASS_COMPLETE_ORIGINAL_SOURCE_AND_EXPLICIT_ABI59_SUCCESSOR",
        original_qualifier_files=63, derived_files=len(files), source_inverse=proofs,
        original_qualifier_proof=original_proof, capsule=capsule_proof,
        entry59_only=True, original59_expectations_unchanged=True,
        original_owner_and_wire_source_unchanged=True,
        old_original_admit_function_invoked=False,
        historical_full20_source_lineage_replayed=False,
        original131_qualified=False, original35_qualified=False,
        native_executed=False, Torch_executed=False, full_pytorch_rewrite_complete=False,
        inputs=inputs.finish())
    S.save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in
        ("status", "original_qualifier_files", "derived_files", "native_executed")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
