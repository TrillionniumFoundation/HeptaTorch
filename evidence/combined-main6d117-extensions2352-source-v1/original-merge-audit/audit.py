#!/usr/bin/env python3
"""Read-only fixed-main whole-source, ABI, routes and Owner compatibility audit.
No aggregate integration, native tools, HIA execution, Torch or Git writes.
"""
import argparse, hashlib, json, re, stat
from pathlib import Path
from collections import Counter
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
SIG=re.compile(rb"^fn (\w+)\(([^()\n]*)\) -> \(([^()\n]*)\) effects\(([^()\n]*)\) entry\((\w+)\)\n")
BLOCK=re.compile(rb"^block (\w+)\(([^()\n]*)\)\n([\s\S]*?)(?=^block |^end\n)",re.M)
CALL=re.compile(rb'"function"\s*:\s*"(\w+)"')
PINS={
"base2275":("inputs/weight_decay2275.hepta",7102982,"f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0","a4cfb18bab6c58d3250a0430c484d7ee43feca59",2275),
"main2313":("generated/main2313/aggregate.hepta",7203447,"42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450","49030de85dd3831220a6e6bb1dd408f78176fc95",2313),
"own2303":("inputs/own2303.hepta",7187397,"20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f","bff511af98a3dbd7c86da4f2ef6aa1ac4bb878f8",2303),
"select60003v1":("inputs/select60003-v1.hepta",7218616,"680604a0e47279930ca48deeea0145b3e2eebc05460ed803f20756bfba017753","21f88cba44573a461d5cc1d8122df95d535d71ae",2314),
"select60003v2":("inputs/select60003-v2.hepta",7221013,"2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a","38a7e59f7a75c5156671cbfaf83975263ad55078",2314)}
MAIN_CHANGED={"command","tsgd229_update","tosgd_wd_gradient","tosgd_command","tosgd_state_inventory","tosgd_drop","tosgd_audit_entry","tosgd_publish"}
EXT_CHANGED={"command","optimizer_audit","saved_release","so_audit_records"}
OWNER_NAMES="""optimizer_audit optimizer_audit_record tosgd_audit_record tosgd_audit_entry tosgd_audit_reference tosgd_drop tosgd_private_tensor tosgd_private_tensor_retain tosgd_private_tensor_release tosgd_typed_node tosgd_parameter_valid tosgd_momentum_valid tosgd_try_release_optional tosgd_try_catch_group tosgd_try_dispose_plan tosgd_publish tosgd_state_inventory saved_release so_audit_records gradient_audit graph_audit graph_collect gradient_binding gradient_unbind so_audit so_tensor_live so_saved_live so_version_release so_storage_release so_version_retain so_storage_retain private_tensor private_tensor_retain private_tensor_release rankn_views_admit rankn_views_base_private rankn_previous_private_tensor ua_family rankn_expand225_previous_command ua2019_command ua2071_command ua2077_command owned_optimizer_command""".split()
SAVED_NAMES=["saved_adleaf60001_"+x for x in """root admit private private_retain private_release gradient_state hold snapshot checked create unpack release publish collect_release audit_private audit_hold borrowed_row""".split()]
def need(ok,why):
    if not ok:raise AssertionError(why)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary single-link input "+str(path))
    raw=path.read_bytes();b=path.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,f)==getattr(b,f) for f in fields) and len(raw)==a.st_size,"stable whole input "+str(path))
    return raw
def split(raw):
    rows=list(FN.finditer(raw));out={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(out)==len(re.findall(rb"^fn ",raw,re.M)),"unique complete names")
    need(HEADER+b"".join(out.values())==raw,"complete source extent")
    return out
def declaration(body):
    m=SIG.match(body);need(m is not None,"complete declaration")
    params=[tuple(x.decode().split(":")) for x in m[2].split(b",") if x]
    need(all(len(x)==2 for x in params),"all parameters typed")
    return dict(line=m[0].decode(),name=m[1].decode(),parameter_names=[x[0] for x in params],parameter_types=[x[1] for x in params],returns=[x.decode() for x in m[3].split(b",") if x],effects=[x.decode() for x in m[4].split(b",") if x],entry=m[5].decode())
