"""Restore published joint source, cold-build once, and run unchanged192 focused plus original2130+14."""
import argparse,concurrent.futures,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("repository","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"new output outside package");idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key]);c.need(os.access(path,os.X_OK),"exact native executable")
    c.unchanged();out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];phases=[];report={"schema":"heptatorch.rankn-f64-complex-joint.public-run.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
    def phase(label,args,timeout):return c.phase(out,label,python+args,timeout)
    try:
        phases.append(phase("restore-published-joint-source",[pkg/"restore.py","--repository",repo,"--output",out/"candidate","--inputs-sha256",a.inputs_sha256],900))
        phases.append(phase("original-cold42-plus-link",[pkg/"cold.py","--root",out,"--compiler",a.compiler,"--linker",a.linker,"--inputs-sha256",a.inputs_sha256],900))
        cold_raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(cold_raw);c.need(cold["status"]=="PASS_ONE_COLD_BUILD","actual original cold passed")
        build=out/"cold-qualification-v1/cold1";evidence=out/"evidence";evidence.mkdir()
        with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
            futures=[]
            for label,dependency in idx["dependencies"].items():futures.append(pool.submit(phase,"restore-evidence-"+label,[repo/c.relative(dependency["namespace"])/"restore_evidence.py","--output",evidence/label,"--inputs-sha256",dependency["evidence_index"]["sha256"]],600))
            for future in futures:phases.append(future.result())
        with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
            jobs=[pool.submit(phase,"actual-original192-focused",[pkg/"run_focused.py","--source",out/"candidate","--build",build,"--evidence",evidence,"--output",out/"focused","--inputs-sha256",a.inputs_sha256],2400),
                  pool.submit(phase,"actual-original2130-and14",[pkg/"original2130/original2130.py","--evidence",evidence/"alias","--cold-report",cold_pin["path"],"--cold-report-sha256",cold_pin["sha256"],"--client",out/"candidate/client/heptatorch","--output",out/"original2130","--inputs-sha256",idx["original2130"]["sha256"],"--timeout","600"],2400)]
            errors=[]
            for future in jobs:
                try:phases.append(future.result())
                except BaseException as error:errors.append(error)
            if errors:raise errors[0]
        fr,fp=c.read(out/"focused/report.json");focused=c.parse(fr);orr,op=c.read(out/"original2130/report.json");original=c.parse(orr)
        c.need(focused["status"]=="PASS_ALL192_FOCUSED_CASES_ON_ONE_JOINT_IMAGE"and focused["cases"]==192,"all focused cases")
        c.need(original["status"]=="PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V6"and original["original_numerical_cases"]==2130 and original["declared_protocol_cases"]==14 and original["native_sessions"]==2134 and original["numerical_fields"]==358756,"actual all original2130 numerical+14controls")
        for key in("image","runtime","manifest"):
            for r in(focused,original):c.need({f:r["products"][key][f]for f in("bytes","sha256")}==idx["products"][key],"one identical native product across every population")
        for name,pin in idx["source_outputs"].items():c.read(out/"candidate"/c.relative(name),pin)
        for name,pin in idx["objects"].items():c.read(build/c.relative(name),pin)
        c.unchanged();report.update(status="PASS_PUBLIC_JOINT_V6_COLD_192_AND_ORIGINAL2130_PLUS14",source_files=44,restored_files=60,functions=3950,units=42,external_calls=32767,call_headroom=1,native_compiler_processes=42,native_linker_processes=1,whole_function_changes=6,focused_cases=192,original_numerical_cases=2130,original_protocol_controls=14,original_native_sessions=2134,original_numerical_fields=358756,cold=cold_pin,focused=fp,original2130=op,products=focused["products"],all_original_comparisons_and_populations_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True,torch_executed=False,frozen_actual_torch_references_used=True,default_runtime_promoted=False,all17_full_rewrite_gates_closed=False)
        rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":focused["products"]["image"]}).decode(),end="",flush=True)
    except BaseException as error:
        report.update(status="FAIL_PUBLIC_JOINT_REPRODUCTION",error_type=type(error).__name__,error=str(error))
        if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
        raise
if __name__=="__main__":main()
