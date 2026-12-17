#!/usr/bin/env python3
"""Join the complete F64 elementary-chain and SGD increments on exact unified3112."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")
SGD=dict(bytes=10184529,sha256="a19cd1efb072d4fc73b1f4618309640deb5fd482a5e23323555a5c0ea92d6bfb")
CHAIN=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return b
def module(p,name):
    raw=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(read(p)==raw,"whole imported module unchanged");return m
def replace_complete(parent,old,replacements,added,order):
    source=parent
    for n in order:
        need(source.count(old[n])==1,"one whole replaced body "+n);source=source.replace(old[n],replacements[n],1)
    suffix=b"".join(added[n] for n in sorted(added));source+=suffix
    restored=source[:-len(suffix)]
    for n in reversed(order):
        need(restored.count(replacements[n])==1,"one whole inverse body "+n);restored=restored.replace(replacements[n],old[n],1)
    need(restored==parent,"whole parent inverse including all unchanged bytes")
    return source
def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
    parent=read(parent_path);need(pin(parent)==PARENT,"whole pinned unified3112")
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.unified3124.complete-inputs.v1","complete input lock")
    inputs={str(HERE/"inputs-lock.json"):pin(lock_raw)}
    for rel,want in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"bounded source path")
        p=ROOT/rel;need(pin(read(p))==want,"whole pinned source "+rel);inputs[str(p)]=want
    sg=module(ROOT/"tools/current_runtime/f64_sgd3118_v1/source/graft.py","unified3124_original_sgd")
    sg_index=sg.source_index();s1,s2,sg_report,sg_inverse=sg.compose(parent)
    sgd_source=s2.encode();need(pin(sgd_source)==SGD,"whole original standalone SGD3118 regenerated")
    cg=module(ROOT/"tools/current_runtime/f64_elementary_chain3118_v1/graft.py","unified3124_original_elementary_chain")
    old=cg.functions(parent);sgd_functions=cg.functions(sgd_source)
    need(len(old)==3112 and len(sgd_functions)==3118,"complete original function populations")
    standalone_replacements,standalone_added,chain_report=cg.derive(old)
    standalone=replace_complete(parent,old,standalone_replacements,standalone_added,cg.WRAPPED)
    need(pin(standalone)==CHAIN,"whole original standalone chain3118 regenerated")
    replacements,added,combined_chain=cg.derive(sgd_functions)
    need(replacements==standalone_replacements and added==standalone_added,"identical whole chain implementation after SGD")
    sg_changed={n for n in old if sgd_functions[n]!=old[n]};sg_added=set(sgd_functions)-set(old)
    need(sg_changed=={"command_argument","sgd","f64ad_step"} and len(sg_added)==6,"exact original SGD scope")
    need(not sg_changed.intersection(replacements) and not sg_added.intersection(added),"disjoint whole function increments")
    source=replace_complete(sgd_source,sgd_functions,replacements,added,cg.WRAPPED)
    after=cg.functions(source);changed=sg_changed|set(replacements);all_added=sg_added|set(added)
    need(len(after)==3124 and set(after)==set(old)|all_added and len(changed)==6 and len(all_added)==12,"complete joined population")
    need(all(after[n]==b for n,b in old.items() if n not in changed),"all3106 untouched whole original functions")
    # Recover the complete root through each explicit inverse.
    tail=b"".join(added[n] for n in sorted(added));root_inverse=source[:-len(tail)]
    for n in reversed(cg.WRAPPED):root_inverse=root_inverse.replace(replacements[n],old[n],1)
    need(root_inverse==sgd_source,"whole SGD3118 recovered from joined source")
    clone_alias=sg_inverse["stage3118_alias"].encode()
    need(root_inverse.endswith(clone_alias),"whole original clone fallback suffix")
    root_inverse=root_inverse[:-len(clone_alias)].replace(sg_inverse["stage3118_replacement"].encode(),sg_inverse["originals"]["f64ad_step"].encode(),1)
    need(root_inverse==s1.encode(),"whole original SGD3117 recovered")
    original_tail=b"".join(sg_inverse["stage3117_added"][n].encode() for n in sg_report["stage3117"]["added"])
    need(root_inverse.endswith(original_tail),"whole original SGD additions suffix")
    root_inverse=root_inverse[:-len(original_tail)]
    for n in sg_report["stage3117"]["changed"]:
        root_inverse=root_inverse.replace(sg_inverse["stage3117_replacements"][n].encode(),sg_inverse["originals"][n].encode(),1)
    need(root_inverse==parent,"every exact3112 byte recovered from joined3124")
    c=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","unified3124_structural")
    structure=c.structural(parent,source)
    checker=module(ROOT/c.CHECKER,"unified3124_all_SSA")
    for n,b in after.items():checker.check_function(n,b)
    parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","unified3124_strict_parser")
    parsed=parser.parse_source(source);parent_parsed=parser.parse_source(parent)
    need(parsed["definitions"]==after and parent_parsed["definitions"]==old and not parsed["imports"] and not parsed["exports"] and not parent_parsed["imports"] and not parent_parsed["exports"],"complete production source envelopes")
    calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","unified3124_call_DAG")
    external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in after.items()})
    closure,closure_external=c.closure(after,sorted(changed|all_added),checker.external(old))
    tree=ast.parse(read(ROOT/"tools/current_runtime/f64_elementary3089_v1/compose.py"))
    roots=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="READONLY_ROOTS" for t in n.targets)]
    need(len(roots)==1,"one complete original readonly declaration")
    readonly_roots=list(ast.literal_eval(roots[0].value))+[cg.PREFIX+"parent_geometry_valid",cg.PREFIX+"local_node_valid",cg.PREFIX+"input_valid"]
    forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
    readonly={}
    for root in readonly_roots:
        reachable,ex=c.closure(after,[root],set())
        need(not ex and all(not any(t in after[n] for t in forbidden) for n in reachable),"whole readonly admission closure "+root);readonly[root]=reachable
    need(len(readonly)==20,"all original17 plus3 chain readonly roots")
    for n in ("command","matmul","partial_command","f64ad_seed","f64ad_accumulate","f64ad_node_valid","f64ad_chain_check","typedclone2711_previous_tensor_row_release"):
        need(after[n]==old[n],"unchanged complete family dispatch "+n)
    need(read(parent_path)==parent and sg.source_index()==sg_index and read(HERE/"inputs-lock.json")==lock_raw and all(pin(read(p))==v for p,v in inputs.items()),"all complete original inputs unchanged")
    report=dict(schema="heptatorch.unified3124.complete-source-join.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),functions=3124,changed_functions=sorted(changed),added_functions=sorted(all_added),
        unchanged_parent_functions=3106,complete_parent_inverse=True,standalone_sgd_regenerated=SGD,standalone_chain_regenerated=CHAIN,
        whole_original_implementations_joined=True,SGD_original_source_index=sg_index,SGD_derivation=sg_report,SGD_complete_inverse=sg_inverse,
        chain_derivation=chain_report,combined_chain_derivation=combined_chain,inputs=inputs,structure=structure,all3124_function_SSA_checked=True,
        strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},exact_external_calls=external,
        complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,readonly_admission_closures=readonly,
        all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,runtime_qualified=False,
        previous_numerical_qualification_transferred=False,SGD_nonfinite_original32_regression_closed=False,full_pytorch_rewrite_complete=False)
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    cg=module(ROOT/"tools/current_runtime/f64_elementary_chain3118_v1/graft.py","unified3124_delta_codec");f=cg.functions(source)
    (a.output/"complete-delta.hepta").write_bytes(b"".join(f[n] for n in report["changed_functions"]+report["added_functions"]))
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","changed_functions","added_functions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
