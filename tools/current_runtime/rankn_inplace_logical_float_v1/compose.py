#!/usr/bin/env python3
"""Add four floating noAD logical_not_ domains with a complete parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d"
PREDECESSOR = "tools/current_runtime/rankn_inplace_not_v1/compose.py"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
TARGET = "rankn_inplace_not_tensor"
ALIAS = "rankn_inplace_logical_previous_tensor"
ANCESTORS = ("parent2778", "parent2777", "parent2769", "parent2764", "parent2699", "parent2712")
OWN = ("compose.py", "build.py", "freeze_lock.py", "derive.py", "algorithms.hepta",
       "wrapper.hepta", "inherited-inputs.json", "source-lock.json")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "complete ordinary source " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "stable complete source " + str(path))
    return raw


def module(path, name):
    original = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == original, "entire imported source unchanged")
    return result


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA function population")
    return result


def inherited():
    seed = json.loads(read(HERE / "inherited-inputs.json"))
    need(seed["schema"] == "heptatorch.inplace-logical-float.inherited-inputs.v1"
         and seed["parent"]["sha256"] == PARENT, "complete fixed common2784 parent and producer seed")
    captured = {}
    for relative, pin in seed["producer_files"].items():
        path = ROOT / relative
        need(identity(read(path)) == pin, "entire fixed inherited producer " + relative)
        captured[str(path)] = pin
    for name, pin in seed["feature_files"].items():
        need(identity(read(HERE / name)) == pin, "entire fixed new source " + name)
    return seed, captured


def source_paths():
    seed, unused = inherited()
    return tuple(sorted({HERE / name for name in OWN} | {ROOT / name for name in seed["producer_files"]}))


def assemble(parent):
    old = functions(parent)
    wrapper = read(HERE / "wrapper.hepta")
    need(functions(wrapper) == {TARGET: wrapper} and ALIAS not in old,
         "one complete original-domain wrapper and vacant retained-body alias")
    derive = module(HERE / "derive.py", "inplace_float_complete_native_derivation")
    added, proof = derive.generate(parent)
    need(len(added) == 3 and set(added).isdisjoint(old), "exactly three complete new float bodies")
    alias = old[TARGET].replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    kernel = b"".join(added[name] for name in sorted(added))
    need(parent.count(old[TARGET]) == 1, "one complete parent mutation entry")
    return parent.replace(old[TARGET], wrapper, 1) + alias + kernel, added, proof


def prepare_lock(parent_path):
    seed, unused = inherited()
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "every actual fixed parent byte")
    source, added, derivation = assemble(parent)
    common = module(ROOT / COMMON, "inplace_float_original_closure_producer")
    checker = common.module(ROOT / common.CHECKER, "inplace_float_original_external_declarations")
    roots = sorted(set(added) | {TARGET, ALIAS})
    closure, external = common.closure(functions(source), roots, checker.external(functions(parent)))
    return dict(schema="heptatorch.inplace-logical-float.complete-source-lock.v1",
        parent=seed["parent"], source=identity(source), functions=len(functions(source)),
        wrapper=identity(read(HERE / "wrapper.hepta")), original_entry=identity(functions(parent)[TARGET]),
        added={name: identity(body) for name, body in added.items()}, complete_native_derivation=derivation,
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        opcode=60028, admitted_action=1, admitted_dtypes=[0, 4, 5, 6],
        old_Bool_I64_body_retained=True, previous_numerical_qualification_transferred=False)


def validate(parent, source, lock, common):
    before, after = functions(parent), functions(source)
    expected, added, derivation = assemble(parent)
    wrapper = read(HERE / "wrapper.hepta")
    need(identity(parent) == lock["parent"] and lock["parent"]["sha256"] == PARENT,
         "entire exact common2784 parent")
    need((len(before), len(after), lock["functions"]) == (2784, 2788, 2788)
         and set(after) == set(before) | set(added) | {ALIAS}, "complete parent and four additional functions")
    need([name for name in before if before[name] != after[name]] == [TARGET],
         "all2783 other original complete functions remain unchanged")
    need(after[TARGET] == wrapper and identity(wrapper) == lock["wrapper"]
         and all(after[name] == body for name, body in added.items())
         and {name: identity(body) for name, body in added.items()} == lock["added"],
         "every full replacement and added native body equals its original derivation")
    alias = before[TARGET].replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    need(after[ALIAS] == alias and identity(before[TARGET]) == lock["original_entry"],
         "complete old Bool/I64 mutation body retained with only its declaration renamed")
    suffix = alias + b"".join(added[name] for name in sorted(added))
    need(source.endswith(suffix), "entire appended body suffix")
    inverse = source[:-len(suffix)]
    need(inverse.count(wrapper) == 1 and inverse.replace(wrapper, before[TARGET], 1) == parent,
         "every original parent byte recovered by full inverse")
    need(derivation == lock["complete_native_derivation"], "both original mutation-body inverses and every explicit edit")
    checker = common.module(ROOT / common.CHECKER, "inplace_float_entire_dependency_checker")
    declarations = checker.external(before)
    need(declarations == checker.external(after), "entire native external interface unchanged")
    closure, external = common.closure(after, sorted(set(added) | {TARGET, ALIAS}), declarations)
    need(closure == lock["complete_dependency_closure"] and external == lock["complete_external_dependency_closure"],
         "every complete direct and transitive native dependency")
    need(source == expected and identity(source) == lock["source"], "whole fixed assembled source")
    return dict(complete_common2784_parent_inverse=True, original_functions_unchanged=2783,
        complete_old_Bool_I64_mutation_retained=True, full_native_derivation=derivation,
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        new_functions=sorted(set(added) | {ALIAS}), changed_function=TARGET,
        opcode=60028, action=1, dtype_codes=[0, 4, 5, 6], no_new_external_calls=True,
        no_new_descriptor_fields=True, native_executed=False, runtime_qualified=False)


def compose(parent_path, expected_parent_sha256=PARENT, parent2778=None, parent2777=None,
            parent2769=None, parent2764=None, parent2699=None, parent2712=None):
    need(__debug__ and expected_parent_sha256 == PARENT, "exact parent with all assertions enabled")
    seed, captured = inherited()
    ancestors = dict(parent2778=parent2778, parent2777=parent2777, parent2769=parent2769,
                     parent2764=parent2764, parent2699=parent2699, parent2712=parent2712)
    need(all(path is not None for path in ancestors.values()), "all six complete actual ancestor sources")
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "whole current2784 aggregate")
    captured[str(Path(parent_path))] = identity(parent)
    for name, path in ancestors.items():
        need(identity(read(path)) == seed["ancestors"][name], "whole fixed ancestor " + name)
        captured[str(Path(path))] = identity(read(path))
    for path in source_paths():
        captured[str(path)] = identity(read(path))
    previous = module(ROOT / PREDECESSOR, "inplace_float_entire_original_composer")
    regenerated, parent_report = previous.compose(parent2778, previous.PARENT, parent2777,
        parent2769, parent2764, parent2699, parent2712)
    need(regenerated == parent, "complete2784 parent regenerated through every original source proof")
    for path, pin in parent_report["inputs"].items():
        simple = {key: pin[key] for key in ("bytes", "sha256")}
        need(captured.setdefault(path, simple) == simple and identity(read(path)) == simple,
             "one unchanged physical identity for every original source producer")
    common = module(ROOT / COMMON, "inplace_float_complete_original_structure")
    source, added, derivation = assemble(parent)
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.inplace-logical-float.complete-source-lock.v1"
         and lock["opcode"] == 60028 and lock["admitted_action"] == 1
         and lock["admitted_dtypes"] == [0, 4, 5, 6], "complete fixed floating mutation domain")
    proof = validate(parent, source, lock, common)
    # This extension changes no public dispatcher or complete public handler.
    # Execute the original structural and whole-u64 routing predicate unchanged.
    structure = common.structural(parent, source)
    original_extra = parent_report["structure"]["complete_original_additional_readonly_closures"]
    contract = json.loads(read(ROOT / common.CONTRACT))
    allowed = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    readonly = common.module(ROOT / common.READONLY, "inplace_float_original_readonly_closures")
    extra = {"readonly_closures": {name: {"opcodes": allowed} for name in original_extra}}
    checked = readonly.readonly_closures(functions(source), extra, types.SimpleNamespace(need=need))
    need(len(checked) == 14 and checked == original_extra, "every original additional read-only closure")
    structure["complete_original_additional_readonly_closures"] = checked
    bodies = functions(source)
    controls = []
    changes = (
        ("erase-original-mutation", source.replace(bodies[ALIAS], b"", 1)),
        ("change-floating-zero-mask", source.replace(bodies["rankn_inplace_logical_float_value"],
            bodies["rankn_inplace_logical_float_value"].replace(b'"value":32767}', b'"value":65535}', 1), 1)),
        ("bypass-version-preflight", source.replace(bodies["rankn_inplace_logical_float_tensor"],
            bodies["rankn_inplace_logical_float_tensor"].replace(b'"version_can_bump"', b'"bump_version"', 1), 1)),
        ("change-old-Bool-I64-loop", source.replace(bodies["rankn_inplace_not_visit"],
            bodies["rankn_inplace_not_visit"].replace(b'"value":18446744073709551615}', b'"value":1}', 1), 1)),
    )
    for name, bad in changes:
        need(bad != source, "actual changed-source negative control " + name)
        try:
            validate(parent, bad, dict(lock, source=identity(bad)), common)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="EXPECTED_REJECTION", error=str(error),
                                 whole_candidate_identity_rebound=True))
        else:
            raise ValueError("changed source accepted: " + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()), "all complete physical inputs unchanged")
    return source, dict(schema="heptatorch.inplace-logical-float.source-admission.v1",
        status="PASS_COMPLETE_FLOAT_INPLACE_SOURCE_AND_ORIGINAL_ROUTE_PREDICATES",
        functions=len(bodies), source=identity(source), parent=identity(parent), proof=proof, structure=structure,
        complete_original_common2784_report=parent_report, corruption_controls=controls, inputs=captured,
        all_inputs_unchanged=True, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    for name in ANCESTORS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256,
        *(getattr(args, name) for name in ANCESTORS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
