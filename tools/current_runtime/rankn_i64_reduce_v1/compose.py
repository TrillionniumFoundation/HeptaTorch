#!/usr/bin/env python3
"""Compose rank-N I64 reductions from the exact, independently reconstructed1347 parent."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e"
PARENT_COMPOSER = "10903050b5c228244319eed40349651a05814736e574b259ae4d0ffc74ddf1f9"
ADDED = ("rankn_i64_reduce_previous_command", "rankn_i64_reduce_emit_response",
         "rankn_i64_reduce_combine", "rankn_i64_reduce_scalar",
         "rankn_i64_reduce_tensor", "rankn_i64_reduce_command")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda item: (item.st_dev, item.st_ino, item.st_size, item.st_mtime_ns,
                           item.st_ctime_ns, item.st_mode)
    require(fields(before) == fields(after) and len(raw) == before.st_size,
            "source changed during read: " + str(path))
    require(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    require(len(result) == len(matches), "duplicate complete HIA function")
    require(len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unparsed HIA function")
    return result


def compose(parent_path=None):
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    parent_builder = HERE.parent / "rankn_tensor_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("frozen_rankn1347_composer", parent_builder)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    parent, parent_report = producer.compose(HERE.parent / "integrated_is_set_to1317_v1/aggregate.hepta")
    require(sha(parent) == PARENT_SOURCE and parent_report["functions"] == 1347,
            "exact complete1347 parent reconstruction")
    require(parent_report["whole_draft_inverse"] and parent_report["whole_1317_inverse"],
            "parent's complete source inverses")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent, "complete supplied parent equals reconstruction")
    parent_bodies = functions(parent)
    require(len(parent_bodies) == 1347, "complete parent function population")
    require(not any(b'{"value":148}' in body for name, body in parent_bodies.items()
                    if "command" in name), "opcode148 is unassigned in parent's command dispatch bodies")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    require(before == parent_bodies["command"] and parent.count(before) == 1,
            "exact replaced parent command body")
    require(list(functions(after)) == ["command"], "one complete command replacement")
    additions = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        require(list(functions(raw)) == [name] and name not in parent_bodies,
                "one distinct complete added function: " + name)
        additions[name] = raw
    require(additions[ADDED[0]] == before.replace(b"fn command(",
                                                  b"fn rankn_i64_reduce_previous_command(", 1),
            "entire previous dispatcher is preserved under its copied name")
    old_emit = parent_bodies["rankn_emit_response"]
    require(old_emit.count(b'{"value":147}') == 1, "one response opcode constant")
    require(additions[ADDED[1]] == old_emit.replace(b"fn rankn_emit_response(",
                                                   b"fn rankn_i64_reduce_emit_response(", 1)
            .replace(b'{"value":147}', b'{"value":148}', 1),
            "response framing differs only by copied name and opcode")
    tail = b"".join(additions[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    require(len(current) == 1353 and set(current) - set(parent_bodies) == set(ADDED),
            "exact1353 candidate function population")
    changed = [name for name in parent_bodies if current[name] != parent_bodies[name]]
    require(changed == ["command"], "all1346 other parent bodies are byte-identical")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent,
            "complete candidate-to1347 inverse")
    for path, raw in captured.items():
        require(read(path, sha(raw)) == raw, "all direct inputs stable after construction")
    for name, meta in parent_report["inputs"].items():
        require(read(Path(name), meta["sha256"]) is not None, "all parent inputs stable")
    report = dict(
        schema="heptatorch.rankn-i64-reduce.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(current),
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        parent_functions=1347, changed_parent_functions=changed,
        unchanged_parent_functions=1346, added_functions=list(ADDED),
        complete_parent_inverse=True, previous_dispatcher_preserved=True,
        original147_bodies_unchanged=True, input_dtype=2, maximum_rank=64,
        opcode=148, protocol_version=1, actions={"1": "sum", "2": "prod", "3": "amin", "4": "amax"},
        native_executed=False, full_upstream_contract_qualified=False,
        parent_construction={key: parent_report[key] for key in
                             ("source_sha256", "functions", "parent_source_sha256",
                              "original_draft_source_sha256", "whole_draft_inverse", "whole_1317_inverse")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=parent_report["inputs"],
    )
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, help="Optional exact1347 source, also checked against its composer.")
    parser.add_argument("--output", type=Path, help="New output directory; omit for source checks only.")
    parser.add_argument("--candidate", type=Path, help="Also require the exact complete candidate bytes.")
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        require(read(args.candidate, report["source_sha256"]) == candidate, "whole supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
