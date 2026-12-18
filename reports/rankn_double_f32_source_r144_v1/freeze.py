#!/usr/bin/env python3
"""Freeze the requested literal double-matmul population; no native/Torch execution."""
import argparse,ast,hashlib,importlib.util,json,stat
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete basis")
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete basis");return b
def jsonbytes(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def changed(source,edits):
    original=source.decode();derived=original
    for before,after in edits:
        need(derived.count(before)==1 and before!=after,"unique source change")
        derived=derived.replace(before,after,1)
    proof=dict(original=pin(source),derived=pin(derived),edits=[dict(before=a,after=b,count=1) for a,b in edits],complete_original_source_inverse=True)
    restored=derived
    for e in reversed(proof["edits"]):
        need(restored.count(e["after"])==e["count"],"unique full inverse")
        restored=restored.replace(e["after"],e["before"])
    need(restored==original,"entire original recovered");return derived.encode(),proof
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--native-basis",type=Path,required=True);p.add_argument("--reference-basis",type=Path,required=True);p.add_argument("--checker",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    checker=read(a.checker);need(pin(checker)==dict(bytes=7969,sha256="e29105c9e5b38f6ff787a124ce428a4803451c54d30a83e29a2ede690e5e7579"),"complete frozen source-only checker");ast.parse(checker)
    original={}
    for kind,root,n in (("native",a.native_basis,31),("reference",a.reference_basis,22)):
        files={x.relative_to(root).as_posix():read(x) for x in sorted(root.rglob("*")) if x.is_file()}
        need(len(files)==n and not any(x.is_symlink() for x in root.rglob("*")),"entire original source inventory")
        for name,b in files.items():
            if name.endswith(".py"):ast.parse(b)
        original[kind]=files
    ref_index=json.loads(original["reference"]["source-index.json"]);need(pin(original["reference"]["source-index.json"])==dict(bytes=3026,sha256="b07aa6f08ce10ec4d094ab87d2810f7298f018d59c9de4b5faef4dde963fde7c"),"exact original fixed-v3 source index")
    for n,w in ref_index["files"].items():need(pin(original["reference"][n])==w,"whole original fixed-v3 input "+n)
    need(pin(original["native"]["probe.py"])==dict(bytes=15055,sha256="b10665b8066e0175188d2bf07ef91d489ee79f0749746fe21748c57a1da66700"),"whole original native probe")
    need(original["native"]["cases.json"]==original["reference"]["cases.json"],"same original unary16 population basis")
    cases=[]
    vals={"a":[.125,-.25,.5,.75],"b":[.25,-.5,.125,.75],"c":[-.375,.625,.5,-.25],"d":[.75,-.125,.25,-.5]}
    topologies={"left":[("m","a","b"),("y","m","c")],"right":[("m","b","c"),("y","a","m")],"shared":[("m","a","b"),("y","m","m")],"two":[("m","a","b"),("n","c","d"),("y","m","n")]}
    leaves={"left":["a","b","c"],"right":["a","b","c"],"shared":["a","b"],"two":["a","b","c","d"]}
    for rank in (5,64):
        shape=[1]*(rank-2)+[2,2]
        for topology in ("left","right","shared","two"):
            for opcode in (57,58):
                cases.append(dict(name="rank%d_f32_double_%s_backward%d"%(rank,topology,opcode),rank=rank,topology=topology,backward_opcode=opcode,inputs={n:dict(dtype=0,requires=1,shape=shape,values=vals[n]) for n in leaves[topology]},seed=dict(dtype=0,requires=0,shape=shape,values=[.5,-.25,.75,-1]),operations=[dict(kind="matmul",name=n,a=x,b=y) for n,x,y in topologies[topology]]))
    plan=dict(schema="heptatorch.rankn-double-f32.literal-probes.v1",purpose="Independent double-matmul population: exact literal inputs only; real native and fixed-Torch execution pending",expected_numeric_outputs_computed=False,reference_values_embedded=False,cases=cases);case_bytes=jsonbytes(plan)
    native=original["native"];ref=original["reference"]
    before_population="""    need(plan['schema'] == 'heptatorch.rankn-nonleaf-f32.literal-probes.v1' and len(plan['cases']) == 16,
         'complete frozen F32 graph population')
    need({(c['rank'], c['unary_operation'], c['order'], c['backward_opcode']) for c in plan['cases']} ==
         {(r, u, d, b) for r in (5, 64) for u in (14, 15) for d in ('prefix', 'suffix') for b in (57, 58)} and
         all(c['seed']['dtype'] == 0 and all(v['dtype'] == 0 for v in c['inputs'].values()) for c in plan['cases']),
         'all exact F32 ranks, unary directions and both backward ABIs')"""
    after_population="""    need(plan['schema'] == 'heptatorch.rankn-double-f32.literal-probes.v1' and len(plan['cases']) == 16,
         'complete frozen F32 double-matmul population')
    need({(c['rank'], c['topology'], c['backward_opcode']) for c in plan['cases']} ==
         {(r, t, b) for r in (5, 64) for t in ('left', 'right', 'shared', 'two') for b in (57, 58)} and
         all(c['seed']['dtype'] == 0 and all(v['dtype'] == 0 for v in c['inputs'].values()) for c in plan['cases']),
         'all exact F32 ranks, double-matmul topologies and both backward ABIs')"""
    native_probe,np=changed(native["probe.py"],[
        ("    args = parser.parse_args()\n","    args = parser.parse_args()\n    load(HERE / 'source-proof.py', 'double_matmul_complete_source_proof').verify(HERE)\n"),
        (before_population,after_population),
        ("heptatorch.rankn-nonleaf-f32.retained-both-backward.actual-probe.v1","heptatorch.rankn-double-f32.retained-both-backward.actual-probe.v1")])
    worker,wp=changed(ref["worker.py"],[
        ('heptatorch.rankn-nonleaf-f32-fixed16.reference-source.v2','heptatorch.rankn-double-f32-fixed16.reference-source.v1'),
        ('    rows[str(HERE/"source-index.json")]=pin(raw)\n    return pin(raw),rows','    rows[str(HERE/"source-index.json")]=pin(raw)\n    load(HERE/"source-proof.py","double_matmul_complete_source_proof").verify(HERE)\n    return pin(raw),rows'),
        ('heptatorch.rankn-nonleaf-f32.literal-probes.v1','heptatorch.rankn-double-f32.literal-probes.v1'),
        ('all unchanged original 16 literal probes','all frozen independent double-matmul16 literal probes'),
        ('heptatorch.rankn-nonleaf-f32-fixed16.actual-fixed-Torch.v2','heptatorch.rankn-double-f32-fixed16.actual-fixed-Torch.v1'),
        ('heptatorch.rankn-nonleaf-f32.actual-fixed-reference.v2','heptatorch.rankn-double-f32.actual-fixed-reference.v1')])
    coordinator,rp=changed(ref["run.py"],[
        ('heptatorch.rankn-nonleaf-f32-fixed16.actual-fixed-custody-suite.v2','heptatorch.rankn-double-f32-fixed16.actual-fixed-custody-suite.v1'),
        ('        dtype_inverse_raw=T.read(HERE/"dtype-observer-inverse.json")','        load(HERE/"source-proof.py","double_matmul_complete_source_proof").verify(HERE)\n        dtype_inverse_raw=T.read(HERE/"dtype-observer-inverse.json")'),
        ('            derived=T.read(HERE/name);basis=T.read(HERE/("basis-f32-v1-"+name))','            derived=T.read(HERE/("basis-unary16-worker.py" if name=="worker.py" else name));basis=T.read(HERE/("basis-f32-v1-"+name))')])
    README_native=b"""# F32 rank-N double-matmul source capsule
Sixteen independent literal cases cover rank5/rank64, left/right/shared/two-inner matmul graphs, and backward57/58. Every tensor is contiguous F32 with leading singleton dimensions and a2x2 matrix; all input leaves require gradients. Explicit seeds and input values are fixed dyadic literals. No expected numerical output is computed or embedded.

The entire original native observe function, owner.py, and all underlying Tensor/Storage/Version/Saved/Owner assertions remain byte-identical. Both backward cycles, held first-cycle gradients, clearing/rebinding, complete partial58 node/leaf counts, after-free protocol responses, full Owner rollback, and final cleanup remain unchanged. Only the main population/schema and source-proof invocation change. Every original31 file is retained, with changed basis files under explicit basis-unary16 names. All old inverse records stay unchanged and are validated against their original endpoints.

Run source-proof.py with --source and --report for a source-only admission. The source index and separate complete runner index bind every file. Actual native/Torch execution and numerical qualification are pending. This population does not qualify arbitrary shapes, strides, broadcast, or additional graph topologies.
"""
    README_ref=b"""# Actual fixed-Torch reference source for F32 double-matmul16
This is a new16-case population, not the old unary16 observation. It preserves the complete old driver.py and actual-dtype original-reference.py byte for byte. The original11 provenance predicates, original private lock, full before/after custody, actual argv/PID, zero extra process audit, RNG checks and complete stream checks remain in place.

The original dtype worker inverse now validates its frozen basis-unary16-worker.py endpoint. A separate whole-source double inverse proves the new worker/run changes; coordinator-dtype and older F32/F64 inverses remain unchanged and are validated independently. original_observe_unchanged remains False, and the actual-dtype/original13-fields/original11 declarations remain truthful.

Native and reference cases.json are identical literal inputs, with no expected tensor values. Source admission runs no native code and imports no Torch. Run source-proof.py --source PACKAGE --report NEW_REPORT for the full source gate. Actual fixed reference execution is pending and must use the original isolated coordinator with the explicit new source-manifest SHA.
"""
    results={};a.output.mkdir(parents=True,exist_ok=False)
    for kind in ("native","reference"):
        old=original[kind];files=dict(old);changed_names=["README.md","cases.json"]+(["probe.py"] if kind=="native" else ["worker.py","run.py","source-index.json"])
        mapping={n:("basis-unary16-"+n if n in changed_names else n) for n in old}
        for n in changed_names:files[mapping[n]]=old[n]
        files["basis-unary16-package-index.json"]=jsonbytes({n:pin(b) for n,b in old.items()})
        files["cases.json"]=case_bytes;files["source-proof.py"]=checker
        if kind=="native":files["probe.py"]=native_probe;files["README.md"]=README_native;inverse_files={"probe.py":np}
        else:files["worker.py"]=worker;files["run.py"]=coordinator;files["README.md"]=README_ref;inverse_files={"worker.py":wp,"run.py":rp}
        proof=dict(schema="heptatorch.rankn-double-f32.complete-source-inverse.v1",kind=kind,basis_files=mapping,basis_files_changed=changed_names,files=inverse_files,whole_population_replacement=dict(original=pin(old["cases.json"]),derived=pin(case_bytes),basis=mapping["cases.json"]),expected_numeric_outputs_computed=False,numeric_fields_or_lifecycle_assertions_weakened=False,original_tensor_observer_and_native_observe_unchanged=True,new_population_not_original_unary16=True,original_reference_dtype_chain_preserved=True,native_executed=False,Torch_executed=False,numerically_qualified=False)
        files["double-source-inverse.json"]=jsonbytes(proof)
        files.pop("source-index.json",None)
        index=dict(schema=("heptatorch.rankn-double-f32.native-source.v1" if kind=="native" else "heptatorch.rankn-double-f32-fixed16.reference-source.v1"),kind=kind,files={n:pin(b) for n,b in sorted(files.items())})
        files["source-index.json"]=jsonbytes(index)
        directory=a.output/"tests"/("rankn_double_f32_probe_v1" if kind=="native" else "rankn_double_f32_fixed16_v1");directory.mkdir(parents=True,exist_ok=False)
        for n,b in sorted(files.items()):
            p=directory/n;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as f:f.write(b)
            p.chmod(0o644)
        sp=importlib.util.spec_from_file_location("double_source_proof_"+kind,directory/"source-proof.py");m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
        report=m.verify(directory);(a.output/(kind+"-source-admission.json")).write_bytes(jsonbytes(report))
        runner_index={n:pin(b) for n,b in sorted(files.items())};(a.output/(kind+"-complete-runner-index.json")).write_bytes(jsonbytes(runner_index))
        results[kind]=dict(path=str(directory),files=len(files),source_index=pin(files["source-index.json"]),complete_runner_index=pin(jsonbytes(runner_index)),admission=pin(jsonbytes(report)))
    for kind,root in (("native",a.native_basis),("reference",a.reference_basis)):
        for n,b in original[kind].items():need(read(root/n)==b,"all complete original sources unchanged")
    need((Path(results["native"]["path"])/"cases.json").read_bytes()==(Path(results["reference"]["path"])/"cases.json").read_bytes(),"new native/reference literal bytes identical")
    report=dict(schema="heptatorch.rankn-double-f32.freeze.r144.v1",status="PASS_SOURCE_ONLY",packages=results,literal_cases=pin(case_bytes),all_original_files_unchanged=True,original_native_observe_body_unchanged=True,original_reference_driver_and_actual_dtype_observer_unchanged=True,all_original_lifecycle_Owner_and_14_fields_preserved=True,all_original_reference_inverse_layers_verified=True,native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
    (a.output/"report.json").write_bytes(jsonbytes(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
