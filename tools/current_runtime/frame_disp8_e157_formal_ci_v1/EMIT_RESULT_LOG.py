#!/usr/bin/env python3
import base64,hashlib,json,os
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==11419 and hashlib.sha256(_RAW).hexdigest()=="4c8d06ced206aa738a8baf07e5304339b04a9734e00e1d22e283cfd881b4cd42"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
def main():
 a=args(("run-id","attempt"));bounded(30,45,268435456);need(a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one current observed identity")
 names=["preflight-process/TERMINAL.json","restore-process/TERMINAL.json","source-process/TERMINAL.json","final-process/TERMINAL.json","final/REPORT.json"]
 for stage in("bootstrap","native","machine","paired"):names.extend(["prepare-"+stage+"-process/TERMINAL.json","launch-"+stage+"/TERMINAL.json",stage+"/CI_STAGE_REPORT.json"])
 result=[];total=0
 for name in names:
  p=relative(a.root,name)
  if not p.exists():result.append({"name":name,"observed":"absent-at-log-capture"});continue
  b,row=read(p,cap=8388608);v=parse(b);record={"name":name,"content":pin(b),"status":v.get("status"),"head":a.head,"run_id":a.run_id,"attempt":1}
  if len(b)<=16384:record["complete_original_base64"]=base64.b64encode(b).decode()
  else:record["complete_original_body_location"]="same-name member in complete Actions artifact"
  line=json.dumps(record,sort_keys=True,separators=(",",":"));total+=len(line.encode())+1;need(total<=1048576,"bounded complete summary log transport");print("HEPTATORCH_DISP8_OBSERVED "+line,flush=True);result.append(record)
 recheck();report={"schema":"heptatorch.disp8-e157.formal-ci.small-observed-log.v1","status":"PASS_BOUNDED_OBSERVED_METADATA_LOG","records":result,"logged_encoded_bytes":total,"complete_outputs_retained_in_artifact":True,"native_or_model_executed":False}
 put(a.root/"small-log/REPORT.json",report);signal.alarm(0)
if __name__=="__main__":main()
