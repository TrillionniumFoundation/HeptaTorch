#!/usr/bin/env python3
"""Run unchanged full-byte layout assertions on actual LeakyReLU with strict custody.

The original720 geometry matrix is preserved byte-for-byte and four finite
cancellation inputs are appended. This does not replace the separate original9672
LeakyReLU qualification, and grants no result for that matrix.
"""
import argparse
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PROJECT="408be196e64b9ab753a3c9a1395a831d0e4f41476b839cab9277e26fa645a209"
HELPERS="83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
SOURCE="0f6a71e96a2b63f27f59d56b96167e2807307573cd987a4ab52c8842e9203ea2"
NATIVE="33ac90d9bffbbc07e8b06a7985f04c26cd784248f5f695173b1b537f06af1a33"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name,digest):
    raw=path.read_bytes();assert sha(raw)==digest
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def observe(q,torch,spec):
    root=q.tensor(torch,bytes.fromhex(spec["root_hex"])).requires_grad_()
    view=torch.as_strided(root,spec["shape"],spec["input_strides"],spec["input_offset"])
    seed_root=q.tensor(torch,bytes.fromhex(spec["seed_root_hex"]))
    seed=torch.as_strided(seed_root,spec["shape"],spec["seed_strides"],0)
    slope=struct.unpack("<d",struct.pack("<Q",spec["alpha_u64"]))[0]
    output=torch.nn.functional.leaky_relu(view,negative_slope=slope,inplace=False)
    contribution,=torch.autograd.grad(output,view,seed,retain_graph=True)
    view.retain_grad();output.backward(seed,retain_graph=True)
    assert q.logical_raw(root).hex()==spec["root_hex"] and root._version==view._version==0
    return dict(index=spec["index"],input=q.snapshot(view),seed=q.snapshot(seed),
        output=q.snapshot(output),contribution=q.snapshot(contribution),
        root_gradient=q.snapshot(root.grad),retained_gradient=q.snapshot(view.grad))
def source_admission(q,p,original,actual):
    bound={}
    def bind(path,digest=None):
        path=Path(path).resolve();raw=p.read(path,digest)
        assert path not in bound or bound[path]==raw
        bound[path]=raw;return raw
    canonical,proof=p.verify_source(actual,bind)
    parent=p.recover_parent(actual);previous=p.parent_module()
    assert original==previous.component("elu").original().apply_extension(previous.recover972(parent))
    assert proof["canonical800_source_sha256"]==sha(canonical)
    for name in ("qualify_layout.py","cases724.py","layout-observer-contract.json"):bind(HERE/name)
    locked=json.loads(bind(HERE/"layout-observer-contract.json"))
    for relative,digest in locked["repository_inputs"].items():bind(ROOT/relative,digest)
    for path,raw in bound.items():assert p.read(path,sha(raw))==raw
    assert sha(actual)==SOURCE
    return dict(proof,source_inputs={str(path):sha(raw) for path,raw in bound.items()},
                selected_operation_wire=65541,selected_operation_graph=62,
                original_elu_ancestor_sha256=sha(original))
def run(args):
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert Path.cwd().resolve()==ROOT
    args.output.mkdir(parents=True,exist_ok=False)
    sys.pycache_prefix=str(args.output/"NO_BYTECODE_CACHE")
    q=load(HERE.parent/"parameterized_elu_layout_f32/qualify.py","leaky_layout_actual_helpers",HELPERS)
    p=load(HERE/"project.py","leaky_layout_actual_project",PROJECT)
    locked=json.loads((HERE/"layout-observer-contract.json").read_bytes())
    assert locked["source_sha256"]==SOURCE and locked["native_sha256"]==NATIVE
    for relative,digest in locked["repository_inputs"].items():assert sha((ROOT/relative).read_bytes())==digest
    cm=load(HERE/"cases724.py","leaky_layout_actual_cases",locked["repository_inputs"][str((HERE/"cases724.py").relative_to(ROOT))])
    specs=cm.cases();assert len(specs)==724
    callback=lambda original,actual:source_admission(q,p,original,actual)
    state=q.admit(args,args.output,callback)
    assert state["built"]["source_sha256"]==SOURCE and state["built"]["native_sha256"]==NATIVE
    torch=q.start_oracle(state,args.output)
    assert q.ELU==65545;q.ELU=65541
    ctx=state["ctx"];owners=state["q"].Owners(args.output)
    Capture=state["q"].capture_session_class(ctx["wire"])
    q.dump(args.output/"cases.json",specs)
    processes=[];results=[];native=None
    try:
        with (args.output/"reference.jsonl").open("x") as refs,(args.output/"native.jsonl").open("x") as actuals:
            for first in range(0,len(specs),32):
                native=Capture(args.build/"heptatorch",args.output/("native-%04d"%first),owners)
                ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
                group=specs[first:first+32]
                for spec in group:
                    expected=observe(q,torch,spec);q.write_row(refs,expected)
                    q.dump(args.output/"current-case.json",spec)
                    row=q.run_focused(spec,expected,native,ctx,args.output)
                    results.append(row);q.write_row(actuals,row)
                q.finish_session(native,ctx,args.output,processes,"complete-leaky-layout724",first,len(group))
                native=None;gc.collect()
                q.dump(args.output/"owners.json",owners.records)
                print(json.dumps(dict(completed=len(results),declared=724)),flush=True)
        custody=q.finish_oracle(state,args.output)
        assert len(results)==724 and len(processes)==23
        report=dict(schema="heptatorch.parameterized-leaky-layout724.actual.v1",
            status="PASS_ACTUAL_LEAKY_LAYOUT724",cases=724,unchanged_geometry_cases=720,
            added_finite_cancellation_cases=4,source_sha256=SOURCE,native_sha256=NATIVE,
            source_admission=state["source_admission"],source_inputs=state["sources"],
            two_cold_builds_checked=state["two_cold_builds_checked"],
            original_eleven_provenance=state["provenance"],processes=processes,
            frames=sum(r["frames"] for r in processes),owners=owners.records,
            native_executed=True,Torch_executed=True,**custody,
            inherited_9672_matrix_executed=False,inherited_9672_PASS_transferred=False,
            all_full_byte_geometry_assertions_unmodified=True,
            complete_independent_readback_executed=False,full_pytorch_rewrite_complete=False)
        q.dump(args.output/"owners.json",owners.records)
        report["evidence_files"]=q.evidence_manifest(args.output)
        q.dump(args.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","cases","frames","source_sha256","native_sha256")}),flush=True)
        return report
    except BaseException:
        failure=dict(status="FAIL",completed=len(results),traceback=traceback.format_exc(),
            source_sha256=SOURCE,native_sha256=NATIVE,inherited_9672_matrix_executed=False)
        q.dump(args.output/"owners.json",owners.records)
        try:
            if native is not None and native.poll() is None:
                q.finish_session(native,ctx,args.output,processes,"failed-leaky-layout724",len(results),0)
            failure.update(q.finish_oracle(state,args.output))
        except BaseException:
            failure["failure_finalization_traceback"]=traceback.format_exc()
        q.dump(args.output/"failure.json",failure)
        raise
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","original-source","output"):
        ap.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
    run(ap.parse_args())
if __name__=="__main__":main()
