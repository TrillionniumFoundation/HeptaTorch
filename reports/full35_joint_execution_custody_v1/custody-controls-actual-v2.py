#!/usr/bin/env python3
"""Source/file controls only; all execution records below are synthetic."""
import argparse,ast,hashlib,json,sys,types
from pathlib import Path

def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    p.chmod(0o644)
def load(p,name):
    m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
    exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def audit(event,args):
    if event.startswith(("subprocess.","os.exec","os.spawn")) or event in ("os.fork","os.system","os.posix_spawn"):raise RuntimeError("no children")
    if event=="import" and str(args[0]).split(".")[0]=="torch":raise RuntimeError("no Torch")

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);a=ap.parse_args()
    root=a.root.resolve(strict=True);out=root/"controls-v1";out.mkdir()
    mod=load(root/"full35_execution_custody.py","actual_execution_custody")
    original=load(root/"run_original35_scoped.py","original_result_predicate")
    util=load(root/"f64_process_family_binding.py","original_streaming_reader")
    fixed={str(p):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&0o777)
           for p in sorted(root.iterdir()) if p.is_file()}
    sys.addaudithook(audit);tests={"positive":[],"rejected":[]}
    def yes(name,evidence):tests["positive"].append(dict(name=name,evidence=evidence))
    def no(name,fn):
        try:fn()
        except Exception as e:tests["rejected"].append(dict(name=name,type=type(e).__name__,message=str(e)))
        else:raise AssertionError("unexpected acceptance "+name)
    original_raw=(root/"qualify_current_runtime.py").read_bytes()
    declared=mod.original_inventories(original_raw)
    assert list(declared["GROUPS"])==[n for n,c in original.GROUPS]
    yes("whole_original35_names_deadlines",dict(groups=35,cases=sum(c for n,c in original.GROUPS),
        original_bytes=len(original_raw),original_sha256=sha(original_raw),deadlines=declared["SUITE_TIMEOUT_SECONDS"]))
    no("alter_complete_original_source",lambda:mod.original_inventories(original_raw+b"\n"))
    argv=["/usr/bin/python3","-I","-S","-B",str(root/"run_original35_scoped.py"),
        "--prepared",str(root/"prepared"),"--source-gate",str(root/"gate.json"),
        "--expected-source-gate-sha256","1"*64,"--f64-execution-report",str(root/"f64/report.json"),
        "--expected-f64-execution-sha256","2"*64,"--tool-build",str(root/"tools"),
        "--expected-tool-build-sha256","3"*64,"--stack-build",str(root/"tools/stack-build"),
        "--torch-python","/usr/bin/python3","--oracle-lock",str(root/"oracle.lock"),
        "--output",str(root/"execution")]
    args=mod.original_arguments(argv);yes("original_eleven_option_invocation",dict(arguments=args,argv=argv))
    for label,alter in [
      ("missing_option",lambda v:v[:-2]),("extra_option",lambda v:v+["--invented","x"]),
      ("duplicate_option",lambda v:v[:25]+["--prepared",str(root/"execution")]),
      ("relative_script",lambda v:v[:4]+["relative.py"]+v[5:]),
      ("disabled_assertions",lambda v:[v[0],"-O",*v[2:]]),
      ("invalid_digest",lambda v:v[:10]+["not-sha"]+v[11:]),
      ("bool_argument",lambda v:[True,*v[1:]])]:
        no(label,lambda alter=alter:mod.original_arguments(alter(argv.copy())))
    candidate=root/"prepared/candidate";candidate.mkdir(parents=True)
    profile=dict(source_sha256=mod.SOURCE,native_sha256=mod.IMAGE,build_sha256="4"*64,
        functions=2831,units=54,build_directory=str(root/"build/native"))
    specs=mod.stage_specs(candidate,root/"execution",profile,args,argv[:4])
    tree=ast.parse((root/"run_original35_scoped.py").read_bytes())
    calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
           and n.func.id=="stage" and len(n.args)==3]
    literal=[(ast.literal_eval(n.args[0]),ast.literal_eval(n.args[2])) for n in calls]
    assert [(n,t) for n,t,c in specs]==literal and specs[-1][2][-2:]==["--output",str(root/"execution/native")]
    yes("exact_four_original_stage_names_deadlines",dict(original_literal_stages=literal,actual_specs=specs))
    def receipt(command,timeout,pid):
        return dict(argv=command,timeout_seconds=timeout,started=True,pid=pid,stdout_EOF=True,stderr_EOF=True,
            forced_cleanup=False,stderr_mirrored=True,exit_code=0,stdout_bytes=0,stdout_sha256=sha(b""),
            stderr_bytes=0,stderr_sha256=sha(b""),cleanup_errors=[],running_descendants_after_cleanup=[],tracked_processes=[])
    base=receipt(["synthetic"],600,1234);mod.clean_receipt(base,600,mirror=True)
    yes("strict_original_supervisor_shape",dict(explicitly_synthetic=True,receipt=base))
    for label,key,value in [
      ("bool_exit","exit_code",False),("bool_pid","pid",True),("bool_timeout","timeout_seconds",True),
      ("wrong_deadline","timeout_seconds",601),("stderr_nonempty","stderr_bytes",1),
      ("stdout_not_EOF","stdout_EOF",False),("stderr_not_EOF","stderr_EOF",False),
      ("forced_cleanup","forced_cleanup",True),("timeout_record","timed_out",False),
      ("execution_error_record","execution_error",{}),("live_descendant","running_descendants_after_cleanup",[123]),
      ("cleanup_error","cleanup_errors",[{}]),("wrong_mirror","stderr_mirrored",False)]:
        bad=json.loads(enc(base));bad[key]=value
        no(label,lambda bad=bad:mod.clean_receipt(bad,600,mirror=True))
    value=dict(schema="heptatorch.current-runtime.qualification.v1",status="PASS_CURRENT_RUNTIME_FOCUSED",
        source_sha256=mod.SOURCE,native_sha256=mod.IMAGE,actual_build_sha256=profile["build_sha256"],
        functions=2831,units=54,required_suites=list(declared["GROUPS"]),required_cases=dict(original.GROUPS),
        required_cases_total=16365,executed_cases_total=16365,suite_timeout_seconds=declared["SUITE_TIMEOUT_SECONDS"],
        suites=[],all_suites_executed=True,all_inputs_unchanged=True,input_recheck_errors=[],failures=[],
        full_pytorch_rewrite_complete=False,schema_closure=False,full_project_status="HOLD",checked_inputs={},
        mandatory_public_f64_view=dict(source_sha256=mod.SOURCE,native_sha256=mod.IMAGE,
            actual_build_sha256=profile["build_sha256"],status="PASS_PHYSICAL_F64_VIEW",
            original_case_denominator=188,new_gate_case_denominator=1124,original35_case_denominator=16365,
            same_build_and_strict_reference_required=True),synthetic_source_control=True)
    native=root/"synthetic-original35/native";native.mkdir(parents=True);inputs=util.StreamingInputs()
    for ordinal,(name,count) in enumerate(original.GROUPS):
        directory=native/name;directory.mkdir();stage=native/(name+"-execution");stage.mkdir()
        report=dict(status="SYNTHETIC_SOURCE_CONTROL_ONLY",source_sha256=mod.SOURCE,native_sha256=mod.IMAGE,
                    native_executed=False,case_rows_not_executed=True)
        raw=enc(report);save(directory/"report.json",raw)
        rec=receipt(["/usr/bin/python3","-I","-S","-B","synthetic.py","--output",str(directory)],
                    declared["SUITE_TIMEOUT_SECONDS"][name],ordinal+10000)
        save(stage/"runner.json",enc(rec));save(stage/"runner.stdout",b"");save(stage/"runner.stderr",b"")
        value["suites"].append(dict(name=name,status="PASS",qualified=True,cases=count,runner=rec,
            original_report=dict(path=name+"/report.json",bytes=len(raw),sha256=sha(raw)),
            original_report_status=report["status"]))
        value["checked_inputs"][str(directory/"report.json")]=dict(bytes=len(raw),sha256=sha(raw),mode=0o644)
        if name not in mod.SEPARATE_GROUPS:
            p=directory/"control-case/raw/transport.json";save(p,enc({"explicitly_synthetic":True,"name":name}))
            value["checked_inputs"][str(p)]=dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=0o644)

    census=mod.verify_qualification(value,profile,original)
    yes("unchanged_original35_result_predicates_on_synthetic_records",dict(census=census,synthetic=True))
    rows=mod.complete_suite_rows(value,native,profile,declared["SUITE_TIMEOUT_SECONDS"],inputs.bind)
    assert len(rows)==35 and sum(row["cases"] for row in rows)==16365
    yes("all35_complete_report_receipt_stream_rows",dict(groups=len(rows),source_controls_only=True))
    authority=mod.standard_transport_population(value,native,inputs.bind)
    assert len(authority["original_suite_groups"])==21 and authority["complete_native_transports"]==21
    yes("full21_original_bound_ledger_domains",authority)
    inputs.recheck()
    yes("all_successful_file_reads_physically_rechecked",dict(files=len(inputs.records),reads=inputs.complete_reads))
    for label,change in [
      ("missing_original_suite",lambda v:v["suites"].pop()),
      ("wrong_original_denominator",lambda v:v.update(executed_cases_total=16364)),
      ("bool_function_count",lambda v:v.update(functions=True)),
      ("bool_case_count",lambda v:v["suites"][0].update(cases=True)),
      ("false_qualification",lambda v:v["suites"][0].update(qualified=False)),
      ("reordered_original_suites",lambda v:v["suites"].reverse()),
      ("missing_whole_input_assertion",lambda v:v.update(all_inputs_unchanged=False)),
      ("qualified_failure",lambda v:v.update(failures=[{"synthetic":True}])),
      ("mismatched_actual_image",lambda v:v.update(native_sha256="0"*64)),
      ("mismatched_actual_build",lambda v:v.update(actual_build_sha256="0"*64)),
      ("incomplete_f64_precondition",lambda v:v["mandatory_public_f64_view"].update(new_gate_case_denominator=1123)),
      ("wrong_final_scope",lambda v:v.update(full_pytorch_rewrite_complete=True))]:
        bad=json.loads(enc(value));change(bad)
        no(label,lambda bad=bad:mod.verify_qualification(bad,profile,original))
    row0=value["suites"][0];recpath=native/(row0["name"]+"-execution")/"runner.json"
    oldrec=recpath.read_bytes()
    def altered_receipt():
        bad=json.loads(enc(value));bad["suites"][0]["runner"]["argv"][-1]=str(native/"different-output")
        recpath.write_bytes(enc(bad["suites"][0]["runner"]))
        try:mod.complete_suite_rows(bad,native,profile,declared["SUITE_TIMEOUT_SECONDS"],util.StreamingInputs().bind)
        finally:recpath.write_bytes(oldrec)
    no("self_consistent_receipt_wrong_actual_output",altered_receipt)
    bad=json.loads(enc(value));bad["suites"][0]["original_report"]["path"]="outside/report.json"
    no("unbound_original_report_path",lambda:mod.complete_suite_rows(bad,native,profile,declared["SUITE_TIMEOUT_SECONDS"],util.StreamingInputs().bind))
    bad=json.loads(enc(value));bad["suite_timeout_seconds"][row0["name"]]+=1
    no("changed_original_suite_deadline",lambda:mod.complete_suite_rows(bad,native,profile,declared["SUITE_TIMEOUT_SECONDS"],util.StreamingInputs().bind))
    std=authority["original_suite_groups"][0];path=Path(std["original_bound_transport_paths"][0])
    bad=json.loads(enc(value));del bad["checked_inputs"][str(path)]
    no("ledger_present_but_absent_from_original_reader",lambda:mod.standard_transport_population(bad,native,util.StreamingInputs().bind))
    bad=json.loads(enc(value));bad["checked_inputs"][str(path)]["mode"]=0o600
    no("whole_original_mode_mismatch",lambda:mod.standard_transport_population(bad,native,util.StreamingInputs().bind))
    bad=json.loads(enc(value));bad["checked_inputs"][str(path)]["bytes"]+=1
    no("whole_original_length_mismatch",lambda:mod.standard_transport_population(bad,native,util.StreamingInputs().bind))
    bad=json.loads(enc(value));bad["checked_inputs"][str(path)]["sha256"]="0"*64
    no("whole_original_hash_mismatch",lambda:mod.standard_transport_population(bad,native,util.StreamingInputs().bind))
    extra=path.parent.parent/"extra/raw/transport.json";save(extra,enc({"synthetic_extra":True}))
    no("complete_extra_ledger_not_in_original_population",lambda:mod.standard_transport_population(value,native,util.StreamingInputs().bind))
    extra.unlink()
    link=path.parent/"indirect.json";link.symlink_to(path)
    no("indirect_output_population",lambda:mod.standard_transport_population(value,native,util.StreamingInputs().bind))
    link.unlink()
    no("duplicate_json_key",lambda:mod.strict(b'{"x":1,"x":1}'))
    no("nonfinite_json",lambda:mod.strict(b'{"x":NaN}'))
    assert not mod.same({"x":True},{"x":1})
    yes("strict_json_scalar_identity",{"bool_equals_int":False})
    final_inputs=util.StreamingInputs()
    assert mod.same(mod.standard_transport_population(value,native,final_inputs.bind),authority)
    mod.complete_suite_rows(value,native,profile,declared["SUITE_TIMEOUT_SECONDS"],final_inputs.bind)
    final_inputs.recheck()
    after={str(p):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&0o777)
           for p in sorted(root.iterdir()) if p.is_file()}
    assert fixed==after
    report=dict(schema="heptatorch.full35.execution-custody.source-controls.v1",status="PASS",
        positive_controls=len(tests["positive"]),rejected_controls=len(tests["rejected"]),tests=tests,
        inputs_before=fixed,inputs_after=after,source_inputs_unchanged=True,
        full_checked_inputs=final_inputs.records,full_checked_identities=final_inputs.identities,
        complete_original35_population_source=declared,explicitly_synthetic_qualification=value,
        original_result_predicate_executed=True,complete_execution_verify_not_executed=True,
        actual_original35_qualification=False,actual_numeric_cases=0,
        actual_children=0,native_processes=0,Torch_imports=0)
    save(out/"report.json",enc(report))
    print(json.dumps({k:report[k] for k in ("status","positive_controls","rejected_controls","actual_children","native_processes","Torch_imports")},sort_keys=True),flush=True)
if __name__=="__main__":main()
