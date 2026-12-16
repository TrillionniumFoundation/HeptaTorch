#!/usr/bin/env python3
"""Compose native, explicitly nondifferentiable rank-N minimum and maximum."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
BASE2506 = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
ALIAS = "rankn_minmax_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "unchanged source during complete read")
    need(expected is None or sha(raw) == expected, "explicit complete source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function population")
    return result


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def inverse(source, expected_parent_sha256=BASE2506):
    need(expected_parent_sha256 == BASE2506, "fixed complete 2506 parent")
    lock = json.loads(read(HERE / "source-lock.json"))
    current = functions(source)
    wrapper = read(HERE / "command.hepta", lock["command_sha256"])
    need(current.get("command") == wrapper and ALIAS in current, "complete new dispatcher and retained fallback")
    alias = current[ALIAS]
    previous = alias.replace(("fn " + ALIAS + "(").encode(), b"fn command(", 1)
    need(functions(previous).keys() == {"command"}, "one complete restored original dispatcher")
    pieces = []
    for filename, expected in lock["added_files"].items():
        raw = read(HERE / "added" / filename, expected)
        entries = functions(raw)
        need(len(entries) == 1, "one complete added native function")
        for name, body in entries.items():
            need(current.get(name) == body, "unchanged complete new native function: " + name)
        pieces.append(raw)
    suffix = alias + b"".join(pieces)
    need(source.endswith(suffix), "exact complete native extension suffix")
    parent = source[:-len(suffix)].replace(wrapper, previous, 1)
    need(sha(parent) == expected_parent_sha256 and len(functions(parent)) == 2506,
         "inverse restores every exact 2506 source byte")
    return parent


def compose(parent_path, expected_parent_sha256=BASE2506):
    need(expected_parent_sha256 == BASE2506, "fixed complete 2506 parent")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    parent = capture(parent_path, expected_parent_sha256)
    previous = functions(parent)
    need(len(previous) == 2506 and not any(name.startswith("rankn_minmax_") for name in previous),
         "complete original population and vacant native namespace")
    need(b'{"value":60022}' not in parent, "vacant opcode 60022 in the fixed native parent")
    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["parent_source_sha256"] == BASE2506 and lock["opcode"] == 60022, "fixed parent and protocol lock")
    for name, expected in lock["dependencies"].items():
        need(name in previous and sha(previous[name]) == expected, "whole fixed native dependency: " + name)
    for name in ("compose.py", "derive.py", "emit.py"):
        capture(HERE / name)
    derivation = module(HERE / "derive.py", "rankn_minmax_derivation")
    emitter = module(HERE / "emit.py", "rankn_minmax_native_emitter")
    derived = derivation.specialize(previous)
    generated = emitter.generate()
    need(not set(derived).intersection(generated), "disjoint native specialization and algorithm populations")
    expected_bodies = {**derived, **generated}
    added, pieces = {}, []
    for filename, expected in lock["added_files"].items():
        raw = capture(HERE / "added" / filename, expected)
        entries = functions(raw)
        need(len(entries) == 1 and not set(entries).intersection(previous) and not set(entries).intersection(added),
             "one distinct native function per complete added file")
        name, body = next(iter(entries.items()))
        need(raw == body == expected_bodies.get(name), "exact complete emitted or derived native body: " + name)
        added.update(entries)
        pieces.append(raw)
    need(set(added) == set(expected_bodies), "complete emitted and specialized function census")
    original = previous["command"]
    alias = original.replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    need(functions(alias).keys() == {ALIAS}, "complete retained original public dispatcher")
    wrapper = capture(HERE / "command.hepta", lock["command_sha256"])
    need(wrapper == emitter.wrapper() and functions(wrapper).keys() == {"command"}, "exact isolated opcode dispatcher")
    suffix = alias + b"".join(pieces)
    source = parent.replace(original, wrapper, 1) + suffix
    current = functions(source)
    need(set(current) == set(previous) | set(added) | {ALIAS}, "complete successor native function census")
    need([name for name in previous if previous[name] != current[name]] == ["command"], "every other original function unchanged")
    need(inverse(source, expected_parent_sha256) == parent, "complete parent and command alias inverse")
    for name in ["command", ALIAS, *added]:
        body = current[name]
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [item.split(b":", 1)[0] for group in re.findall(rb"^block [A-Za-z0-9_]+\(([^\n]*)\)$", body, re.M)
                      for item in group.split(b",") if item]
        need(len(assigned + parameters) == len(set(assigned + parameters)), "unique complete SSA: " + name)
        for callee in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body):
            need(callee.decode() in current, "native direct callee exists: " + callee.decode())
    for path, expected in inputs.items():
        need(len(read(path, expected["sha256"])) == expected["bytes"], "all complete inputs unchanged")
    report = dict(schema="heptatorch.rankn-minmax.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=BASE2506, parent_functions=2506, source_sha256=sha(source), source_bytes=len(source),
        functions=len(current), added_functions=[ALIAS, *added], changed_parent_functions=["command"],
        unchanged_parent_functions=2505, complete_parent_inverse=True, complete_command_alias_inverse=True,
        complete_native_specialization_inverses=True, specializations=sorted(derived), emitted_algorithms=sorted(generated),
        opcode=60022, protocol_version=1, actions={"1": "minimum", "2": "maximum"},
        dtypes=[0, 1, 2, 4, 5, 6], dtype_pairs=36, rank0_promotion=True, maximum_rank=64,
        cpu_only=True, gradients_supported=False, gradient_inputs_refused=True,
        nonfinite_forward_supported=True, reference_profile="torch-2.15.0+cpu-AVX2-single-thread",
        vector_chunks={"F32": 16, "F64": 8, "F16": 32, "BF16": 32},
        native_executed=False, runtime_qualified=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False, inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=BASE2506)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
