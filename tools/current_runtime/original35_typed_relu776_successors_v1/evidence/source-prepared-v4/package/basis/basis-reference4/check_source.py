#!/usr/bin/env python3
"""Verify every fixed source and four literal original slots without Torch/native."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(name,basis,recipe):
    new=(HERE/name).read_bytes();old=(HERE/basis).read_bytes();p=json.loads((HERE/recipe).read_bytes())
    need(sha(new)==p["derived_sha256"]and sha(old)==p["original_sha256"],"complete old/new source pin")
    for row in reversed(p["replacements"]):
        a,b=row["before"].encode(),row["after"].encode();need(new.count(b)==row["count"],"exact inverse count");new=new.replace(b,a,row["count"])
    need(new==old,"whole original source and custody inverse")
def main():
    p=argparse.ArgumentParser();p.add_argument("--actual-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"all original isolated assertions")
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    for row in lock["files"]:
        path=HERE/row["path"];raw=path.read_bytes()
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole new package source")
    inverse("reference.py","basis-half2/reference.py","reference-inverse.json")
    inverse("run.py","basis-half2/run.py","run-inverse.json")
    old=(HERE/"basis-half2/reference.py").read_bytes();new=(HERE/"reference.py").read_bytes()
    def snapshot(raw):
        lines=raw.splitlines(keepends=True)
        node=next(n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.FunctionDef)and n.name=="snapshot")
        return b"".join(lines[node.lineno-1:node.end_lineno])
    need(snapshot(old)==snapshot(new),"complete original physical Tensor/Storage/weak lifetime observer unchanged")
    plan=module(HERE/"cases.py","wide4_frozen_input_plan").CASES
    prior=module(HERE/"basis-wide-neg-cases.py","wide4_original405_cases")
    need(len(prior.CASES)==405 and len(plan)==4,"original405 and new exact4 denominators")
    original=prior.CASES[404]
    need(original["name"]=="successor-unsupported-F64-neg"and original["operation"]=="neg"and original["controls"]is True,
         "one unchanged original controlled input")
    for spec,(op,name)in zip(plan,((12,"exp"),(13,"log"),(14,"sigmoid"),(15,"tanh"))):
        need(spec["original_case_index"]==404 and spec["native_dtype"]==4 and spec["operation"]==name
             and spec["original_expected_status"]==7 and spec["original_request"]==dict(opcode=3,operation=op,reserved=[0,0,0,0,0]),
             "exact original unary slot, original expected refusal and full padding")
        need(original["input"]["dtype"]==4 and original["input"]["shape"]==[2]and original["input"]["strides"]is None
             and original["input"]["offset"]==0 and original["input"]["storage_count"]==2
             and prior.raw_input(original["input"])==bytes.fromhex(spec["input"]["raw_hex"]),"whole original literal bits")
    contract=json.loads((HERE/"source-contract.json").read_bytes())
    raw=a.actual_source.read_bytes()
    need(len(raw)==contract["source_bytes"]and sha(raw)==contract["source_sha256"],"complete actual b689 source")
    marks=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw));need(len(marks)==3632,"complete actual function census")
    bodies={m[1].decode():raw[m.start():marks[i+1].start()if i+1<len(marks)else len(raw)]for i,m in enumerate(marks)}
    for row in contract["functions"]:
        data=bodies[row["name"]];need(data==row["text"].encode()and len(data)==row["bytes"]and sha(data)==row["sha256"],"complete actual dispatch body")
    result=dict(schema="heptatorch.original35.wide4-source-admission.v1",status="PASS_COMPLETE_SOURCE_AND_LITERAL_MAPPING_ONLY",
        cases=4,original_cases=405,original_case_index=404,original_expected_status=7,whole_source_inverses=True,
        snapshot_observer_unchanged=True,source_sha256=contract["source_sha256"],native_sha256=contract["native_sha256"],
        native_executed=False,Torch_executed=False,host_expected_values_computed=False,full_pytorch_rewrite_complete=False)
    with a.output.open("x")as f:f.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
