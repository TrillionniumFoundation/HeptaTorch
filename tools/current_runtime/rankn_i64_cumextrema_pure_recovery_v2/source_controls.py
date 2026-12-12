#!/usr/bin/env python3
"""Only new157 provenance/request/execution-boundary controls, with historical302 preserved."""
import argparse,copy,hashlib,importlib.util,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def dump(path,value):
    with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(path,name,pin=None):
    raw=Path(path).read_bytes()
    need(pin is None or hashlib.sha256(raw).hexdigest()==pin,"full control module pin")
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def reference_plan(L):
    admit=load(L.PRODUCER/"admit.py","cumextrema157_pure_reference_source_admit","c1caa243204770a14282fae5dd6c999dcc1c18cbc0ef22bb87380fb86abc6ab1")
    profile,ledger,pc=admit.admit(L.PRODUCER_SHA)
    reference,recipes,expected=admit.reference_binding(pc,ledger)
    gate=admit.module(L.PRODUCER/"gate.py","cumextrema157_pure_fixed_batch_plan",pc["local_inputs"]["gate.py"]["sha256"],ledger)
    rows=[];totals=dict(case_count=0,geometry_count=0,success=0,rejected=0,successful_batches=0,rejection_batches=0)
    errors={"IndexError":0}
    for group in admit.reference_groups(expected):
        index=group[0]["spec"]["geometry"]["index"];need(index==len(rows),"whole ordered original reference")
        row=dict(index=index,cases=len(group),success=0,rejected=0,successful_batches=0,rejection_batches=0,
                 by_error_type={"IndexError":0})
        for case in group:
            if case["status"]=="SUCCESS":row["success"]+=1
            else:
                row["rejected"]+=1;kind=case["error_type"];row["by_error_type"][kind]+=1;errors[kind]+=1
                need(gate.reference_refusal_status(case)=={"IndexError":2}[kind],
                     "each complete original fixed exception maps to its declared ABI")
        consumed=[]
        for batch in gate.batches(group):
            consumed.extend(x["spec"]["index"]for x in batch)
            if batch[0]["status"]=="SUCCESS":
                need(1<=len(batch)<=12 and all(x["status"]=="SUCCESS"for x in batch),"fixed at-most12 successful pairs /24 long-lived outputs")
                row["successful_batches"]+=1
            else:need(len(batch)==1,"one original rejection");row["rejection_batches"]+=1
        need(consumed==[x["spec"]["index"]for x in group],"full batch plan preserves every original index")
        rows.append(row);totals["case_count"]+=row["cases"];totals["geometry_count"]+=1
        for key in("success","rejected","successful_batches","rejection_batches"):totals[key]+=row[key]
    plan=dict(schema="heptatorch.cumextrema157.fixed-reference-batch-census.v1",
              reference_observations_sha256=admit.OBS_SHA,by_error_type=errors,geometries=rows,**totals)
    L.verify_batch_census(plan);admit.finish_inputs(ledger)
    return plan,profile,reference,ledger
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertions-enabled source controls")
    reader=load(HERE/"read_record.py","cumextrema157_source_only_reader")
    sys.addaudithook(reader.execution_guard)
    L=reader.source_lineage();c=L.verify_sources(a.expected_contract_sha256)
    E=load(HERE/"evidence.py","cumextrema157_complete_decoder_control",c["local_inputs"]["evidence.py"]["sha256"])
    started=time.monotonic();a.output.mkdir(parents=True,exist_ok=False);negative=[]
    def refuse(name,call):
        try:call()
        except (AssertionError,KeyError,ValueError,TypeError,IndexError)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("missing required refusal: "+name)
    # Whole contract keys/counts/types; no original302 controls are re-executed.
    for key in L.FIXED:
        bad=copy.deepcopy(c);del bad[key]
        refuse("missing-contract-"+key,lambda b=bad:L.verify_contract(b))
        bad=copy.deepcopy(c);bad[key]=None if c[key]is not None else False
        refuse("changed-contract-"+key,lambda b=bad:L.verify_contract(b))
    bad=copy.deepcopy(c);bad["unbound_extra"]=True;refuse("extra-contract-key",lambda:L.verify_contract(bad))
    bad=copy.deepcopy(c);bad["local_inputs"]={};refuse("empty-local-census",lambda:L.verify_contract(bad))
    intent=json.loads(L.read(HERE/"reviewed-native-intent.json")[0]);request=intent["request"]
    L.verify_request(copy.deepcopy(request),intent)
    root_review=json.loads(L.read(HERE/"root-native-review.json")[0]);need(L.verify_review(root_review,c,intent),"actual whole root approval positive")
    for key in root_review:
        bad=copy.deepcopy(root_review);del bad[key]
        refuse("missing-root-review-"+key,lambda b=bad:L.verify_review(b,c,intent))
    for key in root_review:
        bad=copy.deepcopy(root_review);bad[key]=None
        refuse("wrong-root-review-"+key,lambda b=bad:L.verify_review(b,c,intent))
    for key in("numerical_qualification_transferred","two_output_allocation_failure_points_individually_qualified","full_PyTorch_equivalence_claimed"):
        bad=copy.deepcopy(root_review);bad[key]=True
        refuse("unsupported-root-qualification-"+key,lambda b=bad:L.verify_review(b,c,intent))
    bad=copy.deepcopy(root_review);bad["exact_request"]["idempotency_key"]+="-unreviewed"
    refuse("root-review-different-complete-request",lambda:L.verify_review(bad,c,intent))
    bad=copy.deepcopy(root_review);bad["extra"]=True
    refuse("extra-root-review-field",lambda:L.verify_review(bad,c,intent))
    for key in request:
        bad=copy.deepcopy(request);del bad[key];refuse("missing-request-"+key,lambda b=bad:L.verify_request(b,intent))
        bad=copy.deepcopy(request);bad[key]=None;refuse("changed-request-"+key,lambda b=bad:L.verify_request(b,intent))
    for index in range(len(request["args"])):
        bad=copy.deepcopy(request);bad["args"][index]+="-changed"
        refuse("changed-argv-"+str(index),lambda b=bad:L.verify_request(b,intent))
    for key,value in (("extra",1),("env",{"OMP_NUM_THREADS":"2"}),("timeout_seconds",7200.0),
                      ("cpu_quota_percent",True),("memory_max_bytes",0),("idempotency_key",request["idempotency_key"]+"-retry")):
        bad=copy.deepcopy(request);bad[key]=value;refuse("whole-request-"+key,lambda b=bad:L.verify_request(b,intent))
    original=L.parent_map();active={}
    for name in L.REUSED|{"read_record.py"}:
        raw,mode=L.read(HERE/name);active[name]=dict(text=raw.decode(),mode=mode)
    deriv=json.loads(L.read(HERE/"full-file-derivation.json")[0]);L.recover_parent(original,active,deriv)
    for name in original:
        bad=copy.deepcopy(original);bad[name]["text"]+="\n"
        refuse("whole-parent-file-"+name,lambda b=bad:L.recover_parent(b,active,deriv))
    for name in active:
        bad=copy.deepcopy(active);bad[name]["text"]+="\n"
        refuse("changed-active-"+name,lambda b=bad:L.recover_parent(original,b,deriv))
    bad=copy.deepcopy(original);bad.pop(next(iter(bad)));refuse("missing-one-parent80",lambda:L.recover_parent(bad,active,deriv))
    bad=copy.deepcopy(original);bad["evidence.py"]["mode"]^=0o100
    refuse("parent-mode",lambda:L.recover_parent(bad,active,deriv))
    bad=copy.deepcopy(deriv);bad["changed"]["read_record.py"]["edits"][0]["count"]+=1
    refuse("whole-reader-inverse",lambda:L.recover_parent(original,active,bad))
    code=json.loads(L.read(HERE/"successor-code-derivation.json")[0])
    L.verify_code_derivation(original,code)
    for name in code["files"]:
        for key in("before_text","after_text","before_sha256","after_sha256"):
            bad=copy.deepcopy(code);bad["files"][name][key]+="x"
            refuse("whole-successor-"+name+"-"+key,lambda b=bad:L.verify_code_derivation(original,b))
        bad=copy.deepcopy(code);bad["files"][name]["semantic_edits"][0]["count"]+=1
        refuse("successor-edit-count-"+name,lambda b=bad:L.verify_code_derivation(original,b))
    bad=copy.deepcopy(code);bad["files"].pop("lineage.py")
    refuse("missing-successor-source",lambda:L.verify_code_derivation(original,bad))
    bad=copy.deepcopy(code);bad["extra"]=True
    refuse("extra-successor-inverse-field",lambda:L.verify_code_derivation(original,bad))
    authority_path=Path(c["authority_directory"])/"actual-authority-raw-v1.json"
    actual=E.jsonfile(authority_path,c["native_actual_authority_sha256"])
    positive=L.validate_actual_identity(actual,c,intent,E)
    native_report=E.jsonfile(Path(c["native_record_directory"])/"report.json",c["native_report_sha256"])
    actual_verified=E.verify_finished_native_authority(authority_path,c["native_actual_authority_sha256"],c["native_job_id"],
        native_report,Path(c["native_record_directory"]),L.PRODUCER,L.PRODUCER_SHA,c["candidate"]["native_sha256"])
    need(L.verify_paired_report(native_report),"complete actual paired metadata/lifetime report positive")
    paired_fields=("output_tensors_per_success","paired_version_witnesses","complete_fields_per_output",
      "two_output_allocation_failure_points_individually_qualified",
      "version_witness_uses_empty_alias_fill_not_Torch_add_implementation")
    for key in paired_fields:
        bad=copy.deepcopy(native_report);del bad[key]
        refuse("missing-paired-native-field-"+key,lambda b=bad:L.verify_paired_report(b))
        bad=copy.deepcopy(native_report);bad[key]=None
        refuse("wrong-paired-native-field-"+key,lambda b=bad:L.verify_paired_report(b))
    for key in("geometries","cases","success","rejected","output_elements","successful_batches",
      "output_releases","input_releases","protocol_refusals","late_failure_transactions","values_releases",
      "indices_releases","paired_version_witnesses","survivor_snapshot_comparisons","full_owner_refusals"):
        bad=copy.deepcopy(native_report);del bad["counts"][key]
        refuse("missing-paired-native-counter-"+key,lambda b=bad:L.verify_paired_report(b))
        bad=copy.deepcopy(native_report);bad["counts"][key]+=1
        refuse("wrong-paired-native-counter-"+key,lambda b=bad:L.verify_paired_report(b))
    bad=copy.deepcopy(native_report);bad["native_processes"]-=1
    refuse("missing-paired-protocol-child",lambda:L.verify_paired_report(bad))
    for op in("cummax","cummin"):
        bad=copy.deepcopy(native_report);bad["counts"]["by_operation"][op]["success"]-=1
        refuse("paired-operation-denominator-"+op,lambda b=bad:L.verify_paired_report(b))
    bad=copy.deepcopy(native_report);bad["counts"]["by_error_type"]["IndexError"]-=1
    refuse("paired-exception-denominator",lambda:L.verify_paired_report(bad))
    for key in actual:
        bad=copy.deepcopy(actual);del bad[key]
        refuse("missing-actual-authority-"+key,lambda b=bad:L.validate_actual_identity(b,c,intent,E))
    for key,value in (("schema","heptatorch.argextrema153.native-actual.v1"),("job_id","wrong"),("extra",True)):
        bad=copy.deepcopy(actual);bad[key]=value;refuse("wrong-authority-"+key,lambda b=bad:L.validate_actual_identity(b,c,intent,E))
    bad=copy.deepcopy(actual);bad["request"]["idempotency_key"]+="-different"
    refuse("authority-unreviewed-request",lambda:L.validate_actual_identity(bad,c,intent,E))
    bad=copy.deepcopy(actual);j=E.unpack_raw_tool(bad["launch_raw"]);j["job"]["idempotency_key"]+="-different"
    bad["launch_raw"]=json.dumps(j);refuse("launch-wrong-idempotency",lambda:L.validate_actual_identity(bad,c,intent,E))
    for event,args in (("subprocess.Popen",("forbidden",)),("socket.connect",()),("ctypes.dlopen",("forbidden",)),
                       ("os.exec",("forbidden",)),("os.spawn",()),("os.posix_spawn",()),("os.fork",()),
                       ("os.forkpty",()),("os.system",("forbidden",)),("import",("torch",)),
                       ("open",("/proc/self/mem",))):
        refuse("installed-no-execution-guard-"+event,lambda e=event,z=args:sys.audit(e,*z))
    # Fresh whole fixed reference enumeration; no native or HIA interpreter run.
    plan,profile,reference,ledger=reference_plan(L)
    expected=json.loads(L.read(HERE/"fixed-reference-batch-census.json")[0])
    need(plan==expected,"all43264 independent source-derived batches match frozen plan")
    for key in("case_count","geometry_count","success","rejected","successful_batches","rejection_batches"):
        bad=copy.deepcopy(plan);bad[key]+=1;refuse("batch-plan-"+key,lambda b=bad:L.verify_batch_census(b))
    bad=copy.deepcopy(plan);bad["geometries"][0]["by_error_type"]["IndexError"]+=1
    refuse("batch-error-class",lambda:L.verify_batch_census(bad))
    boundary=load(HERE/"boundary.py","cumextrema157_strict_native_census",c["local_inputs"]["boundary.py"]["sha256"])
    root=Path(c["native_record_directory"]);catalog=E.jsonfile(root/"records.json",native_report["records_sha256"])
    need(catalog["schema"]=="heptatorch.rankn-i64-cumextrema1443.complete-record-census.v1"
      and len(catalog["files"])==c["native_record_files"],"entire fixed actual member census")
    names,binding=boundary.bind(root,authority_path,catalog["files"],E)
    need(len(names)==c["native_record_files"]+2,"every fixed native record plus exact report/catalog; no sidecars")
    L.verify_sources(a.expected_contract_sha256)
    dump(a.output/"complete-source-proof.json",profile);dump(a.output/"fixed-reference-binding.json",reference)
    dump(a.output/"fresh-source-inputs.json",ledger);dump(a.output/"whole-reference-batch-plan.json",plan)
    dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
    report=dict(schema="heptatorch.cumextrema157.independent-pure-source-controls.v1",
      status="PASS_NEW157_FULL_LINEAGE_REQUEST_AND_EXECUTION_BOUNDARY_SOURCE_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=L.PRODUCER_SHA,
      complete_parent_files=20,complete_producer_files=161,whole_reader_inverse_verified=True,
      unchanged_decoder_replay_boundary_transport=True,historical_parent_negative_controls=302,
      historical_parent_source_job=c["historical_source_controls"]["job_id"],historical_controls_reexecuted=0,
      new_negative_controls=len(negative),negative_controls=negative,positive_whole_request=positive,
      positive_actual_native_authority=actual_verified,strict_external_authority_boundary=binding,
      case_count=43264,geometry_count=1691,processes=1692,success=29736,rejected=13528,
      successful_batches=3093,reference_exception_to_abi=c["reference_exception_to_abi"],protocol_refusals=139,
      late_failure_transactions=8,snapshot_fields=17,outputs_per_success=2,paired_version_witnesses=59472,native_record_files=c["native_record_files"],
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      subprocess_executed=False,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
