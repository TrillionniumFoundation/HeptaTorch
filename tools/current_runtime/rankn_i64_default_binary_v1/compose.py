#!/usr/bin/env python3
"""Compose scoped default-layout rank-N I64 arithmetic from the exact 1365 parent."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4"
PARENT_COMPOSER = "399567d620eaeb232c7467b20d232e519c297c9dbfc9487a3296197e0e8eec98"
UPSTREAM_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
UPSTREAM_BLOB = "427a732b852ce00864bbfbf3bc5e3ac2233555fd"
UPSTREAM_SOURCE = "a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c"
MODEL_SOURCE = "e4745c940b4323841a8cef2432851b0e067d842a46b093b8b0a25254a667faec"
ADDED = (
    "rankn_i64_default_previous_command", "rankn_i64_default_emit_response",
    "rankn_i64_default_command", "rankn_i64_default_tensor", "rankn_i64_default_fill",
    "rankn_i64_default_store", "rankn_i64_default_equal", "rankn_i64_default_contiguous",
    "rankn_i64_default_channels_last", "rankn_i64_default_dense", "rankn_i64_default_write_channels",
    "rankn_i64_default_byte_stride", "rankn_i64_default_operand_compare", "rankn_i64_default_compare",
    "rankn_i64_default_permutation", "rankn_i64_default_permuted_strides",
    "rankn_i64_default_reorder", "rankn_i64_default_layout",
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

    parent_builder = HERE.parent / "rankn_i64_binary_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("frozen_rankn1365_composer", parent_builder)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    parent, parent_report = producer.compose()
    require(sha(parent) == PARENT_SOURCE and parent_report["functions"] == 1365,
            "exact complete 1365 parent reconstruction")
    require(parent_report["complete_parent_inverse"] and
            parent_report["parent_construction"]["complete_parent_inverse"] and
            parent_report["parent_construction"]["parent_construction"]["whole_draft_inverse"] and
            parent_report["parent_construction"]["parent_construction"]["whole_1317_inverse"],
            "parent's complete source inverses")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent,
                "complete supplied parent equals reconstruction")
    parent_bodies = functions(parent)
    require(len(parent_bodies) == 1365, "complete parent function population")
    require(not any(b'{"value":150}' in body for name, body in parent_bodies.items()
                    if "command" in name),
            "opcode 150 is unassigned in parent's command dispatch bodies")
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
                                                  b"fn rankn_i64_default_previous_command(", 1),
            "entire previous dispatcher is preserved under its copied name")
    require(after == before.replace(b'{"value":149}', b'{"value":150}', 1)
            .replace(b'"rankn_i64_binary_command"', b'"rankn_i64_default_command"')
            .replace(b'"rankn_i64_binary_previous_command"', b'"rankn_i64_default_previous_command"'),
            "outer route differs only by opcode and its two selected handler names")
    old_emit = parent_bodies["rankn_i64_binary_emit_response"]
    require(old_emit.count(b'{"value":149}') == 1, "one response opcode constant")
    require(additions[ADDED[1]] == old_emit.replace(b"fn rankn_i64_binary_emit_response(",
                                                   b"fn rankn_i64_default_emit_response(", 1)
            .replace(b'{"value":149}', b'{"value":150}', 1),
            "response framing differs only by copied name and opcode")
    old_command = parent_bodies["rankn_i64_binary_command"]
    require(additions[ADDED[2]] == old_command
            .replace(b"fn rankn_i64_binary_command(", b"fn rankn_i64_default_command(", 1)
            .replace(b'"rankn_i64_binary_tensor"', b'"rankn_i64_default_tensor"')
            .replace(b'"rankn_i64_binary_emit_response"', b'"rankn_i64_default_emit_response"'),
            "command validation and error precedence are copied exactly")
    old_tensor = parent_bodies["rankn_i64_binary_tensor"]
    old_plan = b'call(st_s,st_rank,st_shape,output_strides) {"function":"rankn_i64_binary_strides"}'
    new_plan = b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"rankn_i64_default_layout"}'
    require(old_tensor.count(old_plan) == 1, "one output stride planning call")
    require(additions[ADDED[3]] == old_tensor
            .replace(b"fn rankn_i64_binary_tensor(", b"fn rankn_i64_default_tensor(", 1)
            .replace(old_plan, new_plan, 1)
            .replace(b'"rankn_i64_binary_fill"', b'"rankn_i64_default_fill"'),
            "allocation, admission, shape, count and final validation are copied exactly")
    old_fill = parent_bodies["rankn_i64_binary_fill"]
    old_store = b'''  write_p:u64 = call(el_s,el_output) {"function":"dptr"}
  write_field:u64 = const() {"value":16}
  output_data_at:u64 = int.add.wrap(write_p,write_field)
  output_data:u64 = call(el_s,output_data_at) {"function":"getw"}
  output_delta:u64 = int.mul.wrap(el_index,width)
  output_at:u64 = int.add.wrap(output_data,output_delta)
  stored:u64 = call(el_s,output_at,width,combined) {"function":"typed_store"}
'''
    new_store = b'  stored:u64 = call(el_s,el_output,el_index,combined) {"function":"rankn_i64_default_store"}\n'
    require(old_fill.count(old_store) == 1, "one output storage write site")
    require(additions[ADDED[4]] == old_fill
            .replace(b"fn rankn_i64_binary_fill(", b"fn rankn_i64_default_fill(", 1)
            .replace(old_store, new_store, 1),
            "input bounds, loads and arithmetic are unchanged; output store is checked by true strides")
    tail = b"".join(additions[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    require(len(current) == 1383 and set(current) - set(parent_bodies) == set(ADDED),
            "exact 1383 candidate function population")
    changed = [name for name in parent_bodies if current[name] != parent_bodies[name]]
    require(changed == ["command"], "all 1364 other parent bodies are byte-identical")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent,
            "complete candidate-to-1365 inverse")
    for path, raw in captured.items():
        require(read(path, sha(raw)) == raw, "all direct inputs stable after construction")
    inherited = dict(parent_report["parent_inputs"])
    inherited.update(parent_report["inputs"])
    for name, meta in inherited.items():
        require(read(Path(name), meta["sha256"]) is not None, "all transitive parent inputs stable")
    report = dict(
        schema="heptatorch.rankn-i64-default-binary.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(current),
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        parent_functions=1365, changed_parent_functions=changed,
        unchanged_parent_functions=1364, added_functions=list(ADDED),
        complete_parent_inverse=True, previous_dispatcher_preserved=True,
        original147_148_and149_bodies_unchanged=True, input_dtype=2, maximum_rank=64,
        opcode=150, protocol_version=1, actions={"1": "add", "2": "sub", "3": "mul"},
        output_layout="fresh fixed-Torch default TensorIterator layout within the declared checked stride domain",
        native_executed=False, full_upstream_contract_qualified=False,
        layout_origin=dict(upstream_commit=UPSTREAM_COMMIT, upstream_blob=UPSTREAM_BLOB,
                           upstream_source_sha256=UPSTREAM_SOURCE, authoring_model_sha256=MODEL_SOURCE,
                           source="aten/src/ATen/TensorIterator.cpp"),
        generic_output_byte_stride_limit=9223372036854775807,
        input_byte_stride_comparison="wrap modulo 2^64 then signed ordering",
        parent_construction={key: parent_report[key] for key in
                             ("source_sha256", "functions", "parent_source_sha256",
                              "complete_parent_inverse", "parent_construction")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=inherited,
    )
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, help="Optional exact 1365 source, checked against its composer.")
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
