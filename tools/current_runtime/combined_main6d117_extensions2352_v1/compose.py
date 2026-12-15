#!/usr/bin/env python3
"""Fixed main 6d117 plus production select60003 v2: complete HIA source composition only."""
import argparse,hashlib,json,re,stat,sys
from pathlib import Path
from collections import Counter
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
SIG=re.compile(rb"^fn (\w+)\(([^()\n]*)\) -> \(([^()\n]*)\) effects\(([^()\n]*)\) entry\((\w+)\)\n")
BLOCK=re.compile(rb"^block (\w+)\(([^()\n]*)\)\n([\s\S]*?)(?=^block |^end\n)",re.M)
CALL=re.compile(rb'"function"\s*:\s*"(\w+)"')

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

FIXED_MAIN="6d117db685b11021665edcd9c877fc85bae251b6"
PRODUCT="tools/current_runtime/combined_main6d117_extensions2352_v1"
INPUTS={
"base":dict(bytes=7102982,sha256="f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0",git="a4cfb18bab6c58d3250a0430c484d7ee43feca59"),
"main":dict(bytes=7203447,sha256="42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450",git="49030de85dd3831220a6e6bb1dd408f78176fc95"),
"extension":dict(bytes=7221013,sha256="2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a",git="38a7e59f7a75c5156671cbfaf83975263ad55078"),
"registry":dict(bytes=4999,sha256="a648ed8ae7a0da131eb89b9a843938ceb8eae693bdb2803e6af4c245cf14e891",git="10cd5cd50596f41f318f5b8ce51bff6a70a68555"),
"request_modes":dict(bytes=3569,sha256="7c7871f079f2495d7ddaccb9607fae4187f91ef188827f63c4447b6951ed6dae",git="f71706cfb59c4c36745f4c9cdee19b360a8f6ba8")}
REPLACE={"command","optimizer_audit","saved_release","so_audit_records"}
MAIN_CHANGED={"command","tsgd229_update","tosgd_wd_gradient","tosgd_command","tosgd_state_inventory","tosgd_drop","tosgd_audit_entry","tosgd_publish"}
FALLBACK="saved_adleaf60001_previous_command"
def json_bytes(obj):return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def write_new(path,raw):
    with path.open("xb") as f:f.write(raw)
    need(read(path)==raw,"complete new output readback "+str(path))
    return pin(raw)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B with original assertions")
    ap=argparse.ArgumentParser()
    for name in INPUTS:ap.add_argument("--"+name.replace("_","-"),required=True)
    ap.add_argument("--output",required=True);a=ap.parse_args()
    out=Path(a.output);need(out.is_absolute() and not out.exists(),"new absolute composition output");out.parent.resolve(strict=True)
    paths={name:Path(getattr(a,name)).resolve(strict=True) for name in INPUTS}
    originals={name:read(path) for name,path in paths.items()}
    for name,raw in originals.items():need(pin(raw)==INPUTS[name],"whole fixed input "+name)
    base,m,e=(split(originals[n]) for n in ("base","main","extension"))
    need((len(base),len(m),len(e))==(2275,2313,2314),"exact complete function populations")
    need(set(base)<=set(m) and set(base)<=set(e),"complete common parent retained")
    main_added=set(m)-set(base);ext_added=set(e)-set(base)
    need(len(main_added)==38 and len(ext_added)==39 and not main_added&ext_added,"exact disjoint added names")
    need({n for n in base if base[n]!=m[n]}==MAIN_CHANGED,"exact eight main replacements")
    need({n for n in base if base[n]!=e[n]}==REPLACE,"exact four extension replacements")
    for n in base:need(abi(base[n])==abi(m[n])==abi(e[n]),"complete shared ABI "+n)
    need(external(base)==external(m)==external(e),"exact unchanged external symbols")
    need(FALLBACK in ext_added and e[FALLBACK]==base["command"].replace(b"fn command(",b"fn "+FALLBACK.encode()+b"(",1),"whole old Saved fallback")
    rebased=m["command"].replace(b"fn command(",b"fn "+FALLBACK.encode()+b"(",1)
    need(rebased.replace(b"fn "+FALLBACK.encode()+b"(",b"fn command(",1)==m["command"],"whole fallback header inverse")
    added_order=[n for n in e if n in ext_added]
    candidate={n:(e[n] if n in REPLACE else body) for n,body in m.items()}
    for n in added_order:candidate[n]=rebased if n==FALLBACK else e[n]
    need(len(candidate)==2352 and len(candidate)==len(set(candidate)),"complete 2352 candidate")
    need(sum(candidate[n]==m[n] for n in m)==2309,"all 2309 remaining main bodies exact")
    need(all(candidate[n]==e[n] for n in ext_added if n!=FALLBACK),"38 additions byte exact")
    need(all(candidate[n]==m[n] for n in MAIN_CHANGED-{"command"}),"seven current main noncommand changes exact")
    for n in m:need(abi(candidate[n])==abi(m[n]),"candidate preserves main ABI "+n)
    structures={n:structure(body) for n,body in candidate.items()}
    result_source=HEADER+b"".join(candidate.values());parsed=split(result_source)
    need(list(parsed)==list(candidate) and parsed==candidate,"whole emitted source extent and order")
    need(external(candidate)==external(m),"candidate external set exact")
    inversed=HEADER+b"".join(m[n] if n in REPLACE else candidate[n] for n in candidate if n not in ext_added)
    need(inversed==originals["main"],"full candidate-to-main inverse")
    ext_back={n:(e[n] if n in MAIN_CHANGED-{"command"} or n==FALLBACK else candidate[n]) for n in e}
    need(HEADER+b"".join(ext_back.values())==originals["extension"],"full candidate-to-production-v2 inverse")
    wrappers={n:w for n,b in candidate.items() if (w:=wrapper(b)) is not None}
    chain=spine(candidate,wrappers)
    need([r["opcode"] for r in chain["verified_outer_spine"]]==[60003,60002,60001,60012,60010,229,227,226,225],"exact complete outer route chain")
    need(chain["state_or_legacy_dispatch"]=="rankn_expand225_previous_command","unchanged family dispatcher")
    closures={}
    for n,count in (("saved_adleaf60001_command",198),("rankn_narrow_copy_command",216),("rankn_select_backward60003_command",219)):
        before,external_before=closure(e,n);after,external_after=closure(candidate,n)
        need(len(before)==count and before==after and external_before==external_after==[],"complete operation closure "+n)
        need(all(candidate[x]==e[x] for x in before),"whole unchanged operation dependency "+n)
        closures[n]=dict(defined=count,external=[],names=before,body_pins={x:pin(e[x]) for x in before})
    for n in ("tosgd_typed_node","tosgd_private_tensor","tosgd_private_tensor_retain","tosgd_private_tensor_release","tosgd_audit_reference","optimizer_audit_record","tosgd_audit_record","gradient_audit","graph_audit","graph_collect","rankn_views_admit","ua_family","rankn_expand225_previous_command","ua2019_command","ua2071_command","ua2077_command","owned_optimizer_command"):
        need(base[n]==m[n]==e[n]==candidate[n],"whole shared Owner/Version/family helper "+n)
    audited,_=closure(candidate,"optimizer_audit")
    need("saved_adleaf60001_audit_private" in audited and "tosgd_audit_entry" in audited,"both Saved and current captured optimizer audits reached")
    need(candidate["tosgd_audit_entry"]==m["tosgd_audit_entry"],"current captured empty-key audit retained")
    need(candidate["saved_adleaf60001_previous_saved_release"]==m["saved_release"].replace(b"fn saved_release(",b"fn saved_adleaf60001_previous_saved_release(",1),"complete main original Saved release delegate")
    registry=json.loads(originals["registry"]);modes=json.loads(originals["request_modes"])
    need(registry["scope"]==[225,226,227,228,229],"preserved narrow legacy registry scope")
    need(modes["scope"]==[dict(mode=1,opcode=72,optimizer_kind=3)],"preserved original request mode scope")
    for row in modes["entries"]:
        for record in row["functions"]+row["additional_aliases"]+[row["fallback"],row["kind_dispatch"]]:
            whole=m[record["function"]]
            need({k:pin(whole)[k] for k in ("bytes","sha256")}==record["body"],"exact current-main mode body "+record["function"])
            need(candidate[record["function"]]==whole,"request mode body unmodified")
    inverse={
      "schema":"heptatorch.main6d117-extensions2352.whole-inverse.v1","inputs":INPUTS,"candidate":pin(result_source),
      "main_order":list(m),"extension_order":list(e),"candidate_order":list(candidate),"added_order":added_order,
      "whole_replacements":[dict(name=n,before=pin(m[n]),after=pin(candidate[n]),before_text=m[n].decode(),after_text=candidate[n].decode()) for n in sorted(REPLACE)],
      "whole_additions":[dict(name=n,parent_extension=pin(e[n]),candidate=pin(candidate[n]),parent_extension_text=e[n].decode(),candidate_text=candidate[n].decode()) for n in added_order],
      "extension_inverse_main_changed_bodies":[dict(name=n,extension=pin(e[n]),main=pin(m[n]),extension_text=e[n].decode(),main_text=m[n].decode()) for n in sorted(MAIN_CHANGED-{"command"})],
      "unchanged_main_functions":{n:pin(m[n]) for n in m if n not in REPLACE},
      "candidate_to_complete_main_byte_exact":True,"candidate_to_complete_production_v2_byte_exact":True,
      "one_added_body_rebase":{"name":FALLBACK,"complete_parent_dispatch":pin(m["command"]),"header_before":"fn command(","header_after":"fn "+FALLBACK+"(","whole_forward_and_inverse":True},
      "original_v1_or_experimental_source_used":False}

    opcode_map={
      "schema":"heptatorch.main6d117-extensions2352.opcode-map.v1","fixed_main":FIXED_MAIN,
      "scope":"This independent complete product only; original main registries are preserved, not globally edited.",
      "complete_outer_spine":chain,"all_recognized_whole_wrappers":wrappers,
      "new_extensions":[dict(opcode=code,handler=name,handler_body=pin(candidate[name])) for code,name in ((60001,"saved_adleaf60001_command"),(60002,"rankn_narrow_copy_command"),(60003,"rankn_select_backward60003_command"))],
      "main_extensions_preserved":[dict(opcode=code,handler=name,handler_body=pin(candidate[name])) for code,name in ((60010,"rankn_triangle60010_command"),(60012,"rankn_triidx60012_command"))],
      "legacy_registry":dict(identity=INPUTS["registry"],original=registry),
      "current_main_request_modes":dict(identity=INPUTS["request_modes"],original=modes),
      "state_family_dispatch_unchanged":True,"new_global_allocation_claim":False}
    inverse_raw=json_bytes(inverse);opcodes_raw=json_bytes(opcode_map)
    self_raw=read(Path(__file__).resolve(strict=True))
    lock={
      "schema":"heptatorch.main6d117-extensions2352.source-lock.v1","fixed_main":FIXED_MAIN,"product_path":PRODUCT,
      "composer":pin(self_raw),"inputs":INPUTS,"aggregate":pin(result_source),"whole_inverse":pin(inverse_raw),"opcode_map":pin(opcodes_raw),
      "composition":{"parent_functions":2313,"extension_parent_functions":2314,"common_parent_functions":2275,"candidate_functions":2352,"replace_whole":sorted(REPLACE),"add_whole":added_order,"only_addition_rebased":FALLBACK,"unchanged_main":2309,"unchanged_extension_additions":38,"function_order":"complete main order with four replacements, followed by v2 addition order"},
      "backend_constraints":{"parameters":16,"results":3,"link_bytes":33554432,"image_bytes":16777216,"objects_limit":64,"stack_path_bytes":8384512},
      "qualification":{"formal_source":None,"cold":None,"elf":None,"saved20":None,"narrow144":None,"select60003v2":None,"main_cases":None,"coexistence":None},
      "no_prior_product_qualification_transfer":True}
    lock_raw=json_bytes(lock)
    report={
      "schema":"heptatorch.main6d117-extensions2352.source-report.v1","status":"PASS_REPRODUCIBLE_HIA_COMPOSITION_ONLY",
      "fixed_main":FIXED_MAIN,"inputs":INPUTS,"composer":pin(self_raw),"aggregate":pin(result_source),
      "whole_inverse":pin(inverse_raw),"opcode_map":pin(opcodes_raw),"source_lock":pin(lock_raw),
      "functions":len(candidate),"blocks":sum(v["blocks"] for v in structures.values()),"instruction_lines":sum(v["instruction_lines"] for v in structures.values()),
      "max_block_parameters":max(v["max_block_parameters"] for v in structures.values()),"max_function_parameters":max(v["function_parameters"] for v in structures.values()),"max_results":max(v["results"] for v in structures.values()),
      "shared_parent_abis_checked":2275,"main_abis_preserved":2313,"whole_main_preserved":2309,"whole_extension_additions_preserved":38,
      "new_functions":added_order,"replaced_functions":sorted(REPLACE),"external_calls":external(candidate),"complete_opcode_wrapper_spine":[r["opcode"] for r in chain["verified_outer_spine"]],
      "function_census":{n:dict(body=pin(candidate[n]),declaration=declaration(candidate[n]),structure=structures[n],calls=dict(sorted(Counter(calls(candidate[n])).items()))) for n in candidate},
      "operation_closures":closures,"backend_constraints":lock["backend_constraints"],"current_main_mode_body_pins_rechecked":True,
      "complete_main_inverse":True,"complete_extension_inverse":True,
      "formal_python_hia_parser_executed":False,"native_compiler_executed":False,"result_executable_executed":False,"torch_executed":False,
      "qualification":lock["qualification"],"old_execution_credit_transferred":False}
    report_raw=json_bytes(report)
    for n,p in paths.items():need(read(p)==originals[n],"original input whole reread "+n)
    need(read(Path(__file__).resolve(strict=True))==self_raw,"composer unchanged")
    out.mkdir(mode=0o700)
    outputs={}
    for name,raw in (("aggregate.hepta",result_source),("whole-inverse.json",inverse_raw),("opcode-map.json",opcodes_raw),("source-lock.json",lock_raw),("source-report.json",report_raw)):
        outputs[name]=write_new(out/name,raw)
    print(json.dumps(dict(status=report["status"],functions=report["functions"],blocks=report["blocks"],instructions=report["instruction_lines"],outputs=outputs,qualification=lock["qualification"]),sort_keys=True))
if __name__=="__main__":main()



