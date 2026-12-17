#!/usr/bin/env python3
"""Zero-child replay of every original48 actual request, response and whole Owner."""
import argparse,gzip,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("project","native","reference","reference-report","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args()
 if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("actual -I -S -B pure entry")
 forbidden=[]
 def audit(event,args):
  denied=event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","os.forkpty","os.exec","pty.spawn") or event.startswith(("socket.","ctypes."))
  denied=denied or (event=="import" and str(args[0]).split(".")[0]=="torch")
  if denied:forbidden.append(event);raise RuntimeError("no process/Torch/network in full pure replay: "+event)
 sys.addaudithook(audit)
 c=load(HERE/"core.py","normal48_pure_core");m=c.modules(a.project);rows,checks=c.reference(a.reference,a.reference_report,m["model"])
 c.need(not a.output.exists(),"new complete pure output");a.output.mkdir(parents=True)
 actual=json.loads((a.native/"report.json").read_bytes())
 c.need(actual["cases"]==48 and len(actual["rows"])==48 and actual["full48_normal_recipes_executed"] is True,"entire actual original48 population")
 inputs={str(x):c.pin(x) for x in sorted({*HERE.glob("*.py"),*HERE.glob("*.json"),*(a.project/n for n in m["common"].PINS),a.project/"tests/rankn_inplace_not_v1/common.py",a.reference,a.reference_report,*[q for q in a.native.rglob("*") if q.is_file()]})}
 for path,want in actual["inputs"].items():c.need(c.pin(Path(path))==want,"every exact original native input still complete")
 reader=m["cas"].Reader(a.native/"owner-cas");checked=0;raw_bytes=0
 class CasReadback:
  def put(self,raw):
   nonlocal checked,raw_bytes
   digest=hashlib.sha256(raw).hexdigest();c.need(reader.get(digest,len(raw))==raw,"every full pure Owner rebind");checked+=1;raw_bytes+=len(raw);return digest
 class Replay:
  def __init__(self,row):
   self.row=row;self.frames=0;self.owner_index=0;self.frame_index=0;self.exit_code=None
  def owner(self):
   c.need(self.owner_index<len(self.row["observations"]),"no unrecorded Owner request")
   x=self.row["observations"][self.owner_index];self.owner_index+=1;c.need(x["frame"]==self.frames,"whole Owner phase")
   return dict(pointer=x["pointer"],length=x["length"],live=x["live"],bytes=reader.get(x["owner_sha256"],x["length"]))
  def exchange(self,request):
   c.need(self.frame_index<len(self.row["frames"]),"no unrecorded frame")
   x=self.row["frames"][self.frame_index];self.frame_index+=1
   c.need(x["frame"]==self.frames+1 and bytes.fromhex(x["request_hex"])==request and hashlib.sha256(request).hexdigest()==x["request_sha256"],"every exact actual native request")
   response=bytes.fromhex(x["response_hex"]);c.need(hashlib.sha256(response).hexdigest()==x["response_sha256"],"complete actual response")
   self.frames=x["frame"];return response
  def finish(self):
   t=self.row["terminal"];c.need(t["complete_transport_finish_returned"] and t["exit_code"]==0 and t["stdin_EOF"] and t["stdout_EOF"] and t["stderr_EOF"],"original complete dual EOF and successful native exit")
   c.need(self.frame_index==len(self.row["frames"])==t["frames"] and self.owner_index==len(self.row["observations"]),"all actual frames and Owner endpoints consumed")
   self.exit_code=t["exit_code"]
 results=[]
 for index,(reference,old) in enumerate(zip(rows,actual["rows"],strict=True)):
  c.need(old["id"]==reference["id"] and old["original_recipe"]==reference["original_recipe"],"exact original finite case")
  original_path=a.native/"sessions"/("case-%02d"%index)
  c.need(json.loads((original_path/"result.json").read_bytes())==old,"complete native row independently bound")
  frame_rows=[json.loads(x) for x in (original_path/"frames.jsonl").read_text().splitlines()]
  c.need(frame_rows==old["frames"],"all physical frame records")
  requests=(original_path/"transport/requests.frames.bin").read_bytes();responses=(original_path/"transport/responses.frames.bin").read_bytes();rq=rs=0
  import struct
  for f in frame_rows:
   req=bytes.fromhex(f["request_hex"]);rsp=bytes.fromhex(f["response_hex"])
   req_frame=b"HTOWNR01"+struct.pack("<Q",len(req))+req;rsp_frame=b"HTOWNS01"+struct.pack("<Q",len(rsp))+rsp
   c.need(requests[rq:rq+len(req_frame)]==req_frame and responses[rs:rs+len(rsp_frame)]==rsp_frame,"all complete physical transport bytes")
   rq+=len(req_frame);rs+=len(rsp_frame)
  c.need(rq==len(requests) and rs==len(responses),"both complete transport EOFs")
  new=c.execute_case(m,Replay(old),CasReadback(),reference)
  c.need(json.dumps(new,sort_keys=True)==json.dumps(old,sort_keys=True),"all original numerical, identity, Owner and release decisions unchanged")
  result=dict(id=old["id"],frames=len(old["frames"]),complete_Owner_observations=len(old["observations"]),gaps=len(old["gaps"]),native_blocked=old["blocked"],native_error=old["error"],identical_original_decisions=True)
  results.append(result);c.dump(a.output/("case-%02d.json"%index),result)
 owner_files={x.stem for x in (a.native/"owner-cas/owners").glob("*.json")};block_files={x.name[:-3] for x in (a.native/"owner-cas/blocks").glob("*.gz")}
 c.need(reader.used_owners==owner_files and reader.used_blocks==block_files,"entire physical CAS population consumed")
 c.need(not forbidden and all(c.pin(Path(x))==v for x,v in inputs.items()),"all complete pure inputs unchanged and no forbidden event")
 result=dict(schema="heptatorch.original48.normal-API.whole-pure.v1",status="PASS_COMPLETE_ORIGINAL48_NATIVE_RECORD_REPLAY",cases=48,rows=results,frames=sum(x["frames"] for x in results),complete_Owner_observations=checked,cumulative_raw_Owner_bytes=raw_bytes,unique_owners=len(reader.used_owners),unique_blocks=len(reader.used_blocks),inputs=inputs,actual_pid=os.getpid(),actual_argv=sys.orig_argv,process_events=0,Torch_import_events=0,native_children_started=0,original_native_failures_preserved=actual["failed"],original_observed_gaps=actual["observed_gaps"],original_native_numerical_PASS=not actual["failed"],complete_AD_owner_semantic_model=False,runtime_qualified=False)
 c.dump(a.output/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("rows","inputs","actual_argv","original_native_failures_preserved")}),flush=True)
if __name__=="__main__":main()
