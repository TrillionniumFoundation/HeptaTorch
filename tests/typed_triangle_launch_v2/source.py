#!/usr/bin/env python3
"""Bind the complete launcher correction and preserve every original numerical gate."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/typed_triangle60011_native_v1"
ORIGINAL = {
    "launch.py": {"bytes":5632,"sha256":"968da4f46c6cf3ff5dd4f6900fc92f04796850e6ecbca071192e0ac3e9e859b0"},
    "qualify.py": {"bytes":19536,"sha256":"2a0237b51a27c42ea1c9c42a34288c13c39c2bbff4dad2e78b06cdfbdf88fe68"},
}
FIXED = {
    "tests/current_runtime_process.py": {"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},
    "tests/typed_triangle60011_native_v1/predicates.py": {"bytes":10041,"sha256":"61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"},
}
FILES = {"source.py", "launch.py", "qualify.py", "source-edits.json", "workflow-edits.json", "README.md"}
MKDIR = "            directory.mkdir(parents=True, exist_ok=False)\n"


def need(ok, reason):
    if not ok:
        raise ValueError("typed3104 receipt-directory correction: " + reason)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path).absolute()
    need(path == path.resolve(strict=True), "canonical complete source path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size and all(getattr(before,key) == getattr(after,key) for key in keys),
         "whole source unchanged during read")
    return raw


def transform(raw, edits):
    history = []
    for item in edits:
        before, after = item["before"].encode(), item["after"].encode()
        need(before and before != after and type(item["count"]) is int and item["count"] > 0,
             "explicit nonempty complete edit")
        positions = []
        start = 0
        while True:
            found = raw.find(before, start)
            if found < 0:
                break
            positions.append(found)
            start = found + len(before)
        need(len(positions) == item["count"], "all declared original occurrences")
        output = bytearray()
        end = 0
        inverse = []
        for position in positions:
            output.extend(raw[end:position])
            inverse.append(len(output))
            output.extend(after)
            end = position + len(before)
        output.extend(raw[end:])
        history.append((before, after, inverse, raw))
        raw = bytes(output)
    final = raw
    for before, after, positions, expected in reversed(history):
        for position in reversed(positions):
            need(raw[position:position+len(after)] == after, "exact global inverse location")
            raw = raw[:position] + before + raw[position+len(after):]
        need(raw == expected, "every complete intermediate and original byte recovered")
    return final


def directory_contract(raw):
    tree = ast.parse(raw)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    loops = [node for node in ast.walk(function) if isinstance(node, ast.For)
             and isinstance(node.iter, ast.Name) and node.iter.id == "planned"]
    need(len(loops) == 1, "one whole six-stage execution loop")
    body = loops[0].body
    assignments = [i for i,node in enumerate(body) if isinstance(node,ast.Assign)
                   and any(isinstance(target,ast.Name) and target.id == "directory" for target in node.targets)]
    need(len(assignments) == 1, "one actual per-stage process directory")
    index = assignments[0]
    wanted = ast.parse("directory.mkdir(parents=True, exist_ok=False)").body[0]
    need(index + 2 < len(body) and ast.dump(body[index+1]) == ast.dump(wanted),
         "fresh directory creation immediately follows its assignment")
    call = body[index+2]
    need(isinstance(call,ast.Assign) and isinstance(call.value,ast.Call)
         and isinstance(call.value.func,ast.Attribute)
         and isinstance(call.value.func.value,ast.Name)
         and call.value.func.value.id == "supervisor" and call.value.func.attr == "execute"
         and len(call.value.args) == 3
         and isinstance(call.value.args[1],ast.Name) and call.value.args[1].id == "directory",
         "the unchanged supervisor receives the directory just created")
    return tree


def bind(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated stdlib reader")
    seen = {}
    def take(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path) if inputs is None else inputs.read(path, expected)
        fact = identity(raw)
        need(expected is None or fact == expected, "whole pinned input: " + str(path))
        need(str(path) not in seen or seen[str(path)] == fact, "same entire repeated input")
        seen[str(path)] = fact
        return raw
    need({path.name for path in HERE.iterdir() if path.is_file()} == FILES,
         "all six complete current source-package files")
    ledger = json.loads(take(HERE / "source-edits.json"))
    need(ledger["schema"] == "heptatorch.typed3104.launch-directory.source-edits.v2"
         and ledger["original_failed_run"] == 49723453428
         and ledger["original_failure_reclassified"] is False
         and set(ledger["sources"]) == set(ORIGINAL),
         "two explicit complete source derivations and preserved original failure")
    whole = {}
    for name, old_fact in ORIGINAL.items():
        row = ledger["sources"][name]
        need(row["original"] == dict(path=(OLD/name).relative_to(ROOT).as_posix(), **old_fact)
             and row["current"]["path"] == (HERE/name).relative_to(ROOT).as_posix(),
             "exact original and current complete source paths")
        before = take(OLD/name, old_fact)
        after = take(HERE/name, {key:row["current"][key] for key in ("bytes","sha256")})
        need(transform(before,row["edits"]) == after, "entire source forward and reverse: " + name)
        ast.parse(after, filename=str(HERE/name))
        compile(after, str(HERE/name), "exec", dont_inherit=True, optimize=0)
        whole[name] = {"original":old_fact, "current":identity(after), "whole_edits":len(row["edits"])}
    new_launch = take(HERE/"launch.py")
    tree = directory_contract(new_launch)
    old_tree = ast.parse(take(OLD/"launch.py"))
    before_plan = next(node for node in old_tree.body if isinstance(node,ast.FunctionDef) and node.name == "stages")
    after_plan = next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name == "stages")
    need(ast.dump(before_plan) == ast.dump(after_plan), "entire six-stage argv and timeout function unchanged")
    for namespace, node in (({}, before_plan), ({}, after_plan)):
        module = ast.Module(body=[node], type_ignores=[])
        exec(compile(module, "<complete-original-stage-plan>", "exec", dont_inherit=True, optimize=0), namespace)
        paths = [Path("/actual-plan")/name for name in ("binary","candidate","reference","output")]
        actual = namespace["stages"](*paths)
        need(len(actual) == 6 and [item[0] for item in actual] ==
             ["native","replay","negative-native","negative-replay","resources-native","resources-replay"]
             and [item[3] for item in actual] == [7200,7200,600,600,1800,1800],
             "every original stage and deadline retained")
    need(new_launch.count(MKDIR.encode()) == 1, "one exact directory creation")
    rejected = False
    try:
        directory_contract(new_launch.replace(MKDIR.encode(), b"", 1))
    except ValueError:
        rejected = True
    need(rejected, "actual missing-directory source defect is rejected before execution")
    for path,fact in FIXED.items():
        take(ROOT/path, fact)
    need(b"directory.mkdir(" not in take(ROOT/"tests/current_runtime_process.py"),
         "the unchanged supervisor leaves directory creation to its caller")
    need(set(ledger["support"]) == {"source.py"}, "one complete source guard identity")
    for name,fact in ledger["support"].items():
        need(name == "source.py", "one explicit complete source guard")
        take(HERE/name, fact)
    for name in FILES:
        take(HERE/name)
    workflow = json.loads(take(HERE/"workflow-edits.json"))
    need(workflow["schema"] == "heptatorch.typed3104.launch-directory.workflow-edits.v2"
         and workflow["original"]["path"] == ".github/workflows/hia-typed-triangle-native.yml"
         and workflow["original"]["bytes"] == 226438
         and workflow["original"]["sha256"] == "5dbf72358e84080b5c3741e3b446bc2c7446c744fa58b5f2cccabcac8c5e0d21"
         and workflow["current"]["path"] == ".github/workflows/hia-typed-triangle-native-launch-v2.yml",
         "entire actual failed-run workflow ancestor and new independent entry")
    old_workflow = take(ROOT/workflow["original"]["path"],
                        {key:workflow["original"][key] for key in ("bytes","sha256")})
    current_workflow = take(ROOT/workflow["current"]["path"],
                        {key:workflow["current"][key] for key in ("bytes","sha256")})
    need(transform(old_workflow, workflow["edits"]) == current_workflow,
         "complete actual workflow forward and reverse")
    for path,fact in seen.items():
        need(identity(read(path)) == fact, "all complete inputs unchanged")
    return dict(schema="heptatorch.typed3104.launch-directory.source.v2",
        status="PASS_WHOLE_TYPED3104_RECEIPT_DIRECTORY_SOURCE",
        original_failed_run=49723453428, original_failure_reclassified=False,
        entire_old_sources_unchanged=True, entire_stage_function_unchanged=True,
        six_original_stage_deadlines=[7200,7200,600,600,1800,1800],
        missing_directory_source_control_rejected=True,
        source_inverses=whole, whole_original_workflow_inverse=True,
        actual_code_paths_distinct_from_old_sources=True,
        original_numerical_and_resource_predicates_changed=False,
        complete_inputs=seen, native_executed_by_guard=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    proof=bind()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:proof[key] for key in ("status","original_failed_run",
          "missing_directory_source_control_rejected","native_executed_by_guard")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
