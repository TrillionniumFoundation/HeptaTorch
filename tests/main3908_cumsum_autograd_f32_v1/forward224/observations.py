"""Unchanged original224 observer through current64 Owner frames, followed by complete offline replay."""
import importlib
import json
import math
from pathlib import Path
import signal
import sys
import time
import common as C
import population
import engine
import wire
import sessions
import private_reference
import source_gate
import source_guard
import resources

SCOPE=dict(operation="cumsum",public_opcode=193,cases=224,float_cases=212,I64_controls=12,
    expected_axis_errors=12,reference_snapshots=660,original_engine_scope=engine.SCOPE,
    current_transport="original-Owner-stdin-frames-with-complete-physical-endpoints",
    current64_both_images_required=True,complete_every_frame_Owner=True,
    original_group_deadline_seconds=1200,original_frame_deadline_seconds=120,
    historical_numeric_qualification_inherited=False,autograd_qualified=False,
    explicit_dtype_or_out_qualified=False,full_PyTorch_complete=False)

def modules(env):
    sys.path.insert(0,str(env["producer"]/"tests"))
    for path,pin in env["config"]["original_inputs"].items():
        if path.startswith("tests/half_logical/"):env["inputs"].bind(env["producer"]/path,pin)
    original=importlib.import_module("half_logical.native")
    Live,Replay=sessions.session_classes(original)
    owner_wire=original.load_wire(env["producer"],env["inputs"].bind)
    return dict(original=original,Live=Live,Replay=Replay,wire=owner_wire)

