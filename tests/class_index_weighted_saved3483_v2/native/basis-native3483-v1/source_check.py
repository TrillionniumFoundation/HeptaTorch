"""Complete immutable-source gate for the separate weighted normal-math matrix."""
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
    def locked(candidate):
        need(set(candidate)==set(index["files"])|{"source-index.json"},"entire source membership")
        for n,w in index["files"].items():need(pin(candidate[n])==w,"entire source pin: "+n)
        for n,b in candidate.items():
            if n.endswith(".py"):ast.parse(b)
    locked(files)
    old=module(root/"basis-native3471/source_check.py","weighted_original66_native_source_gate")
    original_proof=old.verify(root/"basis-native3471")
    need(original_proof["cases"]==203 and original_proof["rejection_cases"]==12 and original_proof["cycles"]==387,
         "all complete original source gates and original203/12 plan retained separately")
    for n in ("observer.py","basis-half-native.py","basis-f32-f64-probe.py","basis-observer.py","protocol.py","memory.py","lifetime.py","owner_client.py","literal_encoding.py","resource.py","current_runtime_process.py"):
        need(files[n]==files["basis-native3471/"+n],"whole unchanged original positive observation transport: "+n)
    rules=json.loads(files["whole-native-inverses.json"])
    need(set(rules)=={"driver.py","run.py"} and len(rules["driver.py"]["edits"])==8 and len(rules["run.py"]["edits"])==7,"complete weighted normal driver/run derivations")
    for n,r in rules.items():whole_inverse(files["basis-native3471/"+n],files[n],r)
    driver=ast.parse(files["driver.py"])
    need(not any(isinstance(n,ast.FunctionDef) and n.name=="rejection" for n in driver.body),"no new malformed wire experiment in this mathematical matrix")
    need(files["driver.py"].count(b'for name in sorted(watched):')==3 and b'ordinary-after-free' not in files["driver.py"] and b'partial-after-free' not in files["driver.py"],"whole ordinary deterministic observation order; no new error-lifecycle calls")
    gates=json.loads(files["paired-gates-inverse.json"]);source=files["paired_admission.py"].decode();parent=files["basis-native3471/paired_admission.py"].decode()
    need(pin(parent.encode())==gates["complete_original_reader"] and pin(source.encode())==gates["current_reader"] and gates["whole_original3471_reader_executed"] is True and gates["old_numeric_qualification_transferred"] is False,"complete independently admitted current source and original reader")
    last=parent[parent.rindex('\ndef admit('):]
    physical=last[last.index('    ledger,modes,stable='):last.index('    here=Path(__file__)')]
    need(pin(physical.encode())==gates["complete_original_physical_helpers"] and source.count(physical)==1,"entire original physical file, mode, inventory and stable-read helpers")
    chunks={
        "entire_native_product_and_process_gate":last[last.index('    partition_dir = paired / "partition"'):last.index('    outer_raw=bind(outer/"report.json")')],
        "entire_resource_and_final_reread_gate":last[last.index('    outer_raw=bind(outer/"report.json")'):last.index('    return dict(schema=')],
    }
    for name,text in chunks.items():
        rule=gates["gates"][name];derived=text
        for e in rule["edits"]:
            need(derived.count(e["before"])==e["count"],"complete reused cold gate forward cardinality");derived=derived.replace(e["before"],e["after"])
        whole_inverse(text.encode(),derived.encode(),rule)
        need(source.count(derived)==1,"whole original native/resource gate really occurs in the executable reader")
    lock=json.loads(files["weighted3483-complete-physical-lock.json"])
    need(len(lock["current_package"])==19 and len(lock["source_hydration_pins"])==11,"all exact current producer sources")
    for n,w in lock["current_package"].items():need(pin(files["current-source/"+n])==w,"complete current cold/source file")
    cold=json.loads(files["current-source/cold-inverse.json"])
    reader=module(root/"paired_admission.py","weighted_new_full_paired_source")
    for n,r in cold["files"].items():reader.whole_inverse(files["current-source/"+r["basis"]],files["current-source/"+n],r,need,pin)
    cfg=json.loads(files["config.json"])
    need(cfg["source"]==reader.WEIGHTED_SOURCE and cfg["native"]==reader.WEIGHTED_NATIVE and cfg["pair"]==reader.WEIGHTED_PAIR and
         cfg["full_case_count"]==96 and cfg["full_rejection_count"]==0 and cfg["no_reference_values_consumed_by_native_observer"] is True,
         "new current image, new whole matrix, and no oracle values consumed by native")
    need(cfg["aggregate"]=="/tmp/HeptaTorch-class-index-weighted3483-H-v2/source-v1/aggregate.hepta" and
         cfg["paired"]=="/tmp/HeptaTorch-class-index-weighted3483-native-H-v1/native-sampled-v1" and cfg["binary"]==cfg["paired"]+"/build/native-first/heptatorch","exact current physical candidate paths")
    need(pin(files["cases.json"])==dict(bytes=67335,sha256="ba65e44e9eb033af4f8e091b655119329ef17ffefcfeaac04c268087da27d6bd"),"entire frozen prior-to-oracle weighted input plan")
    plan=json.loads(files["cases.json"])
    need(len(plan["cases"])==plan["expected_case_count"]==96 and plan["expected_cycle_count"]==192 and plan["expected_snapshot_count"]==1602 and
         len(plan["fixtures"])==16 and len(plan["original_tensor_fields"])==14 and plan["expected_outputs_computed"] is False,"whole declared normal mathematical population")
    for s in plan["cases"]:
        need(s["lifecycle"]=="normal" and not s["expect_forward_error"] and not s["expect_backward_error"] and s["cycles"]==2 and s["entry"]=="weighted_version2",
             "only normal existing public forward/ordinary-backward/partial-backward operations")
    controls=[]
    for name in ("paired_admission.py","source_bridge.py","config.json","cases.json","driver.py","whole-native-inverses.json","paired-gates-inverse.json","weighted3483-complete-physical-lock.json","current-source/compose.py","observer.py","current_runtime_process.py","resource.py"):
        broken=dict(files);broken[name]+=b'\n'
        try:locked(broken)
        except ValueError:controls.append(dict(name=name,status="REJECTED"))
        else:raise ValueError("corrupted whole source accepted: "+name)
    return dict(schema="heptatorch.class-index-weighted3483.complete-native-source.v1",status="PASS_COMPLETE_WEIGHTED_NATIVE_OBSERVER_SOURCES",
        source_inputs={n:pin(b) for n,b in files.items()},complete_original66_source_admission=original_proof,
        complete_driver_inverse_edits=8,complete_run_inverse_edits=7,complete_native_gate_inverse_edits=5,complete_resource_gate_inverse_edits=12,
        complete_current_cold_controller_inverses=[10,8],source_corruption_controls=controls,cases=96,cycles=192,snapshots=1602,rejection_cases=0,
        original_tensor_fields=14,complete_descriptor_words=84,complete_Owner_tables=8,
        original203_and12_regression_driver_unchanged=True,original203_and12_current_image_regression_pending=True,
        numerical_qualification_transferred=False,native_executed=False,Torch_executed=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    report=verify(Path(__file__).resolve().parent);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ("status","cases","cycles","snapshots","rejection_cases")}),flush=True)
if __name__=="__main__":main()
