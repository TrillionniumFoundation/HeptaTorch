#!/usr/bin/env python3
"""Compose Saved AD-leaf60001 onto an exact source endpoint of fixed main7fbd.

Source authoring and validation only: no compiler, native process or Torch.
The independent old60001 application and the repository refs are untouched.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

MAIN = "7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88"
TREE = "ef7c5d747e588d13e80b3422447cea24c6e25b60"
ENDPOINTS = {
    "owned2269": (7087677, "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839", 2269),
    "weight_decay2275": (7102982, "f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0", 2275),
}
SAVED = (6749142, "7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25")
REGISTRY = (4999, "a648ed8ae7a0da131eb89b9a843938ceb8eae693bdb2803e6af4c245cf14e891")
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
PREFIX = "saved_adleaf60001_"
CHANGED = ("command", "saved_release", "so_audit_records", "optimizer_audit")
ADAPTED = ("saved_adleaf60001_previous_command", "saved_adleaf60001_previous_saved_release",
           "saved_adleaf60001_audit_hold", "saved_adleaf60001_audit_private",
           "saved_adleaf60001_borrowed_row")
PROTECTED = (
    "entry", "state_header", "ua_family", "ua_frame_family", "private_tensor",
    "tensor_row_release", "graph_collect", "graph_collect_since",
    "dtype_original_graph_node_release", "gradient_binding", "gradient_reference_retain",
    "gradient_reference_release", "gradient_shape_matches", "rankn_views_geometry_valid",
    "rankn_views_base_private", "rankn_views_metadata_valid", "rankn_previous_private_tensor",
    "optimizer_audit_record", "owned_optimizer_command", "optimizer_create", "optimizer_step",
    "optimizer_drop", "optimizer_zero", "tsgd229_command", "tb220_backward", "tb221_backward",
    "typed_autograd217_backward", "tad218_backward", "tosgd_config", "tosgd_defaults",
    "tosgd_word_valid", "tosgd_occurrence",
)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def pinned(raw, pair):
    return len(raw) == pair[0] and hashlib.sha256(raw).hexdigest() == pair[1]

def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link input: "+str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(a,k) == getattr(b,k) for k in fields) and len(raw) == a.st_size,
         "stable complete read: "+str(path))
    return raw

def functions(raw, aggregate=True):
    matches = list(FUNCTION.finditer(raw))
    out = {m[1].decode():m[0] for m in matches}
    need(len(out) == len(matches) == len(re.findall(rb"^fn ",raw,re.M)),
         "complete unique function census")
    cursor = len(HEADER) if aggregate else 0
    need(not aggregate or raw.startswith(HEADER), "exact aggregate header")
    for m in matches:
        need(m.start() == cursor, "no unparsed HIA bytes")
        cursor = m.end()
    need(cursor == len(raw), "no unparsed HIA suffix")
    return out

def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one exact complete edit")
    result = raw.replace(before,after,1)
    need(result.count(after) == 1 and result.replace(after,before,1) == raw,
         "complete literal inverse")
    return result

def rename(raw, before, after):
    return once(raw,("fn "+before+"(").encode(),("fn "+after+"(").encode())

def signature(raw):
    m = re.fullmatch(rb"fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(\w+\)",
                     raw.splitlines()[0])
    need(m is not None, "complete function declaration")
    p = tuple(x.split(b":")[1].decode() for x in m[1].split(b",") if x)
    r = tuple(x.decode() for x in m[2].split(b",") if x)
    e = tuple(x.decode() for x in m[3].split(b",") if x)
    need(len(p) <= 16 and len(r) <= 3, "original parameter/result limits")
    return dict(parameters=p, results=r, effects=e)

def structure(name, raw):
    assigned = re.findall(rb"^  (\w+):\w+ =",raw,re.M)
    found = list(re.finditer(rb"^block (\w+)\(([^\n]*)\)$",raw,re.M))
    blocks = {m[1]:tuple(x.split(b":") for x in m[2].split(b",") if x) for m in found}
    need(len(blocks) == len(found) and blocks, "unique complete blocks: "+name)
    defined = assigned+[p[0] for row in blocks.values() for p in row]
    need(len(defined) == len(set(defined)), "unique SSA definitions: "+name)
    need(max(map(len,blocks.values())) <= 16, "original block limit: "+name)
    for line in raw.splitlines():
        if line.startswith((b"  jump ",b"  branch ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)",line):
                args = [x for x in m[2].split(b",") if x]
                need(m[1] in blocks and len(args) == len(blocks[m[1]]),
                     "complete branch target arity: "+name)
    return dict(blocks=len(blocks), instructions=len(assigned),
                max_block_parameters=max(map(len,blocks.values())))

def external(fs):
    return sorted({m[1].decode() for b in fs.values() for m in CALL.finditer(b)}-set(fs))

def closure(fs, roots):
    pending, seen, missing, edges = list(roots), set(), set(), {}
    while pending:
        n = pending.pop()
        if n in seen or n in missing:
            continue
        if n not in fs:
            missing.add(n)
            continue
        seen.add(n)
        targets = [m[1].decode() for m in CALL.finditer(fs[n])]
        edges[n] = targets
        pending.extend(targets)
    return dict(roots=list(roots), functions=len(seen), external=sorted(missing),
                bodies={n:identity(fs[n]) for n in sorted(seen)},
                complete_call_multiplicity={n:edges[n] for n in sorted(edges)})

def original_owner_audit(raw):
    after = (
        b"block b27(sv220_as:mutbuf,sv220_ak:u64,sv220_ai:u64,sv220_ar:u64)\n"
        b'  sv220_borrowed:u64 = call(sv220_as,sv220_ak,sv220_ar) {"function":"saved_adleaf60001_borrowed_row"}\n'
        b'  sv220_one:u64 = const() {"value":1}\n'
        b"  sv220_skip:bool = compare.eq(sv220_borrowed,sv220_one)\n"
        b"  branch sv220_skip b31(sv220_as,sv220_ak,sv220_ai,sv220_ar) sv220_owned(sv220_as,sv220_ak,sv220_ai,sv220_ar)\n"
        b"block sv220_owned(v207:mutbuf,v208:u64,v209:u64,v210:u64)\n")
    raw = once(raw,after,b"block b27(v207:mutbuf,v208:u64,v209:u64,v210:u64)\n")
    return once(raw,b'  v389:u64 = call(v369,v387,v388) {"function":"saved_adleaf60001_audit_hold"}\n',
                b'  v389:u64 = call(v369,v387,v388) {"function":"private_hold"}\n')

def original_optimizer_audit(raw):
    after = (
        b"block b31(v241:mutbuf,v246:u64)\n"
        b'  sv220_zero:u64 = const() {"value":0}\n'
        b"  sv220_clean:bool = compare.eq(v246,sv220_zero)\n"
        b"  branch sv220_clean sv220_private(v241) sv220_finish(v241,v246)\n"
        b"block sv220_private(sv220_s:mutbuf)\n"
        b'  sv220_error:u64 = call(sv220_s) {"function":"saved_adleaf60001_audit_private"}\n'
        b"  jump sv220_finish(sv220_s,sv220_error)\n"
        b"block sv220_finish(sv220_fs:mutbuf,sv220_fe:u64)\n"
        b'  v408:u64 = const() {"value":1}\n'
        b"  jump b45(sv220_fs,v408,sv220_fe)\n")
    before = (b"block b31(v241:mutbuf,v246:u64)\n"
              b'  v408:u64 = const() {"value":1}\n'
              b"  jump b45(v241,v408,v246)\n")
    return once(raw,after,before)

def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def compose(main_raw, saved_raw, registry_raw, endpoint):
    expected = ENDPOINTS[endpoint]
    need(pinned(main_raw,expected) and pinned(saved_raw,SAVED)
         and pinned(registry_raw,REGISTRY), "all three complete fixed input identities")
    before, old = functions(main_raw), functions(saved_raw)
    need(len(before) == expected[2] and len(old) == 2136, "complete source populations")
    need(not any(n.startswith(PREFIX) for n in before), "disjoint Saved namespace")
    need(b'{"value":60001}' not in main_raw and b"3544385916372079688" not in main_raw,
         "opcode and Hold magic absent in whole main aggregate")
    added = {n:b for n,b in old.items() if n.startswith(PREFIX)}
    need(len(added) == 21 and not set(added)&set(before), "twenty-one disjoint added functions")
    old_added, adaptations = dict(added), []

    def adapt(name, body, reason, delegate=None):
        original = added[name]
        need(original != body, "nonempty compatibility change")
        added[name] = body
        adaptations.append(dict(name=name, before=identity(original), after=identity(body),
                                before_text=original.decode(), after_text=body.decode(),
                                reason=reason, fixed_main_delegate=delegate))

    for alias, original in (
        ("saved_adleaf60001_previous_command","command"),
        ("saved_adleaf60001_previous_saved_release","saved_release")):
        body = rename(before[original],original,alias)
        need(rename(body,alias,original) == before[original], "whole fixed-main delegate")
        adapt(alias,body,"Delegate to the entire current-main body; do not import old Saved219/220 routes.",
              dict(name=original,identity=identity(before[original]),text=before[original].decode()))
    n = "saved_adleaf60001_audit_hold"
    adapt(n,once(added[n],b'{"function":"typed_saved220_audit_hold"}',b'{"function":"private_hold"}'),
          "Preserve main original 128-byte Hold checks, followed by the exact new 192-byte Saved60001 validation.")
    n = "saved_adleaf60001_audit_private"
    prefix = (
        b'  ad60001_old_error:u64 = call(s) {"function":"typed_saved220_audit_private"}\n'
        b'  ad60001_zero:u64 = const() {"value":0}\n'
        b"  ad60001_old_ok:bool = compare.eq(ad60001_old_error,ad60001_zero)\n"
        b"  branch ad60001_old_ok ad60001_scan(s) bad()\n")
    adapt(n,once(added[n],prefix,b"  jump ad60001_scan(s)\n"),
          "Add only the Saved60001 private-reference census after the unchanged main optimizer audit.")
    n = "saved_adleaf60001_borrowed_row"
    prefix = (
        b'  ad60001_old:u64 = call(s,kind,row) {"function":"typed_saved220_borrowed_row"}\n'
        b'  ad60001_one:u64 = const() {"value":1}\n'
        b"  ad60001_old_ok:bool = compare.eq(ad60001_old,ad60001_one)\n"
        b"  branch ad60001_old_ok ad60001_old_done() ad60001_new(s,kind,row)\n"
        b"block ad60001_old_done()\n"
        b'  ad60001_success:u64 = const() {"value":1}\n'
        b"  ret(ad60001_success)\n")
    adapt(n,once(added[n],prefix,b"  jump ad60001_new(s,kind,row)\n"),
          "Only validated kind-5 Saved60001 rows borrow Tensor-owned Storage/Version; all old rows follow the original audit.")
    need(tuple(r["name"] for r in adaptations) == ADAPTED, "exact five compatibility adaptations")
    need(all(added[n] == old_added[n] for n in added if n not in ADAPTED),
         "sixteen complete original Saved functions unchanged")
    replaced = {n:old[n] for n in CHANGED}
    need(original_owner_audit(replaced["so_audit_records"]) == before["so_audit_records"],
         "two declared owner-audit edits are the whole difference from current main")
    need(original_optimizer_audit(replaced["optimizer_audit"]) == before["optimizer_audit"],
         "whole main optimizer audit retained, including kind-3 dispatch")
    for n in CHANGED:
        need(signature(before[n]) == signature(replaced[n]),
             "same parameter types/order/results/effects: "+n)

    candidate, main_inverse = main_raw, []
    for n, body in replaced.items():
        candidate = once(candidate,before[n],body)
        main_inverse.append(dict(name=n,before=identity(before[n]),after=identity(body),
                                 before_text=before[n].decode(),after_text=body.decode(),
                                 signature=signature(body)))
    tail = b"".join(added.values())
    candidate += tail
    after = functions(candidate)
    need(len(after) == expected[2]+21 and set(after) == set(before)|set(added),
         "complete successor census")
    need({n for n in before if before[n] != after[n]} == set(CHANGED),
         "only four current-main functions replaced")
    need(all(before[n] == after[n] for n in PROTECTED),
         "all protected main AD/optimizer/geometry/GC/family bodies unchanged")
    need(external(after) == external(before), "no new external HIA imports")
    need(b"typed_saved219_" not in candidate and b"typed_saved220_" not in candidate,
         "no old colliding Saved219/220 implementation imported")
    structural = {n:structure(n,after[n]) for n in list(CHANGED)+list(added)}
    inverse = candidate[:-len(tail)]
    for row in reversed(main_inverse):
        inverse = once(inverse,row["after_text"].encode(),row["before_text"].encode())
    need(inverse == main_raw, "entire fixed-main aggregate inverse")
    restored = dict(added)
    for row in adaptations:
        need(restored[row["name"]] == row["after_text"].encode(), "whole adapted endpoint")
        restored[row["name"]] = row["before_text"].encode()
    need(restored == old_added, "all twenty-one original Saved functions recovered")

    registry = json.loads(registry_raw)
    need(registry["scope"] == [225,226,227,228,229]
         and registry["unlisted_opcodes_allocated"] is False, "fixed main allocation scope")
    need(all(r["opcode"] != 60001 for r in registry["extensions"]), "unallocated new wire")
    new_registry = json.loads(registry_raw)
    new_registry["audited_main"] = MAIN
    new_registry["scope"].append(60001)
    new_registry["extensions"].append(dict(
        opcode=60001,wire_version=1,handler="saved_adleaf60001_command",
        operation="SavedVariable saved_original=True; bounded F32 leaf requires_grad",
        owner="typed_saved_adleaf60001_main7fbd_v1",status="source-candidate-not-runtime-qualified",
        router=dict(path="tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/changes.hepta",
                    function="command",body={k:identity(after["command"])[k] for k in ("bytes","sha256")}),
        response=dict(path="tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/kernels.hepta",
                      function="saved_adleaf60001_emit_response",
                      body={k:identity(after["saved_adleaf60001_emit_response"])[k] for k in ("bytes","sha256")}),
        hold=dict(bytes=192,magic_u64="3544385916372079688",namespace=PREFIX),
        scope=dict(dtype_id=0,rank_min=0,rank_max=4,count_max=262144,leaf=True,
                   requires_grad=True,saved_original=True,views=False,cuda=False,hooks=False,higher_order=False)))
    need(new_registry["extensions"][:-1] == registry["extensions"]
         and new_registry["retired_conflicting_claims"] == registry["retired_conflicting_claims"],
         "all current registered and retired claims retained exactly")
    registry_out = encoded(new_registry)
    proof = dict(schema="heptatorch.saved60001.main7fbd.whole-inverse.v1",
        fixed_main=MAIN,endpoint=endpoint,parent=identity(main_raw),
        independent_saved_parent=identity(saved_raw),candidate=identity(candidate),
        complete_parent_inverse=True,replacements=main_inverse,
        appended_functions={n:dict(**identity(b),text=b.decode()) for n,b in added.items()},
        saved_compatibility_inverses=adaptations,all_original21_recovered=True,
        registry=dict(before=identity(registry_raw),before_text=registry_raw.decode(),
                      after=identity(registry_out),after_text=registry_out.decode()))
    report = dict(schema="heptatorch.saved60001.main7fbd.source.v1",
        status="PASS_COMPLETE_SOURCE_COMPOSITION",fixed_main=MAIN,fixed_tree=TREE,endpoint=endpoint,
        parent=identity(main_raw),source=identity(candidate),independent_saved_parent=identity(saved_raw),
        parent_functions=len(before),functions=len(after),replaced=list(CHANGED),added=list(added),
        preserved_parent_functions=len(before)-4,changed_saved_functions=list(ADAPTED),
        byte_identical_saved_functions=sorted(set(added)-set(ADAPTED)),
        complete_main_inverse=True,complete_original_saved21_inverse=True,
        whole_parent_function_pins={n:identity(b) for n,b in before.items()},
        protected_functions={n:identity(after[n]) for n in PROTECTED},
        structure=structural,inherited_external=external(before),
        saved_command_closure=closure(after,["saved_adleaf60001_command"]),
        saved_lifetime_audit_closure=closure(after,["saved_adleaf60001_release",
            "saved_adleaf60001_audit_private","saved_adleaf60001_audit_hold","saved_adleaf60001_borrowed_row"]),
        declared_opcode=60001,previous_main_220_221_family_gate_byte_identical=True,
        candidate_family_selection="60001 is neutral; existing main family selection and refusal rules are unchanged",
        storage_scope="F32 rank<=4 nonview leaf; Saved retains node312+208, audit reconstructs336; retained Tensor row owns Storage/Version",
        new_native_image_bytes=None,new_native_sha256=None,compilation=None,native=None,official_reference=None,
        qualification_transferred=False,old_independent8MiB_unchanged=True,
        future_build_limits=dict(function_parameters=16,block_parameters=16,function_results=3,
            image_bytes=16777216,image_source="fixed-main image16 tool; no ELF or build result inherited"))
    return dict(aggregate=candidate,kernels=tail,changes=b"".join(replaced.values()),
                inverse=encoded(proof),report=encoded(report),registry=registry_out)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated Python source-only mode")
    p=argparse.ArgumentParser()
    p.add_argument("--main",required=True,type=Path)
    p.add_argument("--saved",required=True,type=Path)
    p.add_argument("--registry",required=True,type=Path)
    p.add_argument("--endpoint",required=True,choices=sorted(ENDPOINTS))
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    need(not a.output.exists(),"fresh output")
    a.output.parent.resolve(strict=True)
    paths=[Path(__file__),a.main,a.saved,a.registry]
    inputs={str(x.resolve()):read(x) for x in paths}
    result=compose(inputs[str(a.main.resolve())],inputs[str(a.saved.resolve())],
                   inputs[str(a.registry.resolve())],a.endpoint)
    names=dict(aggregate="aggregate.hepta",kernels="kernels.hepta",changes="changes.hepta",
               inverse="whole-inverse.json",report="source-report.json",registry="registry.json")
    a.output.mkdir()
    for key,name in names.items():
        with (a.output/name).open("xb") as stream:
            stream.write(result[key])
        need(read(a.output/name) == result[key],"whole output readback")
    for name,raw in inputs.items():
        need(read(name) == raw,"input unchanged after complete generation")
    run=dict(schema="heptatorch.saved60001.main7fbd.source-run.v1",status="PASS_SOURCE_ONLY",
             inputs={n:identity(b) for n,b in inputs.items()},
             outputs={names[k]:identity(v) for k,v in result.items()},argv=sys.argv,
             executable=sys.executable,compiler_executed=False,native_executed=False)
    with (a.output/"process-report.json").open("xb") as stream:
        stream.write(encoded(run))
    print(json.dumps(dict(status=run["status"],endpoint=a.endpoint,
                          source=identity(result["aggregate"]),functions=ENDPOINTS[a.endpoint][2]+21),
                     sort_keys=True))

if __name__=="__main__":
    main()
