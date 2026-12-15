#!/usr/bin/env python3
"""Read every custody byte and boundary row; report discrepancies without guessing a formula."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from support import (document,geometry,identity,input_words,load,nan16,nan32,need,
                     producer_inventory,read,save,sha,words)
from collect import ENVIRONMENT,ENVIRONMENT_SHA,PROBE,SUPERVISOR,SUPERVISOR_SHA,clean_process

OPERATIONS=("sum_dtype32","widened_sum","add","zero_add","zero_add_zero",
            "reverse_zero_add","reverse_zero_add_zero")


def raw_words(value,width,count):
    need(type(value) is str and re.fullmatch("[0-9a-f]*",value)
         and len(value)==2*width*count,"complete explicit little-endian raw words")
    return words(value,width)


def verify_custody(directory):
    report=document(read(directory/"report.json"))
    need(report["schema"]=="heptatorch.zero-stride-length2.reference-custody.v1"
         and report["status"]=="PASS_COMPLETE_PRIVATE_LENGTH2_BOUNDARY_COLLECTION"
         and report["complete_private_custody"] is True and report["fresh_torch_execution"] is True
         and report["all_inputs_unchanged"] is True and report["native_executed"] is False,
         "complete actual private boundary collection")
    before=document(read(directory/"installation-before.json"))
    after=document(read(directory/"installation-after.json"))
    need(before==after==report["installation"]
         and before["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and before["wheel_members"]==12567 and before["wheel_member_bytes"]==751277549,
         "all private wheel and installed bytes before and after")
    flags=("complete_wheel_member_bytes_and_modes_verified",
        "original_immutable_member_and_installed_mode_predicates_used","all_regular_files",
        "all_single_link","all_private_inodes_unique","public_installation_not_reused")
    need(all(before[name] is True for name in flags),"all original installation predicates")
    need(before["copied_manifest_sha256"]==report["copied_manifest_identity"]["sha256"],"whole independent copy manifest")
    need(report["external_sources"][ENVIRONMENT]["sha256"]==ENVIRONMENT_SHA
         and report["external_sources"][SUPERVISOR]["sha256"]==SUPERVISOR_SHA,"whole original verifier and supervisor pins")
    sources=producer_inventory()
    need(report["source_files"]==sources,"all current reference producers equal admitted source")
    stage=directory/"producer"
    need({str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file()}==set(sources),"complete staged source population")
    for name,pin in sources.items():
        need(identity(stage/name)==pin,"every complete staged producer")
    root,prefix,wheel,copied=(Path(report[k]) for k in ("repository","prefix","wheel","copied_manifest"))
    base=["/usr/bin/env","ATEN_CPU_CAPABILITY=avx2","OMP_NUM_THREADS=1","MKL_NUM_THREADS=1",
          "OPENBLAS_NUM_THREADS=1",str(prefix/"bin/python3.12"),"-I","-B"]
    labels=["installation-before","private-interpreter","reference","installation-after"]
    need([r["stage"] for r in report["processes"]]==labels,"exact complete custody sequence")
    reference=document(read(directory/"reference/report.json"))
    receipts=[]
    for label,row in zip(labels,report["processes"]):
        path=directory/"processes"/label/"runner.json"
        need(Path(row["receipt"])==path and identity(path)==row["receipt_identity"],"complete actual process receipt")
        receipt=document(read(path))
        clean_process(receipt,path.parent)
        stdout=document(read(path.parent/"runner.stdout"))
        if label.startswith("installation-"):
            tail=[str(root/ENVIRONMENT),"--prefix",str(prefix),"--wheel",str(wheel),
                  "--copied-manifest",str(copied),"--output",str(directory/(label+".json"))]
            need(stdout==before,"entire actual verifier stdout")
        elif label=="private-interpreter":
            tail=["-c",PROBE,str(prefix)]
            need(stdout["status"]=="PASS_PRIVATE_INTERPRETER"
                 and Path(stdout["python"])==prefix/"bin/python3.12"
                 and Path(stdout["prefix"])==Path(stdout["base_prefix"])==prefix
                 and all(Path(p).is_relative_to(prefix) for p in stdout["paths"])
                 and stdout["isolated"] is True and stdout["no_bytecode"] is True,"actual confined interpreter")
        else:
            tail=[str(stage/"reference.py"),"--prefix",str(prefix),"--output",str(directory/"reference")]
            need(stdout==dict(status="PASS_FRESH_LENGTH2_BOUNDARY_REFERENCE_ONLY",observations=29920,
                observations_sha256=reference["observations"]["sha256"]),"complete actual reference stdout")
            need(reference["pid"]==receipt["pid"],"actual observed child identity")
        need(receipt["argv"]==base+tail,"exact actual collection command")
        receipts.append(dict(stage=label,identity=identity(path),receipt=receipt))
    need(reference==report["reference"] and identity(directory/"reference/report.json")==report["reference_report_identity"],"whole actual reference report")
    need(reference["schema"]=="heptatorch.zero-stride-length2.reference.v1"
         and reference["status"]=="PASS_FRESH_LENGTH2_BOUNDARY_REFERENCE_ONLY"
         and reference["torch_version"]=="2.15.0+cpu" and reference["cpu_capability"]=="AVX2"
         and reference["threads"]==1 and reference["python"]==str(prefix/"bin/python3.12")
         and reference["prefix"]==reference["base_prefix"]==str(prefix)
         and all(Path(p).is_relative_to(prefix) for p in reference["paths"])
         and reference["isolated"] is True and reference["no_bytecode"] is True,
         "actual fixed reference runtime")
    need(reference["sources"]=={name:sources[name] for name in ("cases.json","reference.py")}
         and reference["cases"]==sources["cases.json"] and reference["pair_count"]==2720
         and reference["layouts"]==11 and reference["observations_count"]==29920
         and reference["all_input_bytes_metadata_versions_unchanged"] is True
         and reference["base_grad_never_written"] is True and reference["native_executed"] is False
         and reference["original24_modified"] is False and reference["denormal_mode_modified"] is False
         and reference["formula_equivalence_assumed"] is False,"exact recorded population and scope")
    need(identity(directory/"reference/progress.jsonl")==reference["progress"],"complete actual progress stream")
    return report,reference,receipts


def analyze(directory):
    directory=Path(directory).resolve(strict=True)
    custody,reference,receipts=verify_custody(directory)
    corpus=document(read(HERE/"cases.json"))
    need(corpus==load(HERE/"casegen.py","length2_fixed_cases").corpus(),"fixed generated raw-word corpus")
    raw=read(directory/"reference/observations.jsonl")
    need(identity(directory/"reference/observations.jsonl")==reference["observations"],"entire actual boundary stream")
    lines=raw.splitlines()
    need(len(lines)==29920 and raw.endswith(b"\n"),"all complete observation rows")
    buckets={}
    baseline={}
    cross_layout=[]
    index=0
    for dtype_spec in corpus["dtypes"]:
        dtype=dtype_spec["dtype"]
        torch_dtype="torch.float16" if dtype=="Half" else "torch.bfloat16"
        for layout in corpus["layouts"]:
            geom=geometry(layout)
            g,z,offset=layout["groups"],layout["zero_axis"],layout["offset"]
            key=dtype+"/"+layout["id"]
            bucket=dict(rows=0,gradient_comparisons={},nan_priority32={},nan_priority16={},
                        cast16_nan_words={},negative_zero_pair_outputs={},nonuniform_lanes=[])
            buckets[key]=bucket
            for pair in dtype_spec["pairs"]:
                row=document(lines[index])
                need(row["index"]==index and row["dtype"]==dtype and row["pair"]==pair
                     and row["layout"]==layout,"whole fixed pair/layout order")
                need(row["inputs_before"]==row["inputs_after"] and row["seed_storage_distinct_from_base"] is True
                     and row["gradient_storage_distinct_from_inputs"] is True and row["base_grad_is_none"] is True,
                     "original input state and independent ownership observations")
                before=row["inputs_before"]
                need(set(before)=={"base","view","seed"},"complete three inputs")
                logical,physical=input_words(pair,layout)
                for name,shape,stride,count in (("base",geom["base_shape"],[2*g+offset]*4+[1],2*g+offset),
                    ("view",geom["view_shape"],geom["view_stride"],2*g),
                    ("seed",geom["view_shape"],geom["seed_stride"],2*g)):
                    state=before[name]
                    need(state["dtype"]==torch_dtype and state["shape"]==shape and state["stride"]==stride
                         and state["numel"]==count and state["version"]==0
                         and state["storage_nbytes"]==len(bytes.fromhex(state["storage_raw"])),"all input metadata")
                    need(state["requires_grad"] is (name!="seed") and state["is_leaf"] is (name!="view")
                         and state["has_base"] is (name!="base")
                         and state["grad_fn"]==("AsStridedBackward0" if name=="view" else None),"all input AD metadata")
                    need(state["storage_offset"]==(offset if name=="view" else 0),"all input offsets")
                    need(raw_words(state["logical_raw"],2,count)==(logical if name=="seed" else [0]*count),"every logical input word")
                    need(raw_words(state["storage_raw"],2,len(physical) if name=="seed" else 2*g+offset)
                         ==(physical if name=="seed" else [0]*(2*g+offset)),"every whole input storage word")
                outputs=row["outputs"]
                need(set(outputs)=={"gradient","typed_sum","typed_keepdim","widened_seed"}
                     |set(OPERATIONS)|{op+"_cast16" for op in OPERATIONS},"whole result population")
                for name,shape,count in (("gradient",geom["base_shape"],2*g+offset),
                     ("typed_sum",geom["reduction_shape"],g),
                     ("typed_keepdim",geom["view_shape"][:z]+[1]+geom["view_shape"][z+1:],g)):
                    state=outputs[name]
                    need(state["dtype"]==torch_dtype and state["shape"]==shape and state["numel"]==count
                         and state["requires_grad"] is False and state["is_leaf"] is True
                         and state["grad_fn"] is None and type(state["version"]) is int and state["version"]>=0
                         and state["storage_offset"]==0,
                         "complete noAD result metadata")
                    raw_words(state["logical_raw"],2,count)
                    need(state["storage_raw"]==state["logical_raw"] and state["storage_nbytes"]==2*count,
                         "whole contiguous result storage bytes")
                gradient=raw_words(outputs["gradient"]["logical_raw"],2,2*g+offset)
                need(gradient[:offset]==[0]*offset and gradient[offset+g:]==[0]*g,"all untouched base slots are positive zero")
                target=gradient[offset:offset+g]
                candidates={"typed_sum":raw_words(outputs["typed_sum"]["logical_raw"],2,g),
                            "typed_keepdim":raw_words(outputs["typed_keepdim"]["logical_raw"],2,g)}
                widened=raw_words(outputs["widened_seed"],4,2*g)
                a32,b32=(widened[0],widened[1]) if z==4 else (widened[0],widened[g])
                need(widened==([a32,b32]*g if z==4 else [a32]*g+[b32]*g),"all widened identical pair inputs")
                outputs32={op:raw_words(outputs[op],4,g) for op in OPERATIONS}
                for op in OPERATIONS:
                    candidates[op+"_cast16"]=raw_words(outputs[op+"_cast16"],2,g)
                for name,value in candidates.items():
                    result=bucket["gradient_comparisons"].setdefault(name,dict(mismatch_rows=[],mismatch_lanes=0))
                    lanes=[i for i,(a,b) in enumerate(zip(target,value)) if a!=b]
                    if lanes:
                        result["mismatch_rows"].append(dict(pair=pair["id"],lanes=lanes))
                        result["mismatch_lanes"]+=len(lanes)
                for name,values in {"gradient":target,**candidates,**outputs32}.items():
                    if len(set(values))>1:
                        bucket["nonuniform_lanes"].append(dict(pair=pair["id"],result=name,
                                                              words=[format(v,"x") for v in values]))
                baseline_key=(dtype,pair["id"])
                if layout["id"]=="inner1":
                    baseline[baseline_key]=target[0]
                elif any(v!=baseline[baseline_key] for v in target):
                    cross_layout.append(dict(dtype=dtype,pair=pair["id"],layout=layout["id"],
                        scalar_word=f"{baseline[baseline_key]:04x}",words=[f"{v:04x}" for v in target]))
                if pair["group"]=="two_nan_cross":
                    for name,values in outputs32.items():
                        hist=bucket["nan_priority32"].setdefault(name,Counter())
                        for value in values:
                            first=nan32(a32) and value==(a32|0x00400000)
                            second=nan32(b32) and value==(b32|0x00400000)
                            label=("both" if first and second else "first_only" if first else "second_only" if second
                                   else "neither" if nan32(value) else "not_nan")
                            hist[label]+=1
                    qa=int(pair["a"],16)|(0x0200 if dtype=="Half" else 0x0040)
                    qb=int(pair["b"],16)|(0x0200 if dtype=="Half" else 0x0040)
                    for name,values in {"gradient":target,**candidates}.items():
                        hist=bucket["nan_priority16"].setdefault(name,Counter())
                        for value in values:
                            first,second=value==qa,value==qb
                            label=("both" if first and second else "first_only" if first else "second_only" if second
                                   else "neither" if nan16(value,dtype) else "not_nan")
                            hist[label]+=1
                for name,values in {"gradient":target,**candidates}.items():
                    hist=bucket["cast16_nan_words"].setdefault(name,Counter())
                    for value in values:
                        if nan16(value,dtype):
                            hist[f"{value:04x}"]+=1
                    if pair["a"]==pair["b"]=="8000":
                        bucket["negative_zero_pair_outputs"][name]=[f"{v:04x}" for v in values]
                bucket["rows"]+=1
                index+=1
    need(index==29920 and len(buckets)==22 and all(b["rows"]==1360 for b in buckets.values()),"all original boundary rows consumed")
    progress=[document(line) for line in read(directory/"reference/progress.jsonl").splitlines()]
    need(len(progress)==22 and [p["observations"] for p in progress]==list(range(1360,29921,1360)),"all complete observer stages")
    return dict(schema="heptatorch.zero-stride-length2.boundary-analysis.v1",
        status="PASS_COMPLETE_PRIVATE_BOUNDARY_RECORD_AND_ANALYSIS",collection=str(directory),
        collection_report=identity(directory/"report.json"),reference=reference,
        actual_processes=receipts,observations_count=index,all_rows_consumed=True,
        buckets=buckets,cross_layout_gradient_differences=cross_layout,
        native_executed=False,formula_equivalence_assumed=False,original24_modified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site record reader")
    result=analyze(args.collection)
    save(args.output,result)
    print(json.dumps(dict(status=result["status"],observations=result["observations_count"],
        cross_layout_gradient_differences=len(result["cross_layout_gradient_differences"])),sort_keys=True),flush=True)


if __name__=="__main__":
    main()
