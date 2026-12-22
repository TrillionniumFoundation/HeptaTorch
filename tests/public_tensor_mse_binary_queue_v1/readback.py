# SOURCE-recovery-v2: explicit successor; old interrupted freeze remains UNKNOWN.
"""Pure complete saved wire/Owner and fixed-reference join. No process or oracle is started."""
import struct
from pathlib import Path

def window(C,rows,first,last):
    C.need(type(first) is int and type(last) is int and 0<=first<=last<=len(rows),
           "whole exact zero-based frame interval")
    return rows[first:last]

def ack(C,record,value):
    C.need(record["value"]==value and record["payload"]==b"","complete original acknowledgement")

def typed_case(C,case,spec,owner,owners,R,T,P,fixed_validator=None):
    C.need(case["schema"]=="heptatorch.cumsum-typed.complete-case.v1"
        and case["spec"]==spec and case["backend"]=="native"
        and case["status"]==("OBSERVED_EXPECTED_TYPED_CUMSUM_REFUSAL"
            if spec["saved_refusal"] else "OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS")
        and case["cleanup_errors"]==case["complete_warnings"]==[]
        and case["assertions"] and all(row["passed"] is True for row in case["assertions"]),
        "entire actual typed program, expected status and cleanup")
    rows=owner["rows"];first,last=case["first_frame"],case["last_frame"]
    frames=window(C,rows,first,last);covered=set();handles={};bindings=[]
    def handle(name):
        if name=="right" and name not in handles and spec["shared_binary_parent"]:
            C.need("left" in handles,"shared binary parent has its actual original constructor")
            handles[name]=handles["left"]
        C.need(name in handles,"operation input has its complete actual constructor/getter "+name)
        return handles[name]
    counts={}
    for ordinal,op in enumerate(case["complete_operations"]):
        C.need(op["ordinal"]==ordinal and op["status"] in ("RETURNED","THREW")
            and first<=op["first_frame"]<=op["last_frame"]<=last,
            "all and only actual operation intervals")
        current=window(C,rows,op["first_frame"],op["last_frame"])
        for n in range(op["first_frame"],op["last_frame"]):
            C.need(n not in covered,"public operation intervals never overlap")
            covered.add(n)
        core=[]
        for row in current:
            for index,command in enumerate(row["commands"]):
                code=command[0]
                if code in (13,96):
                    C.need(row["status"]==0 and index<len(row["records"]),
                           "full successful metadata within a public operation")
                    r=row["records"][index]
                    C.need((code==13 and len(r["payload"])==128 and r["value"]==command[1])
                        or (code==96 and len(r["payload"])==32
                            and r["value"]==struct.unpack("<4Q",r["payload"])[0]),
                        "original whole metadata response width and value")
                elif code==41 and op["operation"]!="release":
                    C.need(row["status"]==0,"original deferred release succeeds")
                    ack(C,row["records"][index],1)
                else:
                    core.append((command,None if row["status"] else row["records"][index],
                                 row["complete_request_body"],row["status"]))
        name=op["operation"];args=op["arguments"]
        C.need(len(core)==1,"one exact original wire operation for "+name)
        cmd,record,request,status=core[0];counts[cmd[0]]=counts.get(cmd[0],0)+1
        expected=None
        if name=="literal":
            C.need(cmd[0]==97 and cmd[1]==args["dtype"] and cmd[2]==96
                and cmd[3:]==(0,0,0,0,0),"original typed literal command")
            config=struct.unpack_from("<8Q",request,cmd[2]);rank=config[0]
            C.need(rank==len(args["shape"]) and config[1]==int(args["requires_grad"])
                and list(config[2:2+rank])==args["shape"]
                and all(x==0 for x in config[2+rank:6])
                and config[6]==cmd[2]+64 and config[7]*2==len(args["storage_hex"])
                and request[config[6]:].hex()==args["storage_hex"],
                "all original literal shape/dtype/gradient and exact raw words reach HIA")
        elif name in ("as_strided","permute"):
            expected=(111,handle(args["input"]),96,80,0,0,0,0)
            payload=struct.unpack_from("<10Q",request,96)
            rank=len(args["shape"])
            C.need(payload==(rank,*(args["shape"]+[0]*(4-rank)),
                *(args["strides"]+[0]*(4-rank)),args["offset"]),
                "whole original element-stride view request")
        elif name=="requires_grad":
            expected=(90,handle(args["input"]),int(args["value"]),0,0,0,0,0)
        elif name in ("clone","detach"):
            expected=(18 if name=="clone" else 19,handle(args["input"]),0,0,0,0,0,0)
        elif name in ("add","sub","mul"):
            expected=(2,{"add":1,"sub":2,"mul":3}[name],handle(args["left"]),handle(args["right"]),0,0,0,0)
        elif name=="mse":
            expected=((16,handle(args["prediction"]),handle(args["target"]),0,0,0,0,0)
                if args["reduction"]=="mean" else
                (60121,1,1,handle(args["prediction"]),handle(args["target"]),
                 {"none":0,"sum":2}[args["reduction"]],0,0))
        elif name in ("neg","exp","square"):
            expected=(3,{"neg":6,"exp":12,"square":16}[name],handle(args["input"]),0,0,0,0,0)
        elif name=="sum":
            expected=(4,7,handle(args["input"]),0,0,0,0,0)
        elif name=="cumsum":
            expected=(193,1,1,handle(args["input"]),args["dim"]&((1<<64)-1),0,0,0)
        elif name=="retain":
            expected=(93,handle(args["input"]),1,0,0,0,0,0)
        elif name=="grad":
            expected=(91,handle(args["input"]),0,0,0,0,0,0)
        elif name=="clear":
            expected=(92,handle(args["input"]),0,0,0,0,0,0)
        elif name=="backward":
            expected=(57,handle(args["output"]),0 if args["seed"] is None else handle(args["seed"]),
                      int(args["retain_graph"]),0,0,0,0)
        elif name=="copy_no_grad":
            expected=(60200,1,1,handle(args["destination"]),handle(args["source"]),1,0,0)
        elif name=="release":
            expected=(41,handle(args["input"]),0,0,0,0,0,0)
        else:
            raise ValueError("unknown actual typed cumsum operation "+name)
        if expected is not None:
            C.need(cmd==expected,"complete actual opcode/arguments/padding "+name)
        if op["status"]=="THREW":
            C.need(spec["saved_refusal"] and name=="backward"
                and status==6==op["native_status"]
                and record is None and op["native_opcodes"]==[cmd[0]]
                and op["complete_error"]["type"]=="NativeError",
                "exact original refused response and retained NativeError")
        else:
            C.need(status==0 and op["complete_error"] is None,"successful source operation has actual success")
            if op["output"] is not None:
                if record["value"]==0:
                    C.need(name=="grad" and op["result_handle"] is None,"only absent canonical gradient is zero")
                else:
                    C.need(str(record["value"])==op["result_handle"] and record["payload"]==b"",
                           "whole actual returned tensor capability")
                    handles[op["output"]]=record["value"]
            elif name=="requires_grad":
                ack(C,record,handle(args["input"]))
            elif name=="copy_no_grad":
                ack(C,record,handle(args["destination"]))
            else:
                C.need(name in ("retain","clear","backward","release"),"every successful operation return is accounted")
                ack(C,record,1)
    projected=[]
    for row in case["complete_snapshots"]:
        s=row["complete_snapshot"]
        C.need(s["owner_root"]==owner["root"] and int(s["tensor_identity"])==handle(row["object"])
            and first<=s["query_first_frame"]-1<s["query_last_frame"]<=last,
            "every whole typed snapshot belongs to its exact operation object and Owner")
        for n in range(s["query_first_frame"]-1,s["query_last_frame"]):
            C.need(n not in covered,"snapshot and operation intervals do not overlap")
            covered.add(n)
        bindings.append(R.bind_full_snapshot(C,s,owners))
        projected.append(dict(label=row["label"],value=T.semantic(s)))
    actual=[row for row in case["complete_semantic_observations"]
            if type(row["value"]) is dict and "logical_hex" in row["value"]]
    C.need(actual==projected,"all and only raw snapshots participate in the complete reference view")
    for n,row in enumerate(frames,first):
        if n not in covered:
            C.need(row["status"]==0 and row["commands"]
                and all(cmd[0]==41 and cmd[1] in handles.values() for cmd in row["commands"]),
                "only exact known deferred Tensor releases occur between recorded operations")
            for record in row["records"]:
                ack(C,record,1)
    failures=[row for row in frames if row["status"]!=0]
    C.need(len(failures)==int(spec["saved_refusal"]),
           "complete original case includes exactly its expected refusal or no refusals")
    (expected_case if fixed_validator is None else fixed_validator)(C,P,spec,case,counts,handles)
    return dict(id=spec["id"],complete_snapshot_bindings=bindings,complete_operation_counts=counts,
                frames=last-first,exact_old_wire_preserved=True)


