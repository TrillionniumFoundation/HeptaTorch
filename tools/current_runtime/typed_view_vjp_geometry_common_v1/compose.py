#!/usr/bin/env python3
"""Compose live typed geometry VJP213 on exact1988 without changing212 or sharedGC."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
PARENT_COUNT = 1988
COUNT = 1994
MODULES = ("admit-tail.hepta", "proxy.hepta", "tensor.hepta")
FALLBACK = "tvjp213_previous_command"
RNG_EXTERNAL = frozenset(("round_f16", "round_bf16"))
RNG_SHA = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target:u64 = const() {"value":213}
  selected:bool = compare.eq(opcode,target)
  branch selected vjp(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block vjp(vr:readbuf,vo:mutbuf,vs:mutbuf,vrec:u64,vat:u64,vfloor:u64)
  result:u64 = call(vr,vo,vs,vrec,vat,vfloor) {"function":"tvjp213_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"tvjp213_previous_command"}
  ret(previous_result)
end
'''

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def read(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete source")
    need(pin is None or sha(raw) == pin, "fixed whole source: " + str(path))
    return raw

def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in found}
    need(len(found) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique functions")
    return result

def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "single whole declared substitution")
    return raw.replace(before, after, 1)

def rename(raw, before, after):
    old = ("fn " + before + "(").encode()
    need(raw.startswith(old), "whole function declaration")
    return once(raw, old, ("fn " + after + "(").encode())

def calls(raw, names):
    return CALL.sub(lambda m: m[1] + names.get(m[2].decode(), m[2].decode()).encode() + m[3], raw)

def check_ssa(name, raw):
    assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
    parameters = [p.split(b":", 1)[0] for row in
                  re.findall(rb"^block \w+\(([^\n]*)\)$", raw, re.M)
                  for p in row.split(b",") if p]
    need(len(assignments + parameters) == len(set(assignments + parameters)), "unique SSA: " + name)

def external(bodies):
    return sorted({m[2].decode() for raw in bodies.values() for m in CALL.finditer(raw)} - set(bodies))

def closure(bodies, roots):
    seen, todo = set(), list(roots)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        need(name in bodies or name in RNG_EXTERNAL, "every declared handler dependency: " + name)
        seen.add(name)
        if name in bodies:
            todo.extend(m[2].decode() for m in CALL.finditer(bodies[name]))
    return seen

def compose(parent):
    parent = Path(parent).resolve(strict=True)
    raw = read(parent, PARENT_SHA)
    before = functions(raw)
    need(len(before) == PARENT_COUNT and not any(n.startswith("tvjp213_") for n in before),
         "exact1988 parent and disjoint213 names")
    need(not any(re.search(rb'\{"value"\s*:\s*213\}', body)
                 for name, body in before.items() if "command" in name), "unassigned213 wire command")
    need({p.name for p in HERE.glob("*.hepta")} == set(MODULES), "complete module census")
    inputs = {name: read(HERE / name) for name in MODULES}
    inventory = {str(parent): identity(raw), str(HERE / "compose.py"): identity(read(HERE / "compose.py"))}
    inventory.update({str(HERE / name): identity(body) for name, body in inputs.items()})
    added = {}
    source_admit_name = "u1555_rankn_typed_view_vjp_admit"
    old_admit = before[source_admit_name]
    start, stop = old_admit.index(b"block ok1("), old_admit.index(b"block bad(")
    old_tail = old_admit[start:stop]
    new_tail = inputs["admit-tail.hepta"]
    need(new_tail.startswith(b"block ok1(") and new_tail.endswith(b"  ret(overlap_route)\n"),
         "explicit new geometry-only admission tail")
    transformed_admit = once(old_admit, old_tail, new_tail)
    added["tvjp213_admit"] = rename(transformed_admit, source_admit_name, "tvjp213_admit")
    recovered_admit = once(rename(added["tvjp213_admit"], "tvjp213_admit", source_admit_name),
                            new_tail, old_tail)
    need(recovered_admit == old_admit, "whole admission inverse;all AD/seed header checks unchanged")
    for file, name in (("proxy.hepta", "tvjp213_proxy"), ("tensor.hepta", "tvjp213_tensor")):
        need(list(functions(inputs[file])) == [name], "one entire authored HIA function")
        added[name] = inputs[file]
    old_command_name = "u1555_rankn_typed_view_vjp_command"
    command_map = {"u1555_rankn_typed_view_vjp_tensor": "tvjp213_tensor",
                   "u1555_rankn_typed_view_vjp_emit_response": "tvjp213_emit_response"}
    added["tvjp213_command"] = calls(rename(before[old_command_name], old_command_name,
                                               "tvjp213_command"), command_map)
    inverse_command = rename(calls(added["tvjp213_command"], {v: k for k, v in command_map.items()}),
                             "tvjp213_command", old_command_name)
    need(inverse_command == before[old_command_name], "complete command and seed lookup inverse")
    old_emitter_name = "u1555_rankn_typed_view_vjp_emit_response"
    added["tvjp213_emit_response"] = once(rename(before[old_emitter_name], old_emitter_name,
        "tvjp213_emit_response"), b'{"value":212}', b'{"value":213}')
    inverse_emitter = rename(once(added["tvjp213_emit_response"], b'{"value":213}', b'{"value":212}'),
                             "tvjp213_emit_response", old_emitter_name)
    need(inverse_emitter == before[old_emitter_name], "whole response inverse")
    added[FALLBACK] = rename(before["command"], "command", FALLBACK)
    need(not set(added).intersection(before) and len(added) == 6, "six disjoint additions")
    tail = b"".join(added.values())
    candidate = once(raw, before["command"], DISPATCH) + tail
    current = functions(candidate)
    need(len(current) == COUNT and set(current) == set(before) | set(added), "entire1994 population")
    need([name for name in before if before[name] != current[name]] == ["command"],
         "all1987 non-dispatch parent bodies byte-identical")
    inverse = once(candidate[:-len(tail)], DISPATCH, before["command"])
    need(inverse == raw, "whole1988 source inverse")
    need(external(current) == external(before), ("no new external dependencies", external(before), external(current)))
    for name, body in {"command": DISPATCH, **added}.items():
        check_ssa(name, body)
    need(RNG_EXTERNAL <= set(external(before)), "two inherited RNG-unit rounding symbols")
    operation = closure(current, ["tvjp213_command"])
    need({"u1555_rankn_lookup", "u1555_rankn_descriptor_valid", "u1555_rankn_geometry_count",
          "rankn_as_strided_vjp_overlap_tensor", "rankn_vjp_geometry_tensor", "rankn_drop_tensor",
          "graph_collect", "rankn_adview_common_private_base"} <= operation,
         "strict seed/kernel/shared GC dependencies all reached")
    for name in ("graph_collect", "rankn_adview_common_private_base", "rankn_make_descriptor",
                 "bind_alias", "u1555_rankn_typed_view_vjp_command"):
        need(current[name] == before[name], "whole inherited lifecycle/212 function preserved")
    for path, entry in inventory.items():
        need(identity(read(path, entry["sha256"])) == entry, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.typed-view-vjp-geometry-common.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent_source_sha256=PARENT_SHA,
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=COUNT,
        parent_functions=PARENT_COUNT, unchanged_parent_functions=PARENT_COUNT - 1,
        changed_parent_functions=["command"], added_functions=list(added),
        added_bodies={name: identity(body) for name, body in added.items()},
        complete_parent_inverse=True, complete_admission_prefix_and_seed_inverse=True,
        complete_command_inverse=True, complete_emitter_inverse=True,
        original_admission_tail=identity(old_tail), replacement_admission_tail=identity(new_tail),
        opcode=213, destination_dtypes=[5, 6], rank_bounds=[5, 64],
        existing212_contract_unchanged=True, temporary_noad_descriptors_share_storage_and_version=True,
        original_ad_fields_modified=False, shared_gc_unchanged=True,
        zero_stride_expansion_reductions_implemented=False,
        automatic_backward=False, full_pytorch_rewrite_complete=False,
        native_executed=False, current_handler_functions=len(operation & set(current)),
        existing_rng_unit_sha256=RNG_SHA, existing_rng_external_calls=sorted(operation - set(current)),
        new_original24_supported_indices=[7, 8, 19, 20],
        runtime_qualified=False, input_files=inventory)
    return candidate, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "source_bytes", "functions",
          "complete_parent_inverse", "current_handler_functions", "runtime_qualified")}, sort_keys=True))

if __name__ == "__main__":
    main()
