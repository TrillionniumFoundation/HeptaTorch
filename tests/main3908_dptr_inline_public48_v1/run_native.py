#!/usr/bin/env python3
"""Run every original F32-step16/F64-step16 case on one newly admitted3908 image."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("step3884_actual_public_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    assert path.read_bytes()==raw
    return value
G=common()
def main():
    G.environment();ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--profile",choices=("f32step16","f64step16"),required=True)
    ap.add_argument("--side",choices=("a","b"),required=True)
    ap.add_argument("--binding",type=Path,required=True)
    ap.add_argument("--binding-sha256",required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.step3884.current-image-complete-public-observations.v1",
        status="FAIL_PUBLIC_NATIVE",source=G.SOURCE,side=a.side,profile=a.profile,
        native=None,plan=None,cases=None,cycles=None,snapshots=None,frames=None,rows=[],
        failed_cases=[],attempts=[],native_case_processes_actual=0,
        only_public_protocol_used=True,process_memory_accessed=False,Torch_executed=False,
        original14_qualified=False,host_expected_numeric_values_computed=False)
    inputs=G.Inputs();code=1
    try:
        c,cpin=G.contract();G.need(c["execution_enabled"] is True,"inactive application cannot execute")
        inputs.read(HERE/"contract.json",cpin)
        for name,pin in c["local_inputs"].items():inputs.read(G.relative(HERE,name),pin)
        braw=inputs.read(a.binding)
        G.need(G.identity(braw)["sha256"]==a.binding_sha256,"externally bound complete current image admission")
        binding=G.decode(braw)
        G.need(binding["schema"]=="heptatorch.main3908.dptr-inline.same-workspace-application-image-binding.v1"
            and binding["status"]=="PASS_CURRENT3908_DPTR_INLINE_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"
            and binding["source"]==G.SOURCE and binding["Owner_source"]==c["Owner_source"]
            and binding["native_producer_contract"]==c["native_producer"]["contract"]
            and binding["runtime_compiler_linker_children"]==130 and binding["fresh_linker_children"]==8,
            "entire separate3908 actual double-cold binding")
        image=binding["images"][a.side];binary=Path(image["path"])
        image_raw,image_fact=G.read(binary,image["identity"])
        G.need(image_fact["physical"]==image["physical"],"exact current image physical identity")
        spec=c["profiles"][a.profile];case_raw=inputs.read(HERE/a.profile/"cases.json",spec["cases"])
        plan=G.decode(case_raw)
        G.need(plan["expected_case_count"]==len(plan["cases"])==spec["case_count"]
            and plan["expected_cycle_count"]==spec["cycle_count"]
            and plan["expected_snapshot_count"]==spec["snapshot_count"]
            and plan["comparison"]==c["comparison"],"all original case objects and exact comparison policy")
        N=G.module(HERE/a.profile/"native.py","step3884_original_public_observer_"+a.profile,c["local_inputs"][a.profile+"/native.py"])
        G.need(N.SOURCE==G.SOURCE and N.NATIVE is None,"old hard-coded image main remains closed")
        result.update(native=image["identity"],plan=G.identity(case_raw),binding=G.identity(braw),
            binding_path=str(a.binding.absolute()),expected_case_count=spec["case_count"])
        for index,case in enumerate(plan["cases"]):
            folder=out/f"{index:02d}"
            attempt=dict(ordinal=index,name=case["name"],status="STARTED",actual_pid=None)
            result["attempts"].append(attempt)
            try:
                row=N.observe(binary,folder,case)
                G.need(row["spec"]==case and row["name"]==case["name"],"unchanged full actual case identity")
                attempt["status"]="RETURNED";attempt["actual_pid"]=row.get("actual_pid")
            except BaseException:
                folder.mkdir(parents=True,exist_ok=True)
                error=traceback.format_exc()
                G.save(folder/"outer-observer-failure.json",dict(ordinal=index,spec=case,complete_traceback=error))
                row=dict(name=case["name"],spec=case,status="FAIL_BEFORE_OR_OUTSIDE_ORIGINAL_OBSERVER_RETURN",
                    snapshots=None,frames=None,actual_pid=None,complete_traceback=error)
                attempt["status"]="RAISED";attempt["complete_traceback"]=error
                path=folder/"report.json"
                if path.is_file():
                    original_raw,original_fact=G.read(path)
                    row["complete_original_partial_report"]=G.decode(original_raw)
                    row["complete_original_partial_report_identity"]=original_fact
            result["rows"].append(row)
            if type(row.get("actual_pid")) is int and row["actual_pid"]>0:
                result["native_case_processes_actual"]+=1
            same_raw,same_fact=G.read(binary,image["identity"])
            G.need(same_raw==image_raw and same_fact==image_fact,"whole current native image unchanged after actual case")
            original_report=folder/"report.json"
            complete_report_identity=G.identity(G.read(original_report)[0]) if original_report.is_file() else None
            G.save(out/f"attempt-{index:02d}.json",dict(attempt=attempt,returned_status=row["status"],complete_original_report=complete_report_identity))
            print(json.dumps(dict(ordinal=index,name=case["name"],status=row["status"],
                actual_pid=row.get("actual_pid"),snapshots=row.get("snapshots"),frames=row.get("frames")),sort_keys=True),flush=True)
        result["failed_cases"]=[r["name"] for r in result["rows"] if r["status"]!="PASS_PUBLIC_NATIVE_OBSERVATION"]
        actual_cases=len(result["rows"])
        all_complete=actual_cases==spec["case_count"] and not result["failed_cases"]
        if all_complete:
            G.need(result["native_case_processes_actual"]==spec["case_count"],"one actual native process per original case")
            G.need(all(len(r["cycles"])==8 and r["normal_public_releases_complete"] is True for r in result["rows"]),"all actual cycles and normal public releases")
            cycles=sum(len(r["cycles"]) for r in result["rows"])
            snapshots=sum(r["snapshots"] for r in result["rows"]);frames=sum(r["frames"] for r in result["rows"])
            G.need((cycles,snapshots,frames)==(spec["cycle_count"],spec["snapshot_count"],spec["frame_count"]),"all complete original actual populations")
            result.update(status=spec["native_success_status"],cases=actual_cases,cycles=cycles,
                snapshots=snapshots,frames=frames,all_inputs_unchanged=True)
        else:
            result["actual_returned_cases"]=actual_cases
            result["known_observed_snapshots"]=sum(r["snapshots"] for r in result["rows"] if type(r.get("snapshots")) is int)
            result["known_observed_frames"]=sum(r["frames"] for r in result["rows"] if type(r.get("frames")) is int)
        result["complete_input_physical_facts"]=inputs.finish()
        result["inputs"]={p:r["identity"] for p,r in result["complete_input_physical_facts"].items()}
        result["complete_image_before_after"]=dict(before=image_fact,after=G.read(binary,image["identity"])[1])
        code=0 if all_complete else 1
    except BaseException:
        result["failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",result)
        print(json.dumps({k:result.get(k) for k in ("schema","status","profile","side","cases","cycles","snapshots","frames","native_case_processes_actual","failed_cases","failure")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
