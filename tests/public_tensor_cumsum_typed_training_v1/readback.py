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
            if spec["expected_reference_failure"] else "OBSERVED_COMPLETE_TYPED_CUMSUM_ACTIONS")
        and case["cleanup_errors"]==case["complete_warnings"]==[]
        and case["assertions"] and all(row["passed"] is True for row in case["assertions"]),
        "entire actual typed program, expected status and cleanup")
    rows=owner["rows"];first,last=case["first_frame"],case["last_frame"]
    frames=window(C,rows,first,last);covered=set();handles={};bindings=[]
    def handle(name):
        if name=="output" and name not in handles:
            C.need(not spec["sum_after"],"explicit sum has its own returned output")
            handles[name]=handles["scan-"+str(len(spec["scans"])-1)]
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
        elif name=="as_strided":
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
        elif name in ("add","mul"):
            expected=(2,1 if name=="add" else 3,handle(args["left"]),handle(args["right"]),0,0,0,0)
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
            C.need(spec["expected_reference_failure"] and name in ("cumsum","backward")
                and status==spec["expected_native_status"]==op["native_status"]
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
    C.need(len(failures)==int(spec["expected_reference_failure"]),
           "complete original case includes exactly its expected refusal or no refusals")
    (expected_case if fixed_validator is None else fixed_validator)(C,P,spec,case,counts,handles)
    return dict(id=spec["id"],complete_snapshot_bindings=bindings,complete_operation_counts=counts,
                frames=last-first,exact_old_wire_preserved=True)


def expected_case(C,P,spec,case,counts,handles):
    """Rebind operation inputs to the fixed fixture, rather than trusting a recorded intent."""
    shape=[] if spec["parent"]=="sum" or spec["sum_after"] else spec["shape"]
    failure=spec["expected_reference_failure"]
    scan_failed=failure and spec["id"].startswith("invalid-dimension-")
    singleton=spec.get("required_raw_incoming_passthrough",False)
    seed_created=not scan_failed and not spec["implicit_seed"]
    raw,physical,stride=P.physical_literal(spec["words"],spec["shape"],spec["input_stride"],spec["dtype"])
    literals={"input" if stride is None else "input-storage":dict(dtype=spec["dtype"],
        shape=physical,logical_shape=spec["shape"],storage_hex=raw.hex(),
        requires_grad=True if stride is None else False)}
    if seed_created:
        raw,physical,stride=P.physical_literal(spec["seed_words"],shape,spec["seed_stride"],spec["dtype"])
        literals["seed" if stride is None else "seed-storage"]=dict(dtype=spec["dtype"],
            shape=physical,logical_shape=shape,storage_hex=raw.hex(),requires_grad=False)
    if singleton and not failure:
        zero=["0"*(2*P.WIDTHS[spec["dtype"]]) for unused in range(P.count(shape))]
        raw,physical,stride=P.physical_literal(zero,shape,None,spec["dtype"])
        literals["zero-seed"]=dict(dtype=spec["dtype"],shape=physical,logical_shape=shape,
                                  storage_hex=raw.hex(),requires_grad=False)
    actual={row["output"]:row["arguments"] for row in case["complete_operations"]
            if row["operation"]=="literal"}
    C.need(actual==literals,"all literal arguments are reconstructed from the original word fixture")
    scans=[row for row in case["complete_operations"] if row["operation"]=="cumsum"]
    expected_scans=1 if scan_failed else len(spec["scans"])
    C.need(len(scans)==expected_scans,"complete source-owned scan population")
    for i,row in enumerate(scans):
        expected_input=("input" if spec["parent"]=="leaf" else "parent") if i==0 else "scan-"+str(i-1)
        C.need(row["output"]=="scan-"+str(i)
            and row["arguments"]==dict(input=expected_input,dim=spec["scans"][i]),
            "complete fixed signed dimension and parent order")
    phases=[] if failure else (["first-"+str(i) for i in range(spec["repeats"])]
        +["clear-rebound"]+(["existing-zero","existing-zero-plus-incoming"] if singleton else []))
    alive=[i for i in range(len(spec["scans"])) if i not in spec["release_intermediate_indexes"]]
    expected={97:len(literals),193:expected_scans}
    def put(op,value):
        if value:
            expected[op]=expected.get(op,0)+value
    put(111,int(spec["input_stride"] is not None)+int(seed_created and spec["seed_stride"] is not None))
    put(90,int(spec["input_stride"] is not None))
    put(18,int(spec["parent"]=="clone"))
    put(3,int(spec["parent"] in ("neg","exp","square")))
    put(4,int(spec["parent"]=="sum")+int(spec["sum_after"] and not scan_failed))
    put(93,0 if scan_failed else len(spec["scans"]))
    put(19,int(spec["mutate_saved_output"]))
    put(60200,int(spec["mutate_saved_output"]))
    put(57,0 if scan_failed else 1 if failure else len(phases))
    put(92,0 if failure else 1+int(singleton))
    put(91,0 if failure else len(phases)*(2+len(alive))+1+int(singleton))
    C.need({key:value for key,value in counts.items() if key!=41}==expected,
           "all exact source-owned original public operations, without hidden computation")
    scalar={}
    for phase in phases:
        scalar[phase+"/canonical"]=handles[phase+"-leaf-gradient"]==handles[phase+"-canonical-gradient"]
        for i in alive:
            scalar[phase+"/retained-present-"+str(i)]=handles[phase+"-retained-"+str(i)]>0
    if not failure:
        scalar["gradient-cleared"]=next(row for row in case["complete_operations"]
            if row["output"]=="absent-gradient")["result_handle"] is None
        scalar["clear-rebound/new-binding"]=handles["clear-rebound-leaf-gradient"]!=handles[
            "first-"+str(spec["repeats"]-1)+"-leaf-gradient"]
        for i in range(1,spec["repeats"]):
            scalar["first-"+str(i)+"/same-existing-binding"]=handles["first-"+str(i)+"-leaf-gradient"]==handles[
                "first-"+str(i-1)+"-leaf-gradient"]
    else:
        stage,status,kind=P.failure_contract(spec)
        scalar["expected-refusal"]=dict(stage=stage,native_status=status,reference_exception=kind)
    actual_scalar={row["label"]:row["value"] for row in case["complete_semantic_observations"]
        if not (type(row["value"]) is dict and "logical_hex" in row["value"])}
    C.need(actual_scalar==scalar,"canonical getter/clear/rebind identities follow actual original capabilities")
    snapshots={row["label"]:row["value"] for row in case["complete_semantic_observations"]
        if type(row["value"]) is dict and "logical_hex" in row["value"]}
    before=snapshots["source-before"]
    C.need(before["dtype"]==spec["dtype"] and before["shape"]==spec["shape"]
        and before["logical_hex"]==P.word_bytes(spec["words"],spec["dtype"]).hex()
        and before["requires_grad"] is True and before["is_leaf"] is True,
        "actual source snapshot contains the complete original word population and leaf metadata")
    after=snapshots["source-after-expected-refusal" if failure else "source-after"]
    C.need(before==after,"whole original input remains unchanged even after expected failure")

def read(C,env,M,image,root,family,backend,side):
    inputs=env["inputs"];root=Path(root).resolve(strict=True)
    stored=C.decode(inputs.read(root/"report.json"))
    report=M["records"].unpack(C,stored,inputs,root)
    C.need(report["schema"]=="heptatorch.cumsum-typed.actual-worker.v1"
        and report["status"]=="OBSERVED_COMPLETE_CUMSUM_TYPED_WORKER"
        and report["family"]==family and report["backend"]==backend and report["side"]==side
        and report["contract"]==env["contract"] and report["image_binding"]==image["binding_identity"]
        and report["source"]==image["candidate_source"] and report["native"]==image["proof"]["native"]
        and report["old_image_qualification_transferred"] is False
        and report["original224_qualification_transferred"] is False
        and report["actual_native_executed"] is (backend=="native")
        and report["actual_Torch_executed"] is (backend=="reference")
        and not any(k in report for k in ("failure","cleanup_failure","reference_finish_failure")),
        "complete original worker identity, domain and terminal")
    plan=C.decode(inputs.read(C.relative(C.ROOT,env["config"]["population_plan"]["path"]),
                             env["config"]["population_plan"]))
    typed=M["population"].validate(plan)
    C.need(family in ("legacy30","typed92","binary4"),"exact independent family")
    specs=(M["old_population"].cases() if family=="legacy30" else
           plan["cases"] if family=="typed92" else M["binary"].cases())
    expected=[s["name"] if family=="legacy30" else s["id"] for s in specs]
    C.need(len(report["cases"])==len(report["case_outputs"])==len(expected)
        and [r["id"] for r in report["cases"]]==expected
        and len(report["complete_population_progress"])==len(expected)
        and report["complete_population_observation"]["cases"]==len(expected),
        "whole ordered original30 or new92 population")
    for ordinal,(spec,row,fact,step) in enumerate(zip(specs,report["cases"],report["case_outputs"],
                                                   report["complete_population_progress"])):
        path=root/"cases"/("%03d.json"%ordinal)
        C.need(row["spec"]==spec and fact["path"]==str(path)
            and C.whole(path,fact["identity"])[1]==fact
            and C.encode(C.decode(inputs.read(path,fact["identity"])))==C.encode(row)
            and step==dict(ordinal=ordinal,id=expected[ordinal],status="COMPLETE_CASE_SAVED",
                           complete_result=row,complete_durable_case_receipt=fact),
            "every original full case and physical receipt was retained before the next case")
    owners={};proofs=[]
    R=M["old_readback"]
    if backend=="native":
        expected_owners=1 if family=="binary4" else 2
        C.need(len(report["complete_Owner_journals"])==expected_owners,
               "complete exact source-owned Owner population")
        for ordinal,saved in enumerate(report["complete_Owner_journals"]):
            path=(root/"native"/("owner-"+str(ordinal))).resolve(strict=True)
            C.need(saved["root"]==str(path),"fixed Owner order and source-owned directory")
            value=R.read_owner(C,inputs,image["journal"],image["protocol"],path,
                               image["proof"]["native"],image["candidate_source"])
            C.need(value["runtime"]==saved["runtime"] and value["state"]==saved["terminal"]
                and value["events"]==saved["complete_event_readback"],"all original saved Owner terminals match raw wire")
            owners[value["root"]]=value
        C.need(len({x["transport"]["pid"] for x in owners.values()})==expected_owners,
               "all explicitly required Owners are distinct actual processes")
        main=owners[str((root/"native/owner-0").resolve(strict=True))]
        foreign=None if family=="binary4" else owners[str((root/"native/owner-1").resolve(strict=True))]
        last=1
        for spec,row in zip(specs,report["cases"]):
            C.need(row["first_frame"]==last,"every complete case interval is contiguous")
            if family=="legacy30":
                proofs.append(R.bind_cumsum_case(C,row,main["rows"],owners,main["root"],M["old_observe"]))
            else:
                proofs.append(typed_case(C,row,spec,main,owners,R,M["actions"],M["population"],
                    M["binary"].expected_case if family=="binary4" else None))
            last=row["last_frame"]
        if family=="legacy30":
            controls=R.bind_cumsum_controls(C,report,main,foreign,last)
            C.need(report["complete_original_cumsum_census"]==M["old_population"].validate(specs)
                and sum(x["actual_cumsum_calls"] for x in proofs)==32
                and sum(x["actual_backward_calls"] for x in proofs)==87,
                "unchanged original30 word, backward and lifecycle census")
        elif family=="typed92":
            controls=typed_controls(C,report,main,foreign,owners,R,last)
        else:
            tail=window(C,main["rows"],last,len(main["rows"]))
            C.need(all(row["status"]==0 and all(cmd[0]==41 for cmd in row["commands"])
                for row in tail),"binary-family tail contains only original deferred release")
            for row in tail:
                for record in row["records"]:
                    ack(C,record,1)
            controls=None
    else:
        C.need(report["complete_Owner_journals"]==[] and report["oracle_provenance"]["status"]=="PASS"
            and len(report["oracle_provenance"]["checks"])==11
            and all(type(v) is bool and v for v in report["oracle_provenance"]["checks"].values()),
            "exact independent original reference and zero native Owners")
        for row in report["cases"]:
            if family=="legacy30":
                C.need(row["status"]=="OBSERVED" and row["first_frame"] is None and row["last_frame"] is None
                    and row["complete_snapshots"]==[]
                    and row["complete_observed"]["status"]=="PASS_OBSERVED_COMPLETE_CUMSUM_AD_ACTIONS"
                    and row["complete_observed"]["warnings"]==row["complete_observed"]["cleanup_errors"]==[],
                    "unchanged original30 full reference actions")
            else:
                C.need(row["backend"]=="pinned-Torch" and row["first_frame"] is row["last_frame"] is None
                    and row["cleanup_errors"]==row["complete_warnings"]==[]
                    and all(v["passed"] is True for v in row["assertions"]),
                    "complete actual typed reference, including observed refusal categories")
                for item in row["complete_snapshots"]:
                    C.need("complete_native_metadata" not in item["complete_snapshot"],
                           "actual reference never claims native metadata")
        controls=None
    C.recorded_inputs(env,report["complete_inputs_after"])
    return report,dict(cases=proofs,controls=controls,
        complete_Owner_frames={key:len(value["rows"]) for key,value in owners.items()},
        expected_population=(typed if family=="typed92" else M["binary"].validate(C,M["population"])
                             if family=="binary4" else M["old_population"].validate(specs)))

def typed_controls(C,report,main,foreign,owners,R,last):
    value=report["typed_controls"]
    expected=[("foreign-F64-Owner-seed",None,None),("wrong-seed-dtype",2,[57]),
              ("wrong-seed-shape",2,[57]),("non-boolean-native-retain-flag",4,[93])]
    C.need(value["status"]=="OBSERVED_FOUR_EXACT_TYPED_CONTROLS"
        and value["main_first"]==last and value["foreign_first"]==1
        and len(value["complete_controls"])==4,
        "complete finite native-only Owner/refusal population")
    bindings=[]
    for row,(name,status,opcodes) in zip(value["complete_controls"],expected):
        C.need(row["name"]==name and row["native_status"]==status and row["native_opcodes"]==opcodes,
               "exact original typed refusal semantics")
        selected=window(C,main["rows"],row["first_frame"],row["last_frame"])
        if status is None:
            C.need(selected==[] and row["complete_error"]["type"]=="ValueError",
                   "foreign-Owner host refusal performs no native request")
        else:
            C.need(selected and all(x["status"]==0 for x in selected[:-1])
                and selected[-1]["status"]==status and not selected[-1]["records"]
                and [cmd[0] for cmd in selected[-1]["commands"]]==opcodes
                and row["complete_error"]["type"]=="NativeError",
                "all original refused native bytes, status and opcode are retained")
        bindings.append(dict(name=name,complete_frame_identities=[
            dict(request=x["request"],response=x["response"],status=x["status"]) for x in selected]))
    for key in ("complete_source_before","complete_source_after"):
        bindings.append(R.bind_full_snapshot(C,value[key],owners))
    C.need(value["complete_source_before"]["complete_native_metadata"]==
        value["complete_source_after"]["complete_native_metadata"]
        and value["complete_source_before"]["logical_hex"]==value["complete_source_after"]["logical_hex"],
        "complete source bytes/Version/layout preserved through all exact refusals")
    main_ops=[cmd[0] for row in main["rows"][last:] for cmd in row["commands"]]
    foreign_ops=[cmd[0] for row in foreign["rows"][1:] for cmd in row["commands"]]
    C.need(main_ops.count(97)==3 and main_ops.count(193)==1 and main_ops.count(57)==2
        and main_ops.count(93)==1 and main_ops.count(91)==1
        and set(main_ops)<={97,193,57,93,91,13,96,98,41}
        and foreign_ops.count(97)==1 and set(foreign_ops)<={97,13,96,41},
        "all and only typed control setup/query/refusal/release commands")
    return dict(complete_controls=value,complete_bindings=bindings)

def compare(C,M,family,native,reference,capture):
    C.need(native["family"]==reference["family"]==family
        and len(native["cases"])==len(reference["cases"])=={"legacy30":30,"typed92":92,"binary4":4}[family],
        "both complete independently observed comparison populations")
    output=[]
    for a,b in zip(native["cases"],reference["cases"]):
        C.need(a["id"]==b["id"] and a["spec"]==b["spec"],"exact same complete source-owned case")
        if family=="legacy30":
            left,right=a["complete_observed"],b["complete_observed"]
        else:
            left,right=M["actions"].comparison_view(a),M["actions"].comparison_view(b)
        observed=dict(schema="heptatorch.cumsum-typed.before-equality.v1",
            id=a["id"],family=family,complete_native_view=left,complete_reference_view=right,
            status="OBSERVED_COMPLETE_COMPARISON_INPUTS_NOT_YET_QUALIFIED")
        receipt=capture(len(output),a["id"],observed)
        C.need(receipt["identity"]==C.identity(C.encode(observed))
            and C.whole(receipt["path"],receipt["identity"])[1]==receipt,
            "complete original comparison inputs are saved before equality")
        C.need(C.encode(left)==C.encode(right),"all raw words/metadata/lifecycle/refusals compare exactly: "+a["id"])
        output.append(dict(id=a["id"],complete_before_equality=receipt,exact=True))
    return output
