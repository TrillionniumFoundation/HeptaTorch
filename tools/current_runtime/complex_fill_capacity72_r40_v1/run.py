"""Restore full source, cold-build native HIA and compare every fill72 field with frozen actual PyTorch."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("repository","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
    pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"absent output outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,path in(("compiler",a.compiler),("linker",a.linker)):
        c.read(c.direct(path),idx["tools"][name]);c.need(os.access(path,os.X_OK),"native tool executable")
    for name,pin in idx["basis_resources"].items():c.read(repo/c.relative(name),pin)
    c.unchanged();out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];phases=[]
    report={"schema":"heptatorch.complex-fill-capacity72.public-run.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
    try:
        phases.append(c.phase(out,"restore-source",python+[pkg/"restore.py","--repository",repo,"--output",out/"source","--inputs-sha256",a.inputs_sha256],300))
        for name,pin in idx["source_outputs"].items():c.read(out/"source"/c.relative(name),pin)
        sr=c.parse(c.read(out/"source/restore-report.json")[0])
        c.need(sr["status"]=="PASS_ONE_FUNCTION_COMPLEX_FILL_CAPACITY_SOURCE"and sr["restored_files"]==59 and sr["source_files"]==44 and sr["external_calls"]==32687 and sr["complete_aggregate_and_owner_inverse"],"complete reconstructed source")
        phases.append(c.phase(out,"restore-evidence",python+[pkg/"restore_evidence.py","--output",out/"evidence","--inputs-sha256",idx["evidence_index"]["sha256"]],300))
        phases.append(c.phase(out,"cold-build",python+[out/"source/tools/current_runtime/build.py","--manifest",out/"source/tools/current_runtime/source/manifest.json","--source-root",out/"source/tools/current_runtime/source","--compiler",a.compiler,"--linker",a.linker,"--output",out/"native"],900))
        br,bp=c.read(out/"native/build.json");build=c.parse(br)
        c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==3941 and build["units_planned"]==42 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["all_inputs_unchanged"]is True and build["limits"]==idx["limits"],"actual complete cold build")
        for process in build["processes"]:
            c.need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True and process["stderr_bytes"]==0 and not process.get("timed_out",False),"actual native process exit and EOF")
        c.need(len(idx["objects"])==42,"entire 42-object set")
        for name,pin in idx["objects"].items():c.read(out/"native"/c.relative(name),pin)
        products={"build":bp}
        for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
            _,products[key]=c.read(out/"native"/name,idx["products"][key])
        reference=c.read(out/"evidence"/c.relative(idx["reference"]["member"]),idx["reference"])[1]
        _,fixture=c.read(pkg/"fixture/FIXTURE_INPUTS.json",idx["fixture_index"])
        profile={"schema":"heptatorch.complex-fill72.profile.r40.v1","fixture":fixture,"bindings":str(out/"source/client/heptatorch"),"modules":idx["modules"],"products":products}
        pp=c.put(out/"profile.json",c.encoded(profile))
        runner=python+[pkg/"fixture/source/runner.py","--profile",out/"profile.json","--profile-sha256",pp["sha256"]]
        phases.append(c.phase(out,"native-fill72",runner+["--output",out/"native72","--mode","native"],900))
        phases.append(c.phase(out,"full-wire-replay72",runner+["--output",out/"replay72","--mode","replay","--replay",out/"native72"],900))
        phases.append(c.phase(out,"compare-frozen-actual-torch72",python+[pkg/"fixture/source/compare.py","--reference",reference["path"],"--candidate",out/"native72/case-results.jsonl","--output",out/"comparison"],180))
        nr,np=c.read(out/"native72/report.json");native=c.parse(nr)
        rr,rp=c.read(out/"replay72/report.json");replay=c.parse(rr)
        cr,cp=c.read(out/"comparison/report.json");comparison=c.parse(cr)
        for row in(native,replay):
            c.need(row["status"]=="PASS_NATIVE_OBSERVATIONS"and row["captured"]==72 and row["raised"]==0 and row["lifetime_pass_count"]==72 and row["complete_protocol_sessions"]==72 and row["all_inputs_bytes_and_nine_fields_unchanged"],"entire 72-case numerical and lifetime populations")
        c.need(replay["full_saved_wire_observation_bytes_equal"]is True and native["native_processes"]==72 and replay["native_processes"]==0,"all complete native communication replayed")
        native_bytes,_=c.read(out/"native72/case-results.jsonl")
        replay_bytes,_=c.read(out/"replay72/case-results.jsonl")
        frozen_bytes,_=c.read(out/"evidence"/c.relative(idx["native72_observations"]["member"]),idx["native72_observations"])
        c.need(native_bytes==replay_bytes==frozen_bytes,"entire fresh/replayed/frozen observations byte-identical")
        c.need(comparison["status"]=="PASS"and comparison["cases"]==comparison["passed"]==72 and comparison["failed"]==0 and comparison["compared_fields"]==14832 and comparison["float_tolerance"]is None and comparison["expected_fields_dropped"]is False,"all exact frozen actual-PyTorch fields")
        original=c.parse(c.read(out/"evidence"/c.relative(idx["original2130_report"]["member"]),idx["original2130_report"])[0])
        c.need(original["status"]=="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING"and original["original_numerical_cases"]==2130 and original["declared_protocol_cases"]==14,"preserved original full numerical and protocol run")
        original_bytes=c.read(out/"evidence"/c.relative(idx["original2130_report"]["member"]))[0]
        c.need(idx["products"]["image"]["sha256"].encode()in original_bytes,"original regression binds this exact native image")
        c.unchanged()
        report.update(status="PASS_COLD_COMPLEX_FILL72_AND_FROZEN_ACTUAL_TORCH",source_files=44,restored_files=59,frontend_modules=13,build_helpers=2,whole_function_changes=1,native_compilations=42,native_links=1,exact_objects=42,external_calls=32687,remaining_call_capacity=81,native_cases=72,lifetime_cases=72,comparison_fields=14832,complete_saved_wire_replay=True,entire_fresh_frozen_replayed_observations_equal=True,products=products,native=np,replay=rp,comparison=cp,all_input_bytes_and_nine_physical_fields_unchanged=True,original_comparison_loop_unchanged=True,preserved_original2130_and14_passed=True,original2130_and14_rerun_this_recipe=False,torch_executed=False,default_runtime_promoted=False,all17_full_rewrite_gates_closed=False)
        result=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":result,"image":products["image"]}).decode(),end="",flush=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
        raise
if __name__=="__main__":main()
