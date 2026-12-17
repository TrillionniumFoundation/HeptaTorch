#!/usr/bin/env python3
"""Compose public logical_not_, F64 elementary AD and floating rank-N matmul."""
import argparse, hashlib, importlib.util, json, re, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10039892,sha256="38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5")
PUBLIC=dict(bytes=10061866,sha256="7ea1a3f6ac80030f7b85d02acad6549996a5f955529d1f9b14193c0da4099641")
ORIGINAL3070=dict(bytes=10069571,sha256="f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007")
ELEMENTARY3089=dict(bytes=10131777,sha256="f097a9f46a8d76fbe769d9a6db09259f0805d3f8ba237a01fc40ac4298681832")
RANK3082=dict(bytes=10089265,sha256="7f0ba98018ff5598c2df742c6daea360b4b0c4c2ea527fb1be11589ba81fd86c")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(ok,message):
    if not ok: raise ValueError(message)
def pin(b):
    if isinstance(b,str): b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole source "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source "+str(p))
    return b
def module(path,name):
    p=Path(path);raw=read(p);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);need(read(p)==raw,"unchanged complete imported source");return m
def functions(b):
    rows=list(FUNCTION.finditer(b));out={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(out)==len(re.findall(rb"^fn ",b,re.M)),"complete unique function census")
    return out
def join(parent,replacements,added,order):
    before=functions(parent)
    need(set(replacements)<=set(before) and set(added).isdisjoint(before),"exact existing replacements and fresh additions")
    need(set(order)==set(added) and len(order)==len(added),"complete unique ordered suffix")
    current=parent
    for n,body in replacements.items():
        need(current.count(before[n])==1,"one complete replacement "+n)
        current=current.replace(before[n],body,1)
    suffix=b"".join(added[n] for n in order);current+=suffix
    inverse=current[:-len(suffix)]
    for n,body in reversed(list(replacements.items())):
        need(inverse.count(body)==1,"one complete inverse replacement "+n)
        inverse=inverse.replace(body,before[n],1)
    need(inverse==parent,"whole parent bytes including every separator restored")
    after=functions(current)
    need(set(after)==set(before)|set(added) and all(after[n]==b for n,b in before.items() if n not in replacements),"all other complete functions unchanged")
    return current,dict(parent=pin(parent),source=pin(current),changed=list(replacements),added=list(order),
                        complete_parent_inverse=True,unchanged_functions=len(before)-len(replacements),
                        original_bodies={n:pin(before[n]) for n in replacements},
                        replacement_bodies={n:pin(b) for n,b in replacements.items()},
                        added_bodies={n:pin(added[n]) for n in order})