def save_bounded(env,path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    C.need(len(raw)<=env["config"]["member_raw_limit"],"complete report within unchanged16MiB member limit")
    return C.write(path,raw)

def literal_logical(spec):
    width={0:4,2:8,4:8}[spec["dtype"]];raw=bytes.fromhex(spec["storage_hex"]);out=bytearray()
    for linear in range(math.prod(spec["shape"])):
        remaining=linear;at=spec["storage_offset"]
        for axis in range(len(spec["shape"])-1,-1,-1):
            at+=(remaining%spec["shape"][axis])*spec["strides"][axis];remaining//=spec["shape"][axis]
        out.extend(raw[at*width:(at+1)*width])
    return out.hex()

def validate_reference_row(row,spec):
    C.need(set(row)=={"name","spec","status","accepted","error","input_before","input_after","result",
            "result_independent","snapshot_count","warnings"} and row["name"]==spec["name"]
           and row["spec"]==spec and row["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION"
           and row["accepted"] is (not spec["expected_error"]) and row["warnings"]==[]
           and row["snapshot_count"]==2+int(row["accepted"]),"complete actual original-shaped reference record")
    before=row["input_before"];width={0:4,2:8,4:8}[spec["dtype"]]
    C.need(set(before)==engine.REFERENCE_FIELDS and before==row["input_after"]
           and before["dtype"]==spec["dtype"] and before["element_size"]==width
           and before["shape"]==spec["shape"] and before["strides"]==spec["strides"]
           and before["numel"]==math.prod(spec["shape"]) and before["storage_offset"]==spec["storage_offset"]
           and before["storage_bytes"]==width*spec["storage_elements"]
           and before["storage_hex"]==spec["storage_hex"] and before["logical_hex"]==literal_logical(spec)
           and before["requires_grad"] is False and before["is_leaf"] is True
           and before["is_view"] is True and before["retains_grad"] is False and before["version"]==0,
           "every literal input bit and all14 actual input fields, without computing cumsum")
    if row["accepted"]:
        value=row["result"]
        C.need(set(value)==engine.REFERENCE_FIELDS and row["error"] is None
               and row["result_independent"] is True and value["dtype"]==spec["dtype"]
               and value["element_size"]==width and value["shape"]==spec["shape"]
               and value["numel"]==before["numel"] and value["storage_offset"]==0
               and value["storage_bytes"]==width*value["numel"]
               and len(value["logical_hex"])==2*width*value["numel"]
               and value["logical_hex"]==value["storage_hex"]
               and value["version"]==0 and value["requires_grad"] is False and value["is_leaf"] is True
               and value["is_view"] is False and value["retains_grad"] is False,
               "complete fresh independent reference output; numerical words are actual Torch observations")
    else:
        C.need(row["result"] is None and row["result_independent"] is None
               and set(row["error"])=={"type","message"} and row["error"]["type"]=="IndexError"
               and type(row["error"]["message"]) is str and row["error"]["message"],
               "complete actual axis error and no output tensor")
    return row

def reference(env,directory,process_directory,process,argv,timeout):
    directory=Path(directory);raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    fixed,pop=population.read(env)
    C.need(report["schema"]=="heptatorch.main3908.public-cumsum224.fresh-private-reference.v1"
           and report["status"]=="OBSERVED_COMPLETE_CUMSUM224_FRESH_FIXED_TORCH"
           and report["source"]==C.SOURCE and report["population"]==pop
           and report["census"]==population.EXPECTED and len(report["rows"])==224
           and report["failures"]==[] and report["Torch_executed"] is True
           and report["Torch_execution_status"]=="ACTUAL_FIXED_TORCH_OBSERVED"
           and report["native_executed"] is False and report["host_expected_values_computed"] is False
           and report["historical_reference_result_reused"] is False
           and report["historical_population_identity_recreated"] is False
           and report["all_inputs_unchanged"] is True and report["rng_unchanged"] is True,
           "all original cases in a new fixed-Torch process, not historical numeric qualification")
    custody=private_reference.read(env,directory,process_directory,process,argv,timeout)
    binding=C.decode(env["inputs"].bind(directory/"private-reference-custody/binding.json"))
    C.need(C.canonical(report["oracle_provenance"])==C.canonical(binding["original_provenance"]),
           "the complete original eleven independent Torch predicates")
    source_gate.recorded_inputs(env,report["complete_inputs"])
    def case(index):
        entry=report["rows"][index]
        C.need(entry["index"]==index and entry["path"]=="case-%04d.json"%index and entry["observed"] is True
               and entry["identity"]["bytes"]<=env["config"]["member_raw_limit"],"entire actual reference case index")
        return validate_reference_row(C.decode(env["inputs"].bind(directory/entry["path"],entry["identity"])),fixed[index])
    snapshots=accepted=0
    for index in range(224):
        row=case(index);snapshots+=row["snapshot_count"];accepted+=int(row["accepted"])
    C.need(snapshots==660 and accepted==212 and
           {"case-%04d.json"%i for i in range(224)}=={p.name for p in directory.glob("case-*.json")},
           "exact660 observations and all224 saved cases without extras or omissions")
    C.need(env["inputs"].bind(directory/"rng-before.bin")==env["inputs"].bind(directory/"rng-after.bin"),
           "complete actual reference RNG unchanged")
    return dict(root=directory,report=report,identity=C.identity(raw),custody=custody,case=case,
                population=pop,cases=fixed)

def image(env,bound,side):
    row=bound["images"][side];raw,fact=env["G"].read(Path(row["path"]),row["identity"])
    C.need(C.canonical(fact["physical"])==C.canonical(row["physical"]),"whole admitted current image physical identity")
    env["inputs"].bind(Path(row["path"]),row["identity"])
    return Path(row["path"])

class GroupDeadline:
    def __enter__(self):
        self.old=signal.getsignal(signal.SIGALRM)
        C.need(signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0),"independent original group timer")
        self.started=time.monotonic()
        def expired(signum,frame):raise TimeoutError("original1200-second cumsum group deadline")
        signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,1200.0)
        return self
    def __exit__(self,*error):
        self.elapsed=time.monotonic()-self.started
        signal.setitimer(signal.ITIMER_REAL,0.0);signal.signal(signal.SIGALRM,self.old)
        if error[0] is None:C.need(self.elapsed<1200.0,"entire original group within1200seconds")
    def check(self):C.need(time.monotonic()-self.started<1200.0,"original1200-second complete-population deadline")

