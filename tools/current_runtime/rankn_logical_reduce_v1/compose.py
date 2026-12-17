#!/usr/bin/env python3
"""Compose native rank-N any/all reductions on an explicitly bound parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
BASE2455 = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
ALIAS = "rankn_logical_reduce_previous_command"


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
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "whole unique HIA function population")
    return result


def compose(parent_path, expected_parent_sha256=BASE2455):
    need(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256), "explicit parent SHA256")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    parent = capture(parent_path, expected_parent_sha256)
    previous = functions(parent)
    need(len(previous) >= 2455 and ALIAS not in previous, "complete2455 or a distinct explicit cumulative successor")
    lock = json.loads(capture(HERE / "source-lock.json"))
    for name, expected in lock["dependencies"].items():
        need(name in previous and sha(previous[name]) == expected, "whole fixed native dependency: " + name)
    capture(HERE / "derive.py")
    capture(Path(__file__))
    spec = importlib.util.spec_from_file_location("rankn_logical_reduce_derivation", HERE / "derive.py")
    derivation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(derivation)
    derived = derivation.specialize(previous)
    added, pieces = {}, []
    for filename, digest in lock["added_files"].items():
        raw = capture(HERE / "added" / filename, digest)
        entries = functions(raw)
        need(len(entries) == 1 and not set(entries).intersection(previous) and not set(entries).intersection(added),
             "one distinct native function per added file")
        for name, body in entries.items():
            need(name not in derived or derived[name] == body, "exact constructor/scalar specialization: " + name)
        added.update(entries)
        pieces.append(raw)
    need(set(derived).issubset(added), "all exact inherited specializations emitted")
    original_command = previous["command"]
    alias = original_command.replace(b"fn command(", b"fn rankn_logical_reduce_previous_command(", 1)
    need(alias != original_command and functions(alias).keys() == {ALIAS}, "complete original command alias")
    wrapper = capture(HERE / "command.hepta", lock["command_sha256"])
    need(functions(wrapper).keys() == {"command"}, "one complete public dispatcher wrapper")
    extension = alias + b"".join(pieces)
    need(parent.count(original_command) == 1, "one complete parent dispatcher")
    source = parent.replace(original_command, wrapper, 1) + extension
    current = functions(source)
    need(set(current) == set(previous) | set(added) | {ALIAS}, "whole successor function inventory")
    need([name for name in previous if previous[name] != current[name]] == ["command"],
         "all other original functions unchanged")
    need(source[:-len(extension)].replace(wrapper, original_command, 1) == parent, "complete parent byte inverse")
    for name in ["command", ALIAS, *added]:
        body = current[name]
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [p.split(b":", 1)[0] for values in re.findall(rb"^block [A-Za-z0-9_]+\(([^\n]*)\)$", body, re.M)
                      for p in values.split(b",") if p]
        need(len(assigned + parameters) == len(set(assigned + parameters)), "unique complete SSA: " + name)
        for callee in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body):
            need(callee.decode() in current, "native direct callee exists: " + callee.decode())
    for path, expected in inputs.items():
        need(len(read(path, expected["sha256"])) == expected["bytes"], "every complete input unchanged")
    report = dict(schema="heptatorch.rankn-logical-reduce.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=expected_parent_sha256, parent_functions=len(previous), source_sha256=sha(source),
        source_bytes=len(source), functions=len(current), added_functions=[ALIAS, *added], changed_parent_functions=["command"],
        unchanged_parent_functions=len(previous) - 1, complete_parent_inverse=True, complete_command_alias_inverse=True,
        opcode=60019, protocol_version=1, actions={"1": "any", "2": "all"}, modes={"0": "flatten", "1": "dimension"},
        keepdim=[0, 1], dtypes=[0, 1, 2, 4, 5, 6], maximum_rank=64, cpu_only=True,
        output_dtype=1, input_gradients_allowed=True, output_has_gradient=False,
        empty_identities={"any": False, "all": True}, legacy_118_119_unchanged=True, native_executed=False, runtime_qualified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False, inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=BASE2455)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
