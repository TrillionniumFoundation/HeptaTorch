#!/usr/bin/env python3
"""Compose Bool/I64 in-place not with a complete singleton public-route extension."""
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
PARENT = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
PREDECESSOR = "tools/current_runtime/rankn_bool_bitwise_not_v1/compose.py"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
ALIAS = "rankn_inplace_not_previous_command"
TARGET = "rankn_inplace_not_command"
OPCODE = 60028
OWN = ("compose.py", "build.py", "freeze_lock.py", "kernel.hepta", "router.hepta",
       "inherited-inputs.json", "source-lock.json")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z0-9_]+)"\}')


def need(condition, message):
    if not condition:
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
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "stable complete source " + str(path))
    return raw


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "complete imported source unchanged")
    return value


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "every complete HIA function and unique name")
    return result


def inherited():
    seed = json.loads(read(HERE / "inherited-inputs.json"))
    need(seed["schema"] == "heptatorch.inplace-not.frozen-inherited-inputs.v1"
         and seed["parent"]["sha256"] == PARENT, "exact complete common2778 seed")
    captured = {}
    for relative, pin in seed["producer_files"].items():
        path = ROOT / relative
        need(identity(read(path)) == pin, "entire fixed inherited producer " + relative)
        captured[str(path)] = pin
    for name, pin in seed["feature_files"].items():
        need(identity(read(HERE / name)) == pin, "entire frozen new HIA producer " + name)
    return seed, captured


def source_paths():
    seed, unused = inherited()
    return tuple(sorted({HERE / name for name in OWN} |
                        {ROOT / name for name in seed["producer_files"]}))


def assemble(parent):
    before = functions(parent)
    router, kernel = read(HERE / "router.hepta"), read(HERE / "kernel.hepta")
    need(ALIAS not in before and parent.count(before["command"]) == 1, "vacant whole retained router alias")
    need(functions(router) == {"command": router}, "complete singleton entry wrapper")
    extra = functions(kernel)
    need(len(extra) == 5 and set(extra).isdisjoint(before), "five distinct new complete HIA functions")
    alias = before["command"].replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    return parent.replace(before["command"], router, 1) + alias + kernel


def route_extension(old, new, before, after):
    need(str(OPCODE) not in old["exact_routes"] and
         set(new["exact_routes"]) == set(old["exact_routes"]) | {str(OPCODE)},
         "exactly one new u64 singleton route")
    rename = lambda name: ALIAS if name == "command" else name
    need(set(new["complete_models"]) == {rename(name) for name in old["complete_models"]} | {"command"},
         "every original complete wrapper plus one public wrapper")
    for value, names in old["all_numeric_branch_census"].items():
        need(new["all_numeric_branch_census"][value] == sorted(rename(name) for name in names),
             "entire original numeric branch census " + value)
    need(new["all_numeric_branch_census"][str(OPCODE)] == ["command"], "one new routing branch")
    for key, prior in [*old["exact_routes"].items(), ("other", old["all_other_u64_opcodes"])]:
        current = new["all_other_u64_opcodes"] if key == "other" else new["exact_routes"][key]
        need(current["handler"] == prior["handler"] and
             current["handler_identity"] == prior["handler_identity"] and
             after[current["handler"]] == before[prior["handler"]],
             "every original u64 class reaches its identical entire handler")
        expected_path = ["command"] + [rename(name) for name in prior["complete_wrapper_path"]]
        expected_decisions = [dict(function="command", compared_opcode=OPCODE, selected=False)]
        expected_decisions += [dict(row, function=rename(row["function"])) for row in prior["complete_decisions"]]
        need(current["complete_wrapper_path"] == expected_path and
             current["complete_decisions"] == expected_decisions and current["all_six_arguments_unchanged"],
             "every old symbolic route and all six arguments are preserved")
    added = new["exact_routes"][str(OPCODE)]
    need(added["handler"] == TARGET and added["handler_identity"] == identity(after[TARGET]) and
         added["complete_wrapper_path"] == ["command"] and
         added["complete_decisions"] == [dict(function="command", compared_opcode=OPCODE, selected=True)] and
         added["all_six_arguments_unchanged"], "complete new exact handler with no hidden selector")
    need(new["other_opcode_count"] == old["other_opcode_count"] - 1 and
         old["entire_u64_domain_partitioned"] and new["entire_u64_domain_partitioned"] and
         new["opcode_selection_does_not_read_other_parameters"], "complete remaining u64 domain")
    return True


