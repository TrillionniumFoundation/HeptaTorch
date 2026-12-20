#!/usr/bin/env python3
"""Compile/bind the complete bounded13 SOURCE and exercise only explicitly non-native interfaces."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMMON_SHA="ef7a087b6be99351a40b5be7824b83afc45b2c404779be4acd82ac6820353c67"
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--producer-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    args=parser.parse_args()
    raw=(HERE/"common.py").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise ValueError("entire SOURCE common")
    C=importlib.util.module_from_spec(importlib.util.spec_from_file_location("remaining13_source_common",HERE/"common.py"))
    exec(compile(raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),C.__dict__)
    C.environment();out=args.output.absolute();C.need(not out.exists(),"new complete SOURCE output")
    out.mkdir(parents=True)
    events=dict(process_starts=0,Torch_imports=0,network_connections=0,FFI_calls=0)
    def audit(event,args):
        key=None
        if event=="subprocess.Popen" or event=="os.system" or event.startswith(("os.exec","os.posix_spawn")):
            key="process_starts"
        elif event=="import" and args and str(args[0]).split(".")[0]=="torch":
            key="Torch_imports"
        elif event in ("socket.connect","socket.getaddrinfo","socket.bind"):
            key="network_connections"
        elif event.startswith("ctypes."):
            key="FFI_calls"
        if key is not None:
            events[key]+=1
            raise RuntimeError("SOURCE-only explicit refusal: "+event)
    sys.addaudithook(audit)
    report=dict(schema="heptatorch.remaining13.complete-source-check.v1",status="FAIL",
        source_only=True,CPython_executed=True,native_executed=False,Torch_executed=False,
        runtime_image=None,actual_numeric_qualification=False,all17site_qualification=False,
        controls=[],source_inputs=[],compiled=[])
    env=None
    def check(label,condition):
        C.need(condition,label)
        report["controls"].append(dict(label=label,status="PASS",NON_NATIVE=True))
    def refusal(label,call):
        try:call()
        except (ValueError,AssertionError) as error:
            report["controls"].append(dict(label=label,status="PASS_REJECTED",NON_NATIVE=True,
                                           type=type(error).__name__,message=str(error)))
        else:raise ValueError("required SOURCE control accepted: "+label)
    try:
        env=C.load(args.producer_root,args.contract_sha256)
        G=env["G"];config=env["config"];inputs=env["inputs"]
        current={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
        check("whole namespace exact source census",current==set(config["local_inputs"])|{"contract.json"})
        for name,pin in config["local_inputs"].items():
            data=inputs.bind(G.relative(HERE,name),pin)
            if name.endswith(".py"):
                ast.parse(data,filename=str(HERE/name))
                compile(data,str(HERE/name),"exec",dont_inherit=True,optimize=0)
                report["compiled"].append(name)
        routes=G.decode(inputs.bind(HERE/"source-routes.json",config["local_inputs"]["source-routes.json"]))
        check("same current source and13 original direct sites",routes["source"]==C.SOURCE
              and routes["direct_site_count"]==len(routes["direct_caller_names"])==13)
        selected=[]
        for row in routes["complete_bodies"]:
            unit=row["unit"];data=inputs.bind(HERE/"source-units"/Path(unit["path"]).name,
                                             {k:unit[k] for k in ("bytes","sha256")})
            body=row["complete_body"].encode()
            check("complete whole unit body "+row["name"],data[row["byte_offset"]:row["byte_offset"]+len(body)]==body
                  and C.identity(body)==row["body_identity"])
            if row["remaining13_direct_caller"]:
                selected.append(row["name"])
                check("one direct expf site "+row["name"],row["same_complete_body_as_oldmap"] is True
                      and len(re.findall(rb'call\([^)]*\) \{"function":"expf"\}',body))==1)
        check("every selected original production caller in exact order",selected==routes["direct_caller_names"])
        reader=G.module(HERE/"read.py","remaining13_source_reader",config["local_inputs"]["read.py"])
        loaded=reader.modules(C,env)
        token=0x1000001000001
        for case in env["M"].cases(env["fixture"]):
            operation=case["operation"]
            if operation=="log_softmax":expected=(21,21,token,case["axis"]&((1<<64)-1))
            elif operation=="softplus":
                expected=(3,65549,token,int(case["beta_u64_hex"],16),int(case["threshold_u64_hex"],16))
            else:expected=(3,{"exp":12,"sigmoid":14,"tanh":15,"silu":65548}[operation],token)
            actual=env["M"].command(case,token)
            check("actual model command "+str(case["index"]),actual==expected)
            packet=loaded["wire"].packet([actual])
            wanted=b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",*expected,*([0]*(8-len(expected))))
            check("whole original command packet "+str(case["index"]),packet==wanted)
        def modified(change):
            value=copy.deepcopy(env["fixture"]);change(value);return lambda:env["M"].cases(value)
        refusal("missing complete fixture row",modified(lambda x:x["lowrank_cases"].pop()))
        refusal("duplicate literal name",modified(lambda x:x["lowrank_cases"][1].update(name=x["lowrank_cases"][0]["name"])))
        refusal("literal storage truncation",modified(lambda x:x["lowrank_cases"][2]["source"].update(storage_hex="")))
        refusal("Half outside original AD domain",modified(lambda x:x["lowrank_cases"][0]["source"].update(requires_grad=True)))
        tracked=next(x["index"] for x in env["fixture"]["lowrank_cases"] if x["source"]["requires_grad"])
        refusal("missing actual backward seed",modified(lambda x:x["lowrank_cases"][tracked].update(seed_hex=None)))
        soft=next(x["index"] for x in env["fixture"]["lowrank_cases"] if x["operation"]=="softplus")
        refusal("truncated Softplus binary64 parameter",modified(lambda x:x["lowrank_cases"][soft].update(beta_u64_hex="1")))
        log=next(x["index"] for x in env["fixture"]["lowrank_cases"] if x["operation"]=="log_softmax" and len(x["source"]["shape"])==3)
        refusal("misattributed spatial bypass",modified(lambda x:x["lowrank_cases"][log].update(axis=1)))
        refusal("unmatched comparison policy",modified(lambda x:x["lowrank_cases"][soft].update(comparison="loose")))
        observer=loaded["Observer"](None,None,None)
        observer.values("synthetic Half equality",b"\0\0",b"\0\0",{"comparison":"exact_half_words"})
        refusal("synthetic Half changed zero sign",lambda:observer.values("synthetic Half",b"\0\0",b"\0\x80",{"comparison":"exact_half_words"}))
        activation={"comparison":"original_activation_F32"}
        observer.values("synthetic F32 equality",struct.pack("<f",1),struct.pack("<f",1),activation)
        refusal("synthetic activation changed zero sign",lambda:observer.values("synthetic zero",struct.pack("<I",0),struct.pack("<I",0x80000000),activation))
        refusal("synthetic activation NaN class",lambda:observer.values("synthetic NaN",struct.pack("<I",0x7fc00000),struct.pack("<f",1),activation))
        refusal("synthetic activation infinity sign",lambda:observer.values("synthetic infinity",struct.pack("<I",0x7f800000),struct.pack("<I",0xff800000),activation))
        refusal("synthetic activation finite bound",lambda:observer.values("synthetic finite",struct.pack("<f",2),struct.pack("<f",1),activation))
        policy={"comparison":"original_forward_nograd_F32"}
        observer.values("synthetic original forward equality",struct.pack("<f",1),struct.pack("<f",1),policy)
        refusal("synthetic original forward finite bound",lambda:observer.values("synthetic finite",struct.pack("<f",2),struct.pack("<f",1),policy))
        check("no process Torch network or FFI was attempted",events==dict.fromkeys(events,0))
        check("no Torch imported by source modules",not any(name.split(".")[0]=="torch" for name in sys.modules))
        inputs.finish()
        report.update(status="PASS_COMPLETE_REMAINING13_SOURCE_ONLY",source_inputs=inputs.rows,
                      lowrank_inputs=108,rankn_inputs=16,remaining_direct_sites=13,
                      namespace_files=len(current),execution_enabled=config["execution_enabled"],
                      qualification="HOLD_NATIVE_TORCH_AND_FULL_OLD_SUITES")
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    report["audit_counts"]=events
    target=out/"report.json";target.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report.get(key) for key in ("status","lowrank_inputs","rankn_inputs",
          "remaining_direct_sites","error","audit_counts")},sort_keys=True),flush=True)
    return int(report["status"]!="PASS_COMPLETE_REMAINING13_SOURCE_ONLY")

if __name__=="__main__":
    raise SystemExit(main())
