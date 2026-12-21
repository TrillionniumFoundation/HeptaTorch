"""Original F64 engines, unchanged2ULP comparator, complete frames/Owner/reference readback."""
import importlib
from pathlib import Path
import struct
import sys

import common as C
import f64_cases
import f64_compare
import f64_engine
import f64_sessions
import private_reference

def modules(env):
    sys.path.insert(0,str(env["producer"]/"tests"))
    for path,pin in env["config"]["original_inputs"].items():
        if path.startswith(("tests/numeric_predicates/","tests/half_logical/")):
            env["inputs"].bind(env["producer"]/path,pin)
    original=importlib.import_module("numeric_predicates.native")
    Live,Replay=f64_sessions.session_classes(original)
    return dict(original=original,Live=Live,Replay=Replay,
                wire=original.load_wire(env["producer"],env["inputs"].bind))

def recorded_inputs(env,rows):
    C.need(type(rows) is dict and rows,"complete observed source/runtime input population")
    for path,wanted in rows.items():
        _,actual=env["G"].read(Path(path),wanted["identity"])
        C.need(actual==wanted,"every original input identity and all seven physical fields")
        env["inputs"].bind(Path(path),wanted["identity"])

def reference(env,directory,process_directory,process,argv,timeout):
    directory=Path(directory);raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    fixed,pin=f64_cases.read(env)
    C.need(report["schema"]=="heptatorch.main3908.current-f64-positive51.reference.v1"
           and report["status"]=="OBSERVED_COMPLETE_CURRENT_F64_POSITIVE51_FIXED_TORCH"
           and report["source"]==C.SOURCE and report["fixture"]==pin
           and report["cases"]==len(report["rows"])==51 and report["noAD_cases"]==24
           and report["AD_cases"]==27 and report["forward_calls"]==54 and report["backward_calls"]==81
           and report["failures"]==[] and report["Torch_executed"] is True
           and report["native_executed"] is False and report["host_expected_values_computed"] is False
           and report["original_AD597_qualified"] is False and report["all_inputs_unchanged"] is True
           and report["rng_unchanged"] is True,"entire separate current51 actual reference; no original597 credit")
    custody=private_reference.read(env,directory,process_directory,process,argv,timeout)
    C.need(C.canonical(report["oracle_provenance"])==
           C.canonical(C.decode(env["inputs"].bind(directory/"private-reference-custody/binding.json"))["original_provenance"]),
           "same complete independent Torch provenance")
    recorded_inputs(env,report["complete_inputs"])
    names=set()
    def blob(pin):
        C.need(type(pin) is dict and set(pin)=={"path","bytes","sha256"}
               and pin["path"]=="blobs/"+pin["sha256"]+".bin","canonical complete observed reference blob")
        names.add(pin["path"])
        return env["inputs"].bind(env["G"].relative(directory,pin["path"]),pin)
    def tensor(value):
        C.need(value["dtype"]=="torch.float64" and value["element_size"]==8,"actual binary64 tensor")
        logical,storage=blob(value["logical"]),blob(value["storage"])
        C.need(len(logical)==8*value["numel"] and len(storage)==value["storage_bytes"],
               "whole observed logical and physical extents")
    for spec,row in zip(fixed,report["rows"],strict=True):
        C.need(C.canonical(row["spec"])==C.canonical(spec) and row["index"]==spec["index"]
               and row["accepted"] is True and row["rng_unchanged"] is True
               and C.decode(env["inputs"].bind(directory/("case-%04d.json"%spec["index"])))==row,
               "complete fixed literal specification and individually persisted actual row")
        tensor(row["input"])
        wanted=struct.pack("<%dQ"%len(spec["logical_words"]),*spec["logical_words"])
        C.need(blob(row["input"]["logical"])==wanted==blob(row["input"]["storage"]),"all literal binary64 input words")
        if spec["kind"]=="noAD":
            tensor(row["result"])
            C.need(all(row[k] is True for k in ("fresh_tensor","fresh_storage","input_unchanged")),
                   "actual complete noAD ownership and input stability")
            continue
        C.need(all(row[k] is True for k in ("complete_source_tensor_unchanged",
               "all_old_nonleaf_gradients_unchanged","gradients_survive_all_graph_handles_dropped"))
               and row["failed_backward_atomicity_qualified"] is False
               and len(row["forwards"])==len(spec["operations"]) and len(row["steps"])==3,
               "original AD engine's complete graph and three explicit backwards")
        for value in row["forwards"]:tensor(value)
        for index,step in enumerate(row["steps"]):
            C.need(step["index"]==index and len(step["gradients"])==len(spec["operations"])+1
                   and len(step["same_previous_gradient_tensor"])==len(step["gradients"])
                   and all(v is True for v in step["previous_nonleaf_gradients_unchanged"]),
                   "all observed gradients and previous retained Tensor identities")
            seed=struct.pack("<%dQ"%len(spec["logical_words"]),*spec["gradient_seeds"][index])
            C.need(blob(step["seed"]["logical"])==seed==blob(step["seed"]["storage"]),"all explicit upstream seed words")
            tensor(step["seed"])
            for value in step["gradients"]:tensor(value)
        C.need(row["freed_backward_error"]["type"]=="RuntimeError" and row["freed_backward_error"]["message"]
               and row["held_after_clear"]==row["held_after_drop"]
               and len(row["held_after_clear"])==1+3*len(spec["operations"]),
               "original freed graph refusal and every held actual gradient")
        for label in ("held_after_clear","held_after_drop"):
            for value in row[label]:
                C.need(0<=value["node_index"]<=len(spec["operations"]),"actual held gradient owner index")
                tensor(value["tensor"])
    C.need(names=={"blobs/"+p.name for p in (directory/"blobs").iterdir() if p.is_file()}
           and all(p.is_file() and not p.is_symlink() for p in (directory/"blobs").iterdir()),
           "all and only complete actual tensor blobs")
    C.need(env["inputs"].bind(directory/"rng-before.bin")==env["inputs"].bind(directory/"rng-after.bin"),
           "whole independent reference Generator unchanged")
    return dict(root=directory,report=report,identity=C.identity(raw),blob=blob,custody=custody)

