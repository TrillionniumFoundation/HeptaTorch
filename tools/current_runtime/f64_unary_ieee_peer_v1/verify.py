"""Offline complete raw transport replay and frozen Torch comparison. Never starts a native or Torch process."""
import argparse,hashlib,importlib.util,json,math,struct,sys,traceback
from pathlib import Path
IMAGE="ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3"
SOURCE="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1"
MATRIX="e8d7bb9f5a9b14757f2d740e519433d1e732b710b01ea366d0c1c1e0d9055086"
NATIVE_REPORT=(225794,"2e33b376e5d4be04df8d3cafde2cc4a98341c23815b9e7e59961884213f63602")
TORCH_REPORT=(133222,"abc3e07491c9f983c5b1ed8e2e7f7f215c208152e0c4c4fcfbf897c0a98bb767")
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def content(path):
 b=path.read_bytes()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def exact(path,expected):
 b=path.read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==expected,(str(path),len(b),hashlib.sha256(b).hexdigest())
 return json.loads(b)
def without_tracebacks(v):
 if isinstance(v,dict):return {k:without_tracebacks(x) for k,x in v.items() if k!="traceback"}
 if isinstance(v,list):return [without_tracebacks(x) for x in v]
 return v
def execute_recorded_observer(native_root,matrix,report):
 path=native_root/"native_observe.py"
 spec=importlib.util.spec_from_file_location("peer_eight_native_observer",path)
 observer=importlib.util.module_from_spec(spec);spec.loader.exec_module(observer)
 transport=observer.ht._tensor
 api=sys.modules[transport.__name__.rsplit(".",1)[0]+"._native"]
 original=transport.NativeSession
 native_pin=next(v for v in report["inputs_before"].values() if v["sha256"]==IMAGE)
 events=[]
 try:
  for case,stored in zip(matrix["cases"],report["cases"],strict=True):
   assert case["name"]==stored["name"]
   directory=native_root/"native-v1"/case["name"]
   checked=observer.R.verify_transport(directory,native_pin)
   frames=[json.loads(line) for line in (directory/"frames.jsonl").read_text().splitlines()]
   request_stream=(directory/"requests.frames.bin").open("rb")
   response_stream=(directory/"responses.frames.bin").open("rb")
   state=dict(next=0,closed=False,statuses=[],commands=0)
   class Replay:
    def __init__(self,*args,**kwargs):pass
    @property
    def closed(self):return state["closed"]
    def __enter__(self):return self
    def __exit__(self,*args):self.close();return False
    def close(self):
     assert state["next"]==len(frames)
     assert not request_stream.read(1) and not response_stream.read(1)
     state["closed"]=True
    def command(self,opcode,*fields):return self.request([(opcode,*fields)])[0]
    def request(self,commands):
     commands=list(commands);body=api.encode_packet(commands)
     expected=b"HTOWNR01"+struct.pack("<Q",len(body))+body
     assert state["next"]<len(frames),"observer requested an unrecorded extra frame"
     event=frames[state["next"]];assert event["frame"]==state["next"]+1
     req=request_stream.read(event["request"]["bytes"]);res=response_stream.read(event["response"]["bytes"])
     assert req==expected,"complete frozen observer request bytes differ"
     assert hashlib.sha256(req).hexdigest()==event["request"]["sha256"]
     assert hashlib.sha256(res).hexdigest()==event["response"]["sha256"]
     assert res[:8]==b"HTOWNS01" and struct.unpack_from("<Q",res,8)[0]+16==len(res)
     state["next"]+=1;state["commands"]+=len(commands)
     try:rows=api._parse_response(res[16:])
     except api.NativeError as error:
      assert event["status"]==error.status;state["statuses"].append(error.status);raise
     assert event["status"]==0
     assert tuple(row.opcode for row in rows)==tuple(command[0] for command in commands)
     state["statuses"].append(0);return rows
   transport.NativeSession=Replay
   row=dict(name=case["name"],operation=case["operation"],mode=case["mode"],status="FAIL",
            stage="start",checks=[],observations=[],gradient_getter_acquisitions=[],backward_calls=[])
   with observer.ht.TensorSession("archived-ffb9",expected_sha256=IMAGE) as session:
    try:
     observer.run_case(session,case,row)
     row["status"]="PASS" if all(c["passed"] for c in row["checks"]) else "FAIL"
    except BaseException as error:
     row["error"]=observer.error_record(error)
     try:row["audit_after_failure"]=session.audit()
     except BaseException as second:row["audit_after_failure_error"]=observer.error_record(second)
   request_stream.close();response_stream.close()
   assert state["closed"] and state["next"]==checked["frames"]
   expected={k:v for k,v in stored.items() if k!="transport"}
   assert without_tracebacks(row)==without_tracebacks(expected),case["name"]+": full observer record differs"
   events.append(dict(name=case["name"],frames=state["next"],commands=state["commands"],
     statuses=state["statuses"],all_recorded_requests_byte_equal=True,
     original_response_parser_used=True,all_observations_checks_and_failed_prefixes_equal=True,
     only_replay_stack_locations_excluded=True,
     raw_requests=content(directory/"requests.frames.bin"),raw_responses=content(directory/"responses.frames.bin")))
 finally:transport.NativeSession=original
 return events
