#!/usr/bin/env python3
"""Replay complete recorded public streams against a whole-body repartitioned image."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,struct,sys,time,traceback

HERE=Path(__file__).resolve().parent
NATIVE_SESSION={"bytes":17770,"sha256":"4cb219b0c18a736639fcbd4ea387f59103c20c777639102e6da0d46361f27a86"}
SUPERVISOR={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
INDEX={"bytes":33923,"sha256":"c2d58357e6d2c21ac19b5ff57eda2dd6294d3a26b44d74a5508649629cd00e25"}
EMPTY=hashlib.sha256(b"").hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def frames(raw,magic):
 out=[];pos=0
 while pos<len(raw):
  need(pos+16<=len(raw)and raw[pos:pos+8]==magic,"complete original frame header")
  n=struct.unpack_from("<Q",raw,pos+8)[0];need(n<=1048576 and pos+16+n<=len(raw),"whole bounded frame")
  out.append(raw[pos:pos+16+n]);pos+=16+n
 need(pos==len(raw),"no trailing partial frame");return out
def ident(s):return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]

def worker(output):
 os.umask(0o022);output.mkdir(parents=True,exist_ok=False);ledger={};completed=[];differences=[]
 report={"schema":"heptatorch.capacity-refinement.complete-public-raw-replay.v1","status":"READING",
  "Torch_executed":False,"old_references_recollected":False,"original35_qualified":False,
  "original84_fixed_Torch_qualified":False,"baseline_physical_admission_transferred":False,
  "parallel_caller_trace_order_replayed":True,"new_parallel_scheduling_test_claimed":False,
  "native_frame_timeout_seconds":120,"original_phase_timeout_seconds":1200}
 def save():(output/"report.json").write_bytes(js(report))
 def read(path,wanted=None,mode=0o644):
  path=Path(path).absolute();before=path.lstat()
  need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==mode,"whole regular physical input "+str(path))
  with path.open("rb")as f:
   opened=os.fstat(f.fileno());raw=f.read();closed=os.fstat(f.fileno())
  need(ident(before)==ident(opened)==ident(closed)==ident(path.lstat())and len(raw)==before.st_size,"stable actual read")
  if wanted is not None:need(pin(raw)=={k:wanted[k]for k in("bytes","sha256")},"whole expected input "+str(path))
  row={**pin(raw),"mode":mode,"physical_identity":ident(before)}
  need(str(path)not in ledger or ledger[str(path)]==row,"same actual input bytes, mode and identity")
  ledger[str(path)]=row;return raw
 start=time.monotonic()
 try:
  read(Path(__file__));read(HERE/"original_native_session.py",NATIVE_SESSION)
  index=json.loads(read(HERE/"baselines.json",INDEX));base=index["baseline_native"];candidate=index["candidate"];cold=Path(candidate["root"])
  cold_raw=read(cold/"report.json",candidate["report"]);cold_report=json.loads(cold_raw)
  need(cold_report["status"]=="PASS_UNCHANGED_BODY_PAIRED_NATIVE_AND_ACTUAL_RELOCATION_CAPACITY"and cold_report["native"]==candidate["native"]and cold_report["units"]==31 and cold_report["products_count"]==66 and cold_report["compiler_linker_processes"]==64,"complete actual refined cold build")
  need(cold_report["all_inputs_unchanged"]and cold_report["all_products_whole_bytes_and_modes_identical"]and cold_report["actual_external_relocations"]==30805 and cold_report["global_patch_capacity"]==32768,"all original actual capacity predicates")
  for path,row in cold_report["inputs"].items():
   read(path,row,row["mode"]);need(ledger[path]["physical_identity"]==row["physical_identity"],"entire current cold physical ledger")
  binary=cold/"native-first/heptatorch";read(binary,candidate["native"],0o500)
  S=module(HERE/"original_native_session.py","unchanged_complete_native_session")
  for row in index["standard_library_globals"]:
   original=json.loads(read(row["path"],row));need(original["native"]==base,"same parent image in original full report")
  cases=[]
  for c in index["standard_library_cases"]:
   d=Path(c["directory"])
   rawfiles={name:read(d/name,p)for name,p in c["files"].items()};t=json.loads(rawfiles["transport.json"])
   need(t["binary_before"]==t["binary_after"]==base and t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and not t["cleanup_errors"]and t["error"]is None and t["automatic_request_retry"]is False,"original complete parent transport")
   need(t["attempted_frames"]==t["completed_frames"]==c["frames"],"entire original standard-library frame population")
   for fn,key in(("requests.frames.bin","requests.frames.bin"),("responses.frames.bin","responses.frames.bin"),("frames.jsonl","frames.jsonl"),("stderr.bin","stderr"),("stdout-after-responses.bin","stdout_after_responses")):
    need(pin(rawfiles[fn])==t[key],"original complete transport child")
   need(not rawfiles["stderr.bin"]and not rawfiles["stdout-after-responses.bin"],"original clean terminal streams")
   events=[json.loads(x)for x in rawfiles["frames.jsonl"].splitlines()]
   cases.append({"name":c["name"],"group":c["group"],"requests":rawfiles["requests.frames.bin"],"responses":rawfiles["responses.frames.bin"],"events":events,"frames":c["frames"],"baseline_status":"PASS","baseline_transport":pin(rawfiles["transport.json"])})
  need(len(cases)==28 and sum(c["frames"]for c in cases)==407,"all 49+358 actual parent frames")
  spec=index["original_ad84"];root=Path(spec["root"])
  ad_raw=read(root/spec["native_report"]["path"],spec["native_report"]);ad=json.loads(ad_raw)
  strict_raw=read(root/spec["strict_report"]["path"],spec["strict_report"])
  need(ad["status"]=="COMPLETE_ORDINARY_PUBLIC_AD_DIAGNOSTIC"and ad["cases"]==84 and ad["native_executed"]and ad["Torch_executed"]is False,"original complete AD84 report")
  need(ad["complete_image_admission"]["native"]==base and ad["complete_candidate_admission"]["native"]==base,"same old image for all AD84 rows")
  need([r["index"]for r in ad["rows"]]==list(range(84)),"entire original AD84 case population")
  failed=[]
  for row in ad["rows"]:
   n=row["index"];d=root/"native"/("case-%03d"%n)
   result_raw=read(d/"result.json");need(json.loads(result_raw)==row,"whole original AD result record")
   transport_raw=read(d/"transport.json");t=json.loads(transport_raw);need(t==row["transport"],"whole original AD transport record")
   need(t["native"]==base and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stdin_closed_normally"]and t["only_public_protocol_used"]and not t["process_memory_accessed"],"original complete AD public process")
   need(t["stderr"]==t["stdout_after_final_response"]=={"bytes":0,"sha256":EMPTY},"original empty AD terminal streams")
   req=read(d/"requests.frames.bin",t["requests"]);resp=read(d/"responses.frames.bin",t["responses"]);events_raw=read(d/"frames.json");events=json.loads(events_raw)
   need(t["frames"]==row["frames"]==len(events),"all original AD frames")
   if row["status"]=="NATIVE_PUBLIC_REFUSAL":failed.append(n)
   cases.append({"name":"ad84--case-%03d"%n,"group":"ad84","requests":req,"responses":resp,"events":events,"frames":t["frames"],"baseline_status":row["status"],"baseline_transport":pin(transport_raw),"baseline_result":pin(result_raw),"baseline_frame_log":pin(events_raw)})
  need(failed==spec["known_public_refusals"]==[72,73,74,75,76,77],"preserve all six original Saved-fill failures")
  need(sum(c["frames"]for c in cases if c["group"]=="ad84")==ad["frames"],"whole AD84 frame total")
  need(len(cases)==112,"all 28+84 parent sessions")
  for c in cases:
   rq=frames(c["requests"],b"HTOWNR01");rp=frames(c["responses"],b"HTOWNS01")
   need(len(rq)==len(rp)==len(c["events"])==c["frames"],"all original request/response frames")
   for i,(req,resp,e)in enumerate(zip(rq,rp,c["events"])):
    need(e["frame"]==i+1 and pin(req)==e["request"]and pin(resp)==e["response"],"complete original frame ledger")
    need(len(resp)>=48 and resp[16:24]==b"HTORSP03"and struct.unpack_from("<Q",resp,24)[0]==3,"original public response header")
   c["request_frames"]=rq;c["response_frames"]=rp
  report.update(status="REPLAYING",baseline_native=base,candidate_native=candidate["native"],
    candidate_complete_cold_report=pin(cold_raw),baseline_ad84_complete_report=pin(ad_raw),
    baseline_ad84_complete_strict_failure=pin(strict_raw),known_AD84_refusals_preserved=failed,
    cases_expected=len(cases),frames_expected=sum(c["frames"]for c in cases),cases=completed)
  save()
  for c in cases:
   trace=output/"cases"/c["name"];statuses=[]
   with S.NativeSession(binary,timeout=120,expected_sha256=candidate["native"]["sha256"],trace_directory=trace)as session:
    for i,(req,resp)in enumerate(zip(c["request_frames"],c["response_frames"])):
     wanted=struct.unpack_from("<Q",resp,40)[0]
     try:session.exchange(req[16:]);actual=0
     except S.NativeError as e:actual=e.status
     statuses.append(actual)
     if actual!=wanted:differences.append({"case":c["name"],"frame":i+1,"field":"status","expected":wanted,"actual":actual})
   current_req=read(trace/"requests.frames.bin");current_resp=read(trace/"responses.frames.bin")
   tr_raw=read(trace/"transport.json");tr=json.loads(tr_raw)
   need(tr["binary_before"]==tr["binary_after"]==candidate["native"]and tr["exit_code"]==0 and tr["clean_eof"]and tr["process_stopped"]and not tr["cleanup_errors"]and tr["error"]is None and tr["automatic_request_retry"]is False,"new complete public native session")
   need(tr["attempted_frames"]==tr["completed_frames"]==c["frames"]and not read(trace/"stderr.bin")and not read(trace/"stdout-after-responses.bin"),"complete new native frames and dual EOF")
   need(tr["requests.frames.bin"]==pin(current_req)and tr["responses.frames.bin"]==pin(current_resp),"new complete stream pins")
   if current_req!=c["requests"]:differences.append({"case":c["name"],"field":"whole_request_stream","expected":pin(c["requests"]),"actual":pin(current_req)})
   if current_resp!=c["responses"]:
    pos=next((i for i,(a,b)in enumerate(zip(c["responses"],current_resp))if a!=b),min(len(c["responses"]),len(current_resp)))
    differences.append({"case":c["name"],"field":"whole_response_stream","expected":pin(c["responses"]),"actual":pin(current_resp),"first_different_byte":pos})
   completed.append({"case":c["name"],"group":c["group"],"frames":c["frames"],"baseline_status":c["baseline_status"],"baseline_transport":c["baseline_transport"],"requests":pin(current_req),"responses":pin(current_resp),"transport":pin(tr_raw),"pid":tr["pid"],"exit_code":tr["exit_code"],"whole_requests_identical":current_req==c["requests"],"whole_responses_identical":current_resp==c["responses"],"statuses":statuses})
   if len(completed)%16==0:print(json.dumps({"completed_sessions":len(completed),"frames":sum(x["frames"]for x in completed),"differences":len(differences)},sort_keys=True),flush=True)
   save()
  for path,row in list(ledger.items()):read(path,row,row["mode"])
  report.update(status="PASS_EXACT_COMPLETE_PUBLIC_RAW_REPLAY"if not differences else"FAIL_EXACT_PUBLIC_RAW_REPLAY",
   sessions=len(completed),frames=sum(x["frames"]for x in completed),
   standard_library_frames=sum(x["frames"]for x in completed if x["group"]!="ad84"),
   ad84_frames=sum(x["frames"]for x in completed if x["group"]=="ad84"),
   differences=differences,difference_count=len(differences),all_inputs_unchanged=True,inputs=ledger,
   elapsed_seconds=time.monotonic()-start)
  save();print(json.dumps({k:report[k]for k in("status","sessions","frames","standard_library_frames","ad84_frames","difference_count")},sort_keys=True),flush=True)
  need(not differences,"complete zero-difference public-stream replay");return 0
 except BaseException as e:
  report.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()},cases=completed,differences=differences,inputs=ledger,elapsed_seconds=time.monotonic()-start);save();raise

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--worker",action="store_true");a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 if a.worker:return worker(a.output)
 os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False);control=a.output/"control";control.mkdir()
 supervisor=HERE/"basis-process.py";need(pin(supervisor.read_bytes())==SUPERVISOR,"whole original phase supervisor")
 P=module(supervisor,"original_supervisor");argv=[sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),"--worker","--output",str(a.output/"replay")]
 (control/"request-intent.json").write_bytes(js({"argv":argv,"cwd":str(a.output),"timeout_seconds":1200,"original_supervisor":SUPERVISOR}))
 receipt=P.execute(argv,control,1200,cwd=a.output,mirror_stderr=True)
 (a.output/"outer.json").write_bytes(js({"schema":"heptatorch.capacity-public-replay.outer.v1","original_phase_timeout_seconds":1200,"original_outer_timeout_seconds":3600,"receipt":receipt}))
 need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt["forced_cleanup"]and not receipt.get("timed_out")and not receipt.get("execution_error")and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and receipt["stderr_bytes"]==0,"whole original replay supervisor gate")
 return 0
if __name__=="__main__":raise SystemExit(main())
