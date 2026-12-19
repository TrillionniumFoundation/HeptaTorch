#!/usr/bin/env python3
"""Compose the exact published Bool3435 and approved ordinary57 call change."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT = "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"
TARGET = "rankn_i64_unary_tensor"
ALIAS = "rankn_bool_bitwise_not_previous_unary_tensor"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')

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
    need(all(byte < 128 for byte in raw), "complete ASCII source")
    first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z0-9_]*\n", raw)
    need(first is not None, "complete aggregate header")
    result = {}
    cursor = first.end()
    while cursor < len(raw):
        match = FUNCTION.match(raw, cursor)
        need(match is not None, "unparsed aggregate byte: " + str(cursor))
        name = match[1].decode("ascii")
        need(name not in result, "unique complete function: " + name)
        result[name] = match[0]
        cursor = match.end()
    need(result and cursor == len(raw), "whole aggregate consumed")
    return result

def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, "fixed complete current3434 parent")
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.bool-ordinary57.source-lock.v1" and
         lock["parent"]["sha256"] == PARENT, "fixed composition domain")
    parent = read(parent_path)
    wrapper = read(HERE / "wrapper.hepta")
    need(identity(parent) == lock["parent"], "whole actual current3434 source")
    need(identity(wrapper) == lock["wrapper"], "whole original Bool dispatch wrapper")
    previous = functions(parent)
    need(len(previous) == 3434 and ALIAS not in previous, "all original functions and vacant alias")
    original = previous[TARGET]
    need(identity(original) == lock["original_target"] and parent.count(original) == 1,
         "one complete unchanged old I64 implementation")
    need(wrapper.startswith(("fn " + TARGET + "(").encode()) and wrapper.endswith(b"end\n") and
         len(FUNCTION.findall(wrapper)) == 1, "one complete new dispatch function")
    alias = original.replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    need(identity(alias) == lock["alias"], "whole declaration-only original I64 alias")
    source = parent.replace(original, wrapper, 1) + alias
    current = functions(source)
    need(len(current) == 3435 and list(current) == list(previous) + [ALIAS], "all original order plus one alias")
    need([name for name in previous if previous[name] != current[name]] == [TARGET],
         "all3433 other original functions unchanged")
    need(current[TARGET] == wrapper and current[ALIAS] == alias and source.endswith(alias),
         "entire wrapper and final alias")
    restored = source[:-len(alias)]
    need(restored.count(wrapper) == 1 and restored.replace(wrapper, original, 1) == parent,
         "complete current3434 source inverse")
    callers = lambda table: sorted(name for name, body in table.items()
                                  if TARGET.encode() in CALL.findall(body))
    need(callers(previous) == callers(current) == ["rankn_i64_unary_command"],
         "unchanged sole validated public caller")
    command = previous["rankn_i64_unary_command"]
    need(command.count(b'call(rd_s,rd_source,rd_source,rd_action) {"function":"rankn_i64_unary_tensor"}') == 1 and
         b'{"function":"rankn_lookup"}' in command and current["rankn_i64_unary_command"] == command,
         "whole original version/action/reserved/handle validation and same-input call")
    closure = {}
    def visit(name):
        if name in closure:
            return
        need(name in current, "complete internal dependency: " + name)
        closure[name] = identity(current[name])
        for called in CALL.findall(current[name]):
            visit(called.decode("ascii"))
    visit(TARGET)
    visit(ALIAS)
    need(dict(sorted(closure.items())) == lock["complete_dependency_closure"],
         "all complete current3435 transitive bodies pinned")
    for name in closure:
        if name not in (TARGET, ALIAS):
            need(current[name] == previous[name], "whole inherited dependency unchanged: " + name)
    need(identity(source) == lock["bool_source"], "whole published Bool3435 aggregate")
    bool_source = source
    original_backward = previous["backward_command"]
    backward_path = HERE / "backward.hepta"
    backward = read(backward_path)
    need(identity(original_backward) == lock["ordinary57_original"]
         and original_backward == lock["complete_original_backward_command"].encode("ascii")
         and identity(backward) == lock["ordinary57_candidate"]
         and backward == lock["complete_candidate_backward_command"].encode("ascii"),
         "both entire approved ordinary57 function bodies")
    old_call = b'{"function":"ranknf32dag_extended"}'
    new_call = b'{"function":"ranknf32dag_graph"}'
    need(original_backward.count(old_call) == 1
         and original_backward.replace(old_call, new_call, 1) == backward,
         "only approved ordinary57 call target changes")
    need("backward_command" not in closure and bool_source.count(original_backward) == 1,
         "ordinary57 is disjoint from all complete Bool dependencies")
    source = bool_source.replace(original_backward, backward, 1)
    combined = functions(source)
    need(len(combined) == 3435 and list(combined) == list(current)
         and [name for name in current if current[name] != combined[name]] == ["backward_command"],
         "entire Bool order retained and exactly one approved function changes")
    need(all(combined[name].split(b"\n", 1)[0] == previous[name].split(b"\n", 1)[0]
             for name in previous), "all original complete function ABIs retained")
    need(source.count(backward) == 1 and source.replace(backward, original_backward, 1) == bool_source,
         "complete combined source inverse to fixed Bool3435")
    restored = source.replace(backward, original_backward, 1)
    need(restored.endswith(alias) and restored[:-len(alias)].count(wrapper) == 1
         and restored[:-len(alias)].replace(wrapper, original, 1) == parent,
         "complete combined inverse to fixed original3434")
    alternate = parent.replace(original_backward, backward, 1).replace(original, wrapper, 1) + alias
    need(alternate == source, "complete disjoint feature edits commute")
    need(identity(source) == lock["source"], "whole final combined3435 aggregate")
    need(read(backward_path) == backward, "whole approved ordinary57 input unchanged")
    need(read(parent_path) == parent and read(HERE / "wrapper.hepta") == wrapper and
         read(HERE / "source-lock.json") == lock_raw, "all complete inputs unchanged")
    return source, dict(
        schema="heptatorch.bool-ordinary57.python-composition.v1",
        status="PASS_COMPLETE_BOOL_ORDINARY57_COMPOSITION",
        parent=identity(parent), bool_parent=identity(bool_source), source=identity(source), functions=3435,
        changed_original_functions=[TARGET, "backward_command"], unchanged_original_functions=3432,
        added_functions=[ALIAS], original_validated_callers=callers(previous),
        complete_dependency_closure=dict(sorted(closure.items())),
        complete_parent_inverse=True, complete_old_I64_declaration_inverse=True,
        complete_Bool_parent_inverse=True, complete_original_ABIs_preserved=True,
        disjoint_feature_order_commutes=True, ordinary57_original=identity(original_backward),
        ordinary57_candidate=identity(backward), retained3438_combined=False,
        all22_qualified=False,
        original3434_source_modified=False, native_executed=False, Torch_executed=False,
        runtime_qualified=False, other_image_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))

if __name__ == "__main__":
    main()
