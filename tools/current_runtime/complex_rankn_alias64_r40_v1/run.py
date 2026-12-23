"""Restore59 source files, cold-build42 units, and reproduce fixed alias64 plus fill16."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard()
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--compiler",type=Path,required=True);ap.add_argument("--linker",type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"absent output outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,path in(("compiler",c.direct(a.compiler)),("linker",c.direct(a.linker))):
        c.read(path,idx["tools"][name]);c.need(os.access(path,os.X_OK),"executable native tool")
    for name,pin in idx["basis_resources"].items():c.read(repo/c.relative(name),pin)
    c.unchanged();out.mkdir(mode=0o700)
    python=[sys.executable,"-I","-S","-B"];phases=[]
    report={"schema":"heptatorch.complex-rankn-alias64.public-run.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
    try:
        phases.append(c.phase(out,"restore-source",python+[pkg/"restore.py","--repository",repo,"--output",out/"source","--inputs-sha256",a.inputs_sha256],180))
        for name,pin in idx["source_outputs"].items():c.read(out/"source"/c.relative(name),pin)
        sr=c.parse(c.read(out/"source/restore-report.json")[0])
        c.need(sr["status"]=="PASS_COMPLETE_ALIAS64_SOURCE_DELTA"and sr["source_files"]==44 and sr["units"]==42 and sr["restored_files"]==59 and sr["external_calls"]==idx["external_calls"]and sr["full_inverse_matches_published_basis"],"complete restored source")
        phases.append(c.phase(out,"restore-frozen-evidence",python+[pkg/"restore_evidence.py","--output",out/"evidence","--inputs-sha256",idx["evidence_index"]["sha256"]],240))
        phases.append(c.phase(out,"cold-build",python+[out/"source/tools/current_runtime/build.py","--manifest",out/"source/tools/current_runtime/source/manifest.json","--source-root",out/"source/tools/current_runtime/source","--compiler",a.compiler,"--linker",a.linker,"--output",out/"native"],900))
        build_raw,build_pin=c.read(out/"native/build.json");build=c.parse(build_raw)
        c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==3941 and build["units_planned"]==42 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"complete cold native build")
        for p in build["processes"]:
            c.need(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["stderr_bytes"]==0 and not p.get("timed_out",False),"native process exit and complete streams")
        for name,pin in idx["objects"].items():c.read(out/"native"/c.relative(name),pin)
        c.need(len(idx["objects"])==42,"complete exact object set")
        products={"build":build_pin}
        for key,basename in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
            _,products[key]=c.read(out/"native"/basename,idx["products"][key])
        source=c.read(pkg/"native_alias64.py",idx["files"]["native_alias64.py"])[0].decode()
        query={"output":str(out/"native64"),"fixture":str(pkg/"fixture"),"fixture_sha256":idx["fixture_sha256"],"bindings":str(out/"source/client/heptatorch"),"modules":idx["modules"],"products":products,"common":{"path":str(pkg/"fixture/source/common.py"),**idx["files"]["fixture/source/common.py"]},"checker":{"path":str(pkg/"helpers/check.py"),**idx["files"]["helpers/check.py"]},"supervisor":{"path":str(pkg/"helpers/process_supervisor.py"),**idx["files"]["helpers/process_supervisor.py"]},"source":source}
        qp=c.put(out/"native64-input.json",c.encoded(query))
        phases.append(c.phase(out,"native64-and-wire-replay",python+[pkg/"invoke_json.py","--program",pkg/"native_alias64.py","--program-sha256",idx["files"]["native_alias64.py"]["sha256"],"--input",out/"native64-input.json","--input-sha256",qp["sha256"]],900))
        nr=c.parse(c.read(out/"native64/report.json")[0])
        c.need(nr["status"]=="PASS_NATIVE_ALIAS64"and nr["captured"]==64 and nr["raised"]==0 and nr["lifetime_pass"]and nr["full_saved_wire_bytes_equal"],"all original native alias cases")
        phases.append(c.phase(out,"frozen-actual-comparison",python+[pkg/"compare_frozen.py","--inputs-sha256",a.inputs_sha256,"--native",out/"native64","--build",out/"native","--evidence",out/"evidence","--output",out/"comparison"],180))
        cr,cp=c.read(out/"comparison/report.json");comparison=c.parse(cr)
        c.need(comparison["status"]=="PASS_EXACT_FROZEN_ACTUAL_TORCH_ALIAS64"and comparison["positive_passed"]==32 and comparison["packet_refusals"]==32 and comparison["lifetime_cases_passed"]==64 and comparison["observation_fields_compared"]==416 and comparison["complete_payload_bytes_compared"]==8162880,"all complete actual-reference values and metadata")
        phases.append(c.phase(out,"native-fill16-and-frozen-actual",python+[pkg/"run_fill16.py","--inputs-sha256",a.inputs_sha256,"--source",out/"source","--build",out/"native","--evidence",out/"evidence","--alias",out/"native64","--output",out/"fill16"],900))
        fr,fp=c.read(out/"fill16/report.json");fill=c.parse(fr)
        c.need(fill["status"]=="PASS_NATIVE_FILL16_FULL_REPLAY_AND_FROZEN_ACTUAL"and fill["native_cases"]==16 and fill["lifetime_cases"]==16 and fill["fields"]==3296 and fill["complete_payload_bytes"]==7488 and fill["complete_saved_wire_replay"],"all original fill16 contracts")
        original=c.parse(c.read(out/"evidence"/c.relative(idx["original2130_report"]["member"]),idx["original2130_report"])[0])
        c.need(original["status"]=="PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_NODE12_BINDING","preserved same-image original2130+14")
        c.unchanged()
        report.update(status="PASS_COLD_SOURCE_ALIAS64_FILL16_AND_FROZEN_ACTUAL_TORCH",source_files=44,restored_files=59,frontend_modules=13,build_helpers=2,native_compilations=42,native_links=1,exact_objects=42,external_calls=idx["external_calls"],native_cases=80,actual_positive_cases=48,alias_positive_cases=32,fill_cases=16,packet_refusals=32,lifetime_cases=80,comparison_fields=3712,complete_payload_bytes=8170368,complete_saved_wire_replay=True,native_frames=nr["native_frames"]+fill["native_frames"],native_commands=nr["native_commands"]+fill["native_commands"],products=products,alias_comparison=cp,fill16=fp,preserved_original2130_and14_passed=True,original2130_and14_rerun_this_recipe=False,all_input_bytes_and_nine_physical_fields_unchanged=True,original_comparison_loop_unchanged=True,torch_executed=False,default_runtime_promoted=False,all17_full_rewrite_gates_closed=False)
        rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":products["image"],"cases":80}).decode(),end="",flush=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
        raise
if __name__=="__main__":main()
