#!/usr/bin/env python3
"""Apply the complete readonly mixed-chain increment to the exact elementary3118 source."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in
         ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return b
def module(p,n):
    raw=read(p);s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m);need(read(p)==raw,"whole imported source unchanged");return m
def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source gate")
    parent=read(parent_path);need(pin(parent)==PARENT,"whole fixed elementary3118")
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
    inputs={str(HERE/"inputs-lock.json"):pin(lock_raw)}
    for rel,expected in lock["files"].items():
        p=ROOT/rel;need(pin(read(p))==expected,"whole frozen input "+rel);inputs[str(p)]=expected
    g=module(HERE/"graft.py","f64_mixed_chain_graft")
    old=g.functions(parent);need(len(old)==3118,"full parent3118 census")
    replacements,added,derivation=g.derive(old)
    source=parent
    for n in g.WRAPPED:
        need(source.count(old[n])==1,"one whole original replacement");source=source.replace(old[n],replacements[n],1)
    suffix=b"".join(added[n] for n in sorted(added));source+=suffix
    restored=source[:-len(suffix)]
    for n in reversed(g.WRAPPED):
        original=g.rename(added[g.PREFIX+"previous_"+n],g.PREFIX+"previous_"+n,n)
        need(restored.count(replacements[n])==1,"one whole inverse replacement")
        restored=restored.replace(replacements[n],original,1)
    need(restored==parent,"every original byte recovered")
    after=g.functions(source)
    need(len(after)==3122 and set(after)==set(old)|set(added),"complete current3122 population")
    need(all(after[n]==b for n,b in old.items() if n not in replacements),"all other3116 original bodies unchanged")
    c=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","chain_complete_structural")
    structure=c.structural(parent,source)
    checker=module(ROOT/c.CHECKER,"chain_complete_SSA_checker")
    for n,b in after.items():checker.check_function(n,b)
    parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","chain_strict_parser")
    parsed=parser.parse_source(source);parsed_parent=parser.parse_source(parent)
    need(parsed["definitions"]==after and parsed_parent["definitions"]==old and
         not parsed["imports"] and not parsed["exports"] and not parsed_parent["imports"] and not parsed_parent["exports"],
         "entire strict production envelopes")
    calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","chain_complete_DAG")
    external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in after.items()})
    closure,closure_external=c.closure(after,list(replacements)+list(added),checker.external(old))
    roots_raw=read(ROOT/"tools/current_runtime/f64_elementary3089_v1/compose.py")
    tree=ast.parse(roots_raw)
    roots=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="READONLY_ROOTS" for t in n.targets)]
    need(len(roots)==1,"one entire original readonly roots declaration")
    readonly_roots=list(ast.literal_eval(roots[0].value))
    readonly_roots += ["f64elementary3112_parent_geometry_valid","f64elementary3112_local_node_valid","f64elementary3112_input_valid","f64inplacead_node_valid",g.PREFIX+"step_valid",g.PREFIX+"chain_valid"]
    readonly_roots=list(dict.fromkeys(readonly_roots))
    readonly={}
    forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',
               b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
    for root in readonly_roots:
        reachable,ex=c.closure(after,[root],set())
        need(not ex and all(not any(token in after[n] for token in forbidden) for n in reachable),
             "complete read-only admission closure "+root)
        readonly[root]=reachable
    need(read(parent_path)==parent and read(HERE/"inputs-lock.json")==lock_raw and
         all(pin(read(p))==v for p,v in inputs.items()),"all frozen complete inputs unchanged")
    report=dict(schema="heptatorch.f64-mixed-chain3122.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),functions=3122,changed_functions=list(g.WRAPPED),
        added_functions=sorted(added),unchanged_parent_functions=3116,complete_parent_inverse=True,
        inputs=inputs,derivation=derivation,structure=structure,all_function_SSA_checked=True,
        strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        exact_external_calls=external,complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,
        readonly_admission_closures=readonly,all_complete_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    g=module(HERE/"graft.py","chain_output_codec");f=g.functions(source)
    (a.output/"complete-delta.hepta").write_bytes(b"".join(f[n] for n in report["changed_functions"]+report["added_functions"]))
    print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions","complete_parent_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