def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source gate")
    parent=read(parent_path);need(pin(parent)==PARENT,"whole exact current3070 tanh parent")
    old=functions(parent);need(len(old)==3070,"complete base3070")
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.unified3112.complete-inputs.v1","exact fixed inputs schema")
    inputs={str(HERE/"inputs-lock.json"):pin(lock_raw)}
    for rel,expected in lock["files"].items():
        p=ROOT/rel;need(pin(read(p))==expected,"complete frozen input "+rel);inputs[str(p)]=expected
    public=module(HERE.parent/"inplace_not_current3081_v1/compose.py","unified3112_public")
    public_source,public_proof=public.generate(parent,ROOT)
    need(pin(public_source)==PUBLIC and len(functions(public_source))==3081,"whole reconstructed public3081")
    fdir=HERE.parent/"f64_elementary3089_v1"
    f64=module(fdir/"graft.py","unified3112_f64")
    old_tanh=read(HERE.parent/"f64_tanh_current3070_v1/original-kernel.hepta")
    need(list(functions(old_tanh))==["f64ad_precise_tanh_word"],"one complete original tanh body")
    need(parent.count(old["f64ad_precise_tanh_word"])==1,"unique current tanh body")
    original3070=parent.replace(old["f64ad_precise_tanh_word"],old_tanh,1)
    need(pin(original3070)==ORIGINAL3070,"all original3070 bytes recovered by whole tanh inverse")
    isolated_elementary,isolated_elementary_proof=f64.compose(original3070,fdir/"basis")
    need(pin(isolated_elementary)==ELEMENTARY3089,"independent original3089 entire-source reconstruction")
    replacements,added,f64_proof=f64.derive(functions(public_source),fdir/"basis")
    middle,f64_join=join(public_source,replacements,added,sorted(added))
    need(len(functions(middle))==3100,"full public-plus-elementary3100 census")
    rdir=HERE.parent/"rankn_matmul_current3082_v1"
    rank=module(rdir/"compose.py","unified3112_rankn")
    isolated_added,isolated_replacements,isolated_rank_proof=rank.derive({n:b.decode() for n,b in old.items()},rdir)
    isolated_rank,isolated_rank_join=join(parent,{n:b.encode() for n,b in isolated_replacements.items()},
                                       {n:b.encode() for n,b in isolated_added.items()},list(isolated_added))
    need(pin(isolated_rank)==RANK3082,"independent original3082 entire-source reconstruction")
    rank_added,rank_replacements,rank_proof=rank.derive({n:b.decode() for n,b in functions(middle).items()},rdir)
    source,rank_join=join(middle,{n:b.encode() for n,b in rank_replacements.items()},
                         {n:b.encode() for n,b in rank_added.items()},list(rank_added))
    after=functions(source)
    changed=[n for n in old if old[n]!=after[n]];added_names=[n for n in after if n not in old]
    expected_changed={"command",*f64.WRAPPED,*rank.REPLACED}
    need(len(after)==3112 and len(added_names)==42 and set(changed)==expected_changed and len(changed)==11,"full unified3112 source population and eleven changed whole functions")
    need(all(after[n]==b for n,b in old.items() if n not in expected_changed),"all3059 other base functions unchanged")
    need(after["f64ad_precise_tanh_word"]==old["f64ad_precise_tanh_word"],"current table-derived tanh retained whole")
    inverse=source
    for n in added_names:
        need(inverse.count(after[n])==1,"complete added body removal "+n);inverse=inverse.replace(after[n],b"",1)
    for n in changed:
        need(inverse.count(after[n])==1,"complete changed body removal "+n);inverse=inverse.replace(after[n],old[n],1)
    need(inverse==parent,"all grandparent bytes restored across the complete three-increment join")
    common=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","unified3112_common")
    need(common.ROOT==ROOT,"unchanged relative checker root")
    structure=common.structural(public_source,source)
    checker=module(ROOT/common.CHECKER,"unified3112_complete_source_checker")
    for n,body in after.items():checker.check_function(n,body)
    parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","unified3112_strict_parser")
    parsed=parser.parse_source(source);parsed_parent=parser.parse_source(parent)
    need(parsed["definitions"]==after and parsed_parent["definitions"]==old and
         not parsed["imports"] and not parsed["exports"] and not parsed_parent["imports"] and not parsed_parent["exports"],"whole strict production envelopes")
    calls=module(rdir/"basis-call-checker.py","unified3112_call_dag")
    external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in after.items()})
    closure,closure_external=common.closure(after,changed+added_names,checker.external(old))
    original_f64_checker=module(fdir/"compose.py","unified3112_f64_readonly_contract")
    readonly={}
    forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',
               b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
    for root in original_f64_checker.READONLY_ROOTS:
        reachable,ex=common.closure(after,[root],set())
        need(not ex and all(not any(token in after[n] for token in forbidden) for n in reachable),"unchanged full read-only admission requirement "+root)
        readonly[root]=reachable
    need(read(parent_path)==parent and read(HERE/"inputs-lock.json")==lock_raw and all(pin(read(p))==v for p,v in inputs.items()),"all complete frozen inputs unchanged")
    report=dict(schema="heptatorch.unified3112.source-admission.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),functions=3112,changed_functions=changed,added_functions=added_names,
        unchanged_base_functions=3059,complete_parent_inverse=True,inputs=inputs,
        standalone_reconstructions=dict(public3081=PUBLIC,original3070=ORIGINAL3070,f64elementary3089=ELEMENTARY3089,rankn3082=RANK3082),
        public_source_admission=public_proof,f64_elementary_derivation=f64_proof,f64_elementary_join=f64_join,
        rankn_derivation=rank_proof,rankn_join=rank_join,structure=structure,
        all3112_function_SSA_blocks_checked=True,exact_external_calls=external,
        strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,
        readonly_admission_closures=readonly,all_complete_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return source,report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,report=compose(a.parent)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    bodies=functions(source)
    (a.output/"complete-delta.hepta").write_bytes(b"".join(bodies[n] for n in report["changed_functions"]+report["added_functions"]))
    print(json.dumps({k:report[k] for k in ("status","parent","source","functions","unchanged_base_functions","complete_parent_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
