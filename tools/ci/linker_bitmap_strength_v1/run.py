#!/usr/bin/env python3
"""Build both exact HIA sources and compare six complete original requests."""
import argparse, hashlib, importlib.util, json, os, signal, statistics, struct
import subprocess, sys, time, traceback
from pathlib import Path, PurePosixPath

OLD="tools/ci/linker_lookup_hoist_v1/"
NEW="tools/current_runtime/linker_bitmap_strength_v1/"
CI="tools/ci/linker_bitmap_strength_v1/"
OLD_RUN=(11407,"38ab74bfba353d50280434efd7965d052bcfdb7282da94373f4a8f2dd3373403")
AUDIT=(6906,"348d654ea3b728f4e741a75a01d699178264db26eacda6b0de1da4177c5ef694")
LOCK=(1070,"a49bce0de2f4f274b3be2b624092f4aeca1657074a9793d2b747fc6ae371af2d")
PARENT=(450560,"02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33")
RESULT=(10674176,"b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893")
ORDER=("parent","candidate","candidate","parent","parent","candidate")

def need(ok,why):
    if not ok:raise ValueError(why)
def ident(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def fixed(raw,pin,label):
    need((len(raw),ident(raw)["sha256"])==pin,"whole fixed "+label);return raw
def module(path,raw,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m

def python_control(audit,repo,parent):
    directory=audit.output/"source-controls";directory.mkdir(exist_ok=False)
    python=Path(sys.executable).resolve(strict=True)
    raw=audit.bind(python);script=repo/NEW/"controls.py";audit.bind(script)
    argv=[str(python),"-I","-S","-B",str(script),"--parent",str(parent),"--output",str(directory/"report.json")]
    row={"argv":argv,"cwd":str(repo),"environment":{"PATH":"/usr/bin:/bin"},"deadline_seconds":60,
         "started":False,"exit_code":None,"stdout_EOF":False,"stderr_EOF":False,"timed_out":False,
         "python":ident(raw),"native_or_reference":False}
    audit_save(directory/"request.json",row)
    started=time.monotonic();child=None;stdout=stderr=b""
    try:
        child=subprocess.Popen(argv,cwd=repo,env=row["environment"],stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        row.update(started=True,pid=child.pid,parent_pid=os.getpid())
        birth=Path("/proc/%d/stat"%child.pid).read_bytes();parts=birth[birth.rfind(b")")+2:].split()
        need(int(birth.split(b" ",1)[0])==child.pid and int(parts[1])==os.getpid(),"actual source-control birth")
        row.update(start_ticks=int(parts[19]),birth=ident(birth));(directory/"birth.proc-stat.bin").write_bytes(birth)
        actual=Path("/proc/%d/exe"%child.pid).read_bytes()
        need(actual==raw,"complete actual source-control Python")
        (directory/"actual-python.bin").write_bytes(actual);row["actual_python"]=ident(actual)
        try:stdout,stderr=child.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            row["timed_out"]=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate()
        row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
        need(child.returncode==0 and not row["timed_out"] and not stderr,"complete original block-effect controls")
        report=json.loads(audit.bind(directory/"report.json"))
        need(report["status"]=="PASS_BOTH_CHANGED_BLOCKS_AND_THREE_EFFECT_MUTATIONS"
             and report["full_effect_comparisons"]==14560 and report["finite_exhaustive_arithmetic_values"]==65536
             and len(report["negative_controls"])==3 and report["native_executed"] is False,
             "whole independent finite control population")
        return row,report
    except BaseException:
        row["error"]=traceback.format_exc()
        if child is not None:
            if child.poll() is None:os.killpg(child.pid,signal.SIGKILL);row["forced_cleanup"]=True
            stdout,stderr=child.communicate();row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
        raise
    finally:
        (directory/"stdout.bin").write_bytes(stdout);(directory/"stderr.bin").write_bytes(stderr)
        row.update(stdout=ident(stdout),stderr=ident(stderr),elapsed_seconds=time.monotonic()-started)
        audit_save(directory/"terminal.json",row)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--plan",action="store_true")
    parser.add_argument("--expected-native",help="Whole separately obtained candidate ELF SHA-256.")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled execution")
    repo=args.repo.resolve(strict=True)
    need(Path(__file__).resolve()==repo/CI/"run.py","canonical current producer")
    need(repo not in args.output.resolve().parents,"independent fresh output root")
    audit_raw=fixed((repo/OLD/"audit.py").read_bytes(),AUDIT,"actual-process recorder")
    recorder=module(repo/OLD/"audit.py",audit_raw,"bitmap_actual_audit")
    global audit_save
    audit_save=recorder.save
    audit=recorder.Audit(args.output)
    report={"schema":"heptatorch.linker-bitmap-strength.actual-native.v1","status":"FAIL_BITMAP_NATIVE_EXECUTION",
            "inputs":audit.inputs,"processes":audit.processes,"bootstrap_compiler_rebuilt":False,
            "bootstrap_bridge_rebuilt":False,"application_executed":False,"old_numerical_qualification_transferred":False,
            "original96_reexecuted":False,"full_pytorch_rewrite_complete":False}
    failure=None
    try:
        own=audit.bind(Path(__file__));audit.retain("original-inputs/actual-runner.py",own,0o400)
        need(audit.bind(repo/OLD/"audit.py")==audit_raw,"whole recorder unchanged")
        oldraw=fixed(audit.bind(repo/OLD/"run.py"),OLD_RUN,"inherited input reader")
        old=module(repo/OLD/"run.py",oldraw,"bitmap_fixed_old_inputs")
        inherited,records,request=old.source_plan(repo)
        records[OLD+"run.py"]=oldraw
        lockraw=fixed(audit.bind(repo/CI/"inputs.json"),LOCK,"bitmap source manifest")
        lock=json.loads(lockraw)
        need(lock["schema"]=="heptatorch.linker-bitmap-strength.fixed-source-inputs.v1"
             and set(lock["files"])=={NEW+n for n in ("source.py","controls.py","basis-f41.hepta","strength-f41.hepta")},
             "exact new source census")
        records[CI+"inputs.json"]=lockraw
        for rel,pin in lock["files"].items():
            p=PurePosixPath(rel);need(str(p)==rel and not p.is_absolute() and ".." not in p.parts,"canonical new input")
            raw=audit.bind(repo/rel);need(ident(raw)==pin,"whole declared new input");records[rel]=raw
        for rel,raw in records.items():
            need(audit.bind(repo/rel)==raw,"whole fixed input unchanged after admission")
            audit.retain("original-inputs/"+rel,raw,0o400)
        image=module(repo/"tools/current_runtime/linker_image16_v1/source.py",records["tools/current_runtime/linker_image16_v1/source.py"],"bitmap_image16")
        image16,image_proof=image.transform(records["tools/current_runtime/entropy_linker/source/linker.hepta"])
        hoist=module(repo/"tools/current_runtime/linker_lookup_hoist_v1/source.py",records["tools/current_runtime/linker_lookup_hoist_v1/source.py"],"bitmap_lookup_parent")
        parent,parent_proof=hoist.transform(image16)
        derive=module(repo/NEW/"source.py",records[NEW+"source.py"],"bitmap_strength_derivation")
        candidate,proof=derive.transform(parent)
        need(ident(parent)==lock["parent_source"] and ident(candidate)==lock["source"],"whole parent/candidate source")
        parent_path=audit.retain("sources/parent-linker.hepta",parent,0o400)
        audit.retain("sources/candidate-linker.hepta",candidate,0o400)
        audit.retain("inputs/exact-original-request.bin",request,0o400)
        audit_save(audit.output/"image16-source-admission.json",image_proof)
        audit_save(audit.output/"lookup-source-admission.json",parent_proof)
        audit_save(audit.output/"bitmap-source-admission.json",proof)
        audit_save(audit.output/"inherited-input-source-plan.json",inherited)
        report.update(parent_source=ident(parent),candidate_source=ident(candidate),
                      inherited_fixed_files=21,new_fixed_files=4,source_inverse=True)
        if args.plan:
            report.update(status="PASS_FIXED_BITMAP_SOURCE_PLAN_ONLY",new_native_processes=0,
                          source_controls_executed=False,performance_measured=False)
        else:
            control,control_report=python_control(audit,repo,parent_path)
            need(control_report["whole_candidate_source"]==ident(candidate),"controls bind the exact emitted candidate")
            report["source_controls"]=control
            bootstrap=module(repo/OLD/"bootstrap.py",records[OLD+"bootstrap.py"],"bitmap_fixed_bootstrap")
            compiler,bridge=bootstrap.tools(audit,repo/OLD/"inputs/bootstrap/bootstrap.tar.xz")
            products={};tools={}
            for name,source in (("parent",parent),("candidate",candidate)):
                obj,stderr,row=audit.native("compile-"+name,compiler,source,120)
                need(row["exit_code"]==0 and not row["timed_out"] and not stderr and obj.startswith(b"\x7fELF"),"actual complete HIA compilation")
                wire=b"HIASTKL1"+struct.pack("<3Q",1,2,0)+b"f0"+struct.pack("<Q",len(obj))+obj
                native,stderr,row=audit.native("link-"+name,bridge,wire,120)
                need(row["exit_code"]==0 and not row["timed_out"] and not stderr and native.startswith(b"\x7fELF"),"actual complete native linking")
                if name=="parent":fixed(native,PARENT,"independently rebuilt current lookup linker")
                else:
                    need(ident(native)["sha256"]!=PARENT[1],"new machine-code identity")
                    need(args.expected_native is None or ident(native)["sha256"]==args.expected_native,"separately locked candidate native")
                tool=audit.retain("products/"+name+"-linker",native,0o700)
                audit.bind(tool);tools[name]=tool;products[name]=dict(path=str(tool),**ident(native))
            report["products"]=products
            audit_save(audit.output/"machine-before.json",{"uname":list(os.uname()),"cpuinfo":Path("/proc/cpuinfo").read_text(),"meminfo":Path("/proc/meminfo").read_text(),"loadavg":Path("/proc/loadavg").read_text()})
            results=[]
            for i,name in enumerate(ORDER,1):
                stdout,stderr,row=audit.native("%02d-%s"%(i,name),tools[name],request,30)
                equal=(len(stdout),ident(stdout)["sha256"])==RESULT
                comparison={"variant":name,"exact_original_output":equal,"expected_output":{"bytes":RESULT[0],"sha256":RESULT[1]},"original_deadline_seconds":30}
                audit_save(audit.output/"processes"/row["label"]/"comparison.json",comparison)
                need(row["actual_executable_observed"] and row["stdout_EOF"] and row["stderr_EOF"],"actual executable and complete EOFs")
                need(row["exit_code"]==0 and not row["timed_out"] and not stderr and equal and row["elapsed_seconds"]<=30,"both variants complete exact request within original 30 seconds")
                results.append({"variant":name,"elapsed_seconds":row["elapsed_seconds"],"pid":row["pid"],"start_ticks":row["start_ticks"],"exact_output":equal})
                audit_save(audit.output/"progress.json",{"completed":len(results),"results":results})
            audit_save(audit.output/"machine-after.json",{"meminfo":Path("/proc/meminfo").read_text(),"loadavg":Path("/proc/loadavg").read_text()})
            pm=statistics.median(r["elapsed_seconds"] for r in results if r["variant"]=="parent")
            cm=statistics.median(r["elapsed_seconds"] for r in results if r["variant"]=="candidate")
            need(len(audit.births)==10 and len(audit.processes)==10,"all ten separate actual native processes")
            need((control["pid"],control["start_ticks"]) not in audit.births,"source control is a separate Python process")
            report.update(status="PASS_FOUR_NEW_HIA_BUILDS_AND_SIX_EXACT_REQUESTS",new_native_processes=10,
                          actual_build_processes=4,actual_comparison_processes=6,source_controls_executed=True,
                          exact_order=list(ORDER),results=results,exact_input=ident(request),
                          exact_output={"bytes":RESULT[0],"sha256":RESULT[1]},parent_median_seconds=pm,candidate_median_seconds=cm,
                          host_specific_ratio=pm/cm,performance_measured=True,host_specific_measurement=True,
                          candidate_identity_separately_locked=args.expected_native is not None)
    except BaseException:
        failure=traceback.format_exc();report["error"]=failure
    finally:
        try:report["all_complete_inputs_unchanged"]=audit.stable()
        except BaseException:
            report["input_stability_error"]=traceback.format_exc();failure=failure or report["input_stability_error"]
        if failure:report["status"]="FAIL_BITMAP_NATIVE_EXECUTION"
        audit_save(audit.output/"report.json",report);custody=audit.custody()
    print(json.dumps({k:v for k,v in report.items() if k not in {"inputs","processes","error","input_stability_error","results","source_controls"}},sort_keys=True))
    if failure:
        print(failure,file=sys.stderr);raise SystemExit(1)
if __name__=="__main__":main()
