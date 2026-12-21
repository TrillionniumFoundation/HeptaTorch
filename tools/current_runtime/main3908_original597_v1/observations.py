"""Complete original AD597 engine on current64 images, with per-case durable reports."""
import importlib
from pathlib import Path
import struct
import sys
import common as C
import population
import engine
import compare
import sessions
import private_reference
import source_gate

def modules(env):
    sys.path.insert(0,str(env["producer"]/"tests"))
    for path,pin in env["config"]["original_inputs"].items():
        if path.startswith(("tests/numeric_predicates/","tests/half_logical/")):
            env["inputs"].bind(env["producer"]/path,pin)
    original=importlib.import_module("numeric_predicates.native")
    Live,Replay=sessions.session_classes(original)
    return dict(original=original,Live=Live,Replay=Replay,
                wire=original.load_wire(env["producer"],env["inputs"].bind))

def save_bounded(env,path,value):
    import json
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    C.need(len(raw)<=env["config"]["member_raw_limit"],"complete individual report within unchanged16MiB member cap")
    return C.write(path,raw)

def reference(env,directory,process_directory,process,argv,timeout):
    directory=Path(directory);raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    fixed,pop=population.read(env)
    C.need(report["schema"]=="heptatorch.main3908.original597.fresh-private-reference.v1"
           and report["status"]=="OBSERVED_COMPLETE_ORIGINAL597_FRESH_FIXED_TORCH"
           and report["source"]==C.SOURCE and report["population"]==pop
           and report["census"]==pop["census"] and len(report["rows"])==597
           and report["failures"]==[] and report["Torch_executed"] is True
           and report["Torch_execution_status"]=="ACTUAL_FIXED_TORCH_OBSERVED"
           and report["native_executed"] is False and report["host_expected_values_computed"] is False
           and report["historical_reference_result_reused"] is False
           and report["historical_population_identity_recreated"] is False
           and report["all_inputs_unchanged"] is True and report["rng_unchanged"] is True,
           "every original case observed in the new fixed-Torch process, with distinct historical provenance")
    custody=private_reference.read(env,directory,process_directory,process,argv,timeout)
    C.need(C.canonical(report["oracle_provenance"])==
           C.canonical(C.decode(env["inputs"].bind(directory/"private-reference-custody/binding.json"))["original_provenance"]),
           "same complete original eleven independent Torch predicates")
    source_gate.recorded_inputs(env,report["complete_inputs"])
    names=set()
    def blob(pin):
        C.need(type(pin) is dict and set(pin)=={"path","bytes","sha256"}
               and pin["path"]=="blobs/"+pin["sha256"]+".bin","canonical complete actual observation blob")
        names.add(pin["path"])
        return env["inputs"].bind(env["G"].relative(directory,pin["path"]),pin)
    def tensor(value):
        C.need(value["dtype"]=="torch.float64" and value["element_size"]==8,"actual original binary64 tensor")
        logical,storage=blob(value["logical"]),blob(value["storage"])
        C.need(len(logical)==8*value["numel"] and len(storage)==value["storage_bytes"],
               "whole actual logical and physical tensor extents")
    def case(index):
        entry=report["rows"][index]
        C.need(entry["index"]==index and entry["path"]=="case-%04d.json"%index
               and entry["accepted"] is True and entry["identity"]["bytes"]<=env["config"]["member_raw_limit"],
               "complete actual case index")
        value=C.decode(env["inputs"].bind(directory/entry["path"],entry["identity"]))
        C.need(value["index"]==index and value["spec"]==fixed[index] and value["accepted"] is True
               and value["rng_unchanged"] is True,"exact original spec and full actual case")
        return value
    for index,spec in enumerate(fixed):
        row=case(index)
        tensor(row["input"])
        literal=struct.pack("<%dQ"%len(spec["logical_words"]),*spec["logical_words"])
        C.need(blob(row["input"]["logical"])==literal==blob(row["input"]["storage"]),
               "every original literal input word in both complete actual byte views")
        C.need(all(row[k] is True for k in ("complete_source_tensor_unchanged",
               "all_old_nonleaf_gradients_unchanged","gradients_survive_all_graph_handles_dropped"))
               and row["failed_backward_atomicity_qualified"] is False
               and len(row["forwards"])==len(spec["operations"]) and len(row["steps"])==3,
               "complete original forward/retention/lifetime obligations")
        for value in row["forwards"]:tensor(value)
        for step_index,step in enumerate(row["steps"]):
            C.need(step["index"]==step_index and len(step["gradients"])==len(spec["operations"])+1
                   and len(step["same_previous_gradient_tensor"])==len(step["gradients"])
                   and all(v is True for v in step["previous_nonleaf_gradients_unchanged"]),
                   "all original gradient and retained-identity observations")
            seed=struct.pack("<%dQ"%len(spec["logical_words"]),*spec["gradient_seeds"][step_index])
            C.need(blob(step["seed"]["logical"])==seed==blob(step["seed"]["storage"]),
                   "all complete original upstream gradient words")
            tensor(step["seed"])
            for value in step["gradients"]:tensor(value)
        C.need(row["freed_backward_error"]["type"]=="RuntimeError" and row["freed_backward_error"]["message"]
               and row["held_after_clear"]==row["held_after_drop"]
               and len(row["held_after_clear"])==1+3*len(spec["operations"]),
               "original freed graph error and complete held-gradient population")
        for label in ("held_after_clear","held_after_drop"):
            for item in row[label]:
                C.need(0<=item["node_index"]<=len(spec["operations"]),"every held gradient graph index")
                tensor(item["tensor"])
    C.need(names=={"blobs/"+p.name for p in (directory/"blobs").iterdir() if p.is_file()}
           and all(p.is_file() and not p.is_symlink() for p in (directory/"blobs").iterdir()),
           "all and only original complete tensor blobs")
    C.need({"case-%04d.json"%i for i in range(597)}=={p.name for p in directory.glob("case-*.json")},
           "all and only original597 full case records")
    C.need(env["inputs"].bind(directory/"rng-before.bin")==env["inputs"].bind(directory/"rng-after.bin"),
           "entire independent reference RNG unchanged")
    return dict(root=directory,report=report,identity=C.identity(raw),blob=blob,custody=custody,
                case=case,population=pop)

