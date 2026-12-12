#!/usr/bin/env python3
"""Compose scoped rank-N I64 broadcast arithmetic from the exact 1353 parent."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899"
PARENT_COMPOSER = "aa876672f0c08ded1d71018d5d8b145ef2b5f1cb7eaf326064d44a52a38e87ca"
OFFSET_HELPER = "04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa"
SHAPE_HELPER = "dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403"
SHAPE_COMMIT = "025f8037bace12e05ae5faef479223f28805c867"
ADDED = (
    "rankn_i64_binary_previous_command", "rankn_i64_binary_emit_response",
    "rankn_checked_broadcast_offset", "rankn_checked_broadcast_shape",
    "rankn_i64_binary_combine", "rankn_i64_binary_admit",
    "rankn_i64_binary_count", "rankn_i64_binary_strides",
    "rankn_i64_binary_available", "rankn_i64_binary_fill",
    "rankn_i64_binary_tensor", "rankn_i64_binary_command",
)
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

    parent_builder = HERE.parent / "rankn_i64_reduce_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("frozen_rankn1353_composer", parent_builder)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    parent, parent_report = producer.compose()
    require(sha(parent) == PARENT_SOURCE and parent_report["functions"] == 1353,
            "exact complete 1353 parent reconstruction")
    require(parent_report["complete_parent_inverse"] and
            parent_report["parent_construction"]["whole_draft_inverse"] and
            parent_report["parent_construction"]["whole_1317_inverse"],
            "parent's complete source inverses")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent,
                "complete supplied parent equals reconstruction")
    parent_bodies = functions(parent)
    require(len(parent_bodies) == 1353, "complete parent function population")
    require(not any(b'{"value":149}' in body for name, body in parent_bodies.items()
                    if "command" in name),
            "opcode 149 is unassigned in parent's command dispatch bodies")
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
                                                  b"fn rankn_i64_binary_previous_command(", 1),
            "entire previous dispatcher is preserved under its copied name")
    old_emit = parent_bodies["rankn_i64_reduce_emit_response"]
    require(old_emit.count(b'{"value":148}') == 1, "one response opcode constant")
    require(additions[ADDED[1]] == old_emit.replace(b"fn rankn_i64_reduce_emit_response(",
                                                   b"fn rankn_i64_binary_emit_response(", 1)
            .replace(b'{"value":148}', b'{"value":149}', 1),
            "response framing differs only by copied name and opcode")
    published_offset = capture(HERE.parent / "tensor_rankn_broadcast_iterator_v1/iterator.hepta",
                               OFFSET_HELPER)
    require(additions[ADDED[2]] == published_offset,
            "complete published broadcast offset helper is byte-identical")
    require(sha(additions[ADDED[3]]) == SHAPE_HELPER,
            "complete broadcast shape helper equals its published commit bytes")
    tail = b"".join(additions[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    require(len(current) == 1365 and set(current) - set(parent_bodies) == set(ADDED),
            "exact 1365 candidate function population")
    changed = [name for name in parent_bodies if current[name] != parent_bodies[name]]
    require(changed == ["command"], "all 1352 other parent bodies are byte-identical")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent,
            "complete candidate-to-1353 inverse")
    for path, raw in captured.items():
        require(read(path, sha(raw)) == raw, "all direct inputs stable after construction")
    inherited = dict(parent_report["parent_inputs"])
    inherited.update(parent_report["inputs"])
    for name, meta in inherited.items():
        require(read(Path(name), meta["sha256"]) is not None, "all transitive parent inputs stable")
    report = dict(
        schema="heptatorch.rankn-i64-binary.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(current),
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        parent_functions=1353, changed_parent_functions=changed,
        unchanged_parent_functions=1352, added_functions=list(ADDED),
        complete_parent_inverse=True, previous_dispatcher_preserved=True,
        original147_and148_bodies_unchanged=True, input_dtype=2, maximum_rank=64,
        opcode=149, protocol_version=1, actions={"1": "add", "2": "sub", "3": "mul"},
        output_layout="fresh C-contiguous; not default TensorIterator preserve-format parity",
        native_executed=False, full_upstream_contract_qualified=False,
        published_helpers={
            "rankn_checked_broadcast_offset": dict(sha256=OFFSET_HELPER,
                source="tools/current_runtime/tensor_rankn_broadcast_iterator_v1/iterator.hepta"),
            "rankn_checked_broadcast_shape": dict(sha256=SHAPE_HELPER, commit=SHAPE_COMMIT,
                source="tools/current_runtime/tensor_rankn_broadcast_shape_v1/shape.hepta"),
        },
        parent_construction={key: parent_report[key] for key in
                             ("source_sha256", "functions", "parent_source_sha256",
                              "complete_parent_inverse", "parent_construction")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=inherited,
    )
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, help="Optional exact 1353 source, checked against its composer.")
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
