#!/usr/bin/env python3
"""Compose exact213/214/215 images and a single live typed-view VJP216 entry."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
PARENT_COUNT = 1988
MODULES = ("admit-tail.hepta", "single-zero2.hepta", "tensor.hepta")
FALLBACK = "tvjp216_previous_command"
RNG_EXTERNAL = frozenset(("round_f16", "round_bf16"))
RNG_SHA = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target216:u64 = const() {"value":216}
  match216:bool = compare.eq(opcode,target216)
  branch match216 unified(r,o,s,rec,at,floor) select213(r,o,s,rec,at,floor,opcode)
block unified(ur:readbuf,uo:mutbuf,us:mutbuf,urec:u64,uat:u64,ufloor:u64)
  unified_result:u64 = call(ur,uo,us,urec,uat,ufloor) {"function":"tvjp216_command"}
  ret(unified_result)
block select213(ar:readbuf,ao:mutbuf,as:mutbuf,arec:u64,aat:u64,afloor:u64,aopcode:u64)
  target213:u64 = const() {"value":213}
  match213:bool = compare.eq(aopcode,target213)
  branch match213 child213(ar,ao,as,arec,aat,afloor) select214(ar,ao,as,arec,aat,afloor,aopcode)
block child213(br:readbuf,bo:mutbuf,bs:mutbuf,brec:u64,bat:u64,bfloor:u64)
  result213:u64 = call(br,bo,bs,brec,bat,bfloor) {"function":"tvjp216_child_213_command"}
  ret(result213)
block select214(cr:readbuf,co:mutbuf,cs:mutbuf,crec:u64,cat:u64,cfloor:u64,copcode:u64)
  target214:u64 = const() {"value":214}
  match214:bool = compare.eq(copcode,target214)
  branch match214 child214(cr,co,cs,crec,cat,cfloor) select215(cr,co,cs,crec,cat,cfloor,copcode)
block child214(dr:readbuf,do:mutbuf,ds:mutbuf,drec:u64,dat:u64,dfloor:u64)
  result214:u64 = call(dr,do,ds,drec,dat,dfloor) {"function":"tvjp216_child_214_command"}
  ret(result214)
block select215(er:readbuf,eo:mutbuf,es:mutbuf,erec:u64,eat:u64,efloor:u64,eopcode:u64)
  target215:u64 = const() {"value":215}
  match215:bool = compare.eq(eopcode,target215)
  branch match215 child215(er,eo,es,erec,eat,efloor) previous(er,eo,es,erec,eat,efloor)
block child215(fr:readbuf,fo:mutbuf,fs:mutbuf,frec:u64,fat:u64,ffloor:u64)
  result215:u64 = call(fr,fo,fs,frec,fat,ffloor) {"function":"tvjp216_child_215_command"}
  ret(result215)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"tvjp216_previous_command"}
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
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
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

def specification():
    raw = read(HERE / "children.json")
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.typed-view-vjp-combined.children.v1"
         and manifest["status"] == "FINAL_FIXED_CHILD_SOURCES", "all three child sources must be finalized")
    need(manifest["parent_source_sha256"] == PARENT_SHA and set(manifest["children"]) == {"213", "214", "215"},
         "one exact common1988 parent and three explicit child sources")
    expected = {"213": "tvjp213_tensor", "214": "typed_vjp214_tensor", "215": "typed_vjp215_tensor"}
    for opcode, child in manifest["children"].items():
        need(type(child["functions"]) is int and child["functions"] > PARENT_COUNT
             and re.fullmatch(r"[0-9a-f]{64}", child["source_sha256"])
             and child["tensor"] == expected[opcode], "fixed whole child image identity")
    return manifest, raw

def compose(parent, children):
    parent = Path(parent).resolve(strict=True)
    need(set(children) == {"213", "214", "215"}, "all three complete actual child images required")
    manifest, manifest_raw = specification()
    raw = read(parent, PARENT_SHA)
    before = functions(raw)
    need(len(before) == PARENT_COUNT and not any(n.startswith("tvjp216_") for n in before),
         "exact1988 parent and disjoint216 names")
    need({p.name for p in HERE.glob("*.hepta")} == set(MODULES), "complete authored HIA module census")
    inputs = {name: read(HERE / name) for name in MODULES}
    inventory = {str(parent): identity(raw), str(HERE / "compose.py"): identity(read(HERE / "compose.py")),
                 str(HERE / "children.json"): identity(manifest_raw)}
    inventory.update({str(HERE / name): identity(body) for name, body in inputs.items()})
    child_raw, child_bodies, child_tails, child_info = {}, {}, {}, {}
    imported, entries = {}, {}
    for opcode in ("213", "214", "215"):
        declared = manifest["children"][opcode]
        path = Path(children[opcode]).resolve(strict=True)
        data = read(path, declared["source_sha256"])
        current = functions(data)
        need(len(current) == declared["functions"] and set(before) <= set(current),
             "complete fixed child function population")
        need([name for name in before if before[name] != current[name]] == ["command"],
             "every child retains all1987 non-dispatch common parent bodies")
        prefix = once(raw, before["command"], current["command"])
        need(data.startswith(prefix) and len(data) > len(prefix), "complete exact parent-prefix/additive-tail child")
        tail = data[len(prefix):]
        additions = functions(tail)
        need(set(additions) == set(current) - set(before)
             and all(additions[n] == current[n] for n in additions),
             "entire child addition tail, including original whitespace")
        need(not (set(additions) & (set(imported) | set(before))), "disjoint child function names")
        entry_name = "tvjp216_child_" + opcode + "_command"
        entry = rename(current["command"], "command", entry_name)
        need(rename(entry, entry_name, "command") == current["command"], "complete child dispatcher inverse")
        need(declared["tensor"] in additions, "whole child tensor is imported without edits")
        imported.update(additions)
        entries[entry_name] = entry
        child_raw[opcode], child_bodies[opcode], child_tails[opcode] = data, current, tail
        inventory[str(path)] = identity(data)
        child_info[opcode] = dict(source_file=str(path), source=identity(data), functions=len(current),
            added_functions=list(additions), added_bodies={n: identity(b) for n, b in additions.items()},
            tail=identity(tail), full_dispatcher_alias=entry_name, complete_source_inverse=True,
            unchanged_parent_functions=PARENT_COUNT - 1, original_child_non_dispatch_bodies_unchanged=True)
    added = dict(entries)
    source_admit_name = "typed_vjp214_admit"
    old_admit = child_bodies["214"][source_admit_name]
    start, stop = old_admit.index(b"block shared("), old_admit.index(b"block bad(")
    old_tail = old_admit[start:stop]
    new_tail = inputs["admit-tail.hepta"]
    need(new_tail.startswith(b"block shared(") and new_tail.endswith(b"  ret(accepted)\n"),
         "explicit complete common validation tail")
    added["tvjp216_admit"] = rename(once(old_admit, old_tail, new_tail), source_admit_name, "tvjp216_admit")
    recovered_admit = once(rename(added["tvjp216_admit"], "tvjp216_admit", source_admit_name), new_tail, old_tail)
    need(recovered_admit == old_admit, "whole214 admission inverse; all live AD and original seed checks retained")
    for file, name in (("single-zero2.hepta", "tvjp216_single_zero2"), ("tensor.hepta", "tvjp216_tensor")):
        need(list(functions(inputs[file])) == [name], "one complete authored HIA function")
        added[name] = inputs[file]
    old_command_name = "u1555_rankn_typed_view_vjp_command"
    command_map = {"u1555_rankn_typed_view_vjp_tensor": "tvjp216_tensor",
                   "u1555_rankn_typed_view_vjp_emit_response": "tvjp216_emit_response"}
    added["tvjp216_command"] = calls(rename(before[old_command_name], old_command_name, "tvjp216_command"), command_map)
    inverse_command = rename(calls(added["tvjp216_command"], {v: k for k, v in command_map.items()}),
                             "tvjp216_command", old_command_name)
    need(inverse_command == before[old_command_name], "complete original212 command/header/private seed lookup inverse")
    old_emitter_name = "u1555_rankn_typed_view_vjp_emit_response"
    added["tvjp216_emit_response"] = once(rename(before[old_emitter_name], old_emitter_name,
        "tvjp216_emit_response"), b'{"value":212}', b'{"value":216}')
    inverse_emitter = rename(once(added["tvjp216_emit_response"], b'{"value":216}', b'{"value":212}'),
                             "tvjp216_emit_response", old_emitter_name)
    need(inverse_emitter == before[old_emitter_name], "whole response inverse")
    added[FALLBACK] = rename(before["command"], "command", FALLBACK)
    need(len(added) == 9 and not (set(added) & (set(imported) | set(before))), "nine disjoint combination additions")
    tail = b"".join(child_tails.values()) + b"".join(added.values())
    candidate = once(raw, before["command"], DISPATCH) + tail
    current = functions(candidate)
    expected_count = PARENT_COUNT + sum(x["functions"] - PARENT_COUNT for x in manifest["children"].values()) + 9
    need(len(current) == expected_count and set(current) == set(before) | set(imported) | set(added),
         "complete combined image population")
    need([name for name in before if before[name] != current[name]] == ["command"],
         "all1987 non-dispatch parent functions remain byte-identical")
    need(once(candidate[:-len(tail)], DISPATCH, before["command"]) == raw, "entire common1988 source inverse")
    for opcode in ("213", "214", "215"):
        entry_name = "tvjp216_child_" + opcode + "_command"
        recovered = once(raw, before["command"], rename(current[entry_name], entry_name, "command")) + child_tails[opcode]
        need(recovered == child_raw[opcode], "entire child source inverse, including all whitespace")
        need(all(current[n] == body for n, body in child_bodies[opcode].items() if n != "command"),
             "every complete child non-dispatch body is byte-identical")
    need(external(current) == external(before), "no new external dependency symbols")
    for name, body in {"command": DISPATCH, **imported, **added}.items():
        check_ssa(name, body)
    operation = closure(current, ["tvjp216_command"])
    need({"u1555_rankn_lookup", "u1555_rankn_descriptor_valid", "u1555_rankn_geometry_count",
          "tvjp213_tensor", "typed_vjp214_tensor", "typed_vjp215_tensor",
          "rankn_drop_tensor", "graph_collect", "rankn_adview_common_private_base"} <= operation,
         "all original seed checks, three complete kernels and unchanged common lifetime dependencies")
    selector_calls = {m[2].decode() for m in CALL.finditer(added["tvjp216_tensor"])}
    need(selector_calls == {"tvjp216_admit", "u1555_rankn_typed_view_vjp_base_contiguous", "dptr", "getw",
                            "u1555_rankn_typed_view_vjp_nonoverlap", "tvjp216_single_zero2",
                            "tvjp213_tensor", "typed_vjp214_tensor", "typed_vjp215_tensor"},
         "closed explicit geometry chooser without status reset or fallback helper")
    need(not re.search(rb"\b(?:store|fill|copy)\b", added["tvjp216_tensor"])
         and not re.search(rb"\b(?:store|fill|copy)\b", added["tvjp216_single_zero2"]),
         "chooser contains no direct mutation operation")
    readonly_roots = ["u1555_rankn_typed_view_vjp_base_contiguous",
                      "u1555_rankn_typed_view_vjp_nonoverlap", "tvjp216_single_zero2", "dptr", "getw"]
    readonly_dependencies = closure(current, readonly_roots)
    need(readonly_dependencies <= set(current), "every geometry reader has an actual complete body")
    readonly_operations = {op.decode() for name in readonly_dependencies for op in
        re.findall(rb"^  \w+:\w+ = ([A-Za-z_][A-Za-z0-9_.]*)\(", current[name], re.M)}
    allowed_readonly_operations = {
        "bit.and", "bit.or", "bool.and", "bool.or", "buffer.load", "call", "const", "select",
        "compare.eq", "compare.ge", "compare.gt", "compare.le", "compare.lt", "compare.ne",
        "int.add.wrap", "int.cast", "int.div.checked", "int.mul.wrap",
        "int.shl.checked", "int.shr.checked", "int.sub.wrap",
    }
    need(readonly_operations <= allowed_readonly_operations,
         "complete transitive geometry-reader closure contains only loads and scalar operations")
    for name in ("graph_collect", "rankn_adview_common_private_base", "rankn_make_descriptor", "bind_alias",
                 "u1555_rankn_typed_view_vjp_command", "u1555_rankn_typed_view_vjp_tensor"):
        need(current[name] == before[name], "unchanged common lifetime and original212 implementation")
    for path, entry in inventory.items():
        need(identity(read(path, entry["sha256"])) == entry, "all whole source inputs unchanged")
    report = dict(schema="heptatorch.typed-view-vjp-combined.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=PARENT_SHA, source_sha256=sha(candidate), source_bytes=len(candidate),
        functions=len(current), parent_functions=PARENT_COUNT, unchanged_parent_functions=PARENT_COUNT - 1,
        changed_parent_functions=["command"], imported_child_functions=list(imported),
        combination_functions=list(added), combination_bodies={n: identity(b) for n, b in added.items()},
        children=child_info, complete_parent_inverse=True, complete_child_source_inverses=True,
        every_child_non_dispatch_body_preserved=True, complete_admission_prefix_and_seed_inverse=True,
        complete_command_inverse=True, complete_emitter_inverse=True,
        original214_admission_tail=identity(old_tail), replacement_common_admission_tail=identity(new_tail),
        opcode=216, inherited_opcodes=[212,213,214,215],
        selection_order=["noncontiguous_base:213","empty_view:214","nonoverlapping_view:214",
                         "single_extent2_zero_stride_axis:215","other_overlap:213"],
        selection_before_child_admission=True, each_child_full_admission_preserved=True,
        selector_readonly_closure=True, selector_dependencies=sorted(readonly_dependencies),
        selector_operations=sorted(readonly_operations),
        failed_child_retry_or_status_reset=False, original_ad_fields_modified=False,
        shared_gc_unchanged=True, destination_dtypes=[5,6], rank_bounds=[5,64],
        original24_new_supported_indices=[6,7,8,9,10,18,19,20,21,22],
        intended_original24_outputs=22, intended_original24_shape_refusals=2,
        current_handler_functions=len(operation & set(current)), existing_rng_unit_sha256=RNG_SHA,
        existing_rng_external_calls=sorted(operation - set(current)), input_files=inventory,
        native_executed=False, runtime_qualified=False, automatic_backward=False, full_pytorch_rewrite_complete=False)
    return candidate, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    for opcode in ("213", "214", "215"):
        parser.add_argument("--child" + opcode, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, {opcode: getattr(args, "child" + opcode) for opcode in ("213","214","215")})
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status","source_sha256","source_bytes","functions",
          "complete_parent_inverse","complete_child_source_inverses","current_handler_functions",
          "runtime_qualified")}, sort_keys=True))

if __name__ == "__main__":
    main()