def image(env,bound,side):
    row=bound["images"][side]
    raw,fact=env["G"].read(Path(row["path"]),row["identity"])
    C.need(C.canonical(fact["physical"])==C.canonical(row["physical"]),"whole current admitted image physical identity")
    env["inputs"].bind(Path(row["path"]),row["identity"])
    return Path(row["path"])

def add_summary(total,saved):
    # The complete original summarize function executes on each complete case.
    # Only its integer counters and histograms are merged; no comparison row is omitted from the saved case.
    partial=engine.summarize([saved])
    for phase,value in partial.items():
        target=total.setdefault(phase,{})
        for key,item in value.items():
            if isinstance(item,dict):
                counts=target.setdefault(key,{})
                for label,count in item.items():
                    C.need(type(count) is int and count>=0,"original complete histogram integer")
                    counts[label]=counts.get(label,0)+count
            else:
                C.need(type(item) is int and item>=0,"original complete summary integer")
                target[key]=target.get(key,0)+item

def run_side(env,bound,side,directory,fixed,loaded):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False);current=image(env,bound,side)
    report=dict(schema="heptatorch.main3908.original597.current64-native-index.v1",status="FAIL",
        source=C.SOURCE,side=side,image=bound["images"][side],reference=fixed["identity"],population=fixed["population"],
        rows=[],failures=[],numerical_failures=[],structural_failures=[],summary={},
        native_executed=False,Torch_executed=False,host_expected_values_computed=False,
        old_image_qualification_inherited=False,historical_reference_result_reused=False,
        counts=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0),
        completed_census={key:0 for key in population.EXPECTED})
    for index in range(597):
        row=fixed["case"](index);where=directory/("case-%04d"%index)
        saved=dict(index=index,status="FAIL_STRUCTURAL");session=observer=None
        try:
            session=loaded["Live"](current,loaded["wire"],where,env["inputs"].bind)
            report["native_executed"]=True
            observer=loaded["original"].Observer(session,loaded["wire"],fixed)
            saved["result"]=engine.execute(observer,row,compare)
            saved["status"]="PASS" if saved["result"]["accepted"] else "FAIL_NUMERICAL"
        except BaseException as error:saved["error"]=C.error(error)
        finally:
            if session is not None:
                try:
                    saved["finish"]=session.finish();saved["frame_endpoints"]=session.frame_endpoints
                    C.need(len(saved["frame_endpoints"])==saved["finish"]["frames"],
                           "two entire Owner endpoints at every original frame")
                except BaseException as error:
                    saved["finish_error"]=C.error(error);saved["status"]="FAIL_STRUCTURAL"
            saved["checks"]=observer.checks if observer is not None else 0
            pin=save_bounded(env,where/"observation.json",saved)
        report["rows"].append(dict(index=index,path="case-%04d/observation.json"%index,identity=pin,status=saved["status"]))
        for key in report["counts"]:
            report["counts"][key]+=saved["checks"] if key=="checks" else saved.get("finish",{}).get(key,0)
        add_summary(report["summary"],saved)
        if "result" in saved:
            result=saved["result"];census=report["completed_census"]
            census["cases"]+=1;census["input_elements"]+=len(row["spec"]["logical_words"])
            for key in ("forward_calls","backward_calls","leaf_gradient_observations","retained_gradient_observations"):
                census[key]+=result[key]
        if index%16==0 or saved["status"]!="PASS":
            import json
            print(json.dumps(dict(side=side,index=index,status=saved["status"],
                                 error=saved.get("error"),finish_error=saved.get("finish_error"))),flush=True)
        if saved["status"]!="PASS":
            report["failures"].append(index)
            report["numerical_failures" if saved["status"]=="FAIL_NUMERICAL" else "structural_failures"].append(index)
    image(env,bound,side);env["inputs"].finish()
    report.update(cases=len(report["rows"]),all_inputs_unchanged=True)
    if report["cases"]==597 and not report["failures"]:
        C.need(report["completed_census"]==population.EXPECTED,"complete actual original operation and gradient counts")
        report["status"]="PASS_ALL_ORIGINAL597_CURRENT64_CASES"
    save_bounded(env,directory/"report.json",report)
    return report

