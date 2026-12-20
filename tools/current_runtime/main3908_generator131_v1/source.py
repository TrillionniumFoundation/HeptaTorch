"""Reconstruct the exact canonical parent, then apply complete reversible source edits."""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise ValueError("complete Generator131 source common")
C = types.ModuleType("generator3908_source_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
SCHEMA = "heptatorch.main3908.generator131.qualification-package.v1"


@contextmanager
def fixture_modules(repository, spec, inputs):
    names = ("current_runtime_fixtures", "current_runtime_generator_fixtures")
    before = {name: sys.modules.get(name) for name in names}
    modules = {}
    try:
        for name in names:
            row = spec["fixture_modules"][name]
            filename = C.path(repository, row["path"])
            module = C.module(filename, inputs.bind(filename, row), name)
            modules[name] = sys.modules[name] = module
        yield modules["current_runtime_generator_fixtures"]
    finally:
        for name, old in before.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old


def apply(raw, edits):
    C.need(type(raw) is bytes, "original whole source bytes")
    current, ledger = raw.decode("ascii", "strict"), []
    for edit in edits:
        before, after, count = (edit[key] for key in ("before", "after", "count"))
        C.need(before and type(count) is int and count > 0
               and current.count(before) == count, "exact complete source anchor")
        positions, start = [], 0
        while True:
            found = current.find(before, start)
            if found < 0:
                break
            positions.append(found)
            start = found + len(before)
        prior = current
        current = current.replace(before, after)
        ledger.append(dict(edit, positions=positions,
                           whole_before=C.identity(prior.encode("ascii")),
                           whole_after=C.identity(current.encode("ascii"))))
    restored = current
    for edit in reversed(ledger):
        pieces, cursor, shift = [], 0, 0
        for old in edit["positions"]:
            at = old + shift
            C.need(restored[at:at + len(edit["after"])] == edit["after"],
                   "complete exact coordinate inverse")
            pieces += [restored[cursor:at], edit["before"]]
            cursor = at + len(edit["after"])
            shift += len(edit["after"]) - len(edit["before"])
        pieces.append(restored[cursor:])
        restored = "".join(pieces)
        C.need(C.identity(restored.encode("ascii")) == edit["whole_before"],
               "whole intermediate source inverse")
    C.need(restored.encode("ascii") == raw, "entire original source restored")
    return current.encode("ascii"), {
        "complete_before": raw.decode("ascii"), "complete_after": current,
        "before": C.identity(raw), "after": C.identity(current.encode("ascii")),
        "edits": ledger, "complete_coordinate_inverse": True,
    }


def complete_functions(raw):
    text = raw.decode("ascii", "strict")
    tree = ast.parse(text)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            C.need(node.name not in result, "unique top-level source definition")
            result[node.name] = ast.dump(node, include_attributes=False)
    return result


def derive(repository, parent, spec, inputs):
    parent = Path(parent).resolve(strict=True)
    with fixture_modules(repository, spec, inputs) as fixture:
        parent_proof = fixture.verify_qualifier(parent, inputs)
    parent_raw = inputs.bind(parent / "package-manifest.json")
    parent_manifest = C.decode(parent_raw)
    C.need(parent_manifest["schema"] == "heptatorch.generator800-original-qualification-source.v1",
           "complete original canonical800 package retained as source")
    members, modes = {}, {}
    for name, row in parent_manifest["files"].items():
        filename = C.path(parent, name)
        raw = inputs.bind(filename, row)
        C.need(C.regular(filename)[1]["mode"] == row["mode"], "original source mode")
        members[name], modes[name] = raw, row["mode"]
    members["package-manifest.json"] = parent_raw
    modes["package-manifest.json"] = C.regular(parent / "package-manifest.json")[1]["mode"]
    outputs = {"parent800/" + name: raw for name, raw in members.items()}
    output_modes = {"parent800/" + name: modes[name] for name in members}
    outputs.update({name: raw for name, raw in members.items() if name != "package-manifest.json"})
    output_modes.update({name: modes[name] for name in members if name != "package-manifest.json"})
    patches = C.decode(inputs.bind(HERE / "source-edits.json",
                                   spec["package_inputs"]["source-edits.json"]))
    C.need(patches["schema"] == "heptatorch.main3908.generator131.complete-patch-result.v1"
           and set(patches["complete_ledgers"]) == {"run.py", "admission.py", "processes.py"},
           "three complete fixed source transformations")
    changes = {}
    expected = {
        "run.py": {"package", "tensor_owner", "entry59", "main"},
        "admission.py": {"admit"},
        "processes.py": {"ToolAudit"},
    }
    for name, declared in patches["complete_ledgers"].items():
        original = members[name]
        C.need(original == declared["complete_before"].encode("ascii")
               and C.identity(original) == declared["before"], "exact complete original " + name)
        result, change = apply(original, declared["edits"])
        C.need(result == declared["complete_after"].encode("ascii")
               and change == declared, "full source derivation and inverse reproduce author bytes")
        before_bodies, after_bodies = complete_functions(original), complete_functions(result)
        C.need(before_bodies.keys() == after_bodies.keys()
               and {key for key in before_bodies if before_bodies[key] != after_bodies[key]}
               == expected[name], "only explicitly declared original definitions changed")
        outputs[name], changes[name] = result, change
    entry_edits = [
        {"before": "RUNTIME_LINKER='0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7'",
         "after": "RUNTIME_LINKER='083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89'",
         "count": 1, "label": "actual separately rebuilt HIASTKR1 image16 tool"},
        {"before": "OLD_SESSION='aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16'",
         "after": "OLD_SESSION='c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb'",
         "count": 1, "label": "actual separately rebuilt three-parameter image16 tool"},
    ]
    C.need(C.identity(members["test_entry.py"]) == spec["original_entry"],
           "whole original entry59, never a different probe fixture")
    entry_raw, changes["test_entry.py"] = apply(members["test_entry.py"], entry_edits)
    C.need(complete_functions(entry_raw) == complete_functions(members["test_entry.py"]),
           "all59 original function bodies and assertions entirely unchanged")
    outputs["test_entry.py"] = entry_raw
    adaptation = C.decode(members["adaptation.json"])
    entry = adaptation["files"]["test_entry.py"]
    C.need(entry["derived_sha256"] == C.identity(members["test_entry.py"])["sha256"]
           and entry["comparisons_expectations_or_case_bodies_changed"] is False,
           "original entry source inverse")
    entry["changes"] += [{key: row[key] for key in ("before", "after")} for row in entry_edits]
    entry["derived_sha256"] = C.identity(entry_raw)["sha256"]
    inverse = entry_raw.decode("ascii")
    for edit in reversed(entry["changes"]):
        C.need(inverse.count(edit["after"]) == 1, "unique entire original entry inverse")
        inverse = inverse.replace(edit["after"], edit["before"], 1)
    C.need(inverse.encode("ascii") == members["frozen/test_entry.py"],
           "two-level exact inverse to the complete original59 program")
    adaptation_raw = C.encode(adaptation)
    outputs["adaptation.json"], changes["adaptation.json"] = apply(members["adaptation.json"], [
        {"before": members["adaptation.json"].decode("ascii"),
         "after": adaptation_raw.decode("ascii"), "count": 1,
         "label": "append only two tool identity source inverses"}])
    for name in ("qualify.py", "probe.hia", "client.py", "reference.py", "reference.cpp",
                 "controls.py", "observe.py", "pytorch_cpu_generator_oracle.py"):
        C.need(outputs[name] == members[name], "entire original numerical/control source " + name)
    C.need(C.identity(outputs["probe.hia"]) == spec["original_probe"],
           "whole original separately compiled probe unchanged")
    proof = {
        "schema": "heptatorch.main3908.generator131.complete-source-inverse.v1",
        "status": "PASS_COMPLETE_SOURCE_DERIVATION_ONLY", "canonical800_parent": parent_proof,
        "complete_parent_manifest": C.identity(parent_raw), "complete_changes": changes,
        "original131_cases_unchanged": True, "original11_compiles_still_required": True,
        "original71_processes_still_required": True, "separate_preparation_processes": 9,
        "original64_cold_manifest_unchanged": True, "native_qualification": "HOLD",
    }
    outputs["source-inverse.json"] = C.encode(proof)
    output_modes["source-inverse.json"] = 0o644
    manifest = {
        "schema": SCHEMA, "source": spec["candidate_source"], "native": spec["candidate_native"],
        "source_inverse": C.identity(outputs["source-inverse.json"]),
        "original_parent_manifest": C.identity(parent_raw),
        "files": {name: dict(C.identity(raw), mode=output_modes[name])
                  for name, raw in sorted(outputs.items())},
        "original131_cases_unchanged": True, "canonical800_production_not_modified": True,
        "qualification": "HOLD",
    }
    return outputs, output_modes, manifest, adaptation, proof


def verify(repository, package, spec, inputs):
    package = Path(package).resolve(strict=True)
    outputs, modes, manifest, adaptation, proof = derive(repository, package / "parent800", spec, inputs)
    raw = inputs.bind(package / "package-manifest.json")
    C.need(C.decode(raw) == manifest and raw == C.encode(manifest), "whole exact new source manifest")
    actual = set()
    for filename in package.rglob("*"):
        C.need(not filename.is_symlink() and (filename.is_file() or filename.is_dir()),
               "complete regular source tree")
        if filename.is_file():
            actual.add(filename.relative_to(package).as_posix())
    C.need(actual == set(outputs) | {"package-manifest.json"}, "no omitted or additional package source")
    for name, expected in outputs.items():
        filename = C.path(package, name)
        C.need(inputs.bind(filename) == expected and C.regular(filename)[1]["mode"] == modes[name],
               "entire derived source identity/mode " + name)
    return {"complete_original_adaptation": adaptation, "complete_source_proof": proof,
            "manifest_sha256": C.identity(raw)["sha256"], "file_count": len(outputs) + 1,
            "canonical800_unmodified": True, "original_cases_and_controls_unchanged": True}


def materialize(repository, parent, package, spec, inputs):
    package = Path(package).absolute()
    C.need(package.resolve() == package and not package.exists()
           and not package.is_relative_to(parent) and not Path(parent).is_relative_to(package),
           "fresh separate source copy")
    outputs, modes, manifest, adaptation, proof = derive(repository, parent, spec, inputs)
    package.mkdir(parents=True)
    for name, raw in sorted(outputs.items()):
        C.write_bytes(C.path(package, name), raw, modes[name])
    C.write_bytes(package / "package-manifest.json", C.encode(manifest), 0o644)
    return verify(repository, package, spec, inputs)


def restore(repository, output, spec, inputs):
    output = Path(output).absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh source restoration directory")
    output.mkdir(parents=True)
    parent = output / "canonical800"
    with fixture_modules(repository, spec, inputs) as fixture:
        fixture.restore_qualifier(repository, parent, inputs)
    result = materialize(repository, parent, output / "qualifier", spec, inputs)
    C.write(output / "source.json", result)
    return result
