#!/usr/bin/env python3
"""Add Bool bitwise_not to the complete common2777 source without changing I64."""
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
PARENT = "4e4ec3e55e981e5ebe972e44119785cee752f44d0981bcbb5a411a149f721f40"
PREDECESSOR = "tools/current_runtime/common2769_f64_clone_chain_v1/compose.py"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
TARGET = "rankn_i64_unary_tensor"
ALIAS = "rankn_bool_bitwise_not_previous_unary_tensor"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z0-9_]+)"\}')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "whole stable input: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "all complete unique HIA functions")
    return result


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == raw, "whole imported producer unchanged")
    return result


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    own = {HERE / name for name in ("compose.py", "build.py", "wrapper.hepta", "source-lock.json")}
    return tuple(sorted(own | {ROOT / name for name in lock["producer_files"]}))


def assemble(parent, wrapper):
    previous = functions(parent)
    need(ALIAS not in previous and parent.count(previous[TARGET]) == 1, "one complete old unary entry and vacant alias")
    original = previous[TARGET]
    alias = original.replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    return parent.replace(original, wrapper, 1) + alias


def validate(parent, source, lock, common):
    before, after = functions(parent), functions(source)
    wrapper = read(HERE / "wrapper.hepta")
    need(identity(parent) == lock["parent"] and lock["parent"]["sha256"] == PARENT,
         "entire fixed common2777 parent")
    need((len(before), len(after)) == (2777, 2778) and set(after) == set(before) | {ALIAS},
         "all2777 original functions and one exact retained alias")
    need([name for name in before if before[name] != after[name]] == [TARGET],
         "all2776 other complete common bodies unchanged")
    need(functions(wrapper) == {TARGET: wrapper} and identity(wrapper) == lock["wrapper"] and
         after[TARGET] == wrapper, "one complete pinned Bool/action4 dispatch wrapper")
    need(identity(before[TARGET]) == lock["original_target"], "entire unchanged old I64 implementation")
    alias = before[TARGET].replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    need(after[ALIAS] == alias and source.endswith(alias), "whole old unary implementation retained as the final alias")
    restored = source[:-len(alias)]
    need(restored.count(wrapper) == 1 and restored.replace(wrapper, before[TARGET], 1) == parent,
         "complete common2777 source inverse")
    old_callers = sorted(name for name, body in before.items()
                         if TARGET.encode() in [match[1] for match in CALL.finditer(body)])
    new_callers = sorted(name for name, body in after.items()
                         if TARGET.encode() in [match[1] for match in CALL.finditer(body)])
    need(old_callers == new_callers == ["rankn_i64_unary_command"],
         "only original validated public unary command calls the changed entry")
    command = before["rankn_i64_unary_command"]
    need(command.count(b'call(rd_s,rd_source,rd_source,rd_action) {"function":"rankn_i64_unary_tensor"}') == 1 and
         b'{"function":"rankn_lookup"}' in command and after["rankn_i64_unary_command"] == command,
         "whole old action/version/reserved/validated-lookup command and same-input call preserved")
    h = common.module(ROOT / common.CHECKER, "bool_not_complete_external_checker")
    declared = h.external(before)
    need(declared == h.external(after), "all original machine-external declarations unchanged")
    closure, external = common.closure(after, [TARGET, ALIAS], declared)
    need(closure == lock["complete_dependency_closure"] and external == lock["complete_external_dependency_closure"],
         "every complete transitive HIA and machine dependency pinned")
    for name in closure:
        if name not in (TARGET, ALIAS):
            need(name in before and after[name] == before[name], "whole inherited dependency unchanged: " + name)
    need(after["rankn_logical_not_common_tensor"] == before["rankn_logical_not_common_tensor"] and
         after["rankn_logical_not_value"] == before["rankn_logical_not_value"] and
         after["rankn_logical_not_fill"] == before["rankn_logical_not_fill"] and
         after["rankn_i64_unary_value"] == before["rankn_i64_unary_value"],
         "whole observed Bool allocation/fill/scalar and original I64 scalar paths preserved")
    need(identity(source) == lock["source"], "entire final common2778 source")
    return dict(complete_common2777_parent_inverse=True, complete_old_I64_unary_alias=True,
        unchanged_common_functions=2776, changed_common_functions=[TARGET], added_functions=[ALIAS],
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        complete_original_public_command=identity(command), original_validated_callers=old_callers,
        opcode=157, version=1, action=4, dtype=1,
        original_action123_and_nonBool_behavior_preserved=True,
        no_new_opcode_or_descriptor_field=True, old_numerical_qualification_transferred=False)


