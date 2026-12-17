#!/usr/bin/env python3
"""Compose the complete verified native contributions under whole-function guards."""
import sys
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("source composition starts no process")
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("source composition imports no Torch")
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,re,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT="2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete source "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"whole source unchanged "+str(p))
    return b
def functions(text):
    rows=list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n",text,re.M))
    result={m[1]:m[0] for m in rows}
    need(len(rows)==len(result) and rows,"exact unique native functions")
    need(text==text[:rows[0].start()]+"".join(m[0] for m in rows),"complete aggregate envelope")
    return result
def module(tag,path):
    spec=importlib.util.spec_from_file_location(tag,path);m=importlib.util.module_from_spec(spec);sys.modules[tag]=m;spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated complete composition")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    inputs={};manifest=json.loads(read(HERE/"contributor-manifest.json"))
    for rel,want in manifest.items():
        b=read(HERE/rel);need(pin(b)=={k:want[k] for k in ("bytes","sha256")},"whole contributor "+rel);inputs[str(HERE/rel)]=pin(b)
    for q in (HERE/"contributor-manifest.json",Path(__file__)):inputs[str(q)]=pin(read(q))
    base=read(a.parent);need(pin(base)==dict(bytes=9195082,sha256=PARENT),"exact whole2774 parent")
    base_text=base.decode();old=functions(base_text);need(len(old)==2774,"whole2774 census")
    ledger=[];stage_rows=[]
    def apply(current,replacements,added,label):
        before=current;before_functions=functions(before)
        need(all(n in before_functions for n in replacements) and not set(added)&set(before_functions),"exact replacement and new populations "+label)
        for n,(expected,body) in replacements.items():
            need(before_functions[n]==expected and current.count(expected)==1,"whole guarded function "+label+"/"+n)
            current=current.replace(expected,body,1)
        suffix="".join(added.values());current+=suffix
        back=current[:-len(suffix)] if suffix else current
        for n,(expected,body) in reversed(list(replacements.items())):
            need(back.count(body)==1,"whole inverse unique "+n);back=back.replace(body,expected,1)
        need(back==before,"complete stage inverse "+label)
        funcs=functions(current);need(len(funcs)==len(before_functions)+len(added),"exact stage function census")
        need(all(funcs[n]==b for n,b in before_functions.items() if n not in replacements),"all unrelated stage functions unchanged")
        ledger.append((replacements,suffix));stage_rows.append(dict(stage=label,parent=pin(before),source=pin(current),functions=len(funcs),changed=list(replacements),added=list(added),whole_inverse=True,unchanged_functions=len(before_functions)-len(replacements)))
        return current
    delta=functions(read(HERE/"f64/complete-nine-function-delta.hepta").decode())
    need(set(delta)&set(old)=={"matmul","command_argument"} and len(delta)==9,"exact original F64 delta")
    f64=apply(base_text,{n:(old[n],b) for n,b in delta.items() if n in old},{n:b for n,b in delta.items() if n not in old},"original_f64_2781")
    need(pin(f64)==dict(bytes=9217613,sha256="7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147"),"exact qualified F64 source reconstructed")
    f64_functions=functions(f64)
    rankn_module=module("complete_root_rankn",HERE/"rankn/compose.py")
    rankn,rankn_delta,rankn_admission=rankn_module.generate(f64.encode())
    need(pin(rankn)==dict(bytes=9261956,sha256="24b2ecb9a21f7382ad9746a1871fca5f5e76addad85982d8f9620a7eeea762b2"),"complete frozen rankN publication successor")
    rf=functions(rankn);changed={n for n in f64_functions if rf[n]!=f64_functions[n]}
    need(changed=={"matmul","command_argument","softmin_protocol_previous_command"},"exact rankN entry mutations")
    current=apply(f64,{n:(f64_functions[n],rf[n]) for n in f64_functions if n in changed},{n:b for n,b in rf.items() if n not in f64_functions},"rankn_2792")
    need(current==rankn,"whole rankN source identity")
    leaf_module=module("complete_root_half_leaf",HERE/"leaf/compose.py")
    leaf,leaf_admission=leaf_module.generate(base)
    need(pin(leaf)==dict(bytes=9222491,sha256="aa9ccc6eba4a1e558e872bd14c8dce1bd3bbc11a678a0d03ea4a096f23c8e915"),"whole exact leaf2780 source")
    lf=functions(leaf);changed={n for n in old if lf[n]!=old[n]}
    need(changed=={"scalar_previous_typed_from_wire","typed_descriptor","leaf_requires_grad","u1542_rankn_adview_admit"},"exact leaf entry mutations")
    current=apply(current,{n:(old[n],lf[n]) for n in old if n in changed},{n:b for n,b in lf.items() if n not in old},"lowrank_half_leaf_2780")
    version=json.loads(read(HERE/"version/source-inverse.json"))
    name=version["function"];prior=read(HERE/"version/old-chain-backward.hepta").decode();after=read(HERE/"version/new-chain-backward.hepta").decode()
    need(name=="cloneview2748_chain_backward" and pin(prior)=={k:version["old_function"][k] for k in ("bytes","sha256")} and pin(after)=={k:version["new_function"][k] for k in ("bytes","sha256")},"whole one-function version patch")
    inverse=after
    for e in reversed(version["edits"]):
        need(inverse.count(e["after"])==e["count"],"complete version edit inverse");inverse=inverse.replace(e["after"],e["before"])
    need(inverse==prior==old[name],"complete original version body inverse")
    need(pin(base_text.replace(prior,after,1))==dict(bytes=9197289,sha256="f11b782cfdfd1f16b705799fb49311519734aa46448cd86a0c50f6d5bd98dd84"),"whole qualified f11 source reconstructed")
    current=apply(current,{name:(prior,after)},{},"empty_leaf_gradient_version")
    plan=json.loads(read(HERE/"half/source-plan.json"));kernel_raw=read(HERE/"half/kernels.hepta")
    need(pin(kernel_raw)==plan["kernels"],"complete original Half/BFloat16 kernels")
    generated=functions(kernel_raw.decode());cf=functions(current);clone_proofs=[]
    for row in plan["clones"]:
        body=generated[row["name"]]
        for e in reversed(row["edits"]):
            need(body.count(e["after"])==e["count"],"whole Half geometry clone inverse");body=body.replace(e["after"],e["before"])
        need(body==cf[row["original_name"]]==f64_functions[row["original_name"]],"whole unchanged F64 geometry/validation body")
        clone_proofs.append(dict(name=row["name"],original=row["original_name"],whole_inverse=True))
    wrapper=generated["matmul"];previous=cf["matmul"].replace("fn matmul(","fn typedmm_lowrank_previous(",1)
    gate_name="matmulrankn2791_previous_argument";before=plan["gate"]["before"];after=plan["gate"]["after"]
    need(gate_name in cf and cf[gate_name].count(before)==1 and after not in cf[gate_name],"one retained lowrank opcode32 dtype gate")
    gate=cf[gate_name].replace(before,after,1)
    added={"typedmm_lowrank_previous":previous,**{n:b for n,b in generated.items() if n!="matmul"}}
    current=apply(current,{"matmul":(cf["matmul"],wrapper),gate_name:(cf[gate_name],gate)},added,"Half_BFloat16_matmul_around_whole_rankn")
    final=functions(current);need(len(final)==2806 and len(final)-len(old)==32,"complete combined2806 function census")
    need(final["typedmm_lowrank_previous"].replace("fn typedmm_lowrank_previous(","fn matmul(",1)==rf["matmul"],"whole rankN dispatch retained below Half")
    need(final["command_argument"]==rf["command_argument"],"whole outer highrank argument admission unchanged")
    need(final[gate_name].replace(after,before,1)==rf[gate_name],"whole original retained lowrank gate inverse")
    need(all(final[n]==b for n,b in f64_functions.items() if n.startswith("f64matmul2781_")),"all seven F64 kernels byte-identical")
    restored=current
    for replacements,suffix in reversed(ledger):
        if suffix:need(restored.endswith(suffix),"exact appended suffix inverse");restored=restored[:-len(suffix)]
        for n,(expected,body) in reversed(list(replacements.items())):
            need(restored.count(body)==1,"exact combined function inverse");restored=restored.replace(body,expected,1)
    need(restored.encode()==base,"every byte of complete original2774 restored across all five increments")
    arities={}
    for name,body in final.items():
        head=re.match(r"^fn \w+\(([^)]*)\) ->",body).group(1);arities[name]=0 if not head else len(head.split(","))
    def calls(body):return [(callee,0 if not values else len(values.split(","))) for values,callee in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',body)]
    external={("cg_putw",3),("rng_next",1),("rng_next64",1),("rng_restore",3),("rng_seed",2),("rng_unit32",1),("rng_unit64",1),("round_bf16",1),("round_f16",1)}
    need({pair for body in final.values() for pair in calls(body) if pair[0] not in final}==external,"exact nine original native external signatures")
    arities.update(dict(external));edges={}
    for name,body in final.items():
        edges[name]=set()
        for callee,arity in calls(body):
            need(callee in arities and arity==arities[callee],"every complete call arity "+name+" -> "+callee)
            if callee in final:edges[name].add(callee)
    active=set();done=set()
    def visit(name):
        need(name not in active,"acyclic complete native call graph "+name)
        if name in done:return
        active.add(name)
        for child in sorted(edges[name]):visit(child)
        active.remove(name);done.add(name)
    for name in final:visit(name)
    for path,want in inputs.items():need(pin(read(path))==want,"whole contributor unchanged after composition")
    changed=sorted(n for n in old if final[n]!=old[n])
    need(set(changed)=={"matmul","command_argument","softmin_protocol_previous_command","scalar_previous_typed_from_wire","typed_descriptor","leaf_requires_grad","u1542_rankn_adview_admit","cloneview2748_chain_backward"},"exact eight changed original functions")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    (out/"aggregate.hepta").write_bytes(current.encode())
    (out/"complete-delta.hepta").write_bytes("".join(b for n,b in final.items() if n not in old or n in changed).encode())
    report=dict(schema="heptatorch.combined2806.whole-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(path=str(a.parent),**pin(base),functions=2774),source=pin(current),functions=2806,
        added_functions=32,changed_originals=changed,original_functions_unchanged=2766,complete_parent_inverse=True,
        stages=stage_rows,all_seven_f64_helpers_unchanged=True,outer_highrank_argument_unchanged=True,
        retained_lowrank_opcode32_gate_only=True,whole_rankn_matmul_dispatch_retained=True,
        clone_body_inverses=clone_proofs,all_native_call_arities_valid=True,complete_call_graph_acyclic=True,
        exact_original_external_call_signatures=sorted(external),source_inputs=inputs,audit=dict(AUDIT),
        native_built=False,native_executed=False,individual_source_qualifications_transferred=False,
        full_pytorch_rewrite_complete=False)
    (out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","changed_originals","audit")}),flush=True)
if __name__=="__main__":main()
