#!/usr/bin/env python3
"""Compose scoped single-dimension rank-N I64 reductions from the exact 1383 parent."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf"
PARENT_COMPOSER = "4ff27b825dc1378b61f6746d380bd4afb8234f48dde23daa507304bbcb76e81a"
UPSTREAM_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ADDED = (
    "rankn_i64_dim_previous_command", "rankn_i64_dim_emit_response",
    "rankn_i64_dim_command", "rankn_i64_dim_tensor", "rankn_i64_dim_normalize",
    "rankn_i64_dim_extent", "rankn_i64_dim_shape", "rankn_i64_dim_inner",
    "rankn_i64_dim_seed", "rankn_i64_dim_cell", "rankn_i64_dim_fill",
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

    parent_builder = HERE.parent / "rankn_i64_default_binary_v1/compose.py"
    capture(parent_builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("frozen_rankn1383_composer", parent_builder)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    parent, parent_report = producer.compose()
    require(sha(parent) == PARENT_SOURCE and parent_report["functions"] == 1383,
            "exact complete 1383 parent reconstruction")
    require(parent_report["complete_parent_inverse"], "parent's complete source inverse")
    if parent_path is not None:
        require(capture(parent_path, PARENT_SOURCE) == parent,
                "complete supplied parent equals reconstruction")
    parent_bodies = functions(parent)
    require(len(parent_bodies) == 1383, "complete parent function population")
    require(not any(b'{"value":151}' in body for name, body in parent_bodies.items()
                    if "command" in name),
            "opcode 151 is unassigned in parent's command dispatch bodies")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    require(before == parent_bodies["command"] and parent.count(before) == 1,
            "exact replaced parent command body")
    require(list(functions(after)) == ["command"], "one complete command replacement")
    require({p.name for p in (HERE / "added").iterdir()} == {name + ".hepta" for name in ADDED},
            "the entire added source directory matches the declared population")
    additions = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        require(list(functions(raw)) == [name] and name not in parent_bodies,
                "one distinct complete added function: " + name)
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        require(len(assigned) == len(set(assigned)),
                "unique instruction-result SSA names in added function: " + name)
        additions[name] = raw
    require(additions[ADDED[0]] == before.replace(b"fn command(",
                                                  b"fn rankn_i64_dim_previous_command(", 1),
            "entire previous dispatcher is preserved under its copied name")
    require(after == before.replace(b'{"value":150}', b'{"value":151}', 1)
            .replace(b'"rankn_i64_default_command"', b'"rankn_i64_dim_command"')
            .replace(b'"rankn_i64_default_previous_command"', b'"rankn_i64_dim_previous_command"'),
            "outer route differs only by opcode and its two selected handler names")
    old_emit = parent_bodies["rankn_i64_default_emit_response"]
    require(old_emit.count(b'{"value":150}') == 1, "one response opcode constant")
    require(additions[ADDED[1]] == old_emit.replace(b"fn rankn_i64_default_emit_response(",
                                                   b"fn rankn_i64_dim_emit_response(", 1)
            .replace(b'{"value":150}', b'{"value":151}', 1),
            "response framing differs only by copied name and opcode")
    tail = b"".join(additions[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    require(len(current) == 1394 and set(current) - set(parent_bodies) == set(ADDED),
            "exact 1394 candidate function population")
    changed = [name for name in parent_bodies if current[name] != parent_bodies[name]]
    require(changed == ["command"], "all 1382 other parent bodies are byte-identical")
    require(candidate[:-len(tail)].replace(after, before, 1) == parent,
            "complete candidate-to-1383 inverse")
    sources = json.loads(capture(HERE / "evidence/primary-sources.json"))
    require(sources["commit"] == UPSTREAM_COMMIT, "fixed upstream semantics source commit")
    for path, raw in captured.items():
        require(read(path, sha(raw)) == raw, "all direct inputs stable after construction")
    inherited = dict(parent_report["parent_inputs"])
    inherited.update(parent_report["inputs"])
    for name, meta in inherited.items():
        require(read(Path(name), meta["sha256"]) is not None, "all transitive parent inputs stable")
    report = dict(
        schema="heptatorch.rankn-i64-dim-reduce.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=len(current),
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        parent_functions=1383, changed_parent_functions=changed,
        unchanged_parent_functions=1382, added_functions=list(ADDED),
        complete_parent_inverse=True, previous_dispatcher_preserved=True,
        original147_through150_bodies_unchanged=True, input_dtype=2, maximum_rank=64,
        opcode=151, protocol_version=1,
        actions={"1": "sum", "2": "prod", "3": "amin", "4": "amax"},
        dimension="one signed-i64 axis; scalar 0/-1; negative axes normalized",
        keepdim=[0, 1], scalar_output_rank=0,
        output_layout="fresh canonical C-contiguous within the inherited checked geometry domain",
        sum_product_arithmetic="modulo 2^64", extrema_order="signed i64",
        empty_axis={"sum": 0, "prod": 1, "amin_status": 2, "amax_status": 2},
        output_element_limit=16777216, output_element_stride_limit=9223372036854775807,
        native_executed=False, full_upstream_contract_qualified=False,
        semantics_origin=sources,
        parent_construction={key: parent_report[key] for key in
                             ("source_sha256", "functions", "parent_source_sha256",
                              "complete_parent_inverse", "parent_construction")},
        inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
        parent_inputs=inherited,
    )
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, help="Optional exact 1383 source, checked against its composer.")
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