def image(env,bound,side):
    row=bound["images"][side]
    raw,fact=env["G"].read(Path(row["path"]),row["identity"])
    C.need(fact["physical"]==row["physical"],"unchanged actual admitted current image")
    env["inputs"].bind(Path(row["path"]),row["identity"])
    return Path(row["path"])

def execute(observer,row,loaded):
    return (f64_engine.execute(observer,row,f64_compare) if row["spec"]["kind"]=="AD"
            else f64_sessions.execute(observer,row,loaded["original"]))

def summary(results):
    return dict(AD=f64_engine.summarize([v for v in results if v["kind"]=="AD"]),
                noAD=f64_sessions.summarize([v for v in results if v["kind"]=="noAD"]))

def run_side(env,bound,side,directory,fixed,loaded):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    current=image(env,bound,side)
    report=dict(schema="heptatorch.main3908.current-f64-positive51.native.v1",status="FAIL",
        source=C.SOURCE,side=side,image=bound["images"][side],reference=fixed["identity"],
        results=[],failures=[],numerical_failures=[],structural_failures=[],native_executed=False,
        Torch_executed=False,host_expected_values_computed=False,original_AD597_qualified=False,
        counts=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0))
    for row in fixed["report"]["rows"]:
        index=row["index"];where=directory/("case-%04d"%index)
        saved=dict(index=index,kind=row["spec"]["kind"],status="FAIL_STRUCTURAL")
        session=observer=None
        try:
            session=loaded["Live"](current,loaded["wire"],where,env["inputs"].bind)
            report["native_executed"]=True
            observer=loaded["original"].Observer(session,loaded["wire"],fixed)
            saved["result"]=execute(observer,row,loaded)
            saved["status"]="PASS" if saved["result"]["accepted"] else "FAIL_NUMERICAL"
        except BaseException as error:saved["error"]=C.error(error)
        finally:
            if session is not None:
                try:
                    saved["finish"]=session.finish()
                    saved["frame_endpoints"]=session.frame_endpoints
                    C.need(len(saved["frame_endpoints"])==saved["finish"]["frames"],
                           "both complete Owner endpoints on every original frame")
                except BaseException as error:
                    saved["finish_error"]=C.error(error);saved["status"]="FAIL_STRUCTURAL"
            saved["checks"]=observer.checks if observer is not None else 0
            C.save(where/"observation.json",saved)
        report["results"].append(saved)
        for key in report["counts"]:
            report["counts"][key]+=saved["checks"] if key=="checks" else saved.get("finish",{}).get(key,0)
        if saved["status"]!="PASS":
            report["failures"].append(index)
            report["numerical_failures" if saved["status"]=="FAIL_NUMERICAL" else "structural_failures"].append(index)
    image(env,bound,side)
    report.update(cases=len(report["results"]),summary=summary(report["results"]),all_inputs_unchanged=True)
    if report["cases"]==51 and not report["failures"]:report["status"]="PASS_CURRENT_F64_POSITIVE51_ONLY"
    C.save(directory/"report.json",report)
    return report

