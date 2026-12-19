#!/usr/bin/env python3
"""Check whole source, original reference inverses and literal input mapping."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import stat

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def need(ok,message):
    if not ok:
        raise ValueError(message)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--actual-source",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    need(__debug__,"all explicit original control and source assertions")
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    for name,pin in lock["files"].items():
        path=HERE/name
        raw=path.read_bytes()
        info=path.lstat()
        need(stat.S_ISREG(info.st_mode) and info.st_nlink==1
             and stat.S_IMODE(info.st_mode)==pin["mode"]
             and len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],"complete frozen source "+name)
        if name.endswith(".py"):
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    inverses=json.loads((HERE/"derivation.json").read_bytes())
    for name,recipe in inverses["files"].items():
        old=(HERE/"basis"/name).read_bytes()
        derived=(HERE/name).read_bytes()
        need(sha(old)==recipe["original_sha256"] and sha(derived)==recipe["derived_sha256"],
             "complete old and new reference files")
        value=derived
        for row in reversed(recipe["edits"]):
            before,after=row["before"].encode(),row["after"].encode()
            need(value.count(after)==row["count"],"unique complete reference inverse")
            value=value.replace(after,before,row["count"])
        need(value==old,"entire original reference custody and checks recovered")
    old_half=runpy.run_path(str(HERE/"basis/half_neg/cases.py"))
    old_wide=runpy.run_path(str(HERE/"basis/wide_neg/cases.py"))
    new=runpy.run_path(str(HERE/"cases.py"))
    old_f64=runpy.run_path(str(HERE/"basis/f64-factory-cases.py"))
    need(len(old_half["CASES"])==371 and len(old_wide["CASES"])==405 and len(new["CASES"])==2,
         "original complete group and new independent reference populations")
    mappings=[]
    for case in (*new["CASES"],old_f64["CASE"]):
        dtype=case["native_dtype"]
        group,index,original=("wide_neg",404,old_wide) if dtype==4 else ("half_neg",369 if dtype==5 else 370,old_half)
        spec=original["CASES"][index]
        literal=original["raw_input"](spec["input"])
        need(spec["controls"] is True and spec["operation"]=="neg"
             and spec["input"]["dtype"]==dtype and spec["input"]["shape"]==[2]
             and spec["input"]["strides"] is None and spec["input"]["offset"]==0
             and spec["input"]["storage_count"]==2 and literal.hex()==case["factory"]["raw_hex"]
             and case["factory"]["requires_grad"] is True
             and case["original_expected_status"]==5,
             "all exact original factory control input bits, geometry and refusal")
        mappings.append(dict(group=group,index=index,name=spec["name"],dtype=dtype,
                             raw_bytes=len(literal),raw_sha256=sha(literal),
                             original_expected_status=5,reference_observed_here=False))
    contract=json.loads((HERE/"source-contract.json").read_bytes())
    before=args.actual_source.stat()
    raw=args.actual_source.read_bytes()
    after=args.actual_source.stat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(identity(before)==identity(after) and len(raw)==contract["source_bytes"]
         and sha(raw)==contract["source_sha256"],"complete unchanged actual retained800 source")
    text=raw.decode()
    marks=list(re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",text))
    need(len(marks)==3632,"complete current projection")
    bodies={m[1]:text[m.start():marks[i+1].start() if i+1<len(marks) else len(text)]
            for i,m in enumerate(marks)}
    for name,pin in contract["source_functions"].items():
        need(bodies[name]==pin["text"] and len(bodies[name].encode())==pin["bytes"]
             and sha(bodies[name].encode())==pin["sha256"],"entire current factory dependency "+name)
    report=dict(schema="heptatorch.original35.half-factory2-source-check.v1",
                status="PASS_COMPLETE_SOURCE_AND_LITERAL_MAPPING_ONLY",mappings=mappings,
                original_half_cases=371,original_wide_cases=405,new_half_reference_cases=2,
                actual_source_sha256=sha(raw),source_function_count=len(marks),
                original_reference_custody_whole_file_inverses=True,
                source_contract_sha256=sha((HERE/"source-contract.json").read_bytes()),
                native_or_Torch_executed=False,original_failures_counted_as_PASS=False,
                wide_unary_and_AD_copy_status="OPEN",full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","new_half_reference_cases","native_or_Torch_executed")}),
          flush=True)

if __name__=="__main__":
    main()