def execute_case(loaded,current,where,row,spec,replay,bind):
    saved=dict(index=spec["index"],status="FAIL");session=observer=None
    try:
        session=loaded["Replay" if replay else "Live"](current,loaded["wire"],where,bind)
        observer=engine.Observer(session)
        saved["observation"]=observer.case(row,spec);saved["status"]="PASS"
    except BaseException as error:
        saved["error"]=dict(type=type(error).__name__,message=str(error))
        if not replay:saved["complete_error"]=C.error(error)
    finally:
        if session is not None:
            try:
                saved["finish"]=session.finish();saved["frame_endpoints"]=session.frame_endpoints
                C.need(len(saved["frame_endpoints"])==saved["finish"]["frames"],
                       "two complete original Owner endpoints for every public request")
            except BaseException as error:
                saved["finish_error"]=dict(type=type(error).__name__,message=str(error));saved["status"]="FAIL"
                if not replay:saved["complete_finish_error"]=C.error(error)
        saved["checks"]=observer.checks if observer is not None else 0
    return saved

def run_side(env,bound,side,directory,fixed,loaded):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    current=image(env,bound,side);association=source_guard.check(C,env,bound,side)
    report=dict(schema="heptatorch.main3908.public-cumsum224.current64-native-index.v1",status="FAIL",
        source=C.SOURCE,side=side,image=bound["images"][side],reference=fixed["identity"],population=fixed["population"],
        scope=SCOPE,complete_current_source_association=association,rows=[],failures=[],
        native_executed=False,Torch_executed=False,host_expected_values_computed=False,
        historical_reference_result_reused=False,historical_numeric_qualification_inherited=False,
        counts=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0),completed_census={k:0 for k in population.EXPECTED})
    try:
        report["startup_resources"]=resources.resources(directory,initial=True)
        with GroupDeadline() as budget:
            for index,spec in enumerate(fixed["cases"]):
                budget.check();row=fixed["case"](index);where=directory/("case-%04d"%index)
                report["native_executed"]=None
                saved=execute_case(loaded,current,where,row,spec,False,env["inputs"].bind)
                report["native_executed"]=True if "finish" in saved else None
                where.mkdir(parents=True,exist_ok=True);pin=save_bounded(env,where/"observation.json",saved)
                report["rows"].append(dict(index=index,path="case-%04d/observation.json"%index,identity=pin,status=saved["status"]))
                for key in report["counts"]:
                    report["counts"][key]+=saved["checks"] if key=="checks" else saved.get("finish",{}).get(key,0)
                if saved["status"]=="PASS":
                    c=report["completed_census"];c["cases"]+=1;c["cumsum_calls"]+=1
                    c["input_elements"]+=math.prod(spec["shape"]);c["reference_snapshots"]+=row["snapshot_count"]
                    c["accepted"]+=int(saved["observation"]["accepted"]);c["axis_errors"]+=int(not saved["observation"]["accepted"])
                else:report["failures"].append(index)
                if index%32==0 or saved["status"]!="PASS":
                    print(json.dumps(dict(side=side,index=index,status=saved["status"],error=saved.get("error"),
                                          finish_error=saved.get("finish_error"))),flush=True)
                budget.check()
        report["group_elapsed_seconds"]=budget.elapsed
        report["final_resources"]=resources.resources(directory,initial=False)
        image(env,bound,side);env["inputs"].finish();report["all_inputs_unchanged"]=True
        C.need(len(report["rows"])==224 and report["failures"]==[]
               and report["completed_census"]==population.EXPECTED,"every original224 case on this current image")
        report["status"]="PASS_ALL_CUMSUM224_CURRENT64_CASES";report["native_executed"]=True
    except BaseException as error:report["error"]=C.error(error)
    report["cases"]=len(report["rows"]);save_bounded(env,directory/"report.json",report)
    return report

