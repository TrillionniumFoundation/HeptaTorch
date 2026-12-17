#!/usr/bin/env python3
"""Join the exact mixed-chain increment with the complete quiet-NaN SGD runtime."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")
PREDECESSOR=dict(bytes=10210578,sha256="e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b")
CHAIN=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
MIXED=dict(bytes=10203607,sha256="6a5dce7ae5e6f3a2026a912d6b8d7c274ec8293529c31d8fc527f06382da1788")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
    raw=p.read_bytes();z=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input")
    return raw
def module(p,name):
    raw=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(read(p)==raw,"whole imported source unchanged");return m
def join(parent,old,replaced,added,order):
    source=parent
    for name in order:
        need(source.count(old[name])==1,"one complete original function "+name)
        source=source.replace(old[name],replaced[name],1)
    suffix=b"".join(added[name] for name in sorted(added));need(suffix and not parent.endswith(suffix),"fresh complete appended helpers")
    source+=suffix;restored=source[:-len(suffix)]
    for name in reversed(order):
        need(restored.count(replaced[name])==1,"one complete inverse function "+name)
        restored=restored.replace(replaced[name],old[name],1)
    need(restored==parent,"whole predecessor bytes restored")
    return source
def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
    parent=read(parent_path);need(pin(parent)==PARENT,"entire unified3112 source")
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.unified3128.complete-inputs.v1","entire source lock")
    inputs={str(HERE/"inputs-lock.json"):pin(lock_raw)}
    for rel,want in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"bounded source input")
        p=ROOT/rel;need(pin(read(p))==want,"entire pinned source "+rel);inputs[str(p)]=want
    previous=module(ROOT/"tools/current_runtime/unified3124_v2/compose.py","unified3128_original_complete_SGD_chain")
    predecessor,prior=previous.compose(parent_path);need(pin(predecessor)==PREDECESSOR,"whole exact joint3124 regenerated")
    chain=module(ROOT/"tools/current_runtime/f64_elementary_chain3118_v1/graft.py","unified3128_original_elementary")
    root_functions=chain.functions(parent)
    replacements,added,chain_derivation=chain.derive(root_functions)
    chain_source=join(parent,root_functions,replacements,added,chain.WRAPPED)
    need(pin(chain_source)==CHAIN,"whole standalone elementary3118 regenerated")
    mixed=module(ROOT/"tools/current_runtime/f64_mixed_chain3122_v1/graft.py","unified3128_original_mixed")
    chain_functions=mixed.functions(chain_source)
    standalone_replaced,standalone_added,standalone_derivation=mixed.derive(chain_functions)
    standalone=join(chain_source,chain_functions,standalone_replaced,standalone_added,mixed.WRAPPED)
    need(pin(standalone)==MIXED,"whole standalone mixed3122 regenerated")
    before=mixed.functions(predecessor)
    replaced,new,derivation=mixed.derive(before)
    need(replaced==standalone_replaced and new==standalone_added,"identical whole mixed-chain increment on SGD image")
    source=join(predecessor,before,replaced,new,mixed.WRAPPED);after=mixed.functions(source)
    need(len(before)==3124 and len(after)==3128 and set(after)==set(before)|set(new),"whole current3128 population")
    need(set(replaced)=={"f64elementary3112_input_valid","f64inplacead_node_valid"} and len(new)==4,"only two readonly wrappers and four helpers")
    need(all(after[name]==body for name,body in before.items() if name not in replaced),"all3122 other complete predecessor functions unchanged")
    root_changed={name for name in root_functions if after[name]!=root_functions[name]}
    root_added=set(after)-set(root_functions)
    need(root_changed==set(prior["changed_functions"]) and root_added==set(prior["added_functions"])|set(new),"whole root join scope")
    need(len(root_changed)==6 and len(root_added)==16,"six root wrappers and sixteen new functions")
    for name in ("command","command_argument","sgd","f64ad_step","f64sgd2971_value","binary","unary","matmul","partial_command","f64ad_seed","f64ad_accumulate","f64ad_node_valid","f64ad_chain_check","typedclone2711_previous_tensor_row_release"):
        need(after[name]==before[name],"entire arithmetic, dispatch and SGD preserved "+name)
    structure_module=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","unified3128_structure")
    structure=structure_module.structural(parent,source)
    checker=module(ROOT/structure_module.CHECKER,"unified3128_all_SSA")
    for name,body in after.items():checker.check_function(name,body)
    parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","unified3128_strict_parser")
    parsed=parser.parse_source(source)
    need(parsed["definitions"]==after and not parsed["imports"] and not parsed["exports"],"whole strict production envelopes")
    calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","unified3128_calls")
    external=calls.check_calls({n:b.decode() for n,b in root_functions.items()},{n:b.decode() for n,b in after.items()})
    closure,closure_external=structure_module.closure(after,sorted(root_changed|root_added),checker.external(root_functions))
    readonly={}
    readonly_roots=list(prior["readonly_admission_closures"])+[mixed.PREFIX+"step_valid",mixed.PREFIX+"chain_valid"]
    forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
    for name in readonly_roots:
        reachable,ex=structure_module.closure(after,[name],set())
        need(not ex and all(not any(t in after[n] for t in forbidden) for n in reachable),"complete readonly admission closure "+name)
        readonly[name]=reachable
    need(len(readonly)==22,"twenty original and two mixed readonly roots")
    need(read(parent_path)==parent and read(HERE/"inputs-lock.json")==lock_raw and all(pin(read(p))==want for p,want in inputs.items()),"all original complete inputs unchanged")
    report=dict(schema="heptatorch.unified3128.complete-source-join.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3128,
        predecessor=PREDECESSOR,predecessor_admission=prior,complete_predecessor_inverse=True,complete_parent_inverse=prior["complete_parent_inverse"],
        standalone_elementary3118_regenerated=CHAIN,standalone_mixed3122_regenerated=MIXED,standalone_mixed_derivation=standalone_derivation,mixed_derivation=derivation,
        changed_predecessor_functions=sorted(replaced),added_predecessor_functions=sorted(new),unchanged_predecessor_functions=3122,
        changed_functions=sorted(root_changed),added_functions=sorted(root_added),unchanged_parent_functions=3106,
        inputs=inputs,all3128_function_SSA_checked=True,structure=structure,strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        exact_external_calls=external,complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,readonly_admission_closures=readonly,
        whole_arithmetic_dispatch_VJP_accumulation_SGD_unchanged=True,all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,
        runtime_qualified=False,previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","complete_predecessor_inverse","changed_predecessor_functions","added_predecessor_functions")},sort_keys=True),flush=True)
if __name__=="__main__":main()

