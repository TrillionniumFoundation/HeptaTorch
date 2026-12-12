#!/usr/bin/env python3
"""Compose native rank-N I64 bitwise operations over the complete 1434 source."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
PARENT_COMPOSER = "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f"
ADDED = ("rankn_i64_bitwise_previous_command", "rankn_i64_bitwise_emit_response",
         "rankn_i64_bitwise_command", "rankn_i64_bitwise_tensor",
         "rankn_i64_bitwise_fill", "rankn_i64_bitwise_combine")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_size,
                              value.st_mtime_ns, value.st_ctime_ns, value.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "stable complete source read: " + str(path))
    need(expected is None or sha(raw) == expected, "source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA functions")
    return bodies


def compose(parent_path=None):
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    builder = HERE.parent / "rankn_index_select_v1/compose.py"
    capture(builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("bitwise_parent1434", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior["functions"] == 1434
         and prior["complete_parent_inverse"], "complete exact 1434 parent and inverse")
    if parent_path is not None:
        need(capture(parent_path, PARENT_SOURCE) == parent, "complete supplied parent")
    old = functions(parent)
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    need(before == old["command"] and parent.count(before) == 1, "sole exact old dispatcher")
    need(after == before.replace(b'{"value":154}', b'{"value":158}', 1)
         .replace(b'"rankn_index_select_command"', b'"rankn_i64_bitwise_command"')
         .replace(b'"rankn_index_select_previous_command"', b'"rankn_i64_bitwise_previous_command"'),
         "only outer opcode and dispatch targets changed")
    need(not any(b'{"value":158}' in body for name, body in old.items() if "command" in name),
         "opcode 158 is unassigned in the complete parent")
    need({path.name for path in (HERE / "added").iterdir()} == {name + ".hepta" for name in ADDED},
         "every added source declared")
    added = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        need(name not in old and list(functions(raw)) == [name], "one distinct complete function")
        results = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(results) == len(set(results)), "unique SSA definitions: " + name)
        added[name] = raw

    def derived(new_name, old_name, replacements):
        expected = old[old_name].replace(("fn " + old_name + "(").encode(),
                                         ("fn " + new_name + "(").encode(), 1)
        for source, target in replacements:
            need(source in expected, "declared source substitution exists")
            expected = expected.replace(source, target)
        need(added[new_name] == expected, "exact inherited implementation: " + new_name)

    derived("rankn_i64_bitwise_previous_command", "command", [])
    derived("rankn_i64_bitwise_emit_response", "rankn_i64_default_emit_response",
            [(b'{"value":150}', b'{"value":158}')])
    derived("rankn_i64_bitwise_command", "rankn_i64_default_command", [
        (b'"rankn_i64_default_tensor"', b'"rankn_i64_bitwise_tensor"'),
        (b'"rankn_i64_default_emit_response"', b'"rankn_i64_bitwise_emit_response"')])
    derived("rankn_i64_bitwise_tensor", "rankn_i64_default_tensor",
            [(b'"rankn_i64_default_fill"', b'"rankn_i64_bitwise_fill"')])
    derived("rankn_i64_bitwise_fill", "rankn_i64_default_fill",
            [(b'"rankn_i64_binary_combine"', b'"rankn_i64_bitwise_combine"')])
    tail = b"".join(added[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1440 and set(current) - set(old) == set(ADDED), "complete 1440 population")
    need([name for name in old if old[name] != current[name]] == ["command"],
         "all 1433 parent semantic functions unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parent, "complete byte inverse to parent")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "direct source unchanged")
    for path, metadata in inherited.items():
        read(Path(path), metadata["sha256"])
    report = dict(schema="heptatorch.rankn-i64-bitwise.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate), source_bytes=len(candidate),
        functions=1440, parent_functions=1434, parent_source_sha256=PARENT_SOURCE,
        parent_composer_sha256=PARENT_COMPOSER, added_functions=list(ADDED),
        changed_parent_functions=["command"], unchanged_parent_functions=1433,
        complete_parent_inverse=True, opcode=158, protocol_version=1,
        actions={"1": "bitwise_and", "2": "bitwise_or", "3": "bitwise_xor"},
        input_dtype=2, output_dtype=2, maximum_rank=64, native_executed=False,
        full_pytorch_rewrite_complete=False,
        parent_construction={key: value for key, value in prior.items() if key not in ("inputs", "parent_inputs")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        need(read(args.candidate, report["source_sha256"]) == candidate, "complete supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("inputs", "parent_inputs", "parent_construction")}, sort_keys=True))


if __name__ == "__main__":
    main()