def structural(parent, source, common):
    original = read(ROOT / COMMON)
    before = b'need(old_routes == new_routes, "every original u64 route and full handler body unchanged")'
    after = b'need(_INPLACE_ROUTE_EXTENSION(old_routes, new_routes, before, after), "all original routes plus the complete singleton extension")'
    need(original.count(before) == 1 and after not in original, "one explicit route-domain specialization")
    effective = original.replace(before, after)
    need(effective.replace(after, before) == original, "whole original structural producer inverse")
    value = types.ModuleType("inplace_not_whole_original_structural_checker")
    value.__file__ = str(ROOT / COMMON)
    value._INPLACE_ROUTE_EXTENSION = route_extension
    exec(compile(effective, str(ROOT / COMMON) + ":singleton-route-extension", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    result = value.structural(parent, source)
    result["complete_structural_producer_derivation"] = dict(
        original=identity(original), effective=identity(effective), complete_original_inverse=True,
        replacement=dict(before=before.decode(), after=after.decode(), occurrences=1),
        every_original_handler_full_body_and_symbolic_route_preserved=True,
        original_block_ABI_cycle_external_and_readonly_checks_unchanged=True,
        new_exact_opcode=OPCODE, no_other_u64_route_changes=True)
    return result


def prepare_lock(parent_path):
    seed, unused = inherited()
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "entire actual fixed parent")
    common = module(ROOT / COMMON, "inplace_not_fixed_closure_producer")
    source = assemble(parent)
    bodies = functions(source)
    checker = common.module(ROOT / common.CHECKER, "inplace_not_original_machine_declarations")
    closure, external = common.closure(bodies, sorted(functions(read(HERE / "kernel.hepta"))),
                                       checker.external(functions(parent)))
    return dict(schema="heptatorch.inplace-not.complete-source-lock.v1",
                parent=seed["parent"], source=identity(source), functions=len(bodies),
                kernel=identity(read(HERE / "kernel.hepta")), router=identity(read(HERE / "router.hepta")),
                original_router=identity(functions(parent)["command"]),
                complete_dependency_closure=closure, complete_external_dependency_closure=external,
                opcode=OPCODE, previous_numerical_qualification_transferred=False)


def validate(parent, source, lock, common):
    before, after = functions(parent), functions(source)
    router, kernel = read(HERE / "router.hepta"), read(HERE / "kernel.hepta")
    new = functions(kernel)
    need(identity(parent) == lock["parent"] and lock["parent"]["sha256"] == PARENT,
         "entire original common2778 source")
    need((len(before), len(after), lock["functions"]) == (2778, 2784, 2784) and
         set(after) == set(before) | set(new) | {ALIAS}, "all original and six added complete functions")
    need([name for name in before if before[name] != after[name]] == ["command"],
         "all2777 original non-entry function bodies unchanged")
    need(identity(router) == lock["router"] and after["command"] == router and
         identity(kernel) == lock["kernel"] and all(after[name] == body for name, body in new.items()),
         "all complete pinned new function bodies")
    alias = before["command"].replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    need(after[ALIAS] == alias and identity(before["command"]) == lock["original_router"],
         "whole old command retained with only its declaration renamed")
    suffix = alias + kernel
    need(source.endswith(suffix), "exact complete appended functions")
    restored = source[:-len(suffix)]
    need(restored.count(router) == 1 and restored.replace(router, before["command"], 1) == parent,
         "every original parent byte recovered by full inverse")
    checker = common.module(ROOT / common.CHECKER, "inplace_not_original_complete_dependency_checker")
    declared = checker.external(before)
    need(declared == checker.external(after), "entire original external machine interface unchanged")
    closure, external = common.closure(after, sorted(new), declared)
    need(closure == lock["complete_dependency_closure"] and
         external == lock["complete_external_dependency_closure"], "all complete new transitive dependencies pinned")
    need(identity(source) == lock["source"], "whole actual final aggregate source")
    return dict(complete_common2778_parent_inverse=True, original_functions_unchanged=2777,
                entire_old_entry_retained=True, new_functions=sorted(set(new) | {ALIAS}),
                complete_dependency_closure=closure, complete_external_dependency_closure=external,
                opcode=OPCODE, version=1, actions={"1": "logical_not_", "2": "bitwise_not_"},
                dtypes=[1, 2], no_new_descriptor_fields=True, no_new_external_calls=True,
                native_executed=False, runtime_qualified=False)


def compose(parent_path, expected_parent_sha256=PARENT, parent2777=None, parent2769=None,
            parent2764=None, parent2699=None, parent2712=None):
    need(__debug__ and expected_parent_sha256 == PARENT, "exact parent and all assertions enabled")
    seed, captured = inherited()
    ancestors = dict(parent2777=parent2777, parent2769=parent2769, parent2764=parent2764,
                     parent2699=parent2699, parent2712=parent2712)
    need(all(path is not None for path in ancestors.values()), "all five complete actual ancestor sources")
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "complete actual2778 source")
    captured[str(Path(parent_path))] = identity(parent)
    for name, path in ancestors.items():
        need(identity(read(path)) == seed["ancestors"][name], "entire fixed ancestor " + name)
        captured[str(Path(path))] = identity(read(path))
    for path in source_paths():
        captured[str(path)] = identity(read(path))
    previous = module(ROOT / PREDECESSOR, "inplace_not_entire_previous_composer")
    regenerated, parent_report = previous.compose(parent2777, previous.PARENT, parent2769,
                                                  parent2764, parent2699, parent2712)
    need(regenerated == parent, "entire parent regenerated through all complete original proofs")
    for path, pin in parent_report["inputs"].items():
        simple = {key: pin[key] for key in ("bytes", "sha256")}
        need(captured.setdefault(path, simple) == simple and identity(read(path)) == simple,
             "every original source producer has one physical unchanged identity")
    common = module(ROOT / COMMON, "inplace_not_entire_original_structure")
    source = assemble(parent)
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.inplace-not.complete-source-lock.v1" and lock["opcode"] == OPCODE,
         "complete new source lock domain")
    proof = validate(parent, source, lock, common)
    structure = structural(parent, source, common)
    original_extra = parent_report["structure"]["complete_original_additional_readonly_closures"]
    contract = json.loads(read(ROOT / common.CONTRACT))
    allowed = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    readonly = common.module(ROOT / common.READONLY, "inplace_not_complete_original_readonly")
    extra = {"readonly_closures": {name: {"opcodes": allowed} for name in original_extra}}
    checked = readonly.readonly_closures(functions(source), extra, types.SimpleNamespace(need=need))
    need(len(checked) == 14 and checked == original_extra, "all fourteen additional original read-only closures")
    structure["complete_original_additional_readonly_closures"] = checked
    bodies = functions(source)
    bad_sources = [
        ("erase-retained-old-router", source.replace(bodies[ALIAS], b"", 1)),
        ("reuse-old-protocol-slot", source.replace(router := bodies["command"],
                                                   router.replace(b'"value":60028}', b'"value":60027}', 1), 1)),
        ("change-inplace-version-gate", source.replace(bodies["rankn_inplace_not_tensor"],
            bodies["rankn_inplace_not_tensor"].replace(b'"version_can_bump"', b'"bump_version"', 1), 1)),
        ("change-old-logical-scalar", source.replace(bodies["rankn_logical_not_value"],
            bodies["rankn_logical_not_value"].replace(b'"value":0}', b'"value":2}', 1), 1)),
    ]
    controls = []
    for name, bad in bad_sources:
        need(bad != source, "actual changed-source control " + name)
        try:
            validate(parent, bad, dict(lock, source=identity(bad)), common)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="EXPECTED_REJECTION", error=str(error),
                                 whole_candidate_identity_rebound=True))
        else:
            raise ValueError("changed complete source accepted " + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()),
         "every complete physical input unchanged after all checks")
    return source, dict(schema="heptatorch.inplace-not.source-admission.v1",
        status="PASS_COMPLETE_INPLACE_NOT_SOURCE_AND_ENTIRE_ROUTE_EXTENSION", functions=len(bodies),
        source=identity(source), parent=identity(parent), proof=proof, structure=structure,
        complete_original_common2778_report=parent_report, corruption_controls=controls,
        inputs=captured, all_inputs_unchanged=True, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    for name in ("parent2777", "parent2769", "parent2764", "parent2699", "parent2712"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main():
    args = arguments()
    source, report = compose(args.parent, args.expected_parent_sha256, args.parent2777,
        args.parent2769, args.parent2764, args.parent2699, args.parent2712)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
