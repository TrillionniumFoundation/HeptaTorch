"""Execute the original complete67 SSA populations on the exact current-derived baseline."""
import argparse,contextlib,hashlib,io,json,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
PREPARER={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-query67-current-controls-v1/PREPARE_CURRENT_QUERY67.py","bytes":12024,"sha256":"e596aaf5b6650a2bbfc2d8aee2888cf0427762248d1450a4546507640faa2a74"}
PREPARATION_REPORT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-query67-current-preparation-v1/REPORT.json"
EXECUTION_OUTPUT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-query67-current-preparation-v1/model-execution-readback-v1"
GRAPH_ROWS={"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-query67-current-controls-v1/CURRENT_QUERY395_GRAPH.json","bytes":175515,"sha256":"f3b32338bba7ed1a8aa2e492287b1a71cab2d23ffd45b786a308678fea357866"}
def main():
 p=argparse.ArgumentParser();p.add_argument("--preparation-report-sha256",required=True);p.add_argument("--preparation-report-bytes",required=True,type=int);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30);started=time.monotonic();cpu=time.process_time()
 raw=Path(PREPARER["path"]).read_bytes()
 if len(raw)!=PREPARER["bytes"]or hashlib.sha256(raw).hexdigest()!=PREPARER["sha256"]:raise AssertionError("fixed whole preparer helpers")
 P=types.ModuleType("_current_query_preparation_helpers");P.__file__=PREPARER["path"];exec(compile(raw,PREPARER["path"],"exec"),P.__dict__)
 need=P.need;read=P.read;put=P.put;enc=P.enc;pin=P.pin;parse=P.parse
 need(read(PREPARER)[0]==raw,"stable original preparation helper input")
 prep_row=dict(path=PREPARATION_REPORT,bytes=a.preparation_report_bytes,sha256=a.preparation_report_sha256)
 prep_raw,prep_stamp=read(prep_row);prep=parse(prep_raw)
 need(prep["status"]=="PASS_CURRENT_QUERY67_INPUT_PREPARATION_ONLY"and prep["model_executed"]is False and prep["full_SOURCE_admission"]is None,"genuine preparation only")
 need(prep["complete_current_closure"]==395 and prep["all110_source_members"]==110 and prep["all_complete_input_final_reads"]is True,"all current input gates")
 need(len(prep["binding_negative_controls"])==12 and all(v["rejected"]is True for v in prep["binding_negative_controls"]),"all12 source binding negatives")
 need(prep["current_runtime"]==dict(bytes=15712633,sha256="8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"),"exact c8fd runtime")
 out=Path(EXECUTION_OUTPUT);need(not out.exists(),"create-only execution readback");out.mkdir()
 result=dict(schema="r54.c8fd.query67-complete-current-model-diagnostic.v1",status="RUNNING",current_endpoint=prep["current_endpoint"],preparation=prep_row,source_qualification=None,full_SOURCE_admission=None,native_qualification=None,full3043_qualification=None,full_pytorch_rewrite_complete=False,compiled_native=False,native_executed=False,SOURCE_executed=False,resource=dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912))
 stdout,stderr=io.StringIO(),io.StringIO();code=None
 try:
  for item in prep["inputs"]:
   value,stamp=read(item["row"]);need(stamp==item["stat"],"all complete prep inputs stable before model")
  model_row=prep["current_model"];model_raw,model_stamp=read(model_row)
  need(pin(model_raw)==dict(bytes=51758,sha256="1e278547df4829b4adf0e7bb17538eb7eac6e7e95062e22f327ce8ebaad7ca53"),"fixed three-identity-edit model")
  request_row=prep["model_request"];request_raw,request_stamp=read(request_row);request=parse(request_raw)
  need(request["controller"]==model_row and request["runtime"]==prep["baseline_runtime"]and request["allow_native_execution"]is False and request["allow_compilation"]is False,"model request complete identity")
  canonical=parse(read(prep["current_endpoint"]["source_index"])[0]);current_row=canonical["source82"]["tools/current_runtime/source/runtime.hepta"]
  current,current_stamp=read(current_row);baseline,baseline_stamp=read(request["runtime"]);before=read(request["before"])[0];after=read(request["after"])[0]
  need(current.count(after)==1 and baseline.count(before)==1 and current.replace(after,before,1)==baseline and baseline.replace(before,after,1)==current,"complete current-only target inverse both directions")
  baseline_pin=pin(baseline);del current,baseline,before,after,value
  model=P.module("_current_query_whole_ssa",model_raw,model_row["path"]);argv=sys.argv
  try:
   sys.argv=[model_row["path"],"--request",request_row["path"],"--request-sha256",request_row["sha256"]]
   with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):code=model.main()
  finally:sys.argv=argv
  result["actual_model_exit_code"]=code
  need(code==0,"complete original SSA main exit0")
  report_path=Path(request["output"])/"REPORT.json";rr=report_path.read_bytes();model_report_row=dict(path=str(report_path),**pin(rr))
  need(read(model_report_row)[0]==rr,"complete stable actual model report");r=parse(rr)
  need(r["status"]=="PASS_MODEL_ONLY"and r["compiled"]is False and r["native_executed"]is False,"genuine model-only success")
  need(r["source_qualification"]is None and r["full3043_qualification"]is None and r["full_pytorch_rewrite_complete"]is False,"no qualification inheritance")
  populations=dict(full_function_cases=67,complete_upper_bound_scan_descriptors=65535,page_tail_continuations=256,byte_reader_comparisons=822,original_inline_dptr_comparisons=117,negative_mutants_detected=6)
  for key,want in populations.items():need(r[key]==want,"full original model population "+key)
  need(r["all_inputs_unchanged"]is True and len(r["full_original_blocks_exercised"])==15 and len(r["full_candidate_blocks_exercised"])==18,"all original/candidate target blocks")
  graph=parse(read(GRAPH_ROWS)[0]);expected={n:x["body"]for n,x in graph.items()};expected["native_f32_graph_external_owner_r46_v1"]=dict(bytes=12943,sha256="3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7")
  custody=r["source_custody"]
  need(custody["complete_runtime"]==baseline_pin and custody["complete_static_call_closure"]==expected and len(expected)==395,"entire actual current395 body closure")
  need(custody["twelve_step_forward_and_reverse"]is True and custody["new_function_count"]==0 and custody["new_declared_import_count"]==0,"only original page-cursor transformation")
  need(custody["full_target_before"]==expected["native_f32_graph_external_owner_r46_v1"]and custody["full_target_after"]==dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"),"exact target body endpoints")
  detail=r["complete_details"];need(Path(detail["path"]).parent==Path(request["output"]),"exact complete model artifact")
  detail_raw,_=read(detail);need(len(detail_raw)==detail["bytes"],"whole compressed detail readback")
  need(stderr.getvalue()==""and len(stdout.getvalue().splitlines())==1,"complete actual model streams")
  printed=parse(stdout.getvalue().encode());need(printed["status"]==r["status"]and printed["full_function_cases"]==67 and printed["complete_upper_bound_scan_descriptors"]==65535 and printed["page_tail_continuations"]==256 and printed["native_executed"]is False,"whole original stdout record")
  for item in prep["inputs"]:
   value,stamp=read(item["row"]);need(stamp==item["stat"],"all complete current inputs final stable read")
  need(read(request_row)[1]==request_stamp and read(model_row)[1]==model_stamp and read(request["runtime"])[1]==baseline_stamp and read(current_row)[1]==current_stamp,"all new model inputs remain stable")
  need(read(prep_row)[1]==prep_stamp,"preparation report remains stable")
  result.update(status="PASS_COMPLETE_CURRENT_QUERY67_DIAGNOSTIC_ONLY",model_executed=True,model_request=request_row,model_controller=model_row,model_report=model_report_row,model_source_custody=custody,model_population=populations,complete_details=detail,complete_details_compressed_full_read=True,complete_details_independent_decoded_review_pending=True,all110_current_inputs_final_read=True,all_original_VM_case_frontier_and_mutant_callables_unchanged=True,all_verifier_callables_original=False,original_model_identity_edits=3)
 except BaseException as error:
  result.update(status="FAIL_CURRENT_QUERY67_DIAGNOSTIC",error=repr(error),traceback=traceback.format_exc(),actual_model_exit_code=code)
 finally:
  result["stdout"]=put(out/"MODEL.stdout.log",stdout.getvalue().encode());result["stderr"]=put(out/"MODEL.stderr.log",stderr.getvalue().encode())
  result.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  receipt=put(out/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=receipt,actual_model_exit_code=code,full_SOURCE_admission=None)));signal.alarm(0)
 return 0 if result["status"]=="PASS_COMPLETE_CURRENT_QUERY67_DIAGNOSTIC_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