def compose(parent_path, expected_parent_sha256=PARENT, parent2769=None, parent2764=None,
            parent2699=None, parent2712=None):
    need(expected_parent_sha256 == PARENT and all(p is not None for p in (
         parent2769, parent2764, parent2699, parent2712)), "exact final parent and all four ancestor sources required")
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.rankn-bool-bitwise-not.source-lock.v1" and
         lock["parent"]["sha256"] == PARENT, "complete fixed Bool-not composition domain")
    captured = {str(path): identity(read(path)) for path in source_paths()}
    for relative, pin in lock["producer_files"].items():
        need(captured[str(ROOT / relative)] == pin, "whole frozen inherited producer: " + relative)
    paths = [Path(path).resolve(strict=True) for path in (
        parent_path, parent2769, parent2764, parent2699, parent2712)]
    contents = [read(path) for path in paths]
    for path, raw, key in zip(paths, contents, ("parent", "common2769", "common2764", "common2699", "common2712")):
        need(identity(raw) == lock[key], "whole complete actual ancestor source: " + key)
        captured[str(path)] = identity(raw)
    previous = module(ROOT / PREDECESSOR, "bool_not_original_complete_common2777")
    regenerated, parent_report = previous.compose(paths[1], previous.PARENT, paths[2], paths[3], paths[4])
    need(regenerated == contents[0], "entire common2777 independently regenerated through every original proof")
    common = module(ROOT / COMMON, "bool_not_original_structure_and_routing")
    source = assemble(contents[0], read(HERE / "wrapper.hepta"))
    proof = validate(contents[0], source, lock, common)
    structure = common.structural(contents[0], source)
    old_closures = parent_report["structure"]["all_previous_and_new_additional_readonly_closures"]
    contract = json.loads(read(ROOT / common.CONTRACT))
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    readonly = common.module(ROOT / common.READONLY, "bool_not_complete_additional_readonly")
    extra = {"readonly_closures": {name: {"opcodes": allow} for name in old_closures}}
    checked = readonly.readonly_closures(functions(source), extra, types.SimpleNamespace(need=need))
    need(len(checked) == 14 and checked == old_closures, "all fourteen original additional read-only closures unchanged")
    structure["complete_original_additional_readonly_closures"] = checked
    for path, pin in parent_report["inputs"].items():
        simple = {key: pin[key] for key in ("bytes", "sha256")}
        need(captured.setdefault(path, simple) == simple and identity(read(path)) == simple,
             "every complete ancestor producer has one unchanged identity")
    bodies = functions(source)
    corruptions = [
        ("remove-complete-I64-unary-alias", source.replace(bodies[ALIAS], b"", 1)),
        ("change-selected-action", source.replace(bodies[TARGET],
            bodies[TARGET].replace(b'"value":4}', b'"value":3}', 1), 1)),
        ("change-original-logical-scalar", source.replace(bodies["rankn_logical_not_value"],
            bodies["rankn_logical_not_value"].replace(b'"value":0}', b'"value":2}', 1), 1)),
    ]
    controls = []
    for name, bad in corruptions:
        need(bad != source, "actual complete source corruption: " + name)
        try:
            validate(contents[0], bad, dict(lock, source=identity(bad)), common)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="PASS_EXPECTED_REJECTION", error=str(error),
                                 complete_candidate_identity_rebound=True))
        else:
            raise ValueError("corrupt Bool-not source accepted: " + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()),
         "all complete inherited and new producers unchanged after composition")
    return source, dict(schema="heptatorch.rankn-bool-bitwise-not.source-admission.v1",
        status="PASS_COMPLETE_COMMON2778_BOOL_BITWISE_NOT_SOURCE",
        functions=2778, source=identity(source), parent=identity(contents[0]), proof=proof,
        structure=structure, complete_original_common2777_report=parent_report,
        corruption_controls=controls, inputs=captured, all_inputs_unchanged=True,
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        other_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    for name in ("parent2769", "parent2764", "parent2699", "parent2712"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256, args.parent2769,
        args.parent2764, args.parent2699, args.parent2712)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
