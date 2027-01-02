#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import base64
def main():
 a=args(("run-id","attempt"));bounded(30,45,268435456);need(a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one current observed identity")
 names=["recovery-bind-process/TERMINAL.json","recovery-controls/BIND_ADMISSION.json","preflight-process/TERMINAL.json","restore-process/TERMINAL.json","source-process/TERMINAL.json","final-process/TERMINAL.json","final/REPORT.json"]
 for stage in("bootstrap","native","machine","paired"):names.extend(["prepare-"+stage+"-process/TERMINAL.json","launch-"+stage+"/TERMINAL.json",stage+"/CI_STAGE_REPORT.json"])
 captured=[]
 origin=RECOVERY/"controls"
 if origin.exists():
  need(not origin.is_symlink(),"ordinary actual recovery records root")
  for path in sorted(origin.rglob("*")):
   need(not path.is_symlink(),"ordinary actual recovery record")
   if not path.is_file():continue
   raw,row=read(path,cap=8388608);relative_name=path.relative_to(origin).as_posix()
   written=put(relative(a.root/"recovered-original-records",relative_name),raw,stat.S_IMODE(path.stat().st_mode))
   captured.append({"original":row,"artifact_copy":written,"original_bytes_equal":True})
 put(a.root/"recovered-original-records/COMPLETE_RECORD_CUSTODY.json",{"records":captured,"original_records_modified":False,"head":a.head,"run_id":a.run_id,"attempt":1})
 result=[];total=0
 for name in names:
  p=relative(a.root,name)
  if not p.exists():result.append({"name":name,"observed":"absent-at-log-capture"});continue
  b,row=read(p,cap=8388608);v=parse(b);record={"name":name,"content":pin(b),"status":v.get("status"),"head":a.head,"run_id":a.run_id,"attempt":1}
  if len(b)<=16384:record["complete_original_base64"]=base64.b64encode(b).decode()
  else:record["complete_original_body_location"]="same-name member in complete Actions artifact"
  line=json.dumps(record,sort_keys=True,separators=(",",":"));total+=len(line.encode())+1;need(total<=1048576,"bounded complete summary log transport");print("HEPTATORCH_REL8_D7_OBSERVED "+line,flush=True);result.append(record)
 recheck();report={"schema":"heptatorch.rel8-exact-D7.formal-ci.small-observed-log.v1","status":"PASS_BOUNDED_OBSERVED_METADATA_LOG","records":result,"recovered_original_record_copies":captured,"logged_encoded_bytes":total,"complete_outputs_retained_in_artifact":True,"native_or_model_executed":False}
 put(a.root/"small-log/REPORT.json",report);signal.alarm(0)
if __name__=="__main__":main()
