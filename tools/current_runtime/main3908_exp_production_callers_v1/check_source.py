"""Compile exact scalar sources and test pure synthetic bytes; never execute an image."""
import argparse
import ast
import collections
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
COMMON={"bytes":5800,"sha256":"4062f17feea1defaae7cd4a060c51ec1037b33aef8c4fef96da757166b7cc290"}

def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}!=COMMON:
        raise ValueError("whole scalar common before import")
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("exp_scalar_source_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    if path.read_bytes()!=raw:raise ValueError("scalar common changed during import")
    return value

C=common()

def check(args):
    audit={"process_attempts":0,"Torch_import_attempts":0}
    def refuse(event,values):
        if event=="subprocess.Popen" or event in ("os.system","os.posix_spawn","os.spawn"):
            audit["process_attempts"]+=1;raise RuntimeError("SOURCE checker cannot execute processes")
        if event=="import" and values and (values[0]=="torch" or str(values[0]).startswith("torch.")):
            audit["Torch_import_attempts"]+=1;raise RuntimeError("SOURCE checker cannot import Torch")
    sys.addaudithook(refuse)
    env=C.load(args.producer_root,args.contract_sha256,active=False)
    G=env["G"];S=env["S"];W=env["W"];config=env["config"]
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result={"schema":"heptatorch.exp.scalar97.cpython-source-controls.v1","status":"FAIL_SOURCE",
        "source":C.SOURCE,"complete_checks":[],"complete_non_native_controls":[],
        "actual_native":False,"actual_Torch":False,"actual_image_read":False,
        "production_branch_observed":False,"all17site_qualification":False,
        "overall_qualification":"HOLD","audit":audit}
    code=1
    def yes(ok,label):
        C.need(ok,label);result["complete_checks"].append(label)
    def rejected(label,call):
        try:call()
        except (ValueError,KeyError,TypeError,struct.error) as error:
            result["complete_non_native_controls"].append({
                "label":label,"status":"REJECTED","exception_type":type(error).__name__,
                "message":str(error),"native":False})
            return
        raise ValueError("NON_NATIVE rejection unexpectedly accepted: "+label)
    try:
        for name,pin in config["local_inputs"].items():
            source=env["inputs"].read(HERE/name,pin)
            if name.endswith(".py"):
                compile(source,str(HERE/name),"exec",dont_inherit=True,optimize=0)
                yes(True,"complete Python source compiled with assertions: "+name)
        for item in config["original_runtime_interfaces"]:
            path=G.relative(env["producer"],item["path"])
            source=env["inputs"].read(path,item["identity"])
            tree=ast.parse(source,filename=str(path))
            for wanted in item["functions"]:
                scope=tree.body
                if wanted["class"] is not None:
                    classes=[node for node in tree.body if isinstance(node,ast.ClassDef)
                             and node.name==wanted["class"]]
                    yes(len(classes)==1,"one original runtime class "+wanted["class"])
                    scope=classes[0].body
                matches=[node for node in scope if isinstance(node,ast.FunctionDef)
                         and node.name==wanted["name"]]
                yes(len(matches)==1,"one original scoped runtime function "+wanted["name"])
                args=matches[0].args
                yes(not args.posonlyargs and not args.kwonlyargs and args.vararg is None
                    and args.kwarg is None and [node.arg for node in args.args]==wanted["arguments"],
                    "exact original runtime interface "+item["path"]+"::"+wanted["name"])
        routes=G.decode(env["inputs"].read(HERE/"source-routes.json"))
        yes(routes["schema"]=="heptatorch.exp.public-scalar-source-routes.v1"
            and routes["source"]==C.SOURCE and routes["public_wire_opcode"]==14
            and routes["scalar_operations"]=={"exp":9,"sigmoid":11}
            and routes["command_words"]==["opcode","scalar_operation","left_bits","right_bits",0,0,0,0],
            "complete original public scalar operation and argument order")
        yes(routes["structural_path_is_dynamic_branch_instrumentation"] is False
            and routes["complete_recursive_closure_claimed"] is False
            and routes["actual_execution"] is False and routes["native_qualification"] is False,
            "whole source route does not impersonate dynamic or recursive qualification")
        protocol=routes["protocol_source"]
        doc=env["inputs"].read(G.relative(env["producer"],protocol["path"]),
            {"bytes":protocol["bytes"],"sha256":protocol["sha256"]}).decode("utf-8")
        yes("| 14 | Scalar numerical operation | scalar_operation, left_bits, right_bits |" in doc,
            "whole original protocol documentation matches native scalar argument order")
        builder_path=G.relative(env["producer"],config["builder"]["path"])
        env["inputs"].read(builder_path,config["builder"]["identity"])
        B=G.module(builder_path,"exp_scalar_original_hia_envelope_parser",config["builder"]["identity"])
        parsed={};units={}
        for row in routes["whole_unit_inputs"]:
            path=G.relative(env["producer"]/config["source_namespace"],row["path"])
            source=env["inputs"].read(path,{"bytes":row["bytes"],"sha256":row["sha256"]})
            yes(row["name"] not in parsed,"unique complete source unit "+row["name"])
            parsed[row["name"]]=B.parse_source(source,unit=True);units[row["name"]]=source
        definitions={}
        for row in routes["complete_definitions"]:
            name=row["name"];unit=parsed[row["module"]];body=unit["definitions"][name]
            yes(name not in definitions,"unique complete bound body "+name)
            yes(body==row["complete_body"].encode("utf-8") and C.identity(body)==row["body_identity"],
                "complete current body bytes and identity "+name)
            yes(units[row["module"]][row["original_byte_offset"]:row["original_byte_offset"]+len(body)]==body,
                "original whole unit byte coordinate "+name)
            signature=[[part.decode("ascii") for part in group] for group in unit["signatures"][name]]
            yes(signature==row["ABI"],"all original typed ABI groups "+name)
            calls=collections.Counter(x.decode("ascii") for x in re.findall(rb' = call\([^)]*\) \{"function":"([A-Za-z0-9_]+)"\}',body))
            yes([[key,calls[key]] for key in sorted(calls)]==row["direct_calls"],
                "all original direct callee multiplicities "+name)
            definitions[name]=row
        path=routes["entry_to_scalar_structural_call_path"]
        yes(len(path)==83 and len(definitions)==85 and path[0]=="entry" and path[-1]=="scalar",
            "all83 original entry-to-scalar functions and two complete arithmetic bodies")
        for left,right in zip(path,path[1:]):
            yes(any(name==right and count>0 for name,count in definitions[left]["direct_calls"]),
                "complete structural source edge "+left+" -> "+right)
        scalar=definitions["scalar"]["complete_body"]
        sigmoid=definitions["sigmoidf"]["complete_body"]
        yes('v103:u64 = const() {"value":9}' in scalar
            and 'v113:u64 = call(v107) {"function":"expf"}' in scalar
            and 'v125:u64 = const() {"value":11}' in scalar
            and 'v135:u64 = call(v129) {"function":"sigmoidf"}' in scalar,
            "both fixed public scalar operations reach their original complete bodies")
        yes('v15:u64 = call(v11) {"function":"expf"}' in sigmoid
            and 'v20:u64 = call(v19) {"function":"expf"}' in sigmoid
            and 'v19:u64 = call(v13) {"function":"negf"}' in sigmoid
            and 'v9:u64 = call(v6,v8) {"function":"ltf"}' in sigmoid,
            "negative and nonnegative sigmoid exp sites with original word negation")
        fixture=env["fixture"];cases=S.fixtures(fixture)
        yes(len(cases)==97 and fixture["sigmoid_source_branches"]=={"negative":11,"nonnegative":13,"nan":3},
            "all97 source expected words and both sigmoid source branches")
        fake_native=C.identity(b"EXPLICIT_NON_NATIVE_IMAGE_SENTINEL")
        pid=12345;requests=bytearray();responses=bytearray();ledger=[]
        for index,case in enumerate(cases):
            body=W.packet([S.command(case)])
            request=b"HTOWNR01"+struct.pack("<Q",len(body))+body
            reply=b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",14,0,case["expected_word"],0)
            response=b"HTOWNS01"+struct.pack("<Q",len(reply))+reply
            requests.extend(request);responses.extend(response)
            ledger.append({"frame":index+1,"pid":pid,"opcodes":[14],
                           "request":C.identity(request),"response":C.identity(response)})
        requests=bytes(requests);responses=bytes(responses)
        terminal={"pid":pid,"exit_code":0,"stdin_closed_normally":True,
            "stdout_EOF":True,"stderr_EOF":True,"stderr":C.identity(b""),
            "stdout_after_final_response":C.identity(b""),"frames":97,"native":fake_native,
            "requests":C.identity(requests),"responses":C.identity(responses),
            "only_public_protocol_used":True,"process_memory_accessed":False}
        def replay(request=requests,response=responses,rows=ledger,final=terminal,stderr=b"",extra=b""):
            return S.replay(W,fixture,request,response,rows,final,stderr,extra,fake_native)
        positive=replay()
        yes(positive["case_count"]==97 and len(positive["cases"])==97
            and positive["all17site_qualification"] is False
            and positive["overall_qualification"]=="HOLD","NON_NATIVE exact synthetic97 public frame reconstruction")
        result["complete_non_native_positive"]={
            "status":"PASS_SYNTHETIC_DATA_ONLY","native":False,"fake_pid":pid,
            "complete_requests_hex":requests.hex(),"complete_responses_hex":responses.hex(),
            "complete_ledger":ledger,"complete_terminal":terminal,"complete_result":positive}
        for offset,label in ((0,"Owner request magic"),(16,"public request magic"),(48,"opcode"),
                             (56,"operation"),(64,"input word"),(80,"unused command word")):
            bad=bytearray(requests);bad[offset]^=1
            final=copy.deepcopy(terminal);final["requests"]=C.identity(bad)
            rows=copy.deepcopy(ledger);rows[0]["request"]=C.identity(bytes(bad[:112]))
            rejected(label,lambda bad=bytes(bad),rows=rows,final=final:replay(request=bad,rows=rows,final=final))
        for offset,label in ((0,"Owner response magic"),(16,"public response magic"),(24,"protocol version"),
                             (32,"record count"),(40,"public status"),(48,"response opcode"),
                             (56,"record status"),(64,"exact expected word"),(71,"upper value bits"),(72,"payload length")):
            bad=bytearray(responses);bad[offset]^=1
            final=copy.deepcopy(terminal);final["responses"]=C.identity(bad)
            rows=copy.deepcopy(ledger);rows[0]["response"]=C.identity(bytes(bad[:80]))
            rejected(label,lambda bad=bytes(bad),rows=rows,final=final:replay(response=bad,rows=rows,final=final))
        for key,value in (("pid",pid+1),("exit_code",1),("stdin_closed_normally",False),
                          ("stdout_EOF",False),("stderr_EOF",False),("only_public_protocol_used",False),
                          ("process_memory_accessed",True),("frames",96),("native",{"bytes":1,"sha256":"0"*64})):
            final=copy.deepcopy(terminal);final[key]=value
            rejected("terminal "+key,lambda final=final:replay(final=final))
        for key,value in (("frame",2),("pid",pid+1),("opcodes",[15]),("request",{"bytes":112,"sha256":"0"*64}),
                          ("response",{"bytes":80,"sha256":"0"*64})):
            rows=copy.deepcopy(ledger);rows[0][key]=value
            rejected("ledger "+key,lambda rows=rows:replay(rows=rows))
        rejected("truncated request stream",lambda:replay(request=requests[:-1]))
        rejected("truncated response stream",lambda:replay(response=responses[:-1]))
        rejected("request trailing byte",lambda:replay(request=requests+b"\0"))
        rejected("response trailing byte",lambda:replay(response=responses+b"\0"))
        rejected("nonempty complete stderr",lambda:replay(stderr=b"unexpected"))
        rejected("nonempty trailing stdout",lambda:replay(extra=b"unexpected"))
        rejected("missing case",lambda:replay(rows=ledger[:-1]))
        final=copy.deepcopy(terminal);final["unapproved"]=True
        rejected("extra terminal field",lambda:replay(final=final))
        for index in (70,71,72,73,88,89,92,93,94,96):
            yes(S.branch(cases[index]["input_word"])==cases[index]["source_branch"],
                "NON_NATIVE exact sign/zero/NaN branch "+str(index))
        yes(audit=={"process_attempts":0,"Torch_import_attempts":0},"no source process or Torch attempt")
        result["complete_fixed_inputs"]=env["inputs"].finish()
        result.update(status="PASS_SOURCE_AND_NON_NATIVE_SCALAR97_CONTROLS_ONLY",
            check_count=len(result["complete_checks"]),
            non_native_refusals=len(result["complete_non_native_controls"]),
            Python_source_compilation_performed=True,actual_source_bodies=85,
            structural_edges=82,actual_image_read=False)
        code=0
    except BaseException:
        result["complete_failure"]=traceback.format_exc()
    finally:
        C.save(G,out/"report.json",result)
        print(json.dumps({key:result.get(key) for key in
            ("schema","status","check_count","non_native_refusals","complete_failure",
             "actual_native","overall_qualification")},sort_keys=True,allow_nan=False),flush=True)
    return code

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--producer-root",type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    return check(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