def compare(matrix,native,oracle):
 assert native["native_sha256"]==IMAGE and native["source_sha256"]==SOURCE
 assert native["status"]==oracle["status"]=="PASS" and native["total"]==oracle["total"]==8
 assert native["reference_matrix_sha256"]==oracle["matrix_sha256"]==MATRIX
 assert native["inputs_before"]==native["inputs_after"] and oracle["inputs_before"]==oracle["inputs_after"]
 assert oracle["torch_version"]=="2.15.0+cpu" and oracle["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 rows=[];total_checks=0;count_observations=0;payload_differences=[];paired_bytes=0
 for case,n,t in zip(matrix["cases"],native["cases"],oracle["cases"],strict=True):
  assert n["name"]==t["name"]==case["name"] and n["mode"]==t["mode"]==case["mode"]
  nr={r["label"]:r for r in n["observations"]};tr={r["label"]:r for r in t["observations"]}
  assert len(nr)==len(n["observations"]) and len(tr)==len(t["observations"])
  assert set(nr)-set(tr)=={"native-seed-grad-"+str(i) for i in range(1,case["backward_steps"]+1)}
  checks=[];differences=[];observations=[]
  def check(cond,label,detail=None):
   checks.append(dict(label=label,passed=bool(cond)))
   if not cond:differences.append(dict(label=label,detail=detail))
  for label,reference in tr.items():
   count_observations+=1;actual=nr.get(label)
   check(actual is not None,label+"/observation-present")
   if actual is None:continue
   check(actual.get("present")==reference["present"],label+"/tensor-presence",
         dict(native=actual.get("present"),torch=reference["present"]))
   if not actual.get("present") or not reference["present"]:
    observations.append(dict(label=label,native_present=actual.get("present"),torch_present=reference["present"]))
    continue
   for field in ("dtype","shape","strides","requires_grad","is_leaf","retains_grad"):
    check(actual[field]==reference[field],label+"/"+field,dict(native=actual[field],torch=reference[field]))
   a=bytes.fromhex(actual["data_hex"]);b=bytes.fromhex(reference["data_hex"])
   check(len(a)==len(b),label+"/complete-data-length")
   paired_bytes+=len(a)
   values=[]
   for j in range(0,min(len(a),len(b)),8):
    x,y=a[j:j+8],b[j:j+8];av,bv=struct.unpack("<d",x)[0],struct.unpack("<d",y)[0]
    ak="nan" if math.isnan(av) else "infinity" if math.isinf(av) else "zero" if av==0 else "finite"
    bk="nan" if math.isnan(bv) else "infinity" if math.isinf(bv) else "zero" if bv==0 else "finite"
    check(ak==bk,label+"/classification/"+str(j//8),dict(native=ak,torch=bk))
    if ak==bk=="nan":
     if x!=y:payload_differences.append(dict(case=case["name"],label=label,index=j//8,native_bits=x.hex(),torch_bits=y.hex()))
    elif ak==bk=="infinity":check(x==y,label+"/infinity-sign/"+str(j//8),dict(native=x.hex(),torch=y.hex()))
    elif ak==bk=="zero":check(x==y,label+"/signed-zero/"+str(j//8),dict(native=x.hex(),torch=y.hex()))
    elif ak==bk=="finite":
     check(math.isclose(av,bv,rel_tol=2e-14,abs_tol=2e-15),label+"/finite-value/"+str(j//8),
           dict(native=av.hex(),torch=bv.hex()))
    values.append(dict(index=j//8,native=x.hex(),torch=y.hex(),exact_bits_equal=x==y,classification=bk))
   observations.append(dict(label=label,complete_raw_bits_equal=a==b,values=values))
  if case["mode"]=="saved_output_mutation":
   nc=n["expected_failure_observed"];tc=t["expected_failure_observed"]
   check(nc is not None and nc["native_status"]==6,case["name"]+"/native-saved-version-rejection",nc)
   check(tc is not None and tc["exception"]=="RuntimeError" and all(w in tc["message"] for w in ("modified","inplace","version")),
         case["name"]+"/actual-Torch-saved-version-rejection")
   check(n["rollback_assumed"] is False and t["rollback_assumed"] is False,case["name"]+"/no-rollback-assumption")
  else:
   check(all(r["error"] is None for r in n["backward_calls"]),case["name"]+"/native-normal-backwards")
  total_checks+=len(checks)
  rows.append(dict(name=case["name"],mode=case["mode"],status="PASS" if not differences else "FAIL",
    checks=checks,differences=differences,observations=observations,
    native_analytic_checks_passed=n["status"]=="PASS",torch_reference_checks_passed=t["status"]=="PASS"))
 return dict(schema="heptatorch.relu-sqrt.peer-eight.comparison.v1",
   status="PASS" if all(r["status"]=="PASS" for r in rows) else "FAIL_TORCH_FAILURE_PREFIX_PARITY",
   passed=sum(r["status"]=="PASS" for r in rows),total=8,cases=rows,total_checks=total_checks,
   paired_tensor_observations=count_observations,paired_raw_bytes=paired_bytes,
   nan_payload_bit_differences=payload_differences,
   native_observer_passed=8,oracle_observer_passed=8,
   reference="actual pinned Torch 2.15 finite observations, not installed-distribution qualification",
   version_counters="actual values retained; seed stability and mutation deltas checked within each execution, not cross-runtime storage identifiers",
   failed_prefix_equality_required=True,source33_qualified=False,default_promoted=False,
   global_owner_qualified=False,full_numerical_interoperability_qualified=False)
def physical_inputs(root):
 rows=[]
 for path in sorted(root.rglob("*")):
  if not path.is_file():continue
  assert not path.is_symlink()
  stat=path.stat();b=path.read_bytes();after=path.stat()
  before_tuple=(stat.st_dev,stat.st_ino,stat.st_mode,stat.st_nlink,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns)
  after_tuple=(after.st_dev,after.st_ino,after.st_mode,after.st_nlink,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
  assert before_tuple==after_tuple
  rows.append(dict(relative=path.relative_to(root).as_posix(),bytes=len(b),
    sha256=hashlib.sha256(b).hexdigest(),physical=list(before_tuple)))
 return rows
def local_original_input_bindings(root,report,original_prefix):
 checked=[]
 for name,wanted in report["inputs_before"].items():
  if not name.startswith(original_prefix+"/"):continue
  path=root/name[len(original_prefix)+1:]
  assert path.is_file(),name
  assert content(path)=={k:wanted[k] for k in ("bytes","sha256")},name
  original=wanted["physical"]
  mode=(original["mode"] if isinstance(original,dict) else original[2])&0o777
  assert path.stat().st_mode&0o777==mode,name
  checked.append(dict(original_path=name,member=path.relative_to(root).as_posix(),
                     bytes=wanted["bytes"],sha256=wanted["sha256"],mode=mode))
 return checked
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--originals",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 before=physical_inputs(a.originals)
 (a.output/"inputs-before.json").write_bytes(enc(before))
 nroot=a.originals/"native";troot=a.originals/"oracle"
 native=exact(nroot/"native-v1/report.json",NATIVE_REPORT)
 oracle=exact(troot/"torch-v1/report.json",TORCH_REPORT)
 matrix=exact(nroot/"matrix.json",(9931,MATRIX))
 assert (troot/"matrix.json").read_bytes()==(nroot/"matrix.json").read_bytes()
 for root,report,sub in [(nroot,native,"native"),(troot,oracle,"torch")]:
  terminal=json.loads((root/(sub+"-control-v1/terminal.json")).read_bytes())
  assert terminal["exit_code"]==0 and not terminal["timed_out"] and terminal["stdout_eof"] and terminal["stderr_eof"]
  assert terminal["stderr"]["bytes"]==0
  for stream in ("stdout","stderr"):
   assert content(root/(sub+"-control-v1/"+stream+".bin"))=={k:terminal[stream][k] for k in ("bytes","sha256")}
  journal=[json.loads(line) for line in (root/(sub+"-v1/cases.jsonl")).read_text().splitlines()]
  assert journal==report["cases"] and len(journal)==8
 local_bindings=local_original_input_bindings(nroot,native,"/var/tmp/HeptaTorch-relu-sqrt-peer-edge-native-ffb9-v1")
 local_bindings+=local_original_input_bindings(troot,oracle,"/var/tmp/HeptaTorch-relu-sqrt-peer-edge-v1")
 (a.output/"bound-local-inputs.json").write_bytes(enc(local_bindings))
 replay=execute_recorded_observer(nroot,matrix,native)
 result=compare(matrix,native,oracle)
 assert sum(r["frames"] for r in replay)==600
 assert result["passed"]==6 and result["status"]=="FAIL_TORCH_FAILURE_PREFIX_PARITY"
 failures={r["name"]:[d["label"] for d in r["differences"]] for r in result["cases"] if r["differences"]}
 assert failures=={"relu_saved_output_mutation":["output-grad-1/tensor-presence"],
                   "sqrt_saved_output_mutation":["output-grad-1/tensor-presence"]}
 assert not result["nan_payload_bit_differences"]
 (a.output/"comparison.json").write_bytes(enc(result))
 (a.output/"observer-replay.json").write_bytes(enc(dict(status="PASS_COMPLETE_RECORDED_EXECUTION_REPLAY",
   cases=replay,frames=600,original_observer_checks=168,native_process_started=False,torch_process_started=False,
   stack_trace_text_retained_in_originals=True)))
 after=physical_inputs(a.originals);assert before==after
 (a.output/"inputs-after.json").write_bytes(enc(after))
 report=dict(schema="heptatorch.relu-sqrt.peer-eight.portable-verification.v2",
   original_files_physical_unchanged=len(before),local_actual_input_bindings=len(local_bindings),
   external_ELF_source_objects_and_Torch_installation_restored=False,
   status="PASS_COMPLETE_CUSTODY_AND_REPLAY",comparison_status=result["status"],
   comparison_passed=6,comparison_total=8,comparison_checks=result["total_checks"],
   paired_tensor_observations=result["paired_tensor_observations"],paired_raw_bytes=result["paired_raw_bytes"],
   native_process_started=False,torch_process_started=False,
   actual_historical_native_sessions=8,actual_historical_native_frames=600,
   complete_recorded_observer_replayed=True,all_response_parsers_and_request_bytes_checked=True,
   comparison=content(a.output/"comparison.json"),replay=content(a.output/"observer-replay.json"),
   source33_qualified=False,default_promoted=False,global_owner_qualified=False)
 (a.output/"report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
