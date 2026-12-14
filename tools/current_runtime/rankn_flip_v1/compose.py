#!/usr/bin/env python3
"""Compose native rank-N flip over scalar1893 or a compatible source successor.

Only the public command router changes. Its entire original body remains the
fallback. Every other inherited function is retained byte for byte. The supplied
parent is always identified in the report; no parent runtime acceptance transfers.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLONE = ROOT / "tools/current_runtime/rankn_clone_common_v1/added"
ADDED = ("rankn_flip_mask", "rankn_flip_offset", "rankn_flip_admit",
         "rankn_flip_tensor", "rankn_flip_fill", "rankn_flip_command",
         "rankn_flip_emit_response")
FALLBACK = "rankn_flip_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary source input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    stable = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(stable(a) == stable(b) and len(raw) == a.st_size, "stable whole source input")
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete functions")
    return result


def once(raw, before, after):
    need(raw.count(before) == 1, "exactly one source substitution")
    return raw.replace(before, after, 1)


def compose(parent):
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    raw = capture(parent)
    original = functions(raw)
    need("command" in original and len(original) >= 1893, "scalar1893-compatible parent")
    need(not (set(ADDED) | {FALLBACK}).intersection(original), "unassigned flip function names")
    need(not any(re.search(rb'(?:selected_opcode|opcode_value):u64 = const\(\) \{"value":205\}', body)
                 for body in original.values()), "opcode205 not previously routed")
    # These are the unchanged executable allocation, layout and copy templates
    # already required by the scalar1893 source, rather than a different host model.
    templates = {}
    for name in ("rankn_clone_common_tensor", "rankn_clone_common_fill",
                 "rankn_clone_common_store", "rankn_clone_common_emit_response"):
        body = capture(CLONE / (name + ".hepta"))
        need(original.get(name) == body, "complete inherited clone helper: " + name)
        templates[name] = body
    required = ("rankn_views_admit", "rankn_lookup", "rankn_checked_linear_offset",
                "u1524_rankn_i64_dims_mask", "u1524_rankn_i64_dims_axis_bit",
                "rankn_clone_common_available", "rankn_created_result", "scalar_i64_decimal_parse")
    need(all(n in original for n in required), "complete native dependency set")
    added = {}
    need({p.name for p in (HERE / "added").iterdir() if p.suffix == ".hepta"}
         == {n + ".hepta" for n in ADDED}, "exact authored HIA inventory")
    for name in ADDED:
        body = capture(HERE / "added" / (name + ".hepta"))
        need(list(functions(body)) == [name], "one complete declared function")
        definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [p.split(b":", 1)[0] for sig in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                      for p in sig.split(b",") if p]
        need(len(definitions + parameters) == len(set(definitions + parameters)), "unique SSA definitions")
        added[name] = body
    tensor = once(templates["rankn_clone_common_tensor"], b"fn rankn_clone_common_tensor(",
                  b"fn rankn_flip_tensor(")
    need(tensor.count(b'"function":"rankn_views_admit"') == 2, "two original admissions")
    tensor = tensor.replace(b'"function":"rankn_views_admit"', b'"function":"rankn_flip_admit"')
    tensor = once(tensor, b'"function":"rankn_clone_common_fill"', b'"function":"rankn_flip_fill"')
    need(added["rankn_flip_tensor"] == tensor, "unchanged clone allocation/layout with explicit flip traversal")
    fill = once(templates["rankn_clone_common_fill"], b"fn rankn_clone_common_fill(", b"fn rankn_flip_fill(")
    fill = once(fill, b'call(of_s,of_rank,of_shape,of_strides,of_index,of_available) {"function":"rankn_checked_linear_offset"}',
                b'call(of_s,of_rank,of_shape,of_strides,of_index,of_available,of_action) {"function":"rankn_flip_offset"}')
    need(added["rankn_flip_fill"] == fill, "only source coordinate mapping changes the copy traversal")
    emit = once(templates["rankn_clone_common_emit_response"], b"fn rankn_clone_common_emit_response(",
                b"fn rankn_flip_emit_response(")
    need(added["rankn_flip_emit_response"] == once(emit, b'{"value":185}', b'{"value":205}'),
         "unchanged native response contract")
    router = capture(HERE / "command.hepta")
    need(list(functions(router)) == ["command"], "whole replacement public router")
    previous = once(original["command"], b"fn command(", b"fn rankn_flip_previous_command(")
    suffix = previous + b"".join(added.values())
    source = once(raw, original["command"], router) + suffix
    current = functions(source)
    need(set(current) == set(original) | set(ADDED) | {FALLBACK}, "exact successor function set")
    need([n for n in original if original[n] != current[n]] == ["command"],
         "every non-router inherited function unchanged")
    need(once(source[:-len(suffix)], router, original["command"]) == raw, "exact complete parent inverse")
    for body in [router, previous, *added.values()]:
        calls = re.findall(rb'\{"function":"([^"]+)"\}', body)
        need(all(n.decode() in current for n in calls), "all direct calls resolve")
    capture(Path(__file__))
    for path, entry in inputs.items():
        whole = read(path)
        need(len(whole) == entry["bytes"] and sha(whole) == entry["sha256"], "unchanged build inputs")
    report = dict(schema="heptatorch.rankn-flip.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=len(current), parent_functions=len(original), unchanged_parent_functions=len(original)-1,
        changed_parent_functions=["command"], added_functions=[FALLBACK, *ADDED],
        parent_source_sha256=sha(raw), source_sha256=sha(source), source_bytes=len(source),
        complete_parent_inverse=True, opcode=205, protocol_version=1,
        dtype_ids=[0,1,2,4,5,6], maximum_rank=64, autograd=False,
        canonical_bool_only=True, malformed_status=7, dimension_status=2,
        parent_native_acceptance_inherited=False, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, inputs=inputs)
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
