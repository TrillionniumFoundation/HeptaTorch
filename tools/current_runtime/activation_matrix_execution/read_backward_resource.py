#!/usr/bin/env python3
"""Pure complete transport/Owner/resource readback of a sealed backward-OOM gate.

This reader does not claim to reexecute every original resource numerical
predicate. It consumes every original frame and checks the actual refusals,
identical transaction recovery, borrowed retained-token ownership, prior root
gradient preservation, native limits and complete original reference custody.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
LIBRARY="deb1579674d861719d7f0e6e2e6420817b612386b2d3f2306c5d1ca7483b2073"


def need(value,message):
    if not value:raise AssertionError(message)


def load_library():
    path=HERE/"resource_record.py";raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==LIBRARY,"complete fixed resource admission/finalization")
    spec=importlib.util.spec_from_file_location("activation_backward_resource_record",path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def source_process_contract(raw):
    tree=ast.parse(raw)
    main=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="main")
    finalizers=[node for node in ast.walk(main) if isinstance(node,ast.Call)
        and isinstance(node.func,ast.Attribute) and node.func.attr=="finish_session"]
    captures=[node for node in ast.walk(main) if isinstance(node,ast.Call)
        and isinstance(node.func,ast.Name) and node.func.id=="Capture"]
    need(len(finalizers)==len(captures)==1 and len(finalizers[0].args)==7
         and len(captures[0].args)==3,"one original complete resource process and finalizer")
    family,first,cases=[ast.literal_eval(node) for node in finalizers[0].args[4:]]
    destination=captures[0].args[1]
    need(isinstance(destination,ast.BinOp) and isinstance(destination.op,ast.Div)
         and isinstance(destination.right,ast.Constant) and type(destination.right.value) is str,
         "original literal resource capture directory")
    need(type(family) is str and family.endswith("-real-backward-OOM")
         and type(first) is int and first==0 and type(cases) is int and cases==1,
         "unchanged exact bounded original backward-resource scope")
    return dict(path=destination.right.value,family=family,first_case=first,cases=cases)


def limits(raw):
    text=raw.decode("ascii")
    found=re.findall(r"^Max address space\s+(\S+)\s+(\S+)\s+bytes\s*$",text,re.M)
    need(len(found)==1,"one complete native address-space-limit row")
    def value(word):
        if word=="unlimited":return -1
        need(word.isdecimal(),"numeric native resource limit")
        return int(word)
    return tuple(value(word) for word in found[0])


def inspect_trace(resource,frames,process,before_limits,restricted_limits,after_limits,status_before):
    need(resource["status"]=="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM"
         and resource["shape"]==[256,256] and resource["input_strides"]==[0,1]
         and resource["seed_strides"]==[1,256] and resource["status_code"]==3
         and all(resource[key] is True for key in
             ("complete_owner_transaction_rollback","prior_root_gradient_preserved",
              "prior_retained_handle_preserved","in_place_marker_data_and_version_rollback",
              "same_transaction_recovery")),
         "complete original actual transactional resource report")
    failed=[row for row in frames if row["frame"]==resource["failure_frame"]]
    need(len(failed)==1 and failed[0]["status"]==3 and failed[0]["records"]==[]
         and failed[0]["phase"]=="backward-resource-transaction-refusal"
         and failed[0]["request_sha256"]==resource["request_sha256"],
         "same original mutation-plus-backward raw refusal and complete request identity")
    recovered=[row for row in frames if row["phase"]=="backward-resource-recovery"
               and row["request_sha256"]==resource["request_sha256"]]
    need(len(recovered)==1 and recovered[0]["status"]==0 and len(recovered[0]["records"])==2
         and recovered[0]["records"][0]["opcode"]==95
         and recovered[0]["records"][1]["opcode"]==29 and recovered[0]["records"][1]["value"]==1,
         "the identical failed transaction later commits both original commands")
    pressure=[row for row in frames if row["phase"]=="backward-resource-pressure"]
    refusal=resource["pressure_refusal"]
    need(type(refusal["attempt"]) is int and 1<=refusal["attempt"]<=128
         and len(pressure)==refusal["attempt"] and resource["pressure_allocations"]==len(pressure)-1
         and pressure[-1]["frame"]==refusal["frame"] and pressure[-1]["status"]==refusal["status"]==3
         and pressure[-1]["records"]==[]
         and all(row["status"]==0 and len(row["records"])==1
                 and row["records"][0]["opcode"]==3 for row in pressure[:-1])
         and len({row["request_sha256"] for row in pressure})==1,
         "entire original bounded pressure loop, one allocation request and real final refusal")
    need(pressure[-1]["frame"]<failed[0]["frame"]<recovered[0]["frame"]
         and [row["status"] for row in frames if row["status"]]==[3,3],
         "both and only ordered original allocation and transaction refusals")
    getters=[(row,record) for row in frames for record in row["records"] if record["opcode"]==91]
    need(len(getters)==3 and getters[0][1]["value"]==getters[1][1]["value"]
         and getters[2][1]["value"]!=getters[0][1]["value"]
         and [row["phase"] for row,record in getters]==[
             "backward-resource-create","backward-resource-check-rollback","backward-resource-recovery"],
         "borrowed old-token alias remains live and successful recovery publishes a distinct token")
    roots=[(row,record) for row in frames for record in row["records"] if record["opcode"]==11]
    need(len(roots)==3 and roots[0][1]==roots[1][1]
         and roots[0][1]["value"]==roots[2][1]["value"]==256
         and all(type(result["payload"]) is bytes and len(result["payload"])==1024 for row,result in roots)
         and [row["phase"] for row,record in roots]==[
             "backward-resource-create","backward-resource-check-rollback","backward-resource-recovery"],
         "complete old root-gradient response preserved across refusal and exact recovery scope")
    need(before_limits==after_limits,"entire original native limits restored byte for byte")
    original=limits(before_limits);restricted=limits(restricted_limits)
    need(restricted[0]==resource["native_limit_bytes"] and restricted[1]==original[1],
         "actual restricted soft limit and unchanged original hard limit")
    status=status_before.decode("ascii")
    pid=re.findall(r"^Pid:\s+(\d+)\s*$",status,re.M)
    vm=re.findall(r"^VmSize:\s+(\d+)\s+kB\s*$",status,re.M)
    need(len(pid)==len(vm)==1 and int(pid[0])==process["pid"]
         and int(vm[0])*1024+65536==resource["native_limit_bytes"],
         "actual native PID and original VmSize-plus64KiB pressure threshold")
    return dict(failure_frame=failed[0]["frame"],recovery_frame=recovered[0]["frame"],
        pressure_refusal_frame=pressure[-1]["frame"],pressure_attempts=len(pressure),
        exact_transaction_request_sha256=resource["request_sha256"],
        complete_prior_root_gradient_response_preserved=True,borrowed_retained_alias_replayed=True,
        native_limits_byte_exact_restoration=True,source_native_status_PID_bound=True,
        resource_numerical_predicates_replayed=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","spec","outer-terminal-status","outer-stdout","outer-stderr","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-seal-sha256","expected-reader-sha256","expected-outer-job-id",
                 "expected-outer-terminal-sha256","expected-outer-stdout-sha256","expected-outer-stderr-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==args.expected_reader_sha256,
         "complete operation-specific physical reader source")
    library=load_library()
    initial=json.loads(args.spec.read_bytes())
    main_roles=[row for row in initial["preload_sources"] if row["path"].endswith("/qualify_main.py")]
    need(len(main_roles)==1,"one explicitly prebound original main observer")
    record=library.open_record(args,Path(__file__).resolve(),args.expected_reader_sha256,main_roles[0],
                               expected_library_sha256=LIBRARY)
    try:
        need(record["spec"]["kind"]=="backward-resource" and len(record["processes"])==1,
             "one exact original actual backward-resource gate")
        lib,ctx=record["lib"],record["ctx"]
        qualifier=lib.read(record["qualifier_path"],record["spec"]["qualifier"]["sha256"])
        contract=source_process_contract(qualifier)
        process=record["processes"][0]
        need(all(process[key]==value for key,value in contract.items()),"original source-bound native process role")
        replay=library.session(record,0)
        frames=[]
        while replay.frames<process["frames"]-1:
            replay.phase=replay.events[replay.frames]["phase"]
            request=replay.requests[replay.frames]
            response=replay.exchange(request)
            status,records=ctx["wire"].parse(response)
            frames.append(dict(frame=replay.frames,phase=replay.phase,status=status,records=records,
                               request_sha256=hashlib.sha256(request).hexdigest()))
        target=record["target"]
        proof=inspect_trace(record["report"]["resource"],frames,process,
            lib.read(target/"limits-before.txt"),lib.read(target/"limits-restricted.txt"),
            lib.read(target/"limits-after.txt"),lib.read(target/"status-before.txt"))
        terminal=ctx["life"].counts(replay.owner(),ctx["Memory"])
        need(terminal==record["report"]["resource"]["terminal_counts"],
             "complete original report-bound terminal Owner counters")
        need(replay.refusals==2,"both and only original allocation/transaction refusal frames")
        library.close_session(record,replay,details=proof)
        library.finish_record(record,dict(saved_reference_only=True,
            all_original_numerical_predicates_replayed=False,cases=1,
            exact_transaction_recovery_replayed=True,prior_root_gradient_preservation_replayed=True,
            borrowed_retained_alias_ownership_replayed=True,complete_native_limits_replayed=True,
            original_resource_numeric_result_reclassified=False))
    except BaseException:
        library.failure(record);raise


if __name__=="__main__":main()