def abi(body):
    d=declaration(body);return {k:d[k] for k in ("parameter_types","returns","effects")}
def structure(body):
    rows=list(BLOCK.finditer(body));blocks={m[1].decode():len(m[2].split(b",")) if m[2] else 0 for m in rows}
    need(len(rows)==len(blocks),"unique blocks");edges=0
    for line in body.splitlines():
        if line.startswith((b"  branch ",b"  jump ")):
            ts=list(re.finditer(rb"(\w+)\(([^()]*)\)",line))
            need(len(ts)==(2 if line.startswith(b"  branch ") else 1),"complete branch/jump")
            for m in ts:
                need(m[1].decode() in blocks and blocks[m[1].decode()]==(len(m[2].split(b",")) if m[2] else 0),"branch target arity");edges+=1
    d=declaration(body);maximum=max(blocks.values(),default=0)
    need(maximum<=16 and len(d["parameter_types"])<=16 and len(d["returns"])<=3,"original backend bounds")
    return dict(blocks=len(blocks),edges=edges,max_block_parameters=maximum,function_parameters=len(d["parameter_types"]),results=len(d["returns"]),instruction_lines=sum(x.startswith(b"  ") for x in body.splitlines()))
def calls(body):return [m[1].decode() for m in CALL.finditer(body)]
def external(fs):return sorted({n for b in fs.values() for n in calls(b)}-set(fs))
def closure(fs,root):
    todo=[root];seen=set();ext=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        if n not in fs:ext.add(n);continue
        seen.add(n);todo.extend(calls(fs[n]))
    return sorted(seen),sorted(ext)
def wrapper(body):
    """Only classify exact three-block opcode wrappers, all six args forwarded.
    Other bodies remain explicit opaque complete inputs; no partial regex credit.
    """
    d=declaration(body)
    if abi(body)!=dict(parameter_types=["readbuf","mutbuf","mutbuf","u64","u64","u64"],returns=["u64"],effects=["read","write","trap"]):return None
    blocks={m[1].decode():(m[2].decode(),m[3].decode().splitlines()) for m in BLOCK.finditer(body)}
    if len(blocks)!=3 or d["entry"] not in blocks:return None
    ps,lines=blocks[d["entry"]];ns=[p.split(":")[0] for p in ps.split(",")]
    if ns!=d["parameter_names"] or len(lines)!=4:return None
    rd=re.fullmatch(r'  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"getr"\}',lines[0])
    co=re.fullmatch(r'  (\w+):u64 = const\(\) \{"value":([0-9]+)\}',lines[1])
    eq=re.fullmatch(r'  (\w+):bool = compare.eq\((\w+),(\w+)\)',lines[2])
    br=re.fullmatch(r'  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)',lines[3])
    if not all((rd,co,eq,br)):return None
    if [rd[2],rd[3]]!=[ns[0],ns[3]] or {eq[2],eq[3]}!={rd[1],co[1]}:return None
    if br[1]!=eq[1] or br[3].split(",")!=ns or br[5].split(",")!=ns:return None
    targets=[]
    for label in (br[2],br[4]):
        if label not in blocks:return None
        ps,ins=blocks[label];parts=[p.split(":") for p in ps.split(",")]
        if [p[1] for p in parts]!=d["parameter_types"] or len(ins)!=2:return None
        ca=re.fullmatch(r'  (\w+):u64 = call\(([^()]*)\) \{"function":"(\w+)"\}',ins[0]);rt=re.fullmatch(r'  ret\((\w+)\)',ins[1])
        if not ca or not rt or ca[1]!=rt[1] or ca[2].split(",")!=[p[0] for p in parts]:return None
        targets.append(ca[3])
    return dict(opcode=int(co[2]),handler=targets[0],fallback=targets[1],whole_body_recognized=True,all_six_arguments_forwarded_in_order=True)
