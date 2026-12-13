#!/usr/bin/env python3
"""Inactive masked161 whole provenance/request/triple-group controls; no numerical replay; all parent history retained."""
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
    admit=load(L.PRODUCER/"admit.py","masked161_pure_reference_source_admit","bc3a933417ce38b20a7c5ed14686a301276682f181f78f674898c042dcea6538")
    profile,ledger,pc=admit.admit(L.PRODUCER_SHA)
    reference,recipes,expected=admit.reference_binding(pc,ledger)
    gate=admit.module(L.PRODUCER/"gate.py","masked161_pure_fixed_batch_plan",pc["local_inputs"]["gate.py"]["sha256"],ledger)
    rows=[];totals=dict(case_count=0,group_count=0,success=0,rejected=0,successful_batches=0,rejection_batches=0)
    errors={"RuntimeError":0};statuses={"2":0,"7":0}
    for group in admit.reference_groups(expected):
        index=group[0]["spec"]["index"]//24
        need(index==len(rows)and len(group)==24,"every complete ordered24-case original group")
        row=dict(index=index,cases=len(group),success=0,rejected=0,successful_batches=0,rejection_batches=0,
                 by_error_type={"RuntimeError":0},by_refusal_status={"2":0,"7":0})
        for case in group:
            need(case["status"]in("SUCCESS","REJECTED"),"exact reference status")
            if case["status"]=="SUCCESS":row["success"]+=1
            else:
                row["rejected"]+=1;kind=case["error_type"]
                need(kind=="RuntimeError","original exception type is not reclassified")
                row["by_error_type"][kind]+=1;errors[kind]+=1
                status=gate.reference_refusal_status(case)
                need(status in(2,7)and (status==7)==(case["spec"]["mask"]["dtype"]!=1),
                     "each original exception retains exact mask dtype/status7 or one of four original status2 categories")
                row["by_refusal_status"][str(status)]+=1;statuses[str(status)]+=1
        consumed=[]
        for batch in gate.batches(group):
            consumed.extend(x["spec"]["index"]for x in batch)
            if batch[0]["status"]=="SUCCESS":
                need(1<=len(batch)<=24 and all(x["status"]=="SUCCESS"for x in batch),"at-most24 original success outputs")
                row["successful_batches"]+=1
            else:
                need(len(batch)==1,"one original refusal transaction");row["rejection_batches"]+=1
        need(consumed==[x["spec"]["index"]for x in group],"whole batch plan preserves every exact original row")
        rows.append(row);totals["case_count"]+=row["cases"];totals["group_count"]+=1
        for key in("success","rejected","successful_batches","rejection_batches"):totals[key]+=row[key]
    plan=dict(schema="heptatorch.masked161.fixed-reference-batch-census.v1",
              reference_observations_sha256=admit.OBS_SHA,by_error_type=errors,by_refusal_status=statuses,groups=rows,**totals)
    L.verify_batch_census(plan);admit.finish_inputs(ledger)
    return plan,profile,reference,ledger
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertions-enabled source controls")
    reader=load(HERE/"read_record.py","count158_source_only_reader")
    sys.addaudithook(reader.execution_guard)
    L=reader.source_lineage();c=L.verify_sources(a.expected_contract_sha256)
    E=load(HERE/"evidence.py","count158_complete_decoder_control",c["local_inputs"]["evidence.py"]["sha256"])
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
    for key in request:
        bad=copy.deepcopy(request);del bad[key];refuse("missing-request-"+key,lambda b=bad:L.verify_request(b,intent))
        bad=copy.deepcopy(request);bad[key]=None;refuse("changed-request-"+key,lambda b=bad:L.verify_request(b,intent))
    for index in range(len(request["args"])):
        bad=copy.deepcopy(request);bad["args"][index]+="-changed"
        refuse("changed-argv-"+str(index),lambda b=bad:L.verify_request(b,intent))
    for key,value in (("extra",1),("env",{"OMP_NUM_THREADS":"2"}),("timeout_seconds",7200.0),
                      ("cpu_quota_percent",True),("memory_max_bytes",0),("idempotency_key",request["idempotency_key"]+"-retry")):
        bad=copy.deepcopy(request);bad[key]=value;refuse("whole-request-"+key,lambda b=bad:L.verify_request(b,intent))
    root_review=json.loads(L.read(HERE/"root-native-review.json")[0]);need(L.verify_root_review(root_review,intent),"actual whole combined1457 root approval positive")
    for key in root_review:
        bad=copy.deepcopy(root_review);del bad[key]
        refuse("missing-root-review-"+key,lambda b=bad:L.verify_root_review(b,intent))
        bad=copy.deepcopy(root_review);bad[key]=None
        refuse("wrong-root-review-"+key,lambda b=bad:L.verify_root_review(b,intent))
    for key in root_review["verification"]["request"]:
        bad=copy.deepcopy(root_review);bad["verification"]["request"][key]=None
        refuse("root-review-wrong-request-"+key,lambda b=bad:L.verify_root_review(b,intent))
    for key in ("qualifier","source_contract","request_canonical_sha256","source_sha256","native_sha256","build_sha256"):
        bad=copy.deepcopy(intent);bad[key]=None
        refuse("root-review-wrong-intent-"+key,lambda b=bad:L.verify_root_review(root_review,b))
    for key in ("cases","successes","refusals","groups","children","protocol_refusals_including8_late",
                "original_snapshots_retained","additional_proxy_snapshots","total_planned_snapshots",
                "all_counts_are_planned_until_actual_native_result"):
        bad=copy.deepcopy(root_review);bad["verification"][key]=None
        refuse("root-review-wrong-scope-"+key,lambda b=bad:L.verify_root_review(b,intent))
    for key in("full_schema_qualified","canonical_default_changed","automatic_retry"):
        bad=copy.deepcopy(root_review);bad[key]=True
        refuse("unsupported-root-qualification-"+key,lambda b=bad:L.verify_root_review(b,intent))
    bad=copy.deepcopy(root_review);bad["extra"]=True
    refuse("extra-root-review-field",lambda:L.verify_root_review(bad,intent))
    source_gate=intent["source_gate"];source_verified=L.verify_source_gate(source_gate,E)
    for key in source_gate:
        bad=copy.deepcopy(source_gate);del bad[key]
        refuse("missing-source-gate-"+key,lambda b=bad:L.verify_source_gate(b,E))
    for key in("report","authority"):
        for field in("path","bytes","sha256","git_blob_sha1"):
            bad=copy.deepcopy(source_gate);bad[key][field]=None
            refuse("changed-source-gate-"+key+"-"+field,lambda b=bad:L.verify_source_gate(b,E))
    for index in range(3):
        bad=copy.deepcopy(source_gate);bad["substage_reports"][index]["sha256"]="0"*64
        refuse("source-gate-substage-"+str(index),lambda b=bad:L.verify_source_gate(b,E))
    bad=copy.deepcopy(source_gate);bad["substage_reports"].reverse()
    refuse("source-gate-substage-order",lambda:L.verify_source_gate(bad,E))
    bad=copy.deepcopy(source_gate);bad["authority"]["actual_capsule_git"]="0"*40
    refuse("source-gate-actual-immutable-authority",lambda:L.verify_source_gate(bad,E))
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
    authority_path=Path(c["native_authority_path"])
    actual=E.jsonfile(authority_path,c["native_actual_authority_sha256"])
    positive=L.validate_actual_identity(actual,c,intent,E)
    native_report=E.jsonfile(Path(c["native_record_directory"])/"report.json",c["native_report_sha256"])
    actual_verified=E.verify_finished_native_authority(authority_path,c["native_actual_authority_sha256"],c["native_job_id"],
        native_report,Path(c["native_record_directory"]),L.PRODUCER,L.PRODUCER_SHA,c["candidate"]["native_sha256"])
    L.verify_mutation_proxy_counts(native_report["counts"])
    proxy_control_start=len(negative)
    for key in tuple(c["mutation_proxy_counts"])+("complete_snapshot_comparisons",):
        bad=copy.deepcopy(native_report["counts"]);del bad[key]
        refuse("proxy-count-missing-"+key,lambda b=bad:L.verify_mutation_proxy_counts(b))
        bad=copy.deepcopy(native_report["counts"]);bad[key]+=1
        refuse("proxy-count-changed-"+key,lambda b=bad:L.verify_mutation_proxy_counts(b))
        bad=copy.deepcopy(native_report["counts"]);bad[key]=True
        refuse("proxy-count-bool-"+key,lambda b=bad:L.verify_mutation_proxy_counts(b))
        bad=copy.deepcopy(native_report["counts"]);bad[key]=float(bad[key])
        refuse("proxy-count-float-"+key,lambda b=bad:L.verify_mutation_proxy_counts(b))
    for bad in (None,[]):
        refuse("proxy-count-whole-map-"+type(bad).__name__,lambda b=bad:L.verify_mutation_proxy_counts(b))
    proxy_control_count=len(negative)-proxy_control_start
    need(proxy_control_count==38,"all38 separate pure counter-format refusals")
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
    need(plan==expected,"all38472 independent source-derived triple groups/batches match fixed reference")
    for key in("case_count","group_count","success","rejected","successful_batches","rejection_batches"):
        bad=copy.deepcopy(plan);bad[key]+=1;refuse("batch-plan-"+key,lambda b=bad:L.verify_batch_census(b))
    bad=copy.deepcopy(plan);bad["groups"][0]["by_error_type"]["RuntimeError"]+=1
    refuse("batch-error-class",lambda:L.verify_batch_census(bad))
    for status in("2","7"):
        bad=copy.deepcopy(plan);bad["groups"][0]["by_refusal_status"][status]+=1
        refuse("batch-refusal-status-"+status,lambda b=bad:L.verify_batch_census(b))
    bad=copy.deepcopy(plan);bad["groups"].reverse()
    refuse("batch-group-order",lambda:L.verify_batch_census(bad))
    bad=copy.deepcopy(plan);bad["groups"][0]["cases"]=23
    refuse("batch-incomplete-group",lambda:L.verify_batch_census(bad))
    bad=copy.deepcopy(plan);bad["groups"][0]["index"]=False
    refuse("batch-bool-index",lambda:L.verify_batch_census(bad))
    boundary=load(HERE/"boundary.py","count158_strict_native_census",c["local_inputs"]["boundary.py"]["sha256"])
    root=Path(c["native_record_directory"]);catalog=E.jsonfile(root/"records.json",native_report["records_sha256"])
    need(catalog["schema"]=="heptatorch.masked-scatter1475.complete-record-census.v1"
      and len(catalog["files"])==c["native_record_files"],"entire actual sealed native member census")
    names,binding=boundary.bind(root,authority_path,catalog["files"],E)
    need(len(names)==c["native_record_files"]+2,"every actual record plus exact report/catalog; no sidecars")
    replay=load(HERE/"replay.py","masked161_complete_original_process_decoder",c["local_inputs"]["replay.py"]["sha256"])
    process_map=E.jsonfile(root/"native-processes.json",catalog["files"]["native-processes.json"]["sha256"])
    need(set(process_map)=={"schema","processes"}and process_map["schema"]=="heptatorch.masked-scatter1475.native-processes.v1",
         "complete recorded masked process metadata")
    process_rows=process_map["processes"]
    need(len(process_rows)==1604
      and [r["name"]for r in process_rows]==["inputs-%04d"%i for i in range(1603)]+["protocol-controls"]
      and all(type(r["group_index"])is int and r["group_index"]==i for i,r in enumerate(process_rows[:1603]))
      and process_rows[-1]["group_index"]is None,"all1604 exact triple-group/protocol summaries")
    for row in process_rows:
        projected=reader.project_group_process(row,replay)
        restored=dict(projected);index=restored.pop("geometry_index");restored["group_index"]=index
        need(restored==row,"every whole group summary reverses without dropping fields")
    first=process_rows[0]
    for key in first:
        bad=copy.deepcopy(first);del bad[key]
        refuse("group-map-missing-"+key,lambda b=bad:reader.project_group_process(b,replay))
    for key,value in(("extra",1),("geometry_index",0),("group_index",False),("group_index",-1),
                      ("group_index",1603),("group_index",0.0),("group_index","0")):
        bad=copy.deepcopy(first);bad[key]=value
        refuse("group-map-extra-or-type-"+key+"-"+repr(value),lambda b=bad:reader.project_group_process(b,replay))
    class Summary:
        def __init__(self,row,projection):self.masked_group_row=row;self.projection=projection
        def check_reconstruction(self,run,final,index):return self.projection
    projected=reader.project_group_process(first,replay)
    need(reader.reconstruct_group_process(Summary(first,projected),None,None,0)==first,
         "whole original summary reconstructor projection positive; no frame replay")
    for key in projected:
        bad=copy.deepcopy(projected);bad[key]=[None]if bad[key]is None else None
        refuse("group-map-reconstructed-field-"+key,
               lambda b=bad:reader.reconstruct_group_process(Summary(first,b),None,None,0))
    L.verify_sources(a.expected_contract_sha256)
    dump(a.output/"complete-source-proof.json",profile);dump(a.output/"fixed-reference-binding.json",reference)
    dump(a.output/"fresh-source-inputs.json",ledger);dump(a.output/"whole-reference-batch-plan.json",plan)
    dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
    report=dict(schema="heptatorch.masked161.independent-pure-source-controls.v1",
      status="PASS_NEW161_FULL_LINEAGE_REQUEST_THREE_INPUT_GROUP_AND_EXECUTION_BOUNDARY_SOURCE_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=L.PRODUCER_SHA,
      complete_parent_files=20,complete_producer_files=195,whole_reader_inverse_verified=True,
      unchanged_decoder_replay_boundary_transport=True,historical_parent_negative_controls=302,
      historical_parent_source_job=c["historical_source_controls"]["job_id"],historical_controls_reexecuted=0,
      historical_immediate_parent_negative_controls=188,
      historical_immediate_parent_source_job=c["historical_immediate_source_controls"]["job_id"],
      historical_combined1457_parent_negative_controls=283,
      historical_combined1457_parent_source_job=c["historical_combined1457_source_controls"]["job_id"],
      historical_masked160_parent_negative_controls=370,
      historical_masked160_parent_source_job=c["historical_masked160_source_controls"]["job_id"],
      all_five_producer_SOURCE_files_and_original_H_verified=source_verified,
      new_negative_controls=len(negative),negative_controls=negative,positive_whole_request=positive,
      positive_actual_native_authority=actual_verified,strict_external_authority_boundary=binding,
      case_count=38472,group_count=1603,processes=1604,success=30464,rejected=8008,
      successful_batches=1507,reference_exception_to_abi=c["reference_exception_to_abi"],protocol_refusals=85,
      late_failure_transactions=8,snapshot_fields=17,native_record_files=c["native_record_files"],
      original_decoder_group_mapping_metadata_only=len(process_rows),reference_snapshots=1114288,
      planned_native_snapshot_comparisons=1382024,actual_native_snapshot_comparisons=native_report["counts"]["complete_snapshot_comparisons"],
      reference_snapshot_count_is_not_native_comparison_count=True,
      mutation_proxy_counter_format_refusals=proxy_control_count,producer_proxy_controls_not_executed_here=115,
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      subprocess_executed=False,native_qualification_transferred=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
