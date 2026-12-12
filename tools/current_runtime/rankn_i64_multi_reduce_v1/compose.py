#!/usr/bin/env python3
"""Compose native multiple-dimension I64 reductions from the exact 1394 parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90"
PARENT_COMPOSER = "391c8179827b41b7db60a9bb024494fe382d42a327ac8dc9d4c02ddaa798dfc0"
UPSTREAM_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ADDED = (
    "rankn_i64_multi_previous_command", "rankn_i64_multi_emit_response",
    "rankn_i64_multi_header", "rankn_i64_multi_command", "rankn_i64_multi_tensor",
    "rankn_i64_multi_mask", "rankn_i64_multi_extrema_valid", "rankn_i64_multi_rank",
    "rankn_i64_multi_shape", "rankn_i64_multi_output_index", "rankn_i64_multi_load",
    "rankn_i64_multi_initialize", "rankn_i64_multi_fill",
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

    parent_builder = HERE.parent / "rankn_i64_dim_reduce_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("frozen_rankn1394_composer", parent_builder)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    parent, parent_report = producer.compose()
    require(sha(parent) == PARENT_SOURCE and parent_report["functions"] == 1394,
            "exact complete 1394 parent reconstruction")
    require(parent_report["complete_parent_inverse"], "parent's complete source inverse")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent, "complete supplied parent")
    parent_bodies = functions(parent)
    require(len(parent_bodies) == 1394, "complete parent function population")
    dispatch_bodies = {name:body for name,body in parent_bodies.items()
                       if name == "command" or name.endswith("previous_command")}
    require(not any(b'{"value":152}' in body for body in dispatch_bodies.values()),
            "opcode 152 is unassigned in the complete parent dispatcher chain")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    require(before == parent_bodies["command"] and parent.count(before) == 1,
            "exact replaced parent command")
    require(list(functions(after)) == ["command"], "one complete replacement")
    require({p.name for p in (HERE / "added").iterdir()} == {n + ".hepta" for n in ADDED},
            "entire added directory matches declared function population")
    additions = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        require(list(functions(raw)) == [name] and name not in parent_bodies,
                "one distinct added function: " + name)
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        require(len(assigned) == len(set(assigned)), "unique instruction-result names: " + name)
        additions[name] = raw
    require(additions[ADDED[0]] == before.replace(b"fn command(",
            b"fn rankn_i64_multi_previous_command(", 1), "full previous dispatcher retained")
    require(after == before.replace(b'{"value":151}', b'{"value":152}', 1)
            .replace(b'"rankn_i64_dim_command"', b'"rankn_i64_multi_command"')
            .replace(b'"rankn_i64_dim_previous_command"', b'"rankn_i64_multi_previous_command"'),
            "outer route changes only opcode and two target names")
    old_emit = parent_bodies["rankn_i64_dim_emit_response"]
    require(old_emit.count(b'{"value":151}') == 1, "one response opcode constant")
    require(additions[ADDED[1]] == old_emit.replace(b"fn rankn_i64_dim_emit_response(",
            b"fn rankn_i64_multi_emit_response(", 1).replace(b'{"value":151}', b'{"value":152}', 1),
            "response framing unchanged except name and opcode")
    tail = b"".join(additions[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    require(len(current) == 1407 and set(current) - set(parent_bodies) == set(ADDED),
            "exact complete 1407 function population")
    changed = [n for n in parent_bodies if current[n] != parent_bodies[n]]
    require(changed == ["command"], "all 1393 other parent bodies byte-identical")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent,
            "complete candidate-to-1394 source inverse")
    sources = json.loads(capture(HERE / "evidence/primary-sources.json"))
    require(sources["commit"] == UPSTREAM_COMMIT, "fixed upstream semantics")
    for path, raw in captured.items():
        require(read(path, sha(raw)) == raw, "all direct inputs stable")
    inherited = dict(parent_report["parent_inputs"])
    inherited.update(parent_report["inputs"])
    for name, meta in inherited.items():
        read(Path(name), meta["sha256"])
    report = dict(
        schema="heptatorch.rankn-i64-multi-reduce.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(current),
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        parent_functions=1394, changed_parent_functions=changed,
        unchanged_parent_functions=1393, added_functions=list(ADDED),
        complete_parent_inverse=True, previous_dispatcher_preserved=True,
        original147_through151_bodies_unchanged=True, input_dtype=2, maximum_rank=64,
        opcode=152, protocol_version=1, actions={"1":"sum", "3":"amin", "4":"amax"},
        dimension="signed-i64 list up to 64 entries; normalized duplicates refused; empty list reduces all",
        keepdim=[0, 1], scalar_output_rank=0, scalar_valid_axes=[0, -1],
        output_layout="fresh canonical C-contiguous within inherited checked geometry domain",
        sum_arithmetic="modulo 2^64", extrema_order="signed i64",
        empty_selected_axis={"sum":0, "amin_status":2, "amax_status":2},
        algorithm="initialize output then visit each physical input through checked rank-N addressing",
        output_element_limit=16777216, output_element_stride_limit=9223372036854775807,
        native_executed=False, full_upstream_contract_qualified=False, semantics_origin=sources,
        parent_construction={key:parent_report[key] for key in
            ("source_sha256", "functions", "parent_source_sha256", "complete_parent_inverse", "parent_construction")},
        inputs={str(path):dict(bytes=len(raw),sha256=sha(raw)) for path,raw in captured.items()},
        parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        require(read(args.candidate, report["source_sha256"]) == candidate, "whole supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
