#!/usr/bin/env python3
"""Combine frozen rank-N join, unary and bitwise HIA components."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
PARENT_COMPOSER = "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f"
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
    identity = lambda item: (item.st_dev, item.st_ino, item.st_size,
                            item.st_mtime_ns, item.st_ctime_ns, item.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "stable complete source read")
    need(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(found) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return found


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent_path=None):
    captured, inherited = {}, {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    def inherit(report):
        for key in ("parent_inputs", "inputs"):
            for path, identity in report[key].items():
                need(path not in inherited or inherited[path] == identity,
                     "consistent shared source identity")
                inherited[path] = identity

    parent_builder = HERE.parent / "rankn_index_select_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    parent, parent_admission = load(parent_builder, "kernel_common_parent").compose()
    need(sha(parent) == PARENT_SOURCE and parent_admission["functions"] == 1434
         and parent_admission["complete_parent_inverse"], "complete fixed common parent")
    inherit(parent_admission)
    if parent_path:
        need(capture(parent_path, PARENT_SOURCE) == parent, "complete supplied common parent")
    lock = json.loads(capture(HERE / "components.json"))
    need(lock["schema"] == "heptatorch.rankn-kernel-components.v1"
         and lock["parent_source_sha256"] == PARENT_SOURCE, "fixed component source contract")
    need([item["opcode"] for item in lock["components"]] == [156, 157, 158],
         "exact join, unary and bitwise component order")
    old = functions(parent)
    candidate = parent
    layers = []
    for component in lock["components"]:
        builder = ROOT / component["composer"]
        capture(builder, component["composer_sha256"])
        source, admission = load(builder, "kernel_component_" + str(component["opcode"])).compose()
        need(sha(source) == component["source_sha256"]
             and admission["source_sha256"] == sha(source)
             and admission["functions"] == component["functions"]
             and admission["parent_source_sha256"] == PARENT_SOURCE
             and admission["complete_parent_inverse"], "exact complete component and parent inverse")
        inherit(admission)
        bodies = functions(source)
        need(set(old) < set(bodies)
             and [name for name in old if old[name] != bodies[name]] == ["command"],
             "component retains every common-parent operation body")
        current = functions(candidate)
        additions = {name: body for name, body in bodies.items() if name not in old}
        previous_name = component["previous_dispatcher"]
        need(previous_name in additions and additions[previous_name] == old["command"].replace(
            b"fn command(", ("fn " + previous_name + "(").encode(), 1),
            "component fallback preserves the complete old dispatcher")
        need(not set(additions).intersection(current), "component helper names do not collide")
        previous = current["command"]
        new_dispatcher = bodies["command"]
        additions[previous_name] = previous.replace(
            b"fn command(", ("fn " + previous_name + "(").encode(), 1)
        tail = b"".join(additions.values())
        need(candidate.count(previous) == 1, "one current outer dispatcher")
        combined = candidate.replace(previous, new_dispatcher, 1) + tail
        need(combined[:-len(tail)].replace(new_dispatcher, previous, 1) == candidate,
             "complete integration-layer byte inverse")
        combined_bodies = functions(combined)
        need([name for name in current if current[name] != combined_bodies[name]] == ["command"],
             "all earlier component operation bodies unchanged")
        need(all(combined_bodies[name] == bodies[name] for name in additions if name != previous_name),
             "new operation bodies match their frozen component")
        layers.append(dict(opcode=component["opcode"], component_source_sha256=sha(source),
                           preceding_source_sha256=sha(candidate), combined_source_sha256=sha(combined),
                           added_functions=list(additions), previous_dispatcher=previous_name,
                           fallback_before_sha256=sha(bodies[previous_name]),
                           fallback_after_sha256=sha(additions[previous_name]), complete_inverse=True))
        candidate = combined
    final = functions(candidate)
    need(len(final) == 1434 + sum(item["functions"] - 1434 for item in lock["components"]),
         "complete combined function population")
    need([name for name in old if old[name] != final[name]] == ["command"],
         "all 1433 original operation bodies retained")
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "direct source input stable after composition")
    for path, identity in inherited.items():
        read(Path(path), identity["sha256"])
    report = dict(schema="heptatorch.rankn-kernels.source-admission.v1",
        status="PASS_COMPLETE_COMPONENT_INVERSES", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(final), parent_functions=1434,
        parent_source_sha256=PARENT_SOURCE, unchanged_parent_functions=1433,
        changed_parent_functions=["command"], complete_parent_inverse=True,
        layers=layers, opcodes=list(range(147, 155)) + [156, 157, 158],
        reserved_unimplemented_opcodes=[155], native_executed=False,
        full_pytorch_rewrite_complete=False,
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
        need(read(args.candidate, report["source_sha256"]) == candidate,
             "complete supplied combined candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
