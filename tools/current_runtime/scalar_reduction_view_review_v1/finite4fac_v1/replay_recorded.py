"""Re-evaluate frozen scalar-view assertions against complete recorded wire frames."""
import argparse,hashlib,importlib.util,json,os,shutil,struct,subprocess,sys,threading,weakref
from pathlib import Path
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--record-root",type=Path,required=True);p.add_argument("--actual-name",required=True);p.add_argument("--expected-status",choices=["PASS","FAIL"],required=True);p.add_argument("--native-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.record_root.resolve();assert not a.output.exists()
 matrix_raw=(root/"matrix.json").read_bytes();assert hashlib.sha256(matrix_raw).hexdigest()=="108d45422d6f84935495706776717fccc7bba5038d8bf7d769ad7c298c88b201"
 assert hashlib.sha256((root/"run.py").read_bytes()).hexdigest()=="ce3d0fb1b4c0bc1112fdbb109c6fbe7015ce7512321fbd9edc0218b9f03573e3"
 matrix=json.loads(matrix_raw);report=json.loads((root/a.actual_name/"report.json").read_bytes())
 assert report["status"]==a.expected_status and report["total"]==8
 assert report["inputs_before"]==report["inputs_after"]
 for name in ("torch_executed","hia_modified","native_rebuilt","default_qualified","source33_qualified","global_ownership_qualified"):assert report[name] is False
 native=[v for k,v in report["inputs_before"].items() if Path(k).name=="heptatorch"]
 assert len(native)==1 and native[0]["sha256"]==a.native_sha256
 native={k:native[0][k] for k in ("bytes","sha256")}
 for rel in ["run.py","record_tools.py","freeze_matrix.py","matrix.json","execute.py"]+[p.relative_to(root).as_posix() for p in sorted((root/"bindings/heptatorch").glob("*.py"))]:
  old=[v for k,v in report["inputs_before"].items() if k.endswith("/"+rel)];assert len(old)==1 and pin((root/rel).read_bytes())=={k:old[0][k] for k in ("bytes","sha256")}
 regenerated=a.output.with_suffix(".matrix");regenerated.mkdir(parents=True,exist_ok=False)
 shutil.copyfile(root/"freeze_matrix.py",regenerated/"freeze_matrix.py")
 mathematical=subprocess.run([sys.executable,"-I","-S","-B",str(regenerated/"freeze_matrix.py")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
 assert mathematical.returncode==0 and mathematical.stdout==mathematical.stderr==b"" and (regenerated/"matrix.json").read_bytes()==matrix_raw
 runner=module("frozen_scalar_view_runner",root/"run.py")
 from heptatorch import _native as N
 from heptatorch import _tensor as T
 assert Path(N.__file__).resolve()==root/"bindings/heptatorch/_native.py"
 class Replay(N.NativeSession):
  def __init__(self,directory):
   self._closed=False;self.events=(directory/"frames.jsonl").open("r");self.requests=(directory/"requests.frames.bin").open("rb");self.responses=(directory/"responses.frames.bin").open("rb");self.count=0
  def exchange(self,body,*,expected_opcodes=None):
   assert not self._closed and len(body)<=N.MAX_BODY_BYTES
   event=json.loads(next(self.events));self.count+=1;assert event["frame"]==self.count
   q=self.requests.read(event["request"]["bytes"]);r=self.responses.read(event["response"]["bytes"])
   assert pin(q)==event["request"] and pin(r)==event["response"]
   assert q==b"HTOWNR01"+struct.pack("<Q",len(body))+bytes(body)
   magic,n=struct.unpack_from("<8sQ",r);assert magic==b"HTOWNS01" and n==len(r)-16 and 32<=n<=N.MAX_BODY_BYTES
   try:result=N._parse_response(r[16:])
   except N.NativeError as error:
    assert error.status==event["status"] and error.status!=0;raise
   assert event["status"]==0
   if expected_opcodes is not None:assert tuple(x.opcode for x in result)==tuple(map(N._word,expected_opcodes))
   return result
  def close(self):
   assert not self.events.read(1) and not self.requests.read(1) and not self.responses.read(1)
   self.events.close();self.requests.close();self.responses.close();self._closed=True
 assert [json.loads(x) for x in (root/a.actual_name/"cases.jsonl").read_text().splitlines()]==report["cases"]
 cases=[];frames=checks=0
 for case,old in zip(matrix["cases"],report["cases"],strict=True):
  assert case["name"]==old["name"] and not old.get("context_error") and not old.get("transport_error")
  directory=root/a.actual_name/case["name"];trace=runner.R.verify_transport(directory,native)
  assert trace["frames"]==old["transport"]["frames"] and trace["terminal"]==old["transport"]["terminal"]
  for name,value in old["transport"]["originals"].items():assert {k:value[k] for k in ("bytes","sha256")}=={k:trace["originals"][name][k] for k in ("bytes","sha256")}
  replay=Replay(directory);session=T.TensorSession.__new__(T.TensorSession);session.native=replay;session._gate=threading.RLock();session._tensors=weakref.WeakValueDictionary()
  row=dict(name=case["name"],status="FAIL",stage="start");summary=None
  try:runner.run_case(session,case,row);row["status"]="PASS"
  except BaseException as error:
   typ=type(error);qualified=typ.__name__ if typ.__module__=="builtins" else typ.__module__+"."+typ.__name__
   summary=qualified+": "+str(error)
   assert old["status"]=="FAIL" and summary==old["error"].strip().splitlines()[-1]
   row["audit_after_failure"]=session.audit()
  replay.close()
  assert row=={k:v for k,v in old.items() if k not in ("transport","error")}
  assert replay.count==trace["frames"];frames+=replay.count;checks+=len(row["checks"])
  cases.append(dict(name=case["name"],recorded_status=old["status"],stage=old["stage"],recorded_checks=len(row["checks"]),frames=replay.count,failure_summary=summary,same_complete_requests_responses=True,same_checks_observations_lifecycle=True))
 assert frames==report["total_frames"] and checks==report["total_checks"] and sum(x["recorded_status"]=="PASS" for x in cases)==report["passed"]
 result=dict(status="COMPLETE_RECORDED_WIRE_AND_FROZEN_ASSERTIONS_VERIFIED",recorded_status=report["status"],recorded_passed=report["passed"],recorded_total=8,checks=checks,frames=frames,cases=cases,native_executed=False,torch_executed=False,original_physical_ids_not_reused=True,frozen_matrix_regenerated_byte_exact=True,default_qualified=False,source33_qualified=False,global_ownership_qualified=False)
 a.output.write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
