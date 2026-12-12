#!/usr/bin/env python3
"""Compose opcode 157 I64 unary kernels over the complete index-select runtime."""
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
ADDED = ("rankn_i64_unary_previous_command", "rankn_i64_unary_emit_response",
         "rankn_i64_unary_command", "rankn_i64_unary_tensor", "rankn_i64_unary_fill",
         "rankn_i64_unary_value")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source read")
    need(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(found) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return found


def compose(parent_path=None):
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    builder = HERE.parent / "rankn_index_select_v1/compose.py"
    capture(builder, PARENT_COMPOSER)
    spec = importlib.util.spec_from_file_location("unary_parent1434", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior["functions"] == 1434, "complete exact parent1434")
    need(prior["complete_parent_inverse"], "complete inherited source inverse")
    if parent_path is not None:
        need(capture(parent_path, PARENT_SOURCE) == parent, "supplied complete parent")
    old = functions(parent)
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    need(before == old["command"] and parent.count(before) == 1, "sole exact outer dispatcher")
    need(not any(b'{"value":157}' in b for n, b in old.items() if "command" in n), "unassigned opcode157")
    need(after == before.replace(b'{"value":154}', b'{"value":157}', 1)
         .replace(b'"rankn_index_select_command"', b'"rankn_i64_unary_command"')
         .replace(b'"rankn_index_select_previous_command"', b'"rankn_i64_unary_previous_command"'),
         "only new opcode and handler names replace outer dispatch")
    need({p.name for p in (HERE / "added").iterdir()} == {n + ".hepta" for n in ADDED}, "all added files declared")
    added = {}
    for name in ADDED:
        raw = capture(HERE / "added" / (name + ".hepta"))
        need(name not in old and list(functions(raw)) == [name], "one complete distinct added body")
        names = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(names) == len(set(names)), "unique SSA results: " + name)
        added[name] = raw
    need(added[ADDED[0]] == before.replace(b"fn command(", b"fn rankn_i64_unary_previous_command(", 1), "whole prior dispatcher retained")
    need(added[ADDED[1]] == old["rankn_i64_reduce_emit_response"]
         .replace(b"rankn_i64_reduce_emit_response", b"rankn_i64_unary_emit_response")
         .replace(b'{"value":148}', b'{"value":157}'), "same response semantics")
    need(added[ADDED[2]] == old["rankn_i64_reduce_command"]
         .replace(b"rankn_i64_reduce_", b"rankn_i64_unary_")
         .replace(b"call(rd_s,rd_source,rd_action)", b"call(rd_s,rd_source,rd_source,rd_action)"),
         "same single-handle validation and result publication")
    need(added[ADDED[3]] == old["rankn_i64_default_tensor"]
         .replace(b"fn rankn_i64_default_tensor(", b"fn rankn_i64_unary_tensor(", 1)
         .replace(b'"rankn_i64_default_fill"', b'"rankn_i64_unary_fill"'),
         "same checked layout and independent allocation for repeated operand")
    tail = b"".join(added[n] for n in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    bodies = functions(candidate)
    changed = [n for n in old if old[n] != bodies[n]]
    need(len(bodies) == 1440 and set(bodies) - set(old) == set(ADDED), "complete1440 population")
    need(changed == ["command"], "all1433 other whole parent bodies unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parent, "whole1440-to1434 byte inverse")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for p, raw in captured.items():
        need(read(p, sha(raw)) == raw, "unchanged direct source")
    for p, meta in inherited.items():
        read(Path(p), meta["sha256"])
    return candidate, dict(schema="heptatorch.rankn-i64-unary.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=1440, parent_functions=1434,
        parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
        changed_parent_functions=changed, unchanged_parent_functions=1433, added_functions=list(ADDED),
        complete_parent_inverse=True, original147_through154_bodies_unchanged=True, opcode=157, protocol_version=1,
        actions={"1": "neg", "2": "abs", "3": "sign", "4": "bitwise_not"}, dtype=2,
        maximum_rank=64, gradients_supported=False,
        output_layout="checked default TensorIterator layout over identical input geometry",
        native_executed=False, full_pytorch_rewrite_complete=False,
        parent_construction={k: v for k, v in prior.items() if k not in ("inputs", "parent_inputs")},
        inputs={str(p): dict(bytes=len(v), sha256=sha(v)) for p, v in captured.items()}, parent_inputs=inherited)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        need(read(args.candidate, report["source_sha256"]) == candidate, "supplied full candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs", "parent_construction")}, sort_keys=True))


if __name__ == "__main__":
    main()
