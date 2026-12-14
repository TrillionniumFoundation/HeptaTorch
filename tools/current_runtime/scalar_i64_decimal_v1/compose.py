#!/usr/bin/env python3
"""Add native decimal int64 scalars to the complete frozen clone1888 source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a"
ADDED = ("scalar_i64_decimal_previous_command", "scalar_i64_decimal_byte",
         "scalar_i64_decimal_parse", "scalar_i64_decimal_command", "scalar_i64_decimal_emit_response")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary source: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    sig = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(sig(a) == sig(b) and len(raw) == a.st_size, "stable whole source")
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete functions")
    return result


def once(raw, before, after):
    need(raw.count(before) == 1, "one exact dispatcher substitution")
    return raw.replace(before, after, 1)


def compose(parent):
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    raw = capture(parent)
    need(len(raw) == 5943396 and sha(raw) == PARENT_SHA, "complete fixed clone1888 parent")
    original = functions(raw)
    need(len(original) == 1888 and not set(ADDED).intersection(original), "complete old and new populations")
    need(not any(b'{"value":203}' in b for n, b in original.items() if "command" in n), "unassigned opcode203")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    need(before == original["command"], "whole original command")
    expected = once(before, b'{"value":185}', b'{"value":203}')
    expected = once(expected, b'"function":"rankn_clone_common_command"', b'"function":"scalar_i64_decimal_command"')
    expected = once(expected, b'"function":"rankn_clone_common_previous_command"', b'"function":"scalar_i64_decimal_previous_command"')
    need(after == expected, "only opcode203 intercepted")
    need({p.name for p in (HERE / "added").iterdir()} == {n + ".hepta" for n in ADDED}, "exact five-function inventory")
    added = {}
    for name in ADDED:
        body = capture(HERE / "added" / (name + ".hepta"))
        need(list(functions(body)) == [name], "one complete declared function")
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [p.split(b":", 1)[0] for sig in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                      for p in sig.split(b",") if p]
        need(len(assignments + parameters) == len(set(assignments + parameters)), "unique complete SSA definitions")
        added[name] = body
    need(added[ADDED[0]] == once(before, b"fn command(", b"fn scalar_i64_decimal_previous_command("), "entire old fallback")
    emit = once(original["rankn_clone_common_emit_response"], b"fn rankn_clone_common_emit_response(",
                b"fn scalar_i64_decimal_emit_response(")
    need(added[ADDED[-1]] == once(emit, b'{"value":185}', b'{"value":203}'), "exact scalar response contract")
    tail = b"".join(added.values())
    source = once(raw, before, after) + tail
    current = functions(source)
    need(len(current) == 1893 and set(current) == set(original) | set(ADDED), "complete1893 source")
    need([n for n in original if original[n] != current[n]] == ["command"], "1887 entire old functions unchanged")
    need(once(source[:-len(tail)], after, before) == raw, "complete exact parent inverse")
    capture(Path(__file__))
    for path, entry in inputs.items():
        whole = read(path)
        need(len(whole) == entry["bytes"] and sha(whole) == entry["sha256"], "unchanged source inputs")
    return source, dict(schema="heptatorch.scalar-i64-decimal.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=1893, parent_functions=1888, unchanged_parent_functions=1887,
        changed_parent_functions=["command"], added_functions=list(ADDED), parent_source_sha256=PARENT_SHA,
        source_sha256=sha(source), source_bytes=len(source), complete_parent_inverse=True,
        opcode=203, protocol_version=1, actions={"1":"parse decimal int64", "2":"fill int64 tensor from decimal scalar"},
        decimal_grammar="0|-?[1-9][0-9]*", minimum_integer="-9223372036854775808", maximum_integer="9223372036854775807",
        malformed_or_overflow_status=7, scalar_evaluation_in_hia=True, host_encoded_scalar_used_for_new_route=False,
        no_tensor_allocation_or_retain=True, parent_native_acceptance_inherited=False,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, required=True);p.add_argument("--output", type=Path, required=True)
    args = p.parse_args();source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
