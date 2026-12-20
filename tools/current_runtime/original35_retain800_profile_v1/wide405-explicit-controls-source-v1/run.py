#!/usr/bin/env python3
"""Execute all original Wide405 with four explicit unary controls and one factory successor and original1200 bound."""
import argparse,ast,hashlib,importlib.util,json,stat,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
C3=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
BUILD=Path("/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first")
BASELINE=Path("/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native")
BUILD_SHA="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
BASELINE_SHA="9ecf6470e9255f8077adafe8978a1ef14109d769ab0a51ec28afca25c4510436"
PYTORCH=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12")
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def write(path,value):
    with path.open("x")as f:f.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def load(path,name,inputs):
    raw=inputs.bind(path);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--source-only",action="store_true");args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         sys.version_info[:3]==(3,12,16),"original exact isolated interpreter")
    out=args.output.absolute();need(not out.exists(),"fresh Wide405 output");out.mkdir(parents=True)
    sys.path.insert(0,str(C3/"tests"))
    from numeric_predicates.run import Inputs
    inputs=Inputs();report=dict(schema="heptatorch.original-wide405.explicit-factory-successor.v1",status="RUNNING",
        original_cases=405,original_controls=46,original_allocation_refusals=2,timeout_seconds=1200,
        native_executed=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False,whole35_status="OPEN")
    try:
        inputs.bind(Path(sys.executable).resolve())
        helper=load(HERE/"successors.py","explicit_wide405_factory_guard",inputs)
        report["source_proof"]=helper.admit(BUILD,inputs)
        budget=inputs.bind(HERE/"basis-original35-qualifier.py")
        syntax=ast.parse(budget)
        declared=[n for n in syntax.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
        need(len(declared)==1 and ast.literal_eval(declared[0].value)["wide_neg"]==1200,"complete original group budget")
        original=json.loads(inputs.bind(BASELINE/"qualification.json",BASELINE_SHA))
        need(original["status"]=="FAIL" and original["all_suites_executed"]is False,"unaltered complete original35 failure")
        selected=next(row for row in original["suites"]if row["name"]=="wide_neg")["original_report"]
        oldraw=inputs.bind(BASELINE/selected["path"],selected["sha256"]);old=json.loads(oldraw)
        need(old["status"]=="FAIL" and old["cases"]==405 and old["failures"]==["case-404"],"exact original failed case404 retained")
        report["original_failure"]={k:selected[k]for k in selected}
        driver=load(HERE/"derived-wide-neg.py","explicit_wide405_entire_selected_driver",inputs)
        reference=driver.read_reference(Path(old["reference_directory"]),Path(old["reference_process_directory"]),inputs)
        typed=driver.relu_controls.read_reference(C3,Path(old["typed_relu_reference_directory"]),Path(old["typed_relu_reference_process_directory"]),inputs)
        need(reference["report_sha256"]==old["reference_sha256"] and typed["report_sha256"]==old["typed_relu_reference_sha256"],"all original frozen numerical observations")
        report["references"]=dict(negation=reference["report_sha256"],sqrt=reference["f64_sqrt_successors"]["report_sha256"],
            typed_relu=typed["report_sha256"],factory=reference["explicit_successors_reference"]["factory"]["report_sha256"],
            unary4=reference["explicit_successors_reference"]["unary"]["report_sha256"])
        argv=[sys.executable,"-I","-S","-B",str(HERE/"derived-wide-neg.py"),"--build-directory",str(BUILD),
            "--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTORCH),"--output",str(out/"native"),
            "--reference-directory",old["reference_directory"],"--reference-execution",old["reference_process_directory"],
            "--typed-relu-reference-directory",old["typed_relu_reference_directory"],
            "--typed-relu-reference-execution",old["typed_relu_reference_process_directory"]]
        report["argv"]=argv
        if args.source_only:
            report["status"]="PASS_COMPLETE_ORIGINAL405_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY"
        else:
            raw=inputs.bind(HERE/"basis-process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
            need(inputs.bind(C3/"tests/current_runtime_process.py")==raw,"whole original supervisor retained")
            process=types.ModuleType("wide405_original_supervisor");process.__file__=str(HERE/"basis-process.py")
            exec(compile(raw,process.__file__,"exec",dont_inherit=True,optimize=0),process.__dict__)
            execution=out/"execution";execution.mkdir()
            receipt=process.execute(argv,execution,1200,cwd=C3,mirror_stderr=False)
            write(execution/"process.json",receipt);report["receipt"]=receipt
            if (out/"native/report.json").exists():
                actual=json.loads(inputs.bind(out/"native/report.json"));report["native_executed"]=actual["native_executed"]
                report["actual_counts"]={k:actual.get(k)for k in("status","cases","frames","checks","owner_reads","mapping_reads","failures")}
            need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and
                 receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in
                 ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),
                 "complete original supervised1200 execution")
            actual=json.loads(inputs.bind(out/"native/report.json"));pure=json.loads(inputs.bind(out/"native/physical-qualification.json"))
            need(actual["status"]=="PASS" and actual["cases"]==405 and actual["failures"]==[] and
                 pure["cases"]==pure["native_sessions"]==405 and pure["protocol_controls"]==46 and
                 pure["actual_allocation_refusals"]==2 and pure["physical_replay"]is True and
                 pure["explicit_unary_factory_control_successors"]["unary_cases"]==4 and
                 pure["explicit_unary_factory_control_successors"]["factory_cases"]==1,"all original405/46/2 and whole raw replay")
            report["physical_qualification"]=pure
            report["status"]="PASS_ALL_ORIGINAL_WIDE405_WITH_EXPLICIT_CONTROLS5"
        inputs.recheck();report["all_inputs_unchanged"]=True
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc())
    finally:
        report["inputs"]=inputs.records;write(out/"report.json",report)
        print(json.dumps({k:report.get(k)for k in("status","actual_counts","error")}),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
