#!/usr/bin/env python3
"""Compose the fixed float1660 and leaf/where1524 HIA sources into one image.

The independent opcode namespace is part of this composition.  The constructor
does not implement tensor arithmetic, load an oracle, execute native code, or
transfer either parent's runtime qualification.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL_NAME = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
PARENTS = {
    "float1660": {
        "bytes": 5255630, "functions": 1660,
        "sha256": "6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904",
        "commit": "082ab502aff2445898c543779f9608f5be764c01",
    },
    "closure1524": {
        "bytes": 4991576, "functions": 1524,
        "sha256": "9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807",
        "commit": "a344a305da3480344ab3e10adb5d436da65cc476",
    },
    "base1347": {
        "functions": 1347,
        "sha256": "b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94",
    },
}
SHARED_REPLACEMENTS = (
    "data_alias", "so_audit", "retained_row_release_original",
    "scalar_previous_dtype_audit", "f64_dtype_audit", "half_dtype_audit",
    "rankn_geometry_hold_valid",
)
FLOAT_BASE_CHANGED = (
    "command", "to_view_base_node", "to_view_base_release",
    "rankn_geometry_count", "rankn_wire_geometry_count",
    "rankn_descriptor_valid", "rankn_copy_contiguous", "rankn_write_query",
)
COMMON_DIFFERENCES = {
    "command", "data_alias", "f64_dtype_audit", "half_dtype_audit",
    "rankn_copy_contiguous", "rankn_descriptor_valid", "rankn_fill_command",
    "rankn_fill_previous_command", "rankn_fill_tensor", "rankn_geometry_count",
    "rankn_geometry_hold_valid", "rankn_i64_default_layout",
    "rankn_wire_geometry_count", "rankn_write_query",
    "retained_row_release_original", "scalar_previous_dtype_audit",
    "so_audit", "to_view_base_node", "to_view_base_release",
}
OPERATIONS = (
    (152, 190, "rankn_i64_dims", "I64 dimension-list reductions"),
    (153, 191, "rankn_i64_arg", "I64 argmin and argmax"),
    (154, 192, "rankn_i64_prod", "I64 dimension product"),
    (155, 193, "rankn_i64_cumsum", "I64 cumulative sum"),
    (156, 194, "rankn_i64_cumprod", "I64 cumulative product"),
    (157, 195, "rankn_i64_cumextrema", "I64 cumulative extrema"),
    (158, 196, "rankn_i64_count_nonzero", "I64 count_nonzero"),
    (159, 197, "rankn_i64_nonzero", "I64 nonzero"),
    (160, 198, "rankn_masked_select", "masked_select"),
    (161, 199, "rankn_masked_scatter", "masked_scatter"),
    (162, 200, "rankn_where", "where"),
    (163, 201, "rankn_fill", "strict-leaf-aware fill"),
    (164, 202, "rankn_leaf", "strict leaf and detached alias management"),
)
PREFIX = "u1524_"
FALLBACK = "unified_float_previous_command"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode,
                          s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete stable source read: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed source digest: " + str(path))
    return raw


def split_source(raw):
    matches = list(FUNCTION.finditer(raw))
    need(matches, "nonempty complete HIA source")
    bodies = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(matches) == len(bodies) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique, completely parsed function population")
    layout = [(m[1].decode("ascii"), raw[m.end():matches[i + 1].start()]
               if i + 1 < len(matches) else raw[m.end():])
              for i, m in enumerate(matches)]
    prefix = raw[:matches[0].start()]
    need(join_source(prefix, layout, bodies) == raw, "lossless source partition")
    return bodies, (prefix, layout)


def join_source(prefix, layout, bodies):
    return prefix + b"".join(bodies[name] + gap for name, gap in layout)


def renamed(body, old, new):
    start = ("fn " + old + "(").encode("ascii")
    replacement = ("fn " + new + "(").encode("ascii")
    need(body.startswith(start), "complete declared function for rename: " + old)
    return body.replace(start, replacement, 1)


def rewrite_calls(body, names):
    return CALL_NAME.sub(
        lambda m: m[1] + names.get(m[2].decode("ascii"), m[2].decode("ascii")).encode("ascii") + m[3],
        body,
    )


def response_opcode(body, old, new):
    before = ('{"value":' + str(old) + '}').encode("ascii")
    after = ('{"value":' + str(new) + '}').encode("ascii")
    need(body.count(before) == 1, "one exact emitted opcode constant")
    return body.replace(before, after, 1)


def dispatcher():
    signature = "start_r:readbuf,start_o:mutbuf,start_s:mutbuf,start_rec:u64,start_at:u64,start_floor:u64"
    lines = [
        "fn command(" + signature + ") -> (u64) effects(read,write,trap) entry(start)",
        "block start(" + signature + ")",
        '  start_opcode:u64 = call(start_r,start_rec) {"function":"getr"}',
        "  jump check0(start_r,start_o,start_s,start_rec,start_at,start_floor,start_opcode)",
    ]
    for i, (_, new, family, _) in enumerate(OPERATIONS):
        names = [name + str(i) for name in ("r", "o", "s", "rec", "at", "floor", "opcode")]
        types = ("readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64", "u64")
        parameters = ",".join(name + ":" + kind for name, kind in zip(names, types))
        args = ",".join(names[:6])
        next_target = ("check" + str(i + 1) + "(" + ",".join(names) + ")"
                       if i + 1 < len(OPERATIONS) else "previous(" + args + ")")
        lines.extend([
            "block check" + str(i) + "(" + parameters + ")",
            "  target" + str(i) + ':u64 = const() {"value":' + str(new) + "}",
            "  selected" + str(i) + ":bool = compare.eq(" + names[-1] + ",target" + str(i) + ")",
            "  branch selected" + str(i) + " invoke" + str(i) + "(" + args + ") " + next_target,
        ])
    for i, (_, _, family, _) in enumerate(OPERATIONS):
        names = [name + str(i) for name in ("ir", "io", "is", "irec", "iat", "ifloor")]
        types = ("readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64")
        parameters = ",".join(name + ":" + kind for name, kind in zip(names, types))
        lines.extend([
            "block invoke" + str(i) + "(" + parameters + ")",
            "  result" + str(i) + ":u64 = call(" + ",".join(names) + ') {"function":"' + PREFIX + family + '_command"}',
            "  ret(result" + str(i) + ")",
        ])
    lines.extend([
        "block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)",
        '  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"' + FALLBACK + '"}',
        "  ret(previous_result)",
        "end",
    ])
    return ("\n".join(lines) + "\n").encode("ascii")


def check_ssa(name, body):
    assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
    parameters = [p.split(b":", 1)[0]
                  for block in re.findall(rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$", body, re.M)
                  for p in block.split(b",") if p]
    definitions = assignments + parameters
    need(len(definitions) == len(set(definitions)), "unique complete SSA definitions: " + name)


def external_calls(bodies):
    return {m[2].decode("ascii") for body in bodies.values() for m in CALL_NAME.finditer(body)
            if m[2].decode("ascii") not in bodies}


def compose(float_source, closure_source=None, base_source=None):
    need(__debug__, "assertions enabled")
    closure_source = closure_source or HERE.parent / "tensor_unified_leaf_where1524_v1/runtime-inactive.hepta"
    base_source = base_source or HERE.parent / "tensor_rankn_geometry_v1/aggregate.hepta"
    paths = dict(float1660=Path(float_source), closure1524=Path(closure_source), base1347=Path(base_source))
    raws, maps, layouts, inputs = {}, {}, {}, {}
    for label, path in paths.items():
        raw = read(path, PARENTS[label]["sha256"])
        need("bytes" not in PARENTS[label] or len(raw) == PARENTS[label]["bytes"], "complete parent size: " + label)
        bodies, layout = split_source(raw)
        need(len(bodies) == PARENTS[label]["functions"], "complete parent function count: " + label)
        raws[label], maps[label], layouts[label] = raw, bodies, layout
        inputs[str(path.resolve())] = dict(bytes=len(raw), sha256=sha(raw))
    f, c, b = maps["float1660"], maps["closure1524"], maps["base1347"]
    need(set(b) - set(f) == {"rankn_copy_within_owner"}, "exact removed float baseline helper")
    need(not set(b) - set(c), "closure retains every common baseline function")
    need([name for name in b if name in f and b[name] != f[name]] == list(FLOAT_BASE_CHANGED),
         "exact floating view/empty/copy baseline changes")
    need(set(name for name in b if b[name] != c[name]) == {"command", *SHARED_REPLACEMENTS},
         "exact closure shared audit/alias changes")
    need(len(set(f) & set(c)) == 1399, "complete two-parent common population")
    need({name for name in set(f) & set(c) if f[name] != c[name]} == COMMON_DIFFERENCES,
         "all same-name differences classified")
    private = [name for name in c if name not in b or name not in f]
    need(len(private) == 178 and len(set(c) - set(b)) == 177, "complete closure private population")
    names = {name: PREFIX + name for name in private}
    need(not set(names.values()) & (set(f) | set(c)) and FALLBACK not in f and FALLBACK not in c,
         "new symbols are disjoint from both complete parents")
    reverse_names = {value: key for key, value in names.items()}
    emissions = {family + "_emit_response": (old, new) for old, new, family, _ in OPERATIONS}
    need(set(emissions) <= set(private), "all independent response emitters are privately namespaced")
    added = {}
    for name in private:
        body = rewrite_calls(renamed(c[name], name, names[name]), names)
        if name in emissions:
            body = response_opcode(body, *emissions[name])
        check_ssa(names[name], body)
        added[names[name]] = body
    replacements = {name: rewrite_calls(c[name], names) for name in SHARED_REPLACEMENTS}
    for name, body in replacements.items():
        check_ssa(name, body)
    command = read(HERE / "command.hepta")
    need(command == dispatcher(), "entire explicit independent dispatcher matches its declared routes")
    inputs[str((HERE / "command.hepta").resolve())] = dict(bytes=len(command), sha256=sha(command))
    check_ssa("command", command)
    fallback = renamed(f["command"], "command", FALLBACK)
    check_ssa(FALLBACK, fallback)
    current_float = dict(f)
    current_float.update(replacements)
    current_float["command"] = command
    prefix = join_source(*layouts["float1660"], current_float)
    tail = fallback + b"".join(added.values())
    source = prefix + tail
    current, _ = split_source(source)
    need(len(current) == 1839 and set(current) == set(f) | set(names.values()) | {FALLBACK},
         "complete 1839-function unified population")
    need([name for name in f if current[name] != f[name]] ==
         [name for name in f if name == "command" or name in SHARED_REPLACEMENTS],
         "every other floating-parent function remains byte-identical")
    need(source.endswith(tail), "entire explicit extension suffix")
    for name, body in added.items():
        need(current[name] == body, "exact entire private function " + name)
    need(external_calls(current) == external_calls(f) | external_calls(c),
         "no added external runtime dependencies")

    float_inverse = dict(current)
    float_patch = {"command": f["command"], **{name: f[name] for name in SHARED_REPLACEMENTS}}
    float_inverse.update(float_patch)
    recovered_float = join_source(*layouts["float1660"], float_inverse)
    need(recovered_float == raws["float1660"], "entire float1660 source byte inverse")
    closure_inverse, closure_patch = {}, {}
    for name in c:
        if name in names:
            body = renamed(current[names[name]], names[name], name)
            body = rewrite_calls(body, reverse_names)
            if name in emissions:
                old, new = emissions[name]
                body = response_opcode(body, new, old)
        elif name in SHARED_REPLACEMENTS:
            body = rewrite_calls(current[name], reverse_names)
        elif name == "command" or current[name] != c[name]:
            need(name == "command" or name in FLOAT_BASE_CHANGED,
                 "only declared floating baseline changes need closure inverse context")
            body = c[name]
            closure_patch[name] = body
        else:
            body = current[name]
        need(body == c[name], "whole closure function inverse: " + name)
        closure_inverse[name] = body
    recovered_closure = join_source(*layouts["closure1524"], closure_inverse)
    need(recovered_closure == raws["closure1524"], "entire closure1524 source byte inverse")
    base_inverse = {name: closure_inverse[name] if closure_inverse[name] == b[name] else b[name] for name in b}
    recovered_base = join_source(*layouts["base1347"], base_inverse)
    need(recovered_base == raws["base1347"], "entire shared1347 source byte inverse")
    for old, new, family, _ in OPERATIONS:
        handler = PREFIX + family + "_command"
        need(command.count(('"function":"' + handler + '"').encode()) == 1,
             "one explicit independent public route")
        need(current[PREFIX + family + "_emit_response"].count(('{"value":' + str(new) + '}').encode()) == 1,
             "matching independent response opcode")
    for path, record in inputs.items():
        need(len(read(Path(path), record["sha256"])) == record["bytes"], "all full inputs unchanged")

    report = dict(
        schema="heptatorch.rankn-unified.source-admission.v1",
        status="PASS_COMPLETE_FLOAT_CLOSURE_AND_BASE_BYTE_INVERSES",
        source_sha256=sha(source), source_bytes=len(source), functions=len(current),
        parent_sources=PARENTS, complete_parent_inverse=True,
        standalone_inverses={
            "float1660": dict(sha256=sha(recovered_float), bytes=len(recovered_float), functions=1660, entire_byte_inverse=True),
            "closure1524": dict(sha256=sha(recovered_closure), bytes=len(recovered_closure), functions=1524, entire_byte_inverse=True),
            "base1347": dict(sha256=sha(recovered_base), bytes=len(recovered_base), functions=1347, entire_byte_inverse=True),
        },
        floating_functions_unchanged=1652,
        shared_replacements=list(SHARED_REPLACEMENTS),
        floating_view_and_empty_repairs_retained=[name for name in FLOAT_BASE_CHANGED if name != "command"],
        private_function_names=names,
        private_functions=178,
        response_opcode_rewrites={PREFIX + family + "_emit_response": dict(old=old, new=new)
                                  for old, new, family, _ in OPERATIONS},
        operations=[dict(parent_opcode=old, opcode=new, handler=PREFIX + family + "_command", operation=label)
                    for old, new, family, label in OPERATIONS],
        float_inverse_patch={name: dict(bytes=len(body), sha256=sha(body)) for name, body in float_patch.items()},
        closure_inverse_patch={name: dict(bytes=len(body), sha256=sha(body)) for name, body in closure_patch.items()},
        external_functions=sorted(external_calls(current)),
        cpu_only=True, maximum_rank=64,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=inputs,
    )
    return source, report, dict(float1660=float_patch, closure1524=closure_patch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--float-source", type=Path, required=True)
    parser.add_argument("--closure-source", type=Path)
    parser.add_argument("--base-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report, inverse = compose(args.float_source, args.closure_source, args.base_source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    for parent, bodies in inverse.items():
        directory = args.output / "inverse" / parent
        directory.mkdir(parents=True)
        for name, body in bodies.items():
            (directory / (name + ".hepta")).write_bytes(body)
    print(json.dumps({key: report[key] for key in (
        "status", "source_sha256", "source_bytes", "functions",
        "floating_functions_unchanged", "private_functions",
        "native_executed", "runtime_qualified", "full_pytorch_rewrite_complete"
    )}, sort_keys=True))


if __name__ == "__main__":
    main()