def read_side(env,bound,side,directory,fixed,loaded,output):
    directory=Path(directory);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.main3908.public-cumsum224.current64-native-index.v1"
           and report["status"]=="PASS_ALL_CUMSUM224_CURRENT64_CASES" and report["source"]==C.SOURCE
           and report["side"]==side and C.canonical(report["image"])==C.canonical(bound["images"][side])
           and report["reference"]==fixed["identity"] and report["population"]==fixed["population"]
           and report["scope"]==SCOPE and report["cases"]==len(report["rows"])==224
           and report["failures"]==[] and report["completed_census"]==population.EXPECTED
           and report["native_executed"] is True and report["Torch_executed"] is False
           and report["host_expected_values_computed"] is False and report["historical_reference_result_reused"] is False
           and report["historical_numeric_qualification_inherited"] is False and report["all_inputs_unchanged"] is True
           and type(report["group_elapsed_seconds"]) in (int,float) and 0<=report["group_elapsed_seconds"]<1200,
           "complete new224 native population and unchanged exact qualification boundary")
    current=image(env,bound,side)
    C.need(C.canonical(report["complete_current_source_association"])==
           C.canonical(source_guard.check(C,env,bound,side)),"all actual current cumsum routes still bound")
    for label,initial in (("startup_resources",True),("final_resources",False)):
        value=report[label];disk=(22 if initial else 2)*(1<<30);memory=(3 if initial else 2)*(1<<30)
        C.need(value["disk_floor"]==disk and value["memory_floor"]==memory
               and value["disk_free"]>=disk and value["memory_available"]>=memory,"original complete recorded resource reserves")
    totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0);custody=[]
    with GroupDeadline() as budget:
        for index,entry in enumerate(report["rows"]):
            budget.check()
            C.need(entry["index"]==index and entry["path"]=="case-%04d/observation.json"%index
                   and entry["status"]=="PASS" and entry["identity"]["bytes"]<=env["config"]["member_raw_limit"],
                   "each original native record has its complete ordered identity")
            where=directory/("case-%04d"%index);saved=C.decode(env["inputs"].bind(directory/entry["path"],entry["identity"]))
            case_inputs=C.Inputs(env["G"])
            observed=execute_case(loaded,current,where,fixed["case"](index),fixed["cases"][index],True,case_inputs.bind)
            C.need(C.canonical(observed)==C.canonical(saved) and observed["status"]=="PASS",
                   "entire unchanged original engine result, exact words, identities, every frame and EOF reproduced")
            owners=C.decode(case_inputs.bind(where/"owners.json"));names={v["sha256"]+".owner.xz" for v in owners}
            C.need(names=={p.name for p in where.glob("*.owner.xz")},"every complete original Owner archive, no omissions")
            for key in totals:totals[key]+=observed["checks"] if key=="checks" else observed["finish"][key]
            case_inputs.finish();record=dict(side=side,index=index,original_record=entry["identity"],
                                            complete_inputs=case_inputs.rows,all_inputs_unchanged=True)
            path="case-%04d-custody.json"%index;custody.append(dict(index=index,path=path,identity=save_bounded(env,output/path,record)))
            budget.check()
    C.need(totals==report["counts"],"every complete frame/Owner/check contributes to the actual census")
    for entry in custody:
        record=C.decode(env["G"].read(output/entry["path"],entry["identity"])[0])
        C.need(record["side"]==side and record["index"]==entry["index"] and record["all_inputs_unchanged"] is True,
               "complete original case custody")
        for path,wanted in record["complete_inputs"].items():
            _,actual=env["G"].read(Path(path),wanted["identity"])
            C.need(C.canonical(actual)==C.canonical(wanted),"all case bytes and seven physical fields unchanged at final EOF")
    image(env,bound,side)
    return dict(schema="heptatorch.main3908.public-cumsum224.complete-current64-replay.v1",
        status="PASS_COMPLETE_SAVED_CURRENT64_CUMSUM224_REPLAY",numerical_qualified=True,
        side=side,original_report=C.identity(raw),counts=totals,cases=224,completed_census=population.EXPECTED,
        complete_case_custody=custody,all_case_inputs_rechecked_after_complete_population=True,
        original_cumsum224_engine_unchanged=True,original_exact_word_and_lifecycle_predicates_unchanged=True,
        complete_every_frame_Owner_endpoints=True,historical_numeric_qualification_inherited=False,
        native_executed=False,Torch_executed=False)
