"""Bind recorded original models to exact physical110; never execute HIA models."""
import contextlib,hashlib,io,json,resource,subprocess,sys,time,types
from pathlib import Path
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
FIXED={"bytes":38349,"sha256":"2a148553d4d925146e56cccc91a7ca5412483406753d17883c23fc85269cbf0f"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def verify(contract,archive,candidate,context,out,read,put,parse,enc,migration):
 need(set(migration)=={"module","program","configuration","logical_archive","actual_archive","cwd"},"complete explicit entity-migration inputs")
 need(str(Path(archive))==migration["logical_archive"],"unchanged logical original record archive")
 archive=Path(migration["actual_archive"]);out=Path(out)
 relation=migration["module"].Relocation(migration["configuration"])
 current_program=migration["program"]
 need(contract["schema"]=="r47.getw32-fp8.complete-source-model-inputs.v1","fixed original model source contract")
 need(ident(contract["physical_index"])==FIXED,"one exact previously modeled physical index")
 need(contract["whole_source_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"original source resources")
 need(contract["readonly_model_recheck_budget"]==dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=90),"unchanged read-only verification budget")
 need(contract["original_models_replayed"]is False,"no original model replay in SOURCE")
 lockraw=read(archive/"LOCK.json",contract["archive_lock"]);lock=parse(lockraw)
 manifest_raw=read(archive/"MANIFEST.json",lock["manifest"]);manifest=parse(manifest_raw)
 expected=set(manifest["files"])|{"LOCK.json","MANIFEST.json"}
 observed={p.relative_to(archive).as_posix()for p in archive.rglob("*")if p.is_file()}
 need(expected==observed and len(expected)==70,"complete original-record archive membership")
 raw={n:read(archive/n,r)for n,r in manifest["files"].items()}
 verifier=raw["VERIFY.py"];need(pin(verifier)==contract["archive_verifier"],"whole unchanged archive verifier")
 V=types.ModuleType("_getw32_fp8_completed_record_archive");V.__file__=str(archive/"VERIFY.py")
 exec(compile(verifier,V.__file__,"exec"),V.__dict__)
 archive_capture=io.StringIO()
 try:
  with contextlib.redirect_stdout(archive_capture):need(V.main()==0,"original records metadata verification")
 finally:
  archive_stdout_raw=archive_capture.getvalue().encode()
  archive_stdout=put(out/"ORIGINAL_RECORD_ARCHIVE_VERIFIER.stdout.log",archive_stdout_raw)
 archive_handoff=parse(raw["HANDOFF.json"])
 archive_summary=dict(status="PASS_SMALL_ORIGINAL_RECORD_ARCHIVE_ONLY",files=len(expected),
  original_record_files=archive_handoff["original_record_files"],
  model_counts=dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6),
  getter7_controls=1302,getter7_mutations=8,source_gate_executed=False,model_executed=False,
  compiler_executed=False,native_executed=False,large_proofs_in_this_archive=False)
 expected_archive_stdout=(json.dumps(archive_summary,sort_keys=True)+"\n").encode()
 need(archive_stdout_raw==expected_archive_stdout,"entire original archive stdout exactly preserved, no ignored extra lines")
 archive_verification=dict(
  verifier=dict(path=str(archive/"VERIFY.py"),**pin(verifier)),
  archive_handoff=dict(path=str(archive/"HANDOFF.json"),**pin(raw["HANDOFF.json"])),
  stdout=archive_stdout,complete_summary=archive_summary,original_call_count=1,original_exit_code=0,
  full_stdout_captured_without_content_change=True,original_verifier_bytes_unchanged=True)

 ir=read(contract["physical_index"]["path"],FIXED);I=parse(ir)
 need(I["schema"]=="r47.getw32-fp8.physical-structural-index.v1"and I["actual_structure"]is True,"fixed physical structure")
 need(all(I[k]is None for k in("actual_source","actual_model","actual_cold","actual_native")),"frozen original qualification fields")
 need(I["limits"]==context["M"].LIMITS and len(I["limits"])==14,"unchanged complete original limits")
 need({k:I[k]for k in context["counts"]}==context["counts"],"same complete physical counts")
 rows={}
 for group,count in GROUPS:
  need(len(I[group])==count and set(I[group])==set(candidate[group]),"all110 exact members")
  rows[group]={}
  for name,r in I[group].items():
   b=read(r["path"],r);need(b==candidate[group][name],"current candidate equals complete actually modeled physical file")
   rows[group][name]=dict(modeled=r,source_candidate=pin(candidate[group][name]))
 need(pin(candidate["source82"]["tools/current_runtime/source/runtime.hepta"])==contract["physical_runtime"],"fixed full physical runtime")
 original=raw["records/model-validation-v1/CHECK_MODELS.py"]
 need(pin(original)==contract["original_postcheck"],"entire original read-only model binding program")
 relation.verify_program(current_program,original)
 original_q=raw["records/model-validation-v1/INPUTS.json"];need(pin(original_q)==contract["original_postcheck_inputs"],"entire original postcheck declaration")
 oq=parse(original_q);need(oq["binding"]==contract["completed_binding"],"exact full actual model binding")
 read(oq["binding"]["path"],oq["binding"])
 previous_raw=raw["records/model-validation-v1/REPORT.json"];need(pin(previous_raw)==contract["completed_postcheck"],"entire actual completed binding report")
 previous=parse(previous_raw)
 need(previous["status"]=="PASS_PHYSICAL_SEVEN_AND_EXACT32_PROJECTED_FP8_MODELS"and ident(previous["physical_index"])==FIXED,"completed models belong to fixed physical index")
 fresh=out/"original-model-record-recheck"
 old=json.dumps(oq["output"],ensure_ascii=True).encode();new=json.dumps(str(fresh),ensure_ascii=True).encode()
 need(old!=new and original_q.count(old)==1 and new not in original_q,"one fresh output locator")
 current_q=original_q.replace(old,new,1);cq=parse(current_q)
 need(cq==dict(oq,output=str(fresh))and current_q.count(new)==1 and current_q.replace(new,old,1)==original_q,"complete one-field postcheck inverse")
 qp=put(out/"ORIGINAL_MODEL_POSTCHECK_OUTPUT_INVERSE.json",dict(schema="r47.getw32-fp8.readonly-postcheck-output-inverse.v1",before=pin(original_q),after=pin(current_q),field="output",before_token=old.decode(),after_token=new.decode(),whole_before_utf8=original_q.decode(),whole_after_utf8=current_q.decode(),all_other_bytes_unchanged=True,HIA_executed=False,original_models_replayed=False))
 argv=["/usr/bin/python3","-I","-S","-B","-c",current_program.decode(),current_q.decode(),json.dumps(migration["configuration"],sort_keys=True,separators=(",",":"))]
 request=dict(schema="r47.ai-source.explicit-entity-relocation-readonly-postcheck-request.v1",argv=argv,cwd=migration["cwd"],env={},stdin=None,timeout_seconds=90,controller=pin(current_program),original_controller=pin(original),migration_configuration=migration["configuration"],original_strict_inplace_gate_executed_on_AI=False,input_declaration=pin(current_q),source_cgroup_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),child_code_enforced_cpu_seconds=30,child_code_enforced_address_space_bytes=2147483648,child_code_enforced_alarm_seconds=90,HIA_executed=False,models_replayed=False)
 rq=put(out/"ORIGINAL_MODEL_POSTCHECK_REQUEST.json",request)
 start_ns=time.time_ns();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 try:
  process=subprocess.run(argv,cwd=request["cwd"],env={},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
 except subprocess.TimeoutExpired as e:
  so=put(out/"original-model-postcheck.stdout.log",e.stdout or b"");se=put(out/"original-model-postcheck.stderr.log",e.stderr or b"")
  put(out/"ORIGINAL_MODEL_POSTCHECK_FAILURE.json",dict(type="TimeoutExpired",request=rq,started_ns=start_ns,finished_ns=time.time_ns(),stdout=so,stderr=se,HIA_executed=False,models_replayed=False));raise
 after=resource.getrusage(resource.RUSAGE_CHILDREN);finish_ns=time.time_ns()
 so=put(out/"original-model-postcheck.stdout.log",process.stdout);se=put(out/"original-model-postcheck.stderr.log",process.stderr)
 receipt=put(out/"ORIGINAL_MODEL_POSTCHECK_RECEIPT.json",dict(schema="r47.getw32-fp8.source-readonly-postcheck-receipt.v1",request=rq,exit_code=process.returncode,stdout=so,stderr=se,stdout_EOF=True,stderr_EOF=True,started_ns=start_ns,finished_ns=finish_ns,cpu_user_seconds=after.ru_utime-before.ru_utime,cpu_system_seconds=after.ru_stime-before.ru_stime,maxrss_kib=after.ru_maxrss,HIA_executed=False,models_replayed=False))
 need(process.returncode==0 and not process.stderr,"complete original result verification with explicit source/destination entity relation")
 report_raw=read(fresh/"REPORT.json");report=parse(report_raw)
 need(set(report)==set(previous),"complete original postcheck result fields")
 entity_proof_raw=read(fresh/"MODEL_ENTITY_RELOCATION_PROOF.json")
 entity_proof=dict(path=str(fresh/"MODEL_ENTITY_RELOCATION_PROOF.json"),**pin(entity_proof_raw))
 result_relation=relation.compare_report(report_raw,previous_raw,entity_proof_raw)
 result_relation_pin=put(out/"ORIGINAL_MODEL_POSTCHECK_COMPLETE_ENTITY_RELATION.json",result_relation)
 summary=parse(process.stdout.splitlines()[-1])
 need(summary["status"]==report["status"]and summary["report"]==dict(path=str(fresh/"REPORT.json"),**pin(report_raw))and summary["counts"]==report["FP8_original_counts"]and summary["execution"]==report["execution"],"complete stdout summary binds exact report")
 need(read(fresh/"CHECK_MODELS.py")==current_program and read(fresh/"INPUTS.json")==current_q,"actual declared derived verifier and original one-field declaration")
 for n,b in raw.items():need(read(archive/n)==b,"all complete model original records remain unchanged")
 need(read(archive/"LOCK.json")==lockraw and read(archive/"MANIFEST.json")==manifest_raw,"complete archive locks remain unchanged")
 need(read(contract["physical_index"]["path"],FIXED)==ir,"original physical index unchanged")
 for group,_ in GROUPS:
  for name,r in I[group].items():need(read(r["path"],r)==candidate[group][name],"all110 modeled input and candidate final identity")
 return dict(schema="r47.getw32-fp8.complete-source-original-model-binding.v1",status="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110",fixed_modeled_index=contract["physical_index"],all110=rows,counts=context["counts"],original_record_archive_verification=archive_verification,completed_postcheck=contract["completed_postcheck"],unchanged_readonly_postcheck=contract["original_postcheck"],actual_readonly_postcheck=pin(current_program),readonly_execution_kind="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION",original_strict_inplace_gate_executed_on_AI=False,complete_original_result_relocation_relation=result_relation_pin,actual_original300_entity_proof=entity_proof,source_entity_custody=relation.configuration["origin_custody"],destination_entity_custody=relation.configuration["copy_custody"],readonly_recheck_report=dict(path=str(fresh/"REPORT.json"),**pin(report_raw)),readonly_recheck_receipt=receipt,output_locator_inverse=qp,all_actual_model_results_equal_completed_record=True,all_original_4_8_130_4_32_6_and1302_8=True,all32_complete_body_projection=True,all4428_ordinary_HIA_bodies_and_calls_unchanged=True,original_P8_full36_table_unchanged=True,physical_source_not_projected=True,original_models_replayed=False,HIA_interpreter_executed=False,compiler_executed=False,native_executed=False,model_semantic_scope=report["model_semantic_scope"],source_gate_qualification=None,cold_qualification=None,native_qualification=None)
