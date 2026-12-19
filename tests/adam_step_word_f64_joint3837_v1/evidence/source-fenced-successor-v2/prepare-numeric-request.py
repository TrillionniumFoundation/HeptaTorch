"""Derive one current observer/comparator request from its complete actual3836 predecessor."""
import argparse,hashlib,json
from pathlib import Path
OLD_ROOT="/tmp/HeptaTorch-F64-step16-joint3836-retain800-H-v1"
NEW_ROOT="/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2"
SOURCE_ROOT="/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source"
BUILD_ROOT="/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v2/native-sampled-v1/build"
SOURCE_PACKAGE="/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package"
NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("old-request","source-gate","source-index","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--mode",choices=("native","pure"),required=True);p.add_argument("--native-report",type=Path)
 a=p.parse_args();oldraw=a.old_request.read_bytes();old=json.loads(oldraw);gate_raw=a.source_gate.read_bytes();gate=json.loads(gate_raw);index=a.source_index.read_bytes()
 need(old["host"]=="desktop"and old["timeout_seconds"]==1800 and old["cwd"]==OLD_ROOT,"original outer budget and root")
 need(gate["status"]=="PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY"and gate["source_index"]==pin(index)and gate["native"]==NATIVE and gate["all_original_source_checks_actually_executed"]and gate["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"complete actual new source gate")
 need(gate["original_native_files"]==22 and gate["original_pure_files"]==25 and gate["planned_snapshots"]==3168 and gate["planned_frames"]==12744,"all original case/field source controls")
 d=json.loads(oldraw);d["cwd"]=NEW_ROOT;d["idempotency_key"]="heptatorch-F64step16-joint3837-retain800-"+a.mode+"-v1-"+pin(index)["sha256"][:12]
 args=d["args"];need(args[:3]==["-I","-S","-B"]and args[3]==OLD_ROOT+"/source-package/"+a.mode+"_guard.py","entire original guard entry");args[3]=NEW_ROOT+"/source-package/"+a.mode+"_guard.py"
 flags={args[i]:i+1 for i in range(4,len(args),2)};need(len(flags)==(len(args)-4)//2,"unique whole original arguments")
 replacements={"--root":NEW_ROOT,"--source-root":SOURCE_ROOT,"--build-root":BUILD_ROOT,"--source-package":SOURCE_PACKAGE,"--source-gate":NEW_ROOT+"/source-actual-v1/report.json","--source-gate-bytes":str(len(gate_raw)),"--source-gate-sha256":pin(gate_raw)["sha256"],"--source-lock-sha256":pin(index)["sha256"]}
 if a.mode=="pure":
  need(a.native_report is not None,"whole actual native report required");native_raw=a.native_report.read_bytes();native=json.loads(native_raw)
  need(native["status"]=="PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS"and native["native"]==NATIVE and native["source_gate"]==pin(index)and native["cases"]==16 and native["cycles"]==128 and native["snapshots"]==3168 and native["frames"]==12744 and native["failed_cases"]==[],"complete current native result")
  replacements.update({"--native-report-bytes":str(len(native_raw)),"--native-report-sha256":pin(native_raw)["sha256"]})
 for flag,value in replacements.items():need(flag in flags,"same original request field");args[flags[flag]]=value
 need(d["args"][flags["--basis"]]==old["args"][flags["--basis"]],"original complete basis unchanged")
 if a.mode=="pure":need(d["args"][flags["--reference"]]==old["args"][flags["--reference"]],"original whole58eb reference path unchanged")
 changes=[];before=json.loads(oldraw)
 for field in("cwd","idempotency_key"):
  changes.append(dict(pointer=[field],before=before[field],after=d[field]))
 for i,(b,v)in enumerate(zip(before["args"],d["args"],strict=True)):
  if b!=v:changes.append(dict(pointer=["args",i],before=b,after=v))
 x=json.loads(oldraw)
 for c in changes:
  z=x
  for k in c["pointer"][:-1]:z=z[k]
  need(z[c["pointer"][-1]]==c["before"],"exact complete request forward");z[c["pointer"][-1]]=c["after"]
 need(x==d,"entire current request forward")
 for c in reversed(changes):
  z=x
  for k in c["pointer"][:-1]:z=z[k]
  need(z[c["pointer"][-1]]==c["after"],"exact complete request reverse");z[c["pointer"][-1]]=c["before"]
 need(x==before,"entire original request reverse")
 data=(json.dumps(d,indent=2,ensure_ascii=False)+"\n").encode();out=a.output;out.mkdir(parents=True,exist_ok=False)
 rows={"previous-request.json":oldraw,"request.json":data,"source-gate.json":gate_raw,"source-index.json":index}
 inv=dict(schema="heptatorch.f64-step16.joint3837.original-request-inverse.v1",original=pin(oldraw),derived=pin(data),changes=changes,whole_dictionary_forward=True,whole_dictionary_reverse=True,original_outer_timeout_seconds=1800,original_phase_timeout_seconds=1200,no_producer_started=True)
 rows["request-inverse.json"]=(json.dumps(inv,sort_keys=True,indent=2)+"\n").encode()
 for name,b in rows.items():
  with(out/name).open("xb")as f:f.write(b)
  (out/name).chmod(0o644)
 print(json.dumps(dict(status="PASS_REQUEST_PREPARATION_ONLY",mode=a.mode,request=pin(data),edits=len(changes),source_index=pin(index),source_gate=pin(gate_raw),remote_job_started=False),sort_keys=True))
if __name__=="__main__":main()