def read_side(env,bound,side,directory,fixed,loaded,output):
    directory=Path(directory);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.main3908.original597.current64-native-index.v1"
           and report["status"] in ("PASS_ALL_ORIGINAL597_CURRENT64_CASES","FAIL")
           and report["source"]==C.SOURCE and report["side"]==side
           and C.canonical(report["image"])==C.canonical(bound["images"][side])
           and report["reference"]==fixed["identity"] and report["population"]==fixed["population"]
           and report["cases"]==len(report["rows"])==597 and report["native_executed"] is True
           and report["Torch_executed"] is False and report["host_expected_values_computed"] is False
           and report["old_image_qualification_inherited"] is False
           and report["historical_reference_result_reused"] is False,
           "complete new current64 attempt, with no old-image or old-reference qualification transfer")
    current=image(env,bound,side);totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0)
    failures=[];numerical=[];structural=[];owner_files=owner_bytes=0;summary={};custody=[];completed={key:0 for key in population.EXPECTED}
    for index,entry in enumerate(report["rows"]):
        C.need(entry["index"]==index and entry["path"]=="case-%04d/observation.json"%index
               and entry["identity"]["bytes"]<=env["config"]["member_raw_limit"],"all original597 individual native records")
        where=directory/("case-%04d"%index);saved=C.decode(env["inputs"].bind(directory/entry["path"],entry["identity"]))
        row=fixed["case"](index)
        C.need(saved["index"]==index and saved["status"]==entry["status"],"complete original native case identity/status")
        case_inputs=C.Inputs(env["G"])
        session=loaded["Replay"](current,loaded["wire"],where,case_inputs.bind)
        observer=loaded["original"].Observer(session,loaded["wire"],fixed)
        observed=dict(index=index,status="FAIL_STRUCTURAL")
        try:
            observed["result"]=engine.execute(observer,row,compare)
            observed["status"]="PASS" if observed["result"]["accepted"] else "FAIL_NUMERICAL"
        except BaseException as error:observed["error"]=dict(type=type(error).__name__,message=str(error))
        observed["finish"]=session.finish();observed["frame_endpoints"]=session.frame_endpoints;observed["checks"]=observer.checks
        expected=dict(saved)
        if "error" in expected:expected["error"]={k:expected["error"][k] for k in ("type","message")}
        C.need(C.canonical(observed)==C.canonical(expected)
               and len(observed["frame_endpoints"])==observed["finish"]["frames"],
               "entire original result, failures, frame EOF and complete Owner endpoints reproduced")
        owners=C.decode(case_inputs.bind(where/"owners.json"));names={v["sha256"]+".owner.xz" for v in owners}
        C.need(names=={p.name for p in where.glob("*.owner.xz")},"all original complete Owner archives")
        owner_files+=len(names);owner_bytes+=sum(v["length"] for v in owners)
        for key in totals:totals[key]+=observer.checks if key=="checks" else observed["finish"][key]
        add_summary(summary,observed)
        if "result" in observed:
            actual=observed["result"];completed["cases"]+=1
            completed["input_elements"]+=len(row["spec"]["logical_words"])
            for key in ("forward_calls","backward_calls","leaf_gradient_observations","retained_gradient_observations"):
                completed[key]+=actual[key]
        case_inputs.finish()
        record=dict(schema="heptatorch.main3908.original597.complete-case-custody.v1",
            side=side,index=index,complete_original_observation=entry["identity"],
            complete_inputs=case_inputs.rows,all_complete_case_inputs_unchanged=True)
        path="case-%04d-custody.json"%index
        custody.append(dict(index=index,path=path,identity=save_bounded(env,output/path,record)))
        if observed["status"]!="PASS":
            failures.append(index);(numerical if observed["status"]=="FAIL_NUMERICAL" else structural).append(index)
    C.need(totals==report["counts"] and failures==report["failures"] and numerical==report["numerical_failures"]
           and structural==report["structural_failures"] and summary==report["summary"]
           and completed==report["completed_census"] and (bool(failures) or completed==population.EXPECTED)
           and (report["status"]=="PASS_ALL_ORIGINAL597_CURRENT64_CASES")== (not failures),
           "every complete original comparison row contributes to unchanged counters and rejection sets")
    # Re-read every complete per-case custody journal and original input after all597 cases.
    # The entire set is rechecked without retaining all Owner-file metadata in one giant map.
    for entry in custody:
        record=C.decode(env["G"].read(output/entry["path"],entry["identity"])[0])
        C.need(record["side"]==side and record["index"]==entry["index"]
               and record["all_complete_case_inputs_unchanged"] is True,"whole per-case custody identity")
        for path,wanted in record["complete_inputs"].items():
            _,actual=env["G"].read(Path(path),wanted["identity"])
            C.need(C.canonical(actual)==C.canonical(wanted),"all original case inputs unchanged through final EOF")
    image(env,bound,side)
    return dict(schema="heptatorch.main3908.original597.complete-current64-replay.v1",
        status="PASS_COMPLETE_SAVED_CURRENT64_ORIGINAL597_REPLAY",original_status=report["status"],
        numerical_qualified=not failures,side=side,original_report=C.identity(raw),counts=totals,cases=597,completed_census=completed,
        failures=failures,numerical_failures=numerical,structural_failures=structural,
        complete_owner_archives=owner_files,complete_owner_observation_bytes=owner_bytes,
        complete_case_custody=custody,all_case_inputs_rechecked_after_complete_population=True,
        original_AD597_engine_unchanged=True,original_2ULP_zero_infinity_NaN_predicates_unchanged=True,
        complete_every_frame_Owner_endpoints=True,old_image_or_reference_qualification_inherited=False,
        native_executed=False,Torch_executed=False)
