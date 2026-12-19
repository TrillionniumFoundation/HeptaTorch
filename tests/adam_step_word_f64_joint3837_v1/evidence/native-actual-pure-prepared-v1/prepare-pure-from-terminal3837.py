"""Prepare the unchanged pure consumer from the complete actual native supervisor; never synthesize math data."""
import hashlib,json
from pathlib import Path
W=Path("/run/heptatorch-optimizer-joint3836-workbench-v1")
OUT=W/"joint3837-pure-request-v1"
ROOT="/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 oldraw=(W/"f64step-joint/pure-H-request.json").read_bytes();old=json.loads(oldraw)
 gate_raw=(W/"joint3837-source-successor-v2/source-gate-full.json").read_bytes();gate=json.loads(gate_raw)
 native_raw=(W/"joint3837-native-request-v1/actual-native-outer.json").read_bytes();native=json.loads(native_raw)
 need(pin(gate_raw)==dict(bytes=104131,sha256="e59c741d7bcf6ec7c1cb91769a271f7efc76ad6724860a81001cb16d4db8b3d2"),"whole actual99 source gate")
 need(pin(native_raw)==dict(bytes=26020,sha256="161f981fbdc7948de440f7259530385a4238a2e82dd62c6a4f972c10ab832145"),"whole actual native supervisor report")
 need(native["status"]=="PASS_COMPLETE_STEP_WORD_F64_NATIVE16_OBSERVATIONS"and native["cases"]==16 and native["cycles"]==128 and native["snapshots"]==3168 and native["frames"]==12744 and native["all_inputs_unchanged"]and native["whole_original_supervisor_unchanged"],"all actual native supervision gates")
 r=native["process"];need(r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and r["timeout_seconds"]==1200 and not any(r.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"entire original1200 native receipt")
 need(native["native"]==dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")and native["source"]==gate["source"],"current source and native binding")
 need(native["native_report"]==dict(bytes=4584217,sha256="806bb2055d5396c6bf89a3eb2c88c1b160c0c8a069655e3f97eaa5059b04d290"),"complete native math report pin from unchanged actual supervisor")
 need(gate["original_native_files"]==22 and gate["original_pure_files"]==25 and gate["all_original_source_checks_actually_executed"]and gate["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"all original source gates")
 q=json.loads(oldraw);need(q["timeout_seconds"]==1800 and q["host"]=="desktop","original outer timeout")
 q["cwd"]=ROOT;q["idempotency_key"]="heptatorch-F64step16-joint3837-retain800-pure-v1-after8bfe"
 args=q["args"];need(args[:3]==["-I","-S","-B"],"original interpreter flags");args[3]=ROOT+"/source-package/pure_guard.py"
 positions={args[i]:i+1 for i in range(4,len(args),2)}
 updates={"--root":ROOT,"--source-root":"/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source","--build-root":"/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v2/native-sampled-v1/build","--source-package":"/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package","--source-gate":ROOT+"/source-actual-v1/report.json","--source-gate-bytes":str(len(gate_raw)),"--source-gate-sha256":pin(gate_raw)["sha256"],"--source-lock-sha256":gate["source_index"]["sha256"],"--native-report-bytes":str(native["native_report"]["bytes"]),"--native-report-sha256":native["native_report"]["sha256"]}
 for name,value in updates.items():need(name in positions,"same whole request fields");args[positions[name]]=value
 for name in("--reference","--basis"):need(args[positions[name]]==old["args"][positions[name]],"unchanged original reference/basis")
 changes=[]
 for name in("cwd","idempotency_key"):changes.append(dict(pointer=[name],before=old[name],after=q[name]))
 for i,(before,after)in enumerate(zip(old["args"],q["args"],strict=True)):
  if before!=after:changes.append(dict(pointer=["args",i],before=before,after=after))
 value=json.loads(oldraw)
 for c in changes:
  row=value
  for k in c["pointer"][:-1]:row=row[k]
  need(row[c["pointer"][-1]]==c["before"],"whole forward field");row[c["pointer"][-1]]=c["after"]
 need(value==q,"complete forward request")
 for c in reversed(changes):
  row=value
  for k in c["pointer"][:-1]:row=row[k]
  need(row[c["pointer"][-1]]==c["after"],"whole reverse field");row[c["pointer"][-1]]=c["before"]
 need(value==old,"complete original request")
 request=(json.dumps(q,indent=2)+"\n").encode()
 inverse=dict(schema="heptatorch.f64-step16.joint3837.actual-terminal-pure-request-inverse.v1",original=pin(oldraw),derived=pin(request),changes=changes,whole_dictionary_forward_reverse=True,complete_actual_native_supervisor=pin(native_raw),native_math_report=native["native_report"],local_full_native_math_readback_pending=True,full_native_math_report_required_by_unchanged_pure_guard_and_comparator=True,original_outer_timeout_seconds=1800,original_worker_timeout_seconds=1200,original_fixed_reference_unchanged=True,original_pure25_unchanged=True,pure_job_started=False)
 files={"previous-request.json":oldraw,"request.json":request,"native-outer-original.json":native_raw,"source-gate-original.json":gate_raw,"request-inverse.json":(json.dumps(inverse,sort_keys=True,indent=2)+"\n").encode()}
 OUT.mkdir(parents=True,exist_ok=False)
 for name,b in files.items():
  with(OUT/name).open("xb")as f:f.write(b)
  (OUT/name).chmod(0o644)
 print(json.dumps(dict(status="PASS_REQUEST_PREPARATION_FROM_COMPLETE_ORIGINAL_NATIVE_TERMINAL_ONLY",request=pin(request),native_math_report=native["native_report"],edits=len(changes),no_native_or_Torch_rerun=True),sort_keys=True))
if __name__=="__main__":main()