def read(C,env,M,image,root,family,backend,side):
    inputs=env["inputs"];root=Path(root).resolve(strict=True)
    stored=C.decode(inputs.read(root/"report.json"))
    report=M["records"].unpack(C,stored,inputs,root)
    C.need(report["schema"]=="heptatorch.mse-binary-queue.actual-worker.v1"
        and report["status"]=="OBSERVED_COMPLETE_MSE_BINARY20_WORKER"
        and report["family"]==family=="mse-binary20" and report["backend"]==backend and report["side"]==side
        and report["contract"]==env["contract"] and report["diagnostic"]==env["diagnostic_identity"]
        and report["image_binding"]==image["binding_identity"]
        and report["source"]==image["candidate_source"] and report["native"]==image["proof"]["native"]
        and report["old_image_qualification_transferred"] is False
        and report["original224_qualification_transferred"] is False
        and report["actual_native_executed"] is (backend=="native")
        and report["actual_Torch_executed"] is (backend=="reference")
        and not any(k in report for k in ("failure","cleanup_failure","reference_finish_failure")),
        "whole actual diagnostic identity, backend and terminal")
    pin=env["diagnostic"]["population_plan"]
    plan=C.decode(inputs.read(C.relative(C.ROOT,pin["path"]),pin))
    specs=M["observer"].specifications(plan)
    C.need(report["complete_fixed_mse_binary_plan"]==plan,"complete unchanged original twenty-case fixture")
    expected=[s["id"] for s in specs]
    C.need(len(report["cases"])==len(report["case_outputs"])==len(expected)==20
        and [r["id"] for r in report["cases"]]==expected
        and len(report["complete_population_progress"])==20
        and report["complete_population_observation"]["cases"]==20,
        "whole ordered independent MSE/binary population")
    for ordinal,(spec,row,fact,step) in enumerate(zip(specs,report["cases"],report["case_outputs"],
                                                   report["complete_population_progress"])):
        path=root/"cases"/("%03d.json"%ordinal)
        C.need(row["spec"]==spec and fact["path"]==str(path)
            and C.whole(path,fact["identity"])[1]==fact
            and C.encode(C.decode(inputs.read(path,fact["identity"])))==C.encode(row)
            and step==dict(ordinal=ordinal,id=expected[ordinal],status="COMPLETE_CASE_SAVED",
                           complete_result=row,complete_durable_case_receipt=fact),
            "every complete original case and whole physical receipt precedes its successor")
    owners={};proofs=[];R=M["old_readback"]
    if backend=="native":
        C.need(len(report["complete_Owner_journals"])==1,"one complete original Owner")
        saved=report["complete_Owner_journals"][0]
        path=(root/"native/owner-0").resolve(strict=True)
        C.need(saved["root"]==str(path),"fixed Owner source path")
        value=R.read_owner(C,inputs,image["journal"],image["protocol"],path,
                           image["proof"]["native"],image["candidate_source"])
        C.need(value["runtime"]==saved["runtime"] and value["state"]==saved["terminal"]
            and value["events"]==saved["complete_event_readback"],
            "all original Owner terminals agree with complete raw wire")
        owners[value["root"]]=value;last=1
        for spec,row in zip(specs,report["cases"]):
            C.need(row["first_frame"]==last,"every complete case interval is contiguous")
            proofs.append(typed_case(C,row,spec,value,owners,R,M["actions"],M["observer"],
                                     M["observer"].expected_case))
            last=row["last_frame"]
        tail=window(C,value["rows"],last,len(value["rows"]))
        C.need(all(row["status"]==0 and all(cmd[0]==41 for cmd in row["commands"]) for row in tail),
               "final Owner tail contains only original deferred releases")
        for row in tail:
            for record in row["records"]:
                ack(C,record,1)
        C.need(sum(x["complete_operation_counts"].get(2,0) for x in proofs)==20
            and sum(x["complete_operation_counts"].get(16,0)+x["complete_operation_counts"].get(60121,0) for x in proofs)==20
            and sum(x["complete_operation_counts"].get(57,0) for x in proofs)==21
            and sum(x["complete_operation_counts"].get(60200,0) for x in proofs)==2
            and sum(x["complete_operation_counts"].get(111,0) for x in proofs)==2,
            "exact twenty binary/MSE pairs, twenty-one VJPs, two copies and two real permutation views")
    else:
        C.need(report["complete_Owner_journals"]==[] and report["oracle_provenance"]["status"]=="PASS"
            and len(report["oracle_provenance"]["checks"])==11
            and all(type(v) is bool and v for v in report["oracle_provenance"]["checks"].values()),
            "unchanged fixed reference eleven predicates and zero native Owners")
        retained=report["complete_reference_profile"]
        profiled=report["complete_reference_profile_return"]
        C.need(retained["status"]=="COMPLETE_PROFILED_REFERENCE_OBSERVATIONS_ONLY"
            and retained["defaults_restored"] is True and retained["secondary"]==[]
            and retained["primary_present"] is False
            and profiled["complete"] is True and profiled["defaults_restored"] is True
            and profiled["profile"]==retained["profile"]
            and retained["profile"]["effective_sum_lanes"]==4
            and retained["profile"]["num_threads"]==1
            and retained["profile"]["original_custody_ATEN_CPU_CAPABILITY"]=="avx2"
            and retained["profile"]["fixed_source_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
            "whole fixed Torch four-lane serial profile and complete restoration")
        C.need(profiled["complete_observations"]["complete_population_observation"]
               ==report["complete_population_observation"]
            and profiled["complete_observations"]["complete_observations"]
               ==report["complete_population_progress"],
            "complete profile observer return is the independently saved whole case population")
        for spec,row in zip(specs,report["cases"]):
            C.need(row["backend"]=="pinned-Torch" and row["first_frame"] is row["last_frame"] is None
                and row["status"]==("OBSERVED_EXPECTED_TYPED_CUMSUM_REFUSAL" if spec["saved_refusal"]
                                   else "OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS")
                and (row["expected_refusal"] is not None) is spec["saved_refusal"]
                and row["cleanup_errors"]==row["complete_warnings"]==[]
                and row["assertions"] and all(v["passed"] is True for v in row["assertions"]),
                "complete actual fixed Torch MSE/binary actions")
            for item in row["complete_snapshots"]:
                C.need("complete_native_metadata" not in item["complete_snapshot"],
                       "actual reference never claims native metadata")
    C.recorded_inputs(env,report["complete_inputs_after"])
    return report,dict(cases=proofs,controls=None,
        complete_Owner_frames={key:len(value["rows"]) for key,value in owners.items()},
        expected_population=dict(cases=20,names=expected,original126_replaced=False))

def compare(C,M,family,native,reference,capture):
    C.need(native["family"]==reference["family"]==family
        and len(native["cases"])==len(reference["cases"])==20 and family=="mse-binary20",
        "both complete independently observed comparison populations")
    output=[]
    for a,b in zip(native["cases"],reference["cases"]):
        C.need(a["id"]==b["id"] and a["spec"]==b["spec"],"exact same complete source-owned case")
        left,right=M["actions"].comparison_view(a),M["actions"].comparison_view(b)
        observed=dict(schema="heptatorch.mse-binary-queue.before-equality.v1",
            id=a["id"],family=family,complete_native_view=left,complete_reference_view=right,
            status="OBSERVED_COMPLETE_COMPARISON_INPUTS_NOT_YET_QUALIFIED")
        receipt=capture(len(output),a["id"],observed)
        C.need(receipt["identity"]==C.identity(C.encode(observed))
            and C.whole(receipt["path"],receipt["identity"])[1]==receipt,
            "complete original comparison inputs are saved before equality")
        C.need(C.encode(left)==C.encode(right),"all raw words/metadata/lifecycle/refusals compare exactly: "+a["id"])
        if a["spec"]["saved_refusal"]:
            for view in (left,right):
                facts={item["label"]:item["value"] for item in view["complete_semantic_observations"]}
                C.need(facts.get("saved-all-leaf-gradients-unchanged") is True,
                       "the frozen Saved expectation is checked only after complete actual observations are durable")
        output.append(dict(id=a["id"],complete_before_equality=receipt,exact=True))
    return output
