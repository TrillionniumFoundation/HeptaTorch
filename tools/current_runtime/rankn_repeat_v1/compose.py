#!/usr/bin/env python3
"""Add native repeat/tile with a byte-for-byte inverse to the complete parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
FILES = ("shape.hepta", "offset.hepta", "fill.hepta", "tensor.hepta", "lookup.hepta",
         "operation.hepta", "emit.hepta")
ADDED = ("rankn_repeat226_shape", "rankn_repeat226_offset", "rankn_repeat226_fill",
         "rankn_repeat226_tensor", "rankn_repeat226_lookup", "rankn_repeat226_command",
         "rankn_repeat226_emit")
FALLBACK = "rankn_repeat226_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary complete source input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    stable = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mode, x.st_mtime_ns, x.st_ctime_ns)
    need(stable(a) == stable(b) and len(raw) == a.st_size, "stable complete source")
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete functions")
    return result


def once(raw, before, after):
    need(raw.count(before) == 1, "one exact source context")
    return raw.replace(before, after, 1)


def compose(parent):
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    raw = capture(parent)
    old = functions(raw)
    required = ("command", "tvjp216_previous_command", "rankn_previous_public_node",
                "rankn_descriptor_valid", "rankn_views_admit", "rankn_make_descriptor",
                "rankn_created_result", "rankn_shape_base", "rankn_stride_base",
                "rankn_i64_binary_count", "rankn_i64_binary_strides",
                "rankn_clone_common_available", "rankn_clone_common_store")
    need(len(old) >= 2019 and all(name in old for name in required), "complete HIA2019-compatible parent")
    need(not (set(ADDED) | {FALLBACK}).intersection(old), "fresh repeat helper names")
    need(not any(re.search(rb'(?:selected_opcode|opcode_value):u64 = const\(\) \{"value":226\}', body)
                 for body in old.values()), "opcode226 not already routed")
    need({p.name for p in HERE.glob("*.hepta")} == {*FILES, "command.hepta"}, "exact authored HIA inventory")
    added = {}
    for name, filename in zip(ADDED, FILES):
        body = capture(HERE / filename)
        need(list(functions(body)) == [name], "one entire declared helper")
        added[name] = body
    router = capture(HERE / "command.hepta")
    need(list(functions(router)) == ["command"], "complete replacement router")
    previous = once(old["command"], b"fn command(", ("fn " + FALLBACK + "(").encode())
    suffix = previous + b"".join(added.values())
    source = once(raw, old["command"], router) + suffix
    current = functions(source)
    need(set(current) == set(old) | set(ADDED) | {FALLBACK}, "exact complete function set")
    need([n for n in old if current[n] != old[n]] == ["command"], "every inherited non-router body unchanged")
    need(once(source[:-len(suffix)], router, old["command"]) == raw, "whole parent byte-for-byte inverse")
    for body in (router, previous, *added.values()):
        calls = re.findall(rb'\{"function":"([^"]+)"\}', body)
        need(all(name.decode() in current for name in calls), "every native direct call resolved")
        definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        signatures = re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
        parameters = [p.split(b":", 1)[0] for sig in signatures for p in sig.split(b",") if p]
        need(all(len(sig.split(b",")) <= 16 for sig in signatures), "native basic-block argument limit")
        need(len(definitions + parameters) == len(set(definitions + parameters)), "unique SSA definitions")
    capture(Path(__file__))
    for name, entry in inputs.items():
        observed = read(name)
        need(entry == dict(bytes=len(observed), sha256=sha(observed)), "all complete source inputs unchanged")
    report = dict(schema="heptatorch.rankn-repeat.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=len(current), parent_functions=len(old), unchanged_parent_functions=len(old)-1,
        changed_parent_functions=["command"], added_functions=[FALLBACK, *ADDED],
        parent_source_sha256=sha(raw), source_sha256=sha(source), source_bytes=len(source),
        complete_parent_inverse=True, opcode=226, protocol_version=1,
        dtype_ids=[0,1,2,4,5,6], maximum_rank=64, maximum_dimension=262144,
        maximum_elements=16777216, autograd=False, preserves_raw_bool_bytes=True,
        malformed_status=7, dimension_status=2, parent_native_acceptance_inherited=False,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