def read_side(env,bound,side,directory,fixed,loaded):
    directory=Path(directory);raw=env["inputs"].bind(directory/"report.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.main3908.current-f64-positive51.native.v1"
           and report["status"] in ("PASS_CURRENT_F64_POSITIVE51_ONLY","FAIL")
           and report["source"]==C.SOURCE and report["side"]==side and report["image"]==bound["images"][side]
           and report["reference"]==fixed["identity"] and report["cases"]==len(report["results"])==51
           and report["native_executed"] is True and report["Torch_executed"] is False
           and report["host_expected_values_computed"] is False and report["original_AD597_qualified"] is False,
           "complete original current51 attempt; no failure reclassification")
    current=image(env,bound,side);totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0)
    replayed=[];failures=[];numerical=[];structural=[];owner_files=owner_bytes=0
    for row,saved in zip(fixed["report"]["rows"],report["results"],strict=True):
        where=directory/("case-%04d"%row["index"])
        C.need(C.decode(env["inputs"].bind(where/"observation.json"))==saved
               and saved["index"]==row["index"] and saved["kind"]==row["spec"]["kind"],
               "whole exact original saved case")
        session=loaded["Replay"](current,loaded["wire"],where,env["inputs"].bind)
        observer=loaded["original"].Observer(session,loaded["wire"],fixed)
        observed=dict(index=row["index"],kind=row["spec"]["kind"],status="FAIL_STRUCTURAL")
        try:
            observed["result"]=execute(observer,row,loaded)
            observed["status"]="PASS" if observed["result"]["accepted"] else "FAIL_NUMERICAL"
        except BaseException as error:observed["error"]=dict(type=type(error).__name__,message=str(error))
        observed["finish"]=session.finish();observed["frame_endpoints"]=session.frame_endpoints
        observed["checks"]=observer.checks
        expected=dict(saved)
        if "error" in expected:expected["error"]={k:expected["error"][k] for k in ("type","message")}
        C.need(C.canonical(observed)==C.canonical(expected)
               and len(observed["frame_endpoints"])==observed["finish"]["frames"],
               "all original results, numerical failures, frames and full Owner endpoints reproduced")
        owners=C.decode(env["inputs"].bind(where/"owners.json"))
        names={v["sha256"]+".owner.xz" for v in owners}
        C.need(names=={p.name for p in where.glob("*.owner.xz")},"all original full Owner archives")
        owner_files+=len(names);owner_bytes+=sum(v["length"] for v in owners)
        for key in totals:totals[key]+=observer.checks if key=="checks" else observed["finish"][key]
        if observed["status"]!="PASS":
            failures.append(row["index"]);(numerical if observed["status"]=="FAIL_NUMERICAL" else structural).append(row["index"])
        replayed.append(observed)
    C.need(totals==report["counts"] and failures==report["failures"] and numerical==report["numerical_failures"]
           and structural==report["structural_failures"] and summary(replayed)==report["summary"]
           and (report["status"]=="PASS_CURRENT_F64_POSITIVE51_ONLY")== (not failures),
           "complete original counters and every failure set preserved")
    image(env,bound,side)
    return dict(schema="heptatorch.main3908.current-f64-positive51.complete-replay.v1",
        status="PASS_COMPLETE_CURRENT51_SAVED_REPLAY",original_status=report["status"],numerical_qualified=not failures,
        side=side,original_report=C.identity(raw),counts=totals,cases=51,failures=failures,
        complete_owner_archives=owner_files,complete_owner_observation_bytes=owner_bytes,
        original_AD597_engine_retained=True,original_AD597_qualified=False,
        complete_every_frame_Owner_endpoints=True,original_2ULP_and_zero_infinity_NaN_predicates_unchanged=True,
        native_executed=False,Torch_executed=False)
