"""Restore the complete placement, cold-build42 units, and verify the preserved capacity-regression evidence."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--compiler",type=Path,required=True);ap.add_argument("--linker",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"absent output outside package")
    idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    for key,path in(("compiler",c.direct(a.compiler)),("linker",c.direct(a.linker))):
        c.read(path,idx["tools"][key]);c.need(os.access(path,os.X_OK),"executable pinned native tool")
    c.unchanged();out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"]
    report={"schema":"heptatorch.f64-numeric-capacity.public-run.r40.v1","status":"RUNNING","phases":[],"full_pytorch_rewrite_complete":False}
    try:
        report["phases"].append(c.phase(out,"restore-source",python+[pkg/"restore.py","--repository",repo,"--output",out/"source","--inputs-sha256",a.inputs_sha256],300))
        sr=c.parse(c.read(out/"source/restore-report.json")[0]);c.need(sr["status"]=="PASS_EXACT_60_FILE_CAPACITY_RECONSTRUCTION"and sr["files"]==60 and sr["whole_runtime_and_all_function_bodies_unchanged"],"complete restored source")
        for name,pin in idx["source_outputs"].items():c.read(out/"source"/c.relative(name),pin)
        report["phases"].append(c.phase(out,"cold-build",python+[out/"source/tools/current_runtime/build.py","--manifest",out/"source/tools/current_runtime/source/manifest.json","--source-root",out/"source/tools/current_runtime/source","--compiler",a.compiler,"--linker",a.linker,"--output",out/"native"],900))
        br,bp=c.read(out/"native/build.json");build=c.parse(br)
        c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==3941 and build["units_planned"]==42 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"cold42+1 and original14limits")
        for process in build["processes"]:
            c.need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True and process["stderr_bytes"]==0 and not process.get("timed_out",False),"complete native process termination")
        for name,pin in idx["objects"].items():c.read(out/"native"/c.relative(name),pin)
        c.need(len(idx["objects"])==42,"all42 exact objects")
        products={"build":bp}
        for key,basename in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
            _,products[key]=c.read(out/"native"/basename,idx["products"][key])
        report["phases"].append(c.phase(out,"restore-evidence",python+[pkg/"restore_evidence.py","--output",out/"evidence","--inputs-sha256",idx["evidence_index"]["sha256"]],240))
        report["phases"].append(c.phase(out,"verify-preserved-regression",python+[pkg/"verify_evidence.py","--evidence",out/"evidence","--output",out/"evidence-comparison","--inputs-sha256",a.inputs_sha256],180))
        er,ep=c.read(out/"evidence-comparison/report.json");ev=c.parse(er)
        c.need(ev["status"]=="PASS_PRESERVED_CAPACITY_REGRESSION_EVIDENCE"and ev["case_observations"]==40 and ev["old_new_native_and_replay_stream_pairs"]==160,"all40 preservedcases and160wholewirepairs")
        c.unchanged()
        report.update(status="PASS_SOURCE_COLD_AND_PRESERVED_CAPACITY_EVIDENCE",source_files=60,native_compilations=42,native_links=1,exact_objects=42,functions=3941,whole_runtime_and_all_function_bodies_unchanged=True,source_external_calls=32712,qualified_identical_image_external_calls=32712,saved_external_calls=47,remaining_call_capacity=56,original32_semantic_passed=20,original32_existing_semantic_failures=12,original32_lifetime_passed=32,original8_passed=8,preserved_case_observations=40,preserved_wire_stream_pairs=160,products=products,preserved_evidence_comparison=ep,all_inputs_bytes_and_nine_physical_fields_unchanged=True,native_runtime_executed_this_run=False,torch_executed_this_run=False,added_semantic_coverage=False,default_runtime_promoted=False,all17_full_rewrite_gates_closed=False)
        rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":products["image"],"external_calls":32712}).decode(),end="",flush=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
        raise
if __name__=="__main__":main()
