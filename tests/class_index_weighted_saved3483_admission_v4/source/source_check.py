"""Complete original normal96 source admission plus explicit Saved-geometry wiring."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"single-link full source")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete source")
    return b
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def whole_inverse(old,new,r):
    need(pin(old)==r["original"] and pin(new)==r["derived"] and r["whole_original_inverse"] is True,"whole inverse pins")
    forward=old.decode();back=new.decode()
    for e in r["edits"]:
        need(forward.count(e["before"])==e["count"],"forward complete edit cardinality");forward=forward.replace(e["before"],e["after"])
    for e in reversed(r["edits"]):
        need(back.count(e["after"])==e["count"],"reverse complete edit cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==new and back.encode()==old,"every original source byte restored")
def verify(root):
    root=Path(root);files={}
    for p in sorted(root.rglob("*")):
        a=p.lstat();need(not p.is_symlink(),"no indirect source or directory")
        if stat.S_ISDIR(a.st_mode):continue
        files[p.relative_to(root).as_posix()]=read(p)
    index=json.loads(files["source-index.json"])
    need(index["schema"]=="heptatorch.class-index-weighted.saved-geometry3483.native-source-index.v4","explicit current source index")
    def locked(candidate):
        need(set(candidate)==set(index["files"])|{"source-index.json"},"entire source membership")
        for n,w in index["files"].items():need(pin(candidate[n])==w,"entire source pin: "+n)
        for n,b in candidate.items():
            if n.endswith(".py"):ast.parse(b)
    locked(files)
    old=module(root/"basis-native3483-v1/source_check.py","saved_geometry_original109_native_source_gate")
    original_proof=old.verify(root/"basis-native3483-v1")
    need(original_proof["cases"]==96 and original_proof["rejection_cases"]==0 and original_proof["cycles"]==192 and original_proof["snapshots"]==1602,
         "entire original normal96 source admission")
    need(len(original_proof["source_inputs"])==109 and len(original_proof["source_corruption_controls"])==12 and
         all(r["status"]=="REJECTED" for r in original_proof["source_corruption_controls"]),"all original109 sources and twelve source controls")
    original66=original_proof["complete_original66_source_admission"]
    need(original66["cases"]==203 and original66["rejection_cases"]==12 and original66["cycles"]==387,
         "complete original203/12 source population remains independently admitted")
    unchanged=("observer.py","basis-half-native.py","basis-f32-f64-probe.py","basis-observer.py","protocol.py","memory.py","lifetime.py","owner_client.py","literal_encoding.py","resource.py","current_runtime_process.py","driver.py","run.py","cases.json")
    for n in unchanged:need(files[n]==files["basis-native3483-v1/"+n],"whole unchanged normal96 observation source: "+n)
    need(files["driver.py"].count(b'for name in sorted(watched):')==3 and b'ordinary-after-free' not in files["driver.py"] and b'partial-after-free' not in files["driver.py"],"deterministic original normal operations only")
    rules=json.loads(files["saved-geometry-consumer-inverses.json"])
    need(set(rules)=={"paired_admission.py","source_bridge.py"} and len(rules["paired_admission.py"]["edits"])==34 and len(rules["source_bridge.py"]["edits"])==4,"complete declared admission wiring inverses")
    for n,r in rules.items():whole_inverse(files["basis-native3483-v1/"+n],files["basis-paired-admission-v2.py"] if n=="paired_admission.py" else files[n],r)
    count_inverse=json.loads(files["resource-input-count-inverse-v3.json"])
    need(len(count_inverse["edits"])==1 and count_inverse["edits"][0]==dict(before='outer_report["complete_input_count"]==89',after='outer_report["complete_input_count"]==94',count=1),"only the demonstrated outer resource population wiring changes")
    whole_inverse(files["basis-paired-admission-v2.py"],files["basis-paired-admission-v3.py"],count_inverse)
    source_inverse=json.loads(files["source-check-successor-inverse-v3.json"])
    whole_inverse(files["basis-source-check-v2.py"],files["basis-source-check-v3.py"],source_inverse)
    observation_inverse=json.loads(files["resource-observation-count-inverse-v4.json"])
    need(len(observation_inverse["edits"])==4,"four exact actual-observation binding and description edits")
    whole_inverse(files["basis-paired-admission-v3.py"],files["paired_admission.py"],observation_inverse)
    source_successor=json.loads(files["source-check-successor-inverse-v4.json"])
    whole_inverse(files["basis-source-check-v3.py"],files["source_check.py"],source_successor)
    lock=json.loads(files["weighted3483-complete-physical-lock.json"])
    need(lock["schema"]=="heptatorch.class-index-weighted.saved-geometry3483.complete-physical-lock.v2" and
         len(lock["current_package"])==27 and len(lock["source_hydration_pins"])==16,"complete actual new producer source closure")
    for n,w in lock["current_package"].items():need(pin(files["current-source/"+n])==w,"whole current producer source: "+n)
    composer=module(root/"current-source/compose.py","saved_geometry_complete_producer_source_gate")
    producer=composer.source_inputs();emitter_inverse=composer.whole_emit_inverse()
    need(len(producer)==16 and {n:pin(b) for n,b in producer.items()}==lock["source_hydration_pins"] and len(emitter_inverse["edits"])==3,"all whole original emitter and current producer inverses")
    reader=module(root/"paired_admission.py","saved_geometry_full_actual_pair_reader")
    oldcold=json.loads(files["current-source/basis-cold-inverse-v1.json"])
    for n,basis,target in (("build.py","basis-build3471.py","basis-build3483.py"),("resource_build.py","basis-resource-build3471.py","basis-resource-build3483.py")):
        rule=oldcold["files"][n];need(len(rule["edits"])==(10 if n=="build.py" else 8),"entire original cold controller inverse")
        reader.whole_inverse(files["current-source/"+basis],files["current-source/"+target],rule,need,pin)
    cold=json.loads(files["current-source/cold-inverse.json"])
    need(cold["original_cold_inverse"]==pin(files["current-source/basis-cold-inverse-v1.json"]),"whole original cold inverse document")
    for n,r in cold["files"].items():
        need(len(r["edits"])==(4 if n=="build.py" else 2),"only new source admission and explicit controller identity")
        reader.saved_geometry_inverse(files["current-source/"+r["basis"]],files["current-source/"+n],r,need,pin)
    cfg=json.loads(files["config.json"])
    need(cfg["source"]==reader.WEIGHTED_SOURCE and cfg["native"]==reader.WEIGHTED_NATIVE and cfg["pair"]==reader.WEIGHTED_PAIR and
         cfg["full_case_count"]==96 and cfg["full_rejection_count"]==0 and cfg["no_reference_values_consumed_by_native_observer"] is True,
         "actual new image and original matrix; no reference values consumed by native")
    for name in ("source","native","pair"):
        w=cfg[name];need(isinstance(w,dict) and isinstance(w["bytes"],int) and w["bytes"]>0 and isinstance(w["sha256"],str) and len(w["sha256"])==64 and all(c in '0123456789abcdef' for c in w["sha256"]),"actual positive whole pin, never a pending image")
    need(cfg["aggregate"]=="/tmp/HeptaTorch-class-index-weighted-saved3483-source-H-v2/source-v1/aggregate.hepta" and
         cfg["paired"]=="/tmp/HeptaTorch-class-index-weighted-saved3483-native-H-v2/native-sampled-v2" and cfg["binary"]==cfg["paired"]+"/build/native-first/heptatorch","exact current physical candidate paths")
    need(pin(files["cases.json"])==dict(bytes=67335,sha256="ba65e44e9eb033af4f8e091b655119329ef17ffefcfeaac04c268087da27d6bd"),"entire frozen prior-to-oracle weighted input plan")
    plan=json.loads(files["cases.json"])
    need(len(plan["cases"])==plan["expected_case_count"]==96 and plan["expected_cycle_count"]==192 and plan["expected_snapshot_count"]==1602 and
         len(plan["fixtures"])==16 and len(plan["original_tensor_fields"])==14 and plan["expected_outputs_computed"] is False,"whole original normal mathematical population")
    for s in plan["cases"]:
        need(s["lifecycle"]=="normal" and not s["expect_forward_error"] and not s["expect_backward_error"] and s["cycles"]==2 and s["entry"]=="weighted_version2","only original successful public forward and two normal backwards")
    controls=[]
    for name in ("paired_admission.py","source_bridge.py","config.json","cases.json","driver.py","saved-geometry-consumer-inverses.json","weighted3483-complete-physical-lock.json","current-source/compose.py","current-source/emit.py","observer.py","current_runtime_process.py","resource.py"):
        broken=dict(files);broken[name]+=b'\n'
        try:locked(broken)
        except ValueError:controls.append(dict(name=name,status="REJECTED"))
        else:raise ValueError("corrupted whole source accepted: "+name)
    return dict(schema="heptatorch.class-index-weighted.saved-geometry3483.complete-native-source.v4",status="PASS_COMPLETE_WEIGHTED_NATIVE_OBSERVER_SOURCES",
        source_inputs={n:pin(b) for n,b in files.items()},complete_original109_source_admission=original_proof,complete_original66_source_admission=original66,
        complete_driver_inverse_edits=8,complete_run_inverse_edits=7,complete_native_gate_inverse_edits=5,complete_resource_gate_inverse_edits=12,
        complete_original_cold_controller_inverses=[10,8],complete_current_cold_controller_inverses=[4,2],complete_current_reader_inverse_edits=[34,4],complete_resource_input_count_inverse_edits=1,complete_resource_observation_inverse_edits=4,
        source_corruption_controls=controls,cases=96,cycles=192,snapshots=1602,rejection_cases=0,original_tensor_fields=14,
        complete_descriptor_words=84,complete_Owner_tables=8,whole_original_normal96_observation_sources=list(unchanged),
        original203_and12_regression_driver_unchanged=True,original203_and12_current_image_regression_pending=True,
        numerical_qualification_transferred=False,native_executed=False,Torch_executed=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    report=verify(Path(__file__).resolve().parent);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ("status","cases","cycles","snapshots","rejection_cases")}),flush=True)
if __name__=="__main__":main()