def spine(fs,ws):
    n="command";seen=set();rows=[]
    while n in ws:
        need(n not in seen,"acyclic fallback");seen.add(n)
        rows.append(dict(function=n,body=pin(fs[n]),**ws[n]));n=ws[n]["fallback"]
    return dict(verified_outer_spine=rows,state_or_legacy_dispatch=n,state_or_legacy_body=pin(fs[n]),remaining_dispatch_not_numerically_interpreted=True)
def dump(out,name,obj):
    raw=(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode();(out/name).write_bytes(raw);return pin(raw)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--root",required=True);ap.add_argument("--output",required=True);args=ap.parse_args()
    root=Path(args.root).resolve(strict=True);out=Path(args.output)
    need(out.is_absolute() and not out.exists(),"fresh absolute audit output")
    out.parent.resolve(strict=True);out.mkdir(mode=0o700)
    raw={};fs={};inputs={};functions={}
    for role,(rel,size,sha,git,count) in PINS.items():
        value=read(root/rel);p=pin(value)
        need(p==dict(bytes=size,sha256=sha,git=git),role+" exact complete aggregate")
        raw[role]=value;fs[role]=split(value);need(len(fs[role])==count,role+" function count")
        inputs[role]=dict(relative_path=rel,**p)
        functions[role]={name:dict(body=pin(body),declaration=declaration(body),structure=structure(body),call_multiplicity=dict(sorted(Counter(calls(body)).items()))) for name,body in fs[role].items()}
    base=fs["base2275"];mainfs=fs["main2313"];own=fs["own2303"];v1=fs["select60003v1"];v2=fs["select60003v2"]
    deltas={}
    for role in ("main2313","own2303","select60003v1","select60003v2"):
        f=fs[role];removed=sorted(set(base)-set(f));added=sorted(set(f)-set(base))
        changed=sorted(n for n in base if n in f and base[n]!=f[n]);unchanged=sorted(n for n in base if n in f and base[n]==f[n])
        need(not removed,role+" no parent removals")
        need(set(changed)==(MAIN_CHANGED if role=="main2313" else EXT_CHANGED),role+" exact changed parent set")
        need(len(added)==dict(main2313=38,own2303=28,select60003v1=39,select60003v2=39)[role],role+" exact additions")
        deltas[role]=dict(removed=removed,added=added,changed=changed,unchanged=unchanged)
    need(set(deltas["main2313"]["added"]).isdisjoint(deltas["select60003v2"]["added"]),"disjoint addition namespaces")
    need(MAIN_CHANGED&EXT_CHANGED=={"command"},"only shared modified parent is command")
    need(set(v1)==set(v2),"v2 preserves entire function-name set")
    v2_changed=sorted(n for n in v1 if v1[n]!=v2[n])
    need(v2_changed==["rankn_select_backward60003_command"],"v2 only original command admission change")
    need(len(v1[v2_changed[0]])==4044 and len(v2[v2_changed[0]])==6441,"v2 exact before/after extent")
    external_rows={role:external(f) for role,f in fs.items()}
    need(all(x==external_rows["base2275"] for x in external_rows.values()),"all original external sets unchanged")
    shared_abi={}
    for name in sorted(base):
        row={}
        for role,f in fs.items():
            need(abi(f[name])==abi(base[name]),"shared function ABI "+role+"/"+name)
            row[role]=dict(declaration=declaration(f[name]),body=pin(f[name]))
        shared_abi[name]=row
    wrappers={role:{n:w for n,b in f.items() if (w:=wrapper(b)) is not None} for role,f in fs.items()}
    spines={role:spine(fs[role],wrappers[role]) for role in fs}
    expected_spines={"base2275":[229,227,226,225],"main2313":[60012,60010,229,227,226,225],"own2303":[60002,60001,229,227,226,225],"select60003v1":[60003,60002,60001,229,227,226,225],"select60003v2":[60003,60002,60001,229,227,226,225]}
    for role,expected in expected_spines.items():
        need([r["opcode"] for r in spines[role]["verified_outer_spine"]]==expected,role+" exact outer route spine")
        need(spines[role]["state_or_legacy_dispatch"]=="rankn_expand225_previous_command",role+" same complete state dispatcher")
    # Construct only a function-map proof. No aggregate, composer, partition or executable is emitted.
    add=set(v2)-set(base);fallback="saved_adleaf60001_previous_command"
    need(fallback in add,"Saved wrapper belongs to added namespace")
    old_renamed=base["command"].replace(b"fn command(",b"fn "+fallback.encode()+b"(",1)
    need(v2[fallback]==old_renamed,"old Saved fallback is the whole fixed-parent dispatcher with one header rename")
    rebased=mainfs["command"].replace(b"fn command(",b"fn "+fallback.encode()+b"(",1)
    need(rebased.replace(b"fn "+fallback.encode()+b"(",b"fn command(",1)==mainfs["command"],"rebase whole inverse")
    proposed=dict(mainfs)
    for name in EXT_CHANGED:proposed[name]=v2[name]
    for name in add:proposed[name]=rebased if name==fallback else v2[name]
    need(len(proposed)==2352,"map-only proposed function count")
    need(sum(proposed[n]==mainfs[n] for n in mainfs)==2309,"all remaining main bodies exact")
    need(all(proposed[n]==v2[n] for n in add if n!=fallback),"38 new complete bodies copied exact")
    need(all(proposed[n]==mainfs[n] for n in MAIN_CHANGED-{"command"}),"all seven main non-command changes retained")
    need(external(proposed)==external_rows["main2313"],"proposal external set unchanged")
    for n in mainfs:need(abi(proposed[n])==abi(mainfs[n]),"proposal preserves main ABI "+n)
    pwrappers={n:w for n,b in proposed.items() if (w:=wrapper(b)) is not None};pspine=spine(proposed,pwrappers)
    need([r["opcode"] for r in pspine["verified_outer_spine"]]==[60003,60002,60001,60012,60010,229,227,226,225],"proposal retains all exact outer commands")
    need(pspine["state_or_legacy_dispatch"]=="rankn_expand225_previous_command","proposal unchanged state dispatch")
    closure_rows={}
    for name,count in (("saved_adleaf60001_command",198),("rankn_narrow_copy_command",216),("rankn_select_backward60003_command",219)):
        defined,ext=closure(v2,name);need(len(defined)==count and not ext,name+" original operation closure")
        changes=sorted(set(defined)&(MAIN_CHANGED-{"command"}));need(not changes,name+" independent of changed main operation helpers")
        common=sorted(set(defined)&set(mainfs))
        changed_shared=sorted(n for n in common if mainfs[n]!=v2[n])
        need(changed_shared==["saved_release"],name+" exact transplanted shared release helper")
        unchanged_shared=sorted(set(common)-set(changed_shared))
        need(all(mainfs[n]==v2[n] for n in unchanged_shared),name+" other shared direct operation helpers are whole-body identical")
        pdefined,pext=closure(proposed,name)
        need(pdefined==defined and pext==ext and all(proposed[n]==v2[n] for n in defined),name+" proposal operation closure byte exact")
        closure_rows[name]=dict(defined=defined,external=ext,shared_with_main=common,unchanged_shared_dependencies=unchanged_shared,transplanted_shared_dependencies=changed_shared,main_changed_dependencies=changes,whole_body_pins={n:pin(v2[n]) for n in defined})
    conflict_names=sorted(MAIN_CHANGED|EXT_CHANGED)
    conflicts={n:{role:dict(body=pin(fs[role][n]),declaration=declaration(fs[role][n]),text=fs[role][n].decode()) for role in ("base2275","main2313","own2303","select60003v2")} for n in conflict_names}
    conflicts[fallback]={"old_extension":dict(body=pin(v2[fallback]),text=v2[fallback].decode()),"proposed_whole_rebased_body":dict(body=pin(rebased),text=rebased.decode()),"exact_new_parent_dispatch":dict(body=pin(mainfs["command"]),text=mainfs["command"].decode())}

    owner_names=sorted(set(OWNER_NAMES+SAVED_NAMES+[n for n in v2 if n.startswith("saved_adleaf60001_")]+list(MAIN_CHANGED)))
    need(all(n in mainfs or n in v2 for n in owner_names),"all named Owner proof functions exist")
    owner_bodies={n:{role:dict(body=pin(fs[role][n]),declaration=declaration(fs[role][n]),calls=calls(fs[role][n]),text=fs[role][n].decode()) for role in ("base2275","main2313","select60003v2") if n in fs[role]} for n in owner_names}
    for n in EXT_CHANGED-{"command"}:
        need(mainfs[n]==base[n],"transplanted extension audit/release body has an unchanged main parent: "+n)
    for n in ("tosgd_typed_node","tosgd_private_tensor","tosgd_private_tensor_retain","tosgd_private_tensor_release","tosgd_audit_reference","optimizer_audit_record","tosgd_audit_record","gradient_audit","graph_audit","graph_collect","so_saved_live","so_tensor_live","so_version_release","so_storage_release","so_version_retain","so_storage_retain","rankn_views_admit","rankn_views_base_private","private_tensor","private_tensor_retain","private_tensor_release","rankn_previous_private_tensor","ua_family","rankn_expand225_previous_command","ua2019_command","ua2071_command","ua2077_command","owned_optimizer_command"):
        need(n in base and base[n]==mainfs[n]==v2[n],n+" exact shared layout/lifecycle helper")
    global_defined,global_ext=closure(proposed,"optimizer_audit")
    need("saved_adleaf60001_audit_private" in global_defined and "tosgd_audit_entry" in global_defined,"global audit reaches both Saved and current captured optimizer accounting")
    need(proposed["tosgd_audit_entry"]==mainfs["tosgd_audit_entry"],"global audit uses the current-main empty-key implementation")
    need(proposed["saved_adleaf60001_audit_private"]==v2["saved_adleaf60001_audit_private"],"global audit preserves exact Saved hold accounting")
    need("saved_adleaf60001_previous_saved_release" in proposed,"complete legacy Saved release fallback retained")
    need(proposed["saved_adleaf60001_previous_saved_release"]==base["saved_release"].replace(b"fn saved_release(",b"fn saved_adleaf60001_previous_saved_release(",1),"Saved release delegation whole inverse")
    graph_edges={n:dict(sorted(Counter(calls(proposed[n])).items())) for n in global_defined}
    owner_review={
        "scope":"Full-source static review plus exact function-map/call-edge verification; not execution of this combined state.",
        "descriptor_offsets":{"total_reference_count":208,"private_reference_count":312,"owner_audit_scratch":336,"gradient_state":[360,384,392],"dtype":576,"requires_grad":32},
        "source_domain_reasoning":[
            {"functions":["saved_adleaf60001_root","saved_adleaf60001_admit"],"finding":"Saved60001 root validates rank <= 4, F32 dtype 0, numel <= 262144, root metadata and 312 <= 208 <= UINT32_MAX. Admission separately requires requires_grad == 1."},
            {"functions":["tosgd_typed_node","tosgd_private_tensor","tosgd_parameter_valid","tosgd_momentum_valid"],"finding":"The captured typed optimizer path requires rank > 4 and <= 64, dtype 5 or 6, and numel <= 262144. Therefore its valid retained parameter/momentum nodes and Saved60001 root nodes are disjoint; this is not proof that arbitrary mixed Owner lifetimes have run."},
            {"functions":["saved_adleaf60001_private_retain","saved_adleaf60001_private_release","saved_adleaf60001_audit_private"],"finding":"Saved retention updates 312 and 208 together with exact bounded guards. Each validated live Saved private hold contributes to scratch 336; original Storage/Version ownership is retained by the Tensor node."},
            {"functions":["optimizer_audit","optimizer_audit_record","tosgd_audit_record","tosgd_audit_entry","tosgd_audit_reference"],"finding":"The extension replaces a main-unchanged optimizer_audit body. Its existing optimizer-record walk resolves the current main tosgd_audit_entry, then the inserted Saved audit accounts Saved holds before the original per-node scratch/private equality and scratch reset."},
            {"functions":["tosgd_audit_entry","tosgd_drop","tosgd_try_release_optional","tosgd_publish"],"finding":"Current main's canonical empty captured-state key uses node=0/incarnation=0 without treating it as a live Tensor. Parameter-reference accounting remains, optional momentum release accepts only the zero/zero sentinel, and publish returns 0 for node 0. These complete current-main bodies are retained."},
            {"functions":["so_audit_records","saved_release","saved_adleaf60001_audit_hold","saved_adleaf60001_borrowed_row","saved_adleaf60001_previous_saved_release"],"finding":"Saved-specific borrowed Tensor/Saved rows and dynamic hold auditing remain exact extension bodies; all other Saved release cases delegate to the complete original main-equal Saved release implementation."},
            {"functions":["rankn_views_admit","tosgd_typed_node"],"finding":"Saved private counts on a valid F32 AD leaf do not satisfy the Half/BF16 rank>4 typed-owned bypass. Narrow/select direct operation closures retain the exact existing noAD admission dependencies."},
            {"functions":["tosgd_command","tosgd_try_catch_group"],"finding":"Captured SGD mode 1 remains the exact current-main handler, including its explicit occurrence-level captured-failure semantics. Static integration does not convert its handled domain errors to transport rollback or alter Saved failure semantics."}
        ],
        "global_optimizer_audit_closure":{"defined":global_defined,"external":global_ext,"edges":graph_edges},
        "unexecuted_coexistence":["Mixed separate F32 Saved and Half/BF16 captured optimizer nodes in the same Owner","captured empty-key creation, publish, both release orders, and audit scratch reset with Saved holds","family 220/221, graph/gradient retention, Version mismatch and late-error whole Owner rollback","60010/60012 main cases with all three extension commands on one newly compiled image"]
    }
    rechecks={}
    for role,(rel,*_) in PINS.items():
        reread=read(root/rel);need(reread==raw[role],role+" complete final reread")
        rechecks[role]=pin(reread)
    plan={
        "schema":"heptatorch.fixed-main-merge-plan.v1","fixed_main":"6d117db685b11021665edcd9c877fc85bae251b6",
        "status":"STATIC_FUNCTION_MAP_ONLY_NO_COMBINED_AGGREGATE_OR_EXECUTION",
        "parent":inputs["main2313"],"common_ancestor":inputs["base2275"],"extension_parent":inputs["select60003v2"],
        "proposed_function_count":2352,"replace_whole_functions":{n:dict(from_role="select60003v2",before=pin(mainfs[n]),after=pin(v2[n])) for n in sorted(EXT_CHANGED)},
        "add_exact_whole_functions":{n:pin(v2[n]) for n in sorted(add) if n!=fallback},
        "rebase_one_added_whole_function":{"name":fallback,"old":pin(v2[fallback]),"proposed":pin(rebased),"source_complete_dispatcher":pin(mainfs["command"]),"only_header_name_change":{"before":"fn command(","after":"fn "+fallback+"("},"whole_forward_and_inverse_verified":True},
        "main_unchanged_complete_bodies":2309,"extension_added_complete_bodies_unchanged":38,
        "current_main_noncommand_changes_preserved":sorted(MAIN_CHANGED-{"command"}),
        "complete_opcode_wrapper_spine":pspine,
        "why_rebase_required":"Copying the old Saved fallback would skip current main's 60012 and 60010 routers. Rebinding the entire current main dispatcher under the Saved fallback name preserves both and all existing six-argument forwarding.",
        "planned_runtime_qualification":{"partition":None,"cold":None,"elf":None,"saved20":None,"narrow144":None,"select60003v2":None,"current_main_cases":None,"shared_owner_coexistence":None},
        "no_credit_transfer_from_original_runs":True
    }
    report={
        "schema":"heptatorch.fixed-main2313-extension-v2-static-audit.v1",
        "result":"PASS_READ_ONLY_WHOLE_SOURCE_ABI_ROUTER_AND_STATIC_OWNER_COMPATIBILITY",
        "fixed_main":"6d117db685b11021665edcd9c877fc85bae251b6","inputs":inputs,"complete_final_rechecks":rechecks,
        "functions":{k:len(v) for k,v in fs.items()},
        "delta_summary":{k:dict(added=len(v["added"]),changed=len(v["changed"]),unchanged=len(v["unchanged"]),removed=len(v["removed"])) for k,v in deltas.items()},
        "shared_parent_abis_checked":len(shared_abi),"common_modified_name_intersection":sorted(MAIN_CHANGED&EXT_CHANGED),
        "added_namespace_intersection":[],"v1_to_v2_changed_functions":v2_changed,"v1_to_v2_other_whole_functions_unchanged":len(v2)-1,
        "external_calls":external_rows,"complete_opcode_wrapper_spines":{k:[x["opcode"] for x in v["verified_outer_spine"]] for k,v in spines.items()},
        "operation_closures":{k:dict(defined=len(v["defined"]),external=v["external"],main_changed_dependencies=v["main_changed_dependencies"],unchanged_shared_dependencies=len(v["unchanged_shared_dependencies"]),transplanted_shared_dependencies=v["transplanted_shared_dependencies"]) for k,v in closure_rows.items()},
        "owner_proof_complete_functions":len(owner_names),"proposal_functions":len(proposed),"proposal_source_emitted":False,
        "proposal_compiled":False,"proposal_executed":False,"qualification_status":"UNBOUND",
        "static_interpretation_limits":["Whole function boundaries, signatures, call edges, branch arities and exact pure opcode wrappers are checked; this is not a new typed SSA/parser or numerical execution.","State-dependent family/legacy dispatchers are preserved as complete bodies and manually reviewed, not inferred from a list of integer literals.","Separate source-domain exclusion and global-audit composition are static findings; same-Owner mixed lifetimes require a new actual combined qualification."]}
    outputs={}
    outputs["full-function-census.json"]=dump(out,"full-function-census.json",dict(schema="heptatorch.whole-function-census.v1",inputs=inputs,functions=functions,deltas=deltas))
    outputs["shared-abi-census.json"]=dump(out,"shared-abi-census.json",dict(schema="heptatorch.shared-abi-census.v1",inputs=inputs,functions=shared_abi))
    outputs["router-census.json"]=dump(out,"router-census.json",dict(schema="heptatorch.exact-wrapper-router-census.v1",inputs=inputs,recognized_whole_wrappers=wrappers,original_spines=spines,proposed_spine=pspine,operation_closures=closure_rows))
    outputs["conflicts-full-bodies.json"]=dump(out,"conflicts-full-bodies.json",dict(schema="heptatorch.complete-conflict-bodies.v1",inputs=inputs,functions=conflicts))
    outputs["owner-proof-full-functions.json"]=dump(out,"owner-proof-full-functions.json",dict(schema="heptatorch.owner-static-proof.v1",inputs=inputs,functions=owner_bodies,review=owner_review))
    outputs["merge-plan.json"]=dump(out,"merge-plan.json",plan)
    outputs["audit-report.json"]=dump(out,"audit-report.json",report)
    result=dict(schema="heptatorch.readonly-audit-result.v1",result=report["result"],inputs=inputs,outputs=outputs,credit=dict(read_only_source_check=True,combined_source_created=False,product_execution=False,native_or_torch_execution=False,prior_execution_credit_transferred=False))
    result_pin=dump(out,"result.json",result)
    print(json.dumps(dict(result=result["result"],result_file=str(out/"result.json"),result_identity=result_pin,outputs=outputs),sort_keys=True))
if __name__=="__main__":main()


