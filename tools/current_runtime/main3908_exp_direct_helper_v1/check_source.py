"""CPython source/interface controls only; no image, native code, Torch or subprocess."""
import argparse
import ast
import copy
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
BUILDER={"bytes":18770,"sha256":"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"}
UNIT_NAMES=("main_callforward_3908_v1_04","main_callforward_3908_v1_17",
            "main_callforward_3908_v1_19","main_callforward_3908_v1_26",
            "main_callforward_3908_v1_32","main_callforward_3908_v1_51",
            "main_callforward_3908_v1_58","owners")

def need(value,reason):
    if not value:raise ValueError(reason)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate source JSON key")
        result[key]=value
    return result

def decode(raw):
    def fail(word):raise ValueError("nonfinite "+word)
    return json.loads(raw,object_pairs_hook=unique,parse_constant=fail)

def read(path,expected=None):
    path=path.absolute()
    need(path.resolve(strict=True)==path and path.is_file(),"canonical source input")
    raw=path.read_bytes()
    if expected is not None:need(identity(raw)==expected,"whole source identity "+str(path))
    return raw

def module(path,expected,name):
    raw=read(path,expected)
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(read(path,expected)==raw,"source unchanged while importing")
    return value

def check(producer,output):
    checks=[];inputs={}
    def yes(value,label):
        need(value,label);checks.append(label)
    def source(path,pin=None):
        raw=read(path,pin);inputs[str(path)]=raw;return raw
    def rejected(action,label):
        try:action()
        except (ValueError,KeyError,UnicodeError,AssertionError):
            checks.append(label);return
        raise ValueError("negative control unexpectedly passed: "+label)
    config=decode(source(HERE/"contract.json"))
    yes(config["schema"]=="heptatorch.exp.private-helper-source-contract.v1"
        and config["all17site_qualification"] is False
        and config["direct_helper_counts_as_production_entry"] is False,"explicit unit-test-only contract scope")
    for name,pin in config["local_inputs"].items():
        raw=source(HERE/name,pin)
        if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
    direct=module(HERE/"direct_image.py",config["local_inputs"]["direct_image.py"],"exp_helper_source_direct")
    builder_path=producer/"tools/current_runtime/main3908_exp_source_v1/build_portable.py"
    source(builder_path,BUILDER);builder=module(builder_path,BUILDER,"exp_helper_source_builder")
    plan_path=producer/"tools/current_runtime/main3908_exp_source_v1/complete-plan.json"
    plan=decode(source(plan_path,config["source_plan"]))
    yes(plan["source"]==config["source"]==direct.SOURCE,"complete current plan and source")
    units={row["name"]:row for row in plan["unit_roster"]}
    parsed={}
    for name in UNIT_NAMES:
        row=units[name]
        raw=source(producer/"tools/current_runtime/main3908_exp_source_v1"/row["path"],row["source"])
        parsed[name]=builder.parse_source(raw,unit=True)
    signatures={}
    for unit in parsed.values():
        for name in unit["exports"]:
            yes(name not in signatures,"unique inspected export "+name)
            signatures[name]=unit["signatures"][name]
    for name,wanted in direct.REQUIRED_ABI.items():
        yes(direct.signature_text(signatures[name])==tuple(tuple(group) for group in wanted),
            "actual original parser byte-signature boundary "+name)
    original=signatures[direct.HELPER]
    yes(all(type(item) is bytes for group in original for item in group),"original parser returns bytes")
    yes([list(group) for group in direct.signature_text(original)]==config["helper_ABI"],
        "whole helper ABI equals fixed contract")
    rejected(lambda:direct.signature_text(tuple(tuple(item.decode() for item in group) for group in original)),
             "text input cannot impersonate original bytes ABI")

    # This is deliberately synthetic metadata, not an ELF object or native qualification.
    one={"exports":[direct.HELPER],"imports":{},"signatures":{direct.HELPER:original}}
    values=[0]*32
    values[:10]=[2,0,4,1,14,1,7,1,1,1]
    raw=struct.pack("<8Q",int.from_bytes(b"HIAOBJ01","little"),3,1,1,1,0,256,0)+struct.pack("<32Q",*values)
    detail={"complete_sections":[[0]*10 for _ in range(8)],"complete_symbol_names":{"2":direct.HELPER}}
    detail["complete_sections"][7][4:6]=[0,320]
    machine={"records":[{"name":direct.HELPER,"symbol":2,"imported":False}]}
    yes(direct.typed_interfaces(raw,one,detail,machine)==[{"name":direct.HELPER,"words":values}],
        "NON_NATIVE complete synthetic typed row")
    for index in range(40):
        bad=bytearray(raw);bad[index*8]^=1
        rejected(lambda bad=bytes(bad):direct.typed_interfaces(bad,one,detail,machine),
                 "NON_NATIVE reject altered exact ABI word "+str(index))
    for key,value in (("name","wrong"),("symbol",3),("imported",True)):
        altered=copy.deepcopy(machine);altered["records"][0][key]=value
        rejected(lambda altered=altered:direct.typed_interfaces(raw,one,detail,altered),
                 "NON_NATIVE reject machine/typed mismatch "+key)

    def fake(name,mode):
        target=direct.MappedImage.__new__(direct.MappedImage)
        target.closed=target.busy=target.blocked=False
        target.calls=[];target.image=4194304;target.stack=33554432
        target.admission={"complete_exports":{name:{"image_offset":4096}}}
        events=[];entered=[]
        def save(record):
            if mode=="start-failure" and record["status"]=="STARTED":
                raise ValueError("explicit fake START write failure")
            events.append(copy.deepcopy(record))
            if mode=="return-failure" and record["status"]=="RETURNED":
                raise ValueError("explicit fake return write failure")
        def invoke(address,arguments,results,stack):
            entered.append({"address":address,"stack":stack,
                            "words":list((ctypes.c_uint64*32).from_address(arguments))})
            if mode=="invoke-failure":raise ValueError("explicit NON_NATIVE invoke failure")
            result=(ctypes.c_uint64*8).from_address(results)
            if name=="step":
                result[0]=123456;result[1]=8192;result[2]=128
            elif name!="close":result[0]=987
        target.save_call=save;target.invoke=invoke
        args={"step":[(1000,96),(2000,1048576),(0,0),(0,0)],"close":[(1000,96)],
              direct.HELPER:[(1000,96),21,7,(1<<64)-1]}[name]
        result=None;failure=None
        try:result=target.call(name,args)
        except ValueError as error:failure={"type":type(error).__name__,"message":str(error)}
        if mode=="ok":
            yes(failure is None and len(entered)==1 and not target.blocked,
                "NON_NATIVE call wrapper enters exactly once "+name)
            expected=((123456,8192),128) if name=="step" else () if name=="close" else (987,)
            yes(result==expected and [row["status"] for row in events]==["STARTED","RETURNED"],
                "NON_NATIVE complete private results/journal "+name)
            yes(entered[0]["address"]==target.image+4096
                and entered[0]["stack"]==target.stack+direct.PAGE+direct.STACK,
                "NON_NATIVE exact address and separate stack "+name)
        else:
            yes(failure is not None and target.blocked and not target.busy,
                "NON_NATIVE failure blocks subsequent native entry "+mode)
            status={"start-failure":"NOT_ENTERED_START_JOURNAL_FAILED",
                    "invoke-failure":"UNKNOWN_NATIVE_CALL_OUTCOME",
                    "return-failure":"RETURNED"}[mode]
            yes(target.calls[0]["status"]==status and len(entered)==(0 if mode=="start-failure" else 1),
                "NON_NATIVE truthful call outcome "+mode)
            before=len(entered)
            rejected(lambda:target.call(name,args),"NON_NATIVE no retry after "+mode)
            yes(len(entered)==before,"NON_NATIVE rejected retry has no entry "+mode)
        return {"entry":name,"mode":mode,"result":result,"failure":failure,
                "complete_events":events,"complete_calls":target.calls,"complete_fake_entries":entered,
                "actual_native_executed":False}
    fake_results=[fake(name,"ok") for name in ("step","close",direct.HELPER)]
    fake_results.extend(fake(direct.HELPER,mode) for mode in ("start-failure","invoke-failure","return-failure"))
    owner_tree=ast.parse(source(HERE/"private_owner.py"))
    nested=[node for node in ast.walk(owner_tree) if isinstance(node,ast.ClassDef) and node.name=="Session"]
    yes(len(nested)==1 and [node.name for node in nested[0].body if isinstance(node,ast.FunctionDef)]
        ==["__init__","issue","borrowed","helper","finish"],"original wire create/tensor methods inherited unchanged")
    yes(config["case_count"]==56 and config["op21_expected_exp_callsite_cases"]==28
        and config["op20_controls"]==28,"fixed scalar unit-test population")
    for path,raw in inputs.items():yes(read(Path(path))==raw,"whole source unchanged "+path)
    result={"schema":"heptatorch.exp.direct-helper-cpython-source-controls.v1",
            "status":"PASS_SOURCE_AND_NON_NATIVE_WRAPPER_CONTROLS_ONLY",
            "complete_checks":checks,"check_count":len(checks),
            "complete_inputs":{path:identity(raw) for path,raw in inputs.items()},
            "complete_synthetic_call_controls":fake_results,
            "Python_source_compilation_performed":True,"synthetic_ABI_words":40,
            "native_image_read":False,"native_image_mapped":False,
            "native_or_HIA_executed":False,"Torch_executed":False,
            "production_entry_coverage":False,"all17site_qualification":False,
            "overall_qualification":"HOLD"}
    output.mkdir(parents=True,exist_ok=False)
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (output/"report.json").open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(read(output/"report.json")==raw,"whole SOURCE control report")
    return result

def main():
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
         "CPython3.12 -I -S -B")
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--producer-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=check(args.producer_root.absolute(),args.output.absolute())
    print(json.dumps({key:result[key] for key in ("status","check_count","overall_qualification")},
                     sort_keys=True),flush=True)

if __name__=="__main__":main()
