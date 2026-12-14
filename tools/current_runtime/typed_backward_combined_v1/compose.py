#!/usr/bin/env python3
"""Compose the bounded220 engine with every retained2019 VJP entry."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
COMMON_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
PARENT_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
SHARED = (
    "gradient_binding", "gradient_reference_retain", "gradient_reference_release",
    "dtype_original_gradient_audit", "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_or_original_descriptor_valid", "command",
)
ALIASES = {
    "tb220_previous_base_valid": "u1542_rankn_adview_base_valid",
    "tb220_previous_descriptor_valid": "u1542_rankn_adview_or_original_descriptor_valid",
    "tb220_previous_command": "command",
}
EXPECTED_ADDED = {
    "tb220_finite_word", "tb220_not_nan_word", "tb220_grad_valid",
    "tb220_private_gradient", "tb220_shape_matches", "tb220_bound_base_valid",
    "tb220_gradient_valid", "tb220_gradient_lookup", "tb220_leaf_lookup",
    "tb220_seed_finite", "tb220_accumulation_pass", "tb220_backward",
    "tb220_get_grad", "tb220_clear_grad", "tb220_command", "tb220_grad_layout",
    "tb220_bound_base_layout", "tb220_retained_publish", "tb220_publish_gradient",
    "tb220_drop_gradient", "tb220_emit_response", "tb220_previous_base_valid",
    "tb220_previous_descriptor_valid", "tb220_previous_command",
}
CALLEE_EDITS = {
    "gradient_binding": {"private_tensor": "tb220_private_gradient"},
    "gradient_reference_retain": {"private_tensor": "tb220_private_gradient"},
    "gradient_reference_release": {"private_tensor": "tb220_private_gradient"},
    "dtype_original_gradient_audit": {
        "private_tensor": "tb220_private_gradient",
        "gradient_shape_matches": "tb220_shape_matches",
    },
}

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
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link complete source")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete source")
    need(pin is None or sha(raw) == pin, "whole fixed source identity: " + str(path))
    return raw

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ",raw,re.M)),
         "every complete function has one unique declaration")
    return result

def once(raw, before, after):
    need(raw.count(before) == 1 and before != after, "one exact complete replacement")
    return raw.replace(before,after,1)

def rename(raw, old, new):
    before, after = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(raw.startswith(before), "only a complete function declaration is renamed")
    return once(raw,before,after)

def remap_calls(raw, mapping):
    return CALL.sub(lambda m: m[1] + mapping.get(m[2].decode(),m[2].decode()).encode() + m[3],raw)

def direct(raw):
    return sorted({m[2].decode() for m in CALL.finditer(raw)})

def external(fs):
    return sorted({callee for raw in fs.values() for callee in direct(raw)} - set(fs))

def closure(fs, name):
    todo, seen, outside = [name], set(), set()
    while todo:
        current = todo.pop()
        if current in seen or current in outside:
            continue
        if current not in fs:
            outside.add(current)
            continue
        seen.add(current)
        todo.extend(direct(fs[current]))
    return dict(functions=sorted(seen), external=sorted(outside))

def ssa(name, raw):
    assignments = re.findall(rb"^  (\w+):\w+ =",raw,re.M)
    parameters = [p.split(b":",1)[0]
        for row in re.findall(rb"^block \w+\(([^\n]*)\)$",raw,re.M)
        for p in row.split(b",") if p]
    need(len(assignments+parameters) == len(set(assignments+parameters)),
         "unique full-function SSA definitions: " + name)
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0
        for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$",raw,re.M)}
    for line in raw.splitlines():
        if line.startswith((b"  branch ",b"  jump ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)",line):
                need(m[1] in blocks and (len(m[2].split(b",")) if m[2] else 0) == blocks[m[1]],
                     "complete branch target and arity: " + name)

def compose(parent, common_parent, backward):
    specification_raw = read(HERE/"upstream.json")
    specification = json.loads(specification_raw)
    need(specification["schema"] == "heptatorch.typed-backward-combined.upstream.v1"
         and specification["parent_source_sha256"] == PARENT_SHA
         and specification["common_parent_source_sha256"] == COMMON_SHA
         and specification["backward_functions"] == 2012
         and len(specification["backward_source_sha256"]) == 64,
         "explicit fixed upstream source specification")
    parent, common_parent, backward = (Path(p).resolve(strict=True) for p in (parent,common_parent,backward))
    source2019 = read(parent,PARENT_SHA)
    source1988 = read(common_parent,COMMON_SHA)
    source2012 = read(backward,specification["backward_source_sha256"])
    p, c, b = (functions(raw) for raw in (source2019,source1988,source2012))
    need((len(p),len(c),len(b)) == (2019,1988,2012), "three exact entire source populations")
    need(set(c) <= set(p) and set(c) <= set(b), "complete common ancestry in both images")
    added2019, added220 = set(p)-set(c), set(b)-set(c)
    need(len(added2019) == 31 and added220 == EXPECTED_ADDED and not added2019.intersection(added220),
         "exact disjoint31 combined-view and24 backward additions")
    need({n for n in c if p[n] != c[n]} == {"command"}, "all1987 common nondispatch bodies identical")
    need({n for n in c if b[n] != c[n]} == set(SHARED), "all and only7 original backward shared changes")
    need(not any(n.startswith("tb220_") for n in p), "no occupied backward private namespace")
    need(not any(re.search(rb'\{"value"\s*:\s*220\}',raw)
         for name,raw in p.items() if "command" in name), "unassigned220 in the entire retained routing image")
    need(external(p) == external(c) == external(b), "same complete external dependency set")

    derived = {}
    for name,mapping in CALLEE_EDITS.items():
        need(remap_calls(c[name],mapping) == b[name], "only the original declared shared callee edits: " + name)
        need(remap_calls(b[name],{v:k for k,v in mapping.items()}) == c[name],
             "complete shared callee inverse: " + name)
        derived[name] = dict(callee_mapping=mapping,full_inverse=True)
    for alias,original in ALIASES.items():
        need(rename(b[alias],alias,original) == c[original], "complete previous body alias: " + alias)

    parent_prefix = once(source1988,c["command"],p["command"])
    need(source2019.startswith(parent_prefix), "entire2019 prefix is the common source with only its command replaced")
    parent_tail = source2019[len(parent_prefix):]
    need(set(functions(parent_tail)) == added2019, "entire31-function2019 append region including all separators")
    backward_prefix = source1988
    for name in SHARED:
        backward_prefix = once(backward_prefix,c[name],b[name])
    need(source2012.startswith(backward_prefix), "entire2012 prefix is the common source with exactly7 replacements")
    backward_tail = source2012[len(backward_prefix):]
    need(set(functions(backward_tail)) == EXPECTED_ADDED, "entire original24-function backward append region")

    previous2019 = rename(p["command"],"command","tb220_previous_command")
    need(rename(previous2019,"tb220_previous_command","command") == p["command"],
         "complete retained2019 dispatcher inverse")
    imported_tail = once(backward_tail,b["tb220_previous_command"],previous2019)
    candidate_prefix = source2019
    for name in SHARED:
        candidate_prefix = once(candidate_prefix,p[name],b[name])
    need(candidate_prefix == backward_prefix + parent_tail, "two exact source-prefix normal forms agree")
    candidate = candidate_prefix + imported_tail
    after = functions(candidate)
    need(len(after) == 2043 and set(after) == set(p)|EXPECTED_ADDED, "complete2043 source population")
    need({n for n in p if p[n] != after[n]} == set(SHARED), "all2012 other2019 function bodies unchanged")
    need(all(after[n] == p[n] for n in added2019), "every retained212-216 addition remains byte-identical")
    need(all(after[n] == b[n] for n in EXPECTED_ADDED-{"tb220_previous_command"}),
         "all23 imported non-dispatch-alias function bodies are byte-identical")
    need(after["tb220_previous_command"] == previous2019 and after["command"] == b["command"],
         "unchanged220 outer dispatcher and exact full2019 fallback")

    inverse_parent = candidate[:-len(imported_tail)]
    for name in reversed(SHARED):
        inverse_parent = once(inverse_parent,b[name],p[name])
    need(inverse_parent == source2019, "complete byte-for-byte2019 source inverse")
    need(candidate[len(backward_prefix):len(backward_prefix)+len(parent_tail)] == parent_tail,
         "complete exact2019 append-region location")
    inverse_child = candidate[:len(backward_prefix)] + candidate[len(backward_prefix)+len(parent_tail):]
    inverse_child = once(inverse_child,previous2019,b["tb220_previous_command"])
    need(inverse_child == source2012, "complete byte-for-byte2012 backward source inverse")
    need(external(after) == external(c), "no new unresolved or external callees")
    for name in list(SHARED) + sorted(EXPECTED_ADDED):
        need(list(functions(after[name])) == [name], "one entire changed or imported function")
        ssa(name,after[name])

    shared_closures = {}
    for name in SHARED:
        before, following = closure(p,name), closure(after,name)
        shared_closures[name] = dict(before_direct=direct(p[name]),after_direct=direct(after[name]),
            before_transitive=before,after_transitive=following,
            changed_shared_reachable=sorted(set(following["functions"]) & set(SHARED)),
            imported_reachable=sorted(set(following["functions"]) & EXPECTED_ADDED),
            newly_reachable=sorted(set(following["functions"])-set(before["functions"])),
            original_shared_body=identity(p[name]),current_shared_body=identity(after[name]))
    retained_entry_roots = (
        "u1555_rankn_typed_view_vjp_tensor","tvjp213_tensor",
        "typed_vjp214_tensor","typed_vjp215_tensor","tvjp216_tensor",
    )
    retained_closures = {}
    for name in retained_entry_roots:
        need(name in p and p[name] == after[name], "whole retained VJP entry body: " + name)
        reachable = closure(after,name)
        retained_closures[name] = dict(whole_body_unchanged=True,
            changed_shared_reachable=sorted(set(reachable["functions"]) & set(SHARED)),
            imported_reachable=sorted(set(reachable["functions"]) & EXPECTED_ADDED),
            complete_transitive=reachable)
    backward_original = direct(b["tb220_backward"])
    need("u1555_rankn_typed_view_vjp_admit" in backward_original
         and "u1555_rankn_typed_view_vjp_tensor" in backward_original
         and direct(after["tb220_backward"]) == backward_original,
         "bounded automatic backward is not silently widened to216")

    records = {str(parent):identity(source2019),str(common_parent):identity(source1988),
               str(backward):identity(source2012),str(HERE/"compose.py"):identity(read(HERE/"compose.py")),
               str(HERE/"upstream.json"):identity(specification_raw)}
    for path,row in records.items():
        need(identity(read(path,row["sha256"])) == row, "complete source custody before and after composition")
    report = dict(schema="heptatorch.typed-backward-combined.source.v1",
        status="PASS_COMPLETE_2019_AND_2012_SOURCE_INVERSES",functions=2043,
        source_sha256=sha(candidate),source_bytes=len(candidate),
        parent_functions=2019,parent_source_sha256=PARENT_SHA,
        original_backward_functions=2012,original_backward_source_sha256=specification["backward_source_sha256"],
        common_parent_functions=1988,common_parent_source_sha256=COMMON_SHA,
        original_backward_source_commit=specification["backward_source_commit"],
        upstream_source_qualification=specification["source_qualification"],
        changed_parent_functions=list(SHARED),unchanged_parent_functions=2012,
        imported_functions=sorted(EXPECTED_ADDED),unchanged_imported_functions=23,
        imported_alias_difference="tb220_previous_command: whole2019 dispatcher, declaration renamed only",
        exact2019_append_region=identity(parent_tail),exact_original220_append_region=identity(backward_tail),
        imported220_append_region=identity(imported_tail),
        complete_parent_inverse=True,complete_original_backward_inverse=True,
        complete_retained_dispatcher_inverse=True,all_retained_VJP_non_dispatch_bodies_unchanged=True,
        all23_imported_nonalias_bodies_unchanged=True,no_new_external_dependencies=True,
        full_original_shared_callee_inverses=derived,
        shared_call_closures=shared_closures,retained_entry_call_closures=retained_closures,
        parent_function_identities={n:identity(raw) for n,raw in p.items()},
        current_changed_or_added_identities={n:identity(after[n]) for n in list(SHARED)+sorted(EXPECTED_ADDED)},
        upstream_admission_and_tensor_callees_unchanged=True,
        opcode=220,retained_opcodes=[212,213,214,215,216],
        automatic_backward_domain="one live op44 edge; finite independent seed; nonempty injective positive-stride view; strict contiguous leaf; retain_graph=True",
        automatic_backward_uses_combined216=False,
        upstream_runtime_acceptance_inherited=False,native_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,inputs=records)
    return candidate,report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent","common-parent","backward","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__,"assertions enabled")
    source,report=compose(args.parent,args.common_parent,args.backward)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","functions","source_sha256","source_bytes",
        "changed_parent_functions","unchanged_parent_functions","native_executed","runtime_qualified")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
