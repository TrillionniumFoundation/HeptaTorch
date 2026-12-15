#!/usr/bin/env python3
"""Compose wire168 transpose_copy.int onto one immutable complete 2019 parent.

This program reads text and writes a new source image. It does not run HIA,
Torch, a compiler, a linker, or any historical qualification command.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
PARENT_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
PARENT_BYTES = 6327497
OLD_SHA = "50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102"
OLD_BYTES = 5143093
COPY_OLD = "rankn_copy_within_owner"
COPY_NEW = "u1524_rankn_copy_within_owner"
SIX = (
    "rankn_transpose_copy_lookup", "rankn_transpose_copy_shape",
    "rankn_transpose_copy_offset", "rankn_transpose_copy_dense",
    "rankn_transpose_copy_emit_response", "rankn_transpose_copy_command",
)
FALLBACK = "rankn_transpose_copy_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}')
HEADER = re.compile(rb"fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)\n")
BLOCK = re.compile(rb"^block (\w+)\(([^\n]*)\)\n", re.M)
EXTERNAL = frozenset(("rng_unit64", "round_f16", "round_bf16"))


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path, pin=None):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = lambda x: (x.st_dev, x.st_ino, x.st_mode, x.st_nlink,
                        x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    need(fields(a) == fields(b) and a.st_size == len(raw), "stable complete input")
    need(pin is None or identity(raw)["sha256"] == pin, "complete fixed input: " + str(path))
    return raw


def functions(raw):
    ms = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in ms}
    need(len(ms) == len(bodies) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete functions")
    prefix = re.match(rb"hia-asm.v1 hepta.hia.program.v8 \w+\n", raw)
    need(prefix is not None and raw == prefix[0] + b"".join(bodies.values()),
         "complete aggregate including every separator")
    return bodies


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "unique whole substitution")
    return raw.replace(before, after, 1)


def rename(raw, old, new):
    before = ("fn " + old + "(").encode()
    need(raw.startswith(before), "exact function header")
    return once(raw, before, ("fn " + new + "(").encode())


def port_body(name, raw):
    raw = raw.replace(('{"function":"' + COPY_OLD + '"}').encode(),
                      ('{"function":"' + COPY_NEW + '"}').encode())
    if name == "rankn_transpose_copy_command":
        raw = once(raw,
            b'  handle:u64 = call(cs,copied,cstartnode) {"function":"rankn_created_result"}',
            b'  created_handle:u64 = call(cs,copied,cstartnode) {"function":"rankn_created_result"}')
        raw = once(raw,
            b'call(cs,co,cat,handle,zero_c) {"function":"rankn_transpose_copy_emit_response"}',
            b'call(cs,co,cat,created_handle,zero_c) {"function":"rankn_transpose_copy_emit_response"}')
    return raw


def closure(bodies, roots):
    defined, external, todo = set(), set(), list(roots)
    while todo:
        name = todo.pop()
        if name in defined or name in external:
            continue
        if name not in bodies:
            need(name in EXTERNAL, "unbound HIA call: " + name)
            external.add(name)
            continue
        defined.add(name)
        todo.extend(x.decode() for x in CALL.findall(bodies[name]))
    members = sorted(defined)
    edges = []
    for name in members:
        counts = collections.Counter(x.decode() for x in CALL.findall(bodies[name]))
        edges.extend(dict(caller=name, callee=k, multiplicity=v) for k, v in sorted(counts.items()))
    return dict(roots=list(roots), members=members, member_count=len(members),
                body_pins={n: identity(bodies[n]) for n in members},
                external=sorted(external), edges=edges,
                call_instructions=sum(e["multiplicity"] for e in edges))


def params(raw):
    return [(x.split(b":")[0].decode(), x.split(b":")[1].decode())
            for x in raw.split(b",") if x]


def typed_edges(bodies, names):
    signatures = {}
    for name, body in bodies.items():
        h = HEADER.match(body)
        need(h is not None, "complete function signature")
        signatures[name] = ([t for _, t in params(h[2])],
                            [x.decode() for x in h[3].split(b",") if x])
    rows = []
    for name in names:
        body = bodies[name]
        bs = list(BLOCK.finditer(body))
        targets = {b[1].decode(): params(b[2]) for b in bs}
        h = HEADER.match(body)
        need(targets[h[5].decode()] == params(h[2]), "entry parameters exactly match")
        declarations, branch_count, call_count = [], 0, 0
        for i, block in enumerate(bs):
            local = dict(params(block[2]))
            declarations.extend(local)
            text = body[block.end():bs[i+1].start() if i+1 < len(bs) else len(body)-4]
            for line in text.decode().splitlines():
                assigned = re.fullmatch(r"  (\w+):(\w+) = (\S+)\(([^)]*)\)(.*)", line)
                effect = re.fullmatch(r"  _ = (\S+)\(([^)]*)\)(.*)", line)
                if assigned or effect:
                    op = assigned[3] if assigned else effect[1]
                    args = (assigned[4] if assigned else effect[2]).split(",")
                    args = [a for a in args if a]
                    need(all(a in local for a in args), "all instruction arguments in block: " + name)
                    if op == "call":
                        tail = assigned[5] if assigned else effect[3]
                        callee = json.loads(tail)["function"]
                        need(callee in signatures, "new call has complete local signature")
                        actual = [local[a] for a in args]
                        need(actual == signatures[callee][0], "typed call parameters: " + name + " -> " + callee)
                        if assigned:
                            need(signatures[callee][1] == [assigned[2]], "typed call result")
                        call_count += 1
                    if assigned:
                        need(assigned[1] not in local, "unique block definition")
                        declarations.append(assigned[1])
                        local[assigned[1]] = assigned[2]
                    continue
                if line.startswith("  branch ") or line.startswith("  jump "):
                    if line.startswith("  branch "):
                        condition = line.split()[1]
                        need(local.get(condition) == "bool", "typed branch predicate")
                    for target, arguments in re.findall(r"(\w+)\(([^)]*)\)", line):
                        args = [a for a in arguments.split(",") if a]
                        need(target in targets and all(a in local for a in args), "declared block target and arguments")
                        need([local[a] for a in args] == [t for _, t in targets[target]], "typed block edge")
                        branch_count += 1
                elif line.startswith("  ret("):
                    args = [x for x in line[6:-1].split(",") if x]
                    need(all(a in local for a in args), "defined return")
                    need([local[a] for a in args] == signatures[name][1], "typed return")
                else:
                    need(False, "unparsed new instruction: " + name + ": " + line)
        need(len(declarations) == len(set(declarations)), "whole-function SSA uniqueness: " + name)
        rows.append(dict(name=name, blocks=len(bs), calls=call_count, edges=branch_count,
                         max_block_parameters=max(len(p) for p in targets.values()), body=identity(body)))
    return rows


def compose(parent_path, old_path):
    parent = read(parent_path, PARENT_SHA)
    old = read(old_path, OLD_SHA)
    need(len(parent) == PARENT_BYTES and len(old) == OLD_BYTES, "whole parent byte sizes")
    before, historical = functions(parent), functions(old)
    need(len(before) == 2019 and len(historical) == 1572, "both exact source populations")
    need(not (set(SIX) | {FALLBACK}) & set(before), "all seven added names disjoint")
    authored = read(HERE / "transpose-copy.hepta")
    expected = b"".join(port_body(n, historical[n]) for n in SIX)
    need(authored == expected, "six entire historical bodies, two helper bindings and one local identifier rename")
    need(sum(historical[n].count(('{"function":"' + COPY_OLD + '"}').encode()) for n in SIX) == 2,
         "two original copy-helper calls: shape metadata and one-element-width data copy")
    fallback = rename(before["command"], "command", FALLBACK)
    dispatch = read(HERE / "command.hepta")
    need(dispatch == historical["command"], "entire original168 dispatcher unchanged")
    copy_original = read(HERE / "lineage/original-copy-helper.hepta")
    need(rename(copy_original, COPY_OLD, COPY_NEW) == before[COPY_NEW],
         "exact byte-copy helper body, only its definition name differs")
    core = once(parent, before["command"], dispatch) + authored + fallback
    after = functions(core)
    need(len(after) == 2026 and list(after) == list(before) + list(SIX) + [FALLBACK],
         "all2019 original positions and exactly seven appended functions")
    need([n for n in before if before[n] != after[n]] == ["command"],
         "every2018 non-dispatch complete function unchanged")
    need(after[FALLBACK] == fallback and
         rename(after[FALLBACK], FALLBACK, "command") == before["command"],
         "whole2019 command retained, including all213/214/215/216 paths")
    need(core.endswith(authored + fallback), "entire additive tail")
    inverse = once(core[:-len(authored + fallback)], dispatch, before["command"])
    need(inverse == parent, "full parent reconstruction, no bytes dropped")
    for n in SIX:
        reverted = after[n].replace(('{"function":"' + COPY_NEW + '"}').encode(),
                                    ('{"function":"' + COPY_OLD + '"}').encode())
        if n == "rankn_transpose_copy_command":
            need(reverted.count(b"created_handle") == 2, "exact definition and single use")
            reverted = reverted.replace(b"created_handle", b"handle")
        need(reverted == historical[n], "full1572 body inverse: " + n)
    direct = sorted({x.decode() for n in SIX for x in CALL.findall(after[n])} - set(SIX))
    need(all(n in before for n in direct), "all external module dependencies are actual2019 definitions")
    report = dict(
        schema="heptatorch.transpose-copy168.common2019.source.v1",
        status="PASS_COMPLETE_SOURCE_COMPOSITION_ONLY", declaration="transpose_copy.int(Tensor self, int dim0, int dim1) -> Tensor",
        wire=168, parent=identity(parent), historical=identity(old), candidate=identity(core),
        parent_functions=2019, historical_functions=1572, functions=2026,
        unchanged_parent_functions=2018, appended=list(SIX) + [FALLBACK],
        full_parent_inverse=True, full_historical_six_body_inverse=True,
        full_parent_command_inverse=True, copy_helper_definition_name_only=True,
        current_descriptor_validator_preserved=identity(before["rankn_descriptor_valid"]),
        current_views_geometry_validator_preserved=identity(before["rankn_views_geometry_valid"]),
        current_views_metadata_validator_preserved=identity(before["rankn_views_metadata_valid"]),
        direct_dependencies={n: identity(before[n]) for n in direct},
        operation=closure(after, ("rankn_transpose_copy_dense",)),
        command=closure(after, ("rankn_transpose_copy_command",)),
        fallback=closure(after, (FALLBACK,)),
        typed_new_functions=typed_edges(after, ("command",) + SIX + (FALLBACK,)),
        compiler_executed=False, linker_executed=False, HIA_executed=False, Torch_executed=False,
        upstream_numerical_qualification=None, native_qualification=None, full_operator_contract=False)
    inverse_record = dict(schema="heptatorch.transpose-copy168.common2019.whole-inverse.v1",
        parent=identity(parent), historical=identity(old), candidate=identity(core),
        complete_parent_command_before=before["command"].decode(),
        complete_dispatch_after=dispatch.decode(), entire_added_tail=(authored+fallback).decode(),
        complete_original_six={n:historical[n].decode() for n in SIX},
        complete_ported_six={n:after[n].decode() for n in SIX},
        complete_old_copy_helper=copy_original.decode(), complete_current_copy_helper=before[COPY_NEW].decode(),
        parent_command_alias=fallback.decode())
    return core, report, inverse_record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--original1572", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    raw, report, inverse = compose(args.parent, args.original1572)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, body in (("aggregate.hepta", raw), ("source-admission.json", json_bytes(report)),
                       ("whole-inverse.json", json_bytes(inverse))):
        target = args.output / name
        with target.open("xb") as f:
            f.write(body)
        need(read(target) == body, "complete output readback")
    print(json_bytes({k: report[k] for k in ("status", "parent", "historical", "candidate",
                                              "functions", "unchanged_parent_functions",
                                              "full_parent_inverse", "full_historical_six_body_inverse")}).decode(), end="")


if __name__ == "__main__":
    main()
