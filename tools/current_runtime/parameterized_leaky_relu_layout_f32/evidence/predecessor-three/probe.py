#!/usr/bin/env python3
"""Selected actual LeakyReLU overlap probe; not the inherited 9672-case qualification."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

ROOT=Path("/home/qq/heptatorch-work/20261209-4aeb/HeptaTorch")
HERE=Path(__file__).resolve().parent
def load(path,name,expected):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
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

def main():
    ap=argparse.ArgumentParser()
    for name in ("build","second-build","original-source","output"):
        ap.add_argument("--"+name,type=lambda v:Path(v).absolute(),required=True)
    ap.add_argument("--indices",default="183,184,185")
    args=ap.parse_args()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert Path.cwd().resolve()==ROOT
    args.output.mkdir(parents=True,exist_ok=False)
    sys.pycache_prefix=str(args.output/"NO_BYTECODE_CACHE")
    q=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","leaky_overlap_frozen_helpers",
        "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539")
    p=load(ROOT/"tools/current_runtime/canonical1009_activations/project.py","leaky_overlap_1009_source",
        "ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419")
    primary=HERE/"oracle-Activation.cpp";primary_raw=primary.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(primary_raw)).encode()+b"\0"+primary_raw).hexdigest()=="80cf707dfebd11e6bd08fd130ce9bc750f5686f2"
    def source_admission(original,actual):
        bound={}
        def bind(path,digest=None):
            path=Path(path).resolve();raw=p.read(path,digest)
            assert path not in bound or bound[path]==raw
            bound[path]=raw;return raw
        ancestor,proof=p.verify_source(actual,bind)
        elu=p.component("elu")
        assert original==elu.original().apply_extension(p.recover972(actual))
        assert proof["canonical800_source_sha256"]==q.sha(ancestor)
        bind(Path(__file__).resolve());bind(primary)
        for name in ("source-contract.json","backward.hepta","forward.hepta","phase.hepta","qualify.py"):
            bind(ROOT/"tools/current_runtime/parameterized_leaky_relu_f32"/name)
        for path,raw in bound.items():assert p.read(path,q.sha(raw))==raw
        return dict(proof,source_inputs={str(path):q.sha(raw) for path,raw in bound.items()},
                    selected_operation_wire=65541,selected_operation_graph=62,
                    original_elu_ancestor_sha256=q.sha(original))
    state=q.admit(args,args.output,source_admission)
    torch=q.start_oracle(state,args.output)
    assert q.ELU==65545
    q.ELU=65541
    all_specs=state["cases_module"].cases()
    indices=list(range(len(all_specs))) if args.indices=="all" else [int(x) for x in args.indices.split(",")]
    assert indices and len(indices)==len(set(indices)) and all(0<=i<len(all_specs) for i in indices)
    specs=[all_specs[i] for i in indices]
    q.dump(args.output/"selected-cases.json",specs)
    ctx=state["ctx"];owners=state["q"].Owners(args.output)
    Capture=state["q"].capture_session_class(ctx["wire"])
    rows=[];processes=[]
    with (args.output/"reference.jsonl").open("x") as refs:
        for spec in specs:
            expected=observe(q,torch,spec);q.write_row(refs,expected)
            q.dump(args.output/"current-case.json",spec)
            native=Capture(args.build/"heptatorch",args.output/("native-%04d"%spec["index"]),owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            row={"index":spec["index"],"shape":spec["shape"],"input_strides":spec["input_strides"],
                 "seed_strides":spec["seed_strides"],"slope_u64":spec["alpha_u64"],
                 "expected_contribution_strides":expected["contribution"]["strides"]}
            try:
                row["comparison"]=q.run_focused(spec,expected,native,ctx,args.output)
                row["status"]="MATCH"
            except AssertionError as exc:
                row.update(status="DIFFERENCE",exception=repr(exc),traceback=traceback.format_exc())
                tb=exc.__traceback__
                while tb:
                    if tb.tb_frame.f_code.co_name=="run_focused":
                        local=tb.tb_frame.f_locals
                        if "gradient" in local:
                            row["native_root_gradient_hex"]=local["gradient"]["payload"].hex()
                            row["reference_root_gradient_hex"]=expected["root_gradient"]["logical_hex"]
                    tb=tb.tb_next
            q.finish_session(native,ctx,args.output,processes,"selected-leaky-overlap-probe",spec["index"],1)
            rows.append(row);q.dump(args.output/"comparison-rows.json",rows)
            q.dump(args.output/"owners.json",owners.records)
            print(json.dumps({k:row[k] for k in ("index","status","shape","input_strides","seed_strides")}),flush=True)
    custody=q.finish_oracle(state,args.output)
    differences=[r for r in rows if r["status"]!="MATCH"]
    result=dict(schema="heptatorch.parameterized-leaky-overlap-selected-probe.v1",
        status="OBSERVED_NATIVE_DIFFERENCES" if differences else "NO_DIFFERENCE_IN_SELECTED_PROBE",
        source_sha256=state["built"]["source_sha256"],native_sha256=state["built"]["native_sha256"],
        selected_operation_wire=65541,selected_operation_graph=62,selected_cases=len(rows),
        differences=len(differences),rows=rows,source_admission=state["source_admission"],
        oracle_provenance=state["provenance"],source_inputs=state["sources"],
        processes=processes,frames=sum(r["frames"] for r in processes),owners=owners.records,
        evidence_files=q.evidence_manifest(args.output),**custody,
        inherited_9672_matrix_executed=False,full_matrix_qualified=False,
        native_executed=True,Torch_executed=True,full_pytorch_rewrite_complete=False)
    q.dump(args.output/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","selected_cases","differences","frames","source_sha256","native_sha256")}),flush=True)

if __name__=="__main__":
    main()
