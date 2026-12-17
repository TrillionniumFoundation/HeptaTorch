#!/usr/bin/env python3
"""Replay every mixed48 request, response and complete Owner without a child."""
import argparse,hashlib,importlib.util,json,os,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("observer","project","native","reference","reference-pins","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args()
 if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("actual -I -S -B pure entry")
 forbidden=[]
 def audit(event,args):
  denied=event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","os.forkpty","os.exec","pty.spawn") or event.startswith(("socket.","ctypes."))
  denied=denied or (event=="import" and str(args[0]).split(".")[0]=="torch")
  if denied:forbidden.append(event);raise RuntimeError("no process/Torch/network in full pure replay: "+event)
 sys.addaudithook(audit)
 n=load(HERE/"native.py","mixed48_complete_native_source")
 c=load(a.observer/"core.py","mixed48_original_pure_core");c.need(c.pin(a.observer/"core.py")==n.CORE,"complete original core")
 m=c.modules(a.project);references,refproof=n.reference(c,a.reference,a.reference_pins)
 c.need(not a.output.exists(),"new complete pure output");a.output.mkdir(parents=True)
 actual=json.loads((a.native/"report.json").read_bytes())
 c.need(actual["schema"]=="heptatorch.f64-mixed48.finite-native.v1" and actual["cases"]==len(actual["rows"])==len(references)==48,"entire actual mixed48 population")
 c.need(actual["reference"]==refproof,"same complete actual fixed reference")
 paths={*HERE.iterdir(),*a.observer.iterdir(),*(a.project/name for name in m["common"].PINS),a.project/"tests/rankn_inplace_not_v1/common.py",a.reference_pins}
 paths|={f for root in (a.reference,a.native) for f in root.rglob("*") if f.is_file()}
 inputs={str(f):c.pin(f) for f in sorted(paths)}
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
 for index,(reference,old) in enumerate(zip(references,actual["rows"],strict=True)):
  c.need(old["spec"]==reference["spec"],"same complete actual48 finite input")
  directory=a.native/"sessions"/("case-%02d"%index)
  c.need(json.loads((directory/"result.json").read_bytes())==old,"whole native row independently bound")
  # v1 recorded every frame in result.json and both complete binary streams.
  # Bind the recorded fields directly to those actual streams below; do not
  # invent a missing frames.jsonl or relabel a newly derived file as original.
  frames=old["frames"]
  c.need(isinstance(frames,list),"complete original recorded frame population")
  requests=(directory/"transport/requests.frames.bin").read_bytes();responses=(directory/"transport/responses.frames.bin").read_bytes();rq=rs=0
  for frame in frames:
   req=bytes.fromhex(frame["request_hex"]);rsp=bytes.fromhex(frame["response_hex"])
   rf=b"HTOWNR01"+struct.pack("<Q",len(req))+req;sf=b"HTOWNS01"+struct.pack("<Q",len(rsp))+rsp
   c.need(requests[rq:rq+len(rf)]==rf and responses[rs:rs+len(sf)]==sf,"all complete physical transport bytes");rq+=len(rf);rs+=len(sf)
  c.need(rq==len(requests) and rs==len(responses),"both complete transport EOFs")
  new=n.execute_case(c,m,Replay(old),CasReadback(),reference)
  c.need(json.dumps(new,sort_keys=True)==json.dumps(old,sort_keys=True),"all numerical, alias, Owner and release decisions unchanged")
  result=dict(name=old["spec"]["name"],frames=len(old["frames"]),complete_Owner_observations=len(old["observations"]),gaps=len(old["gaps"]),native_blocked=old["blocked"],native_error=old["error"],identical_original_decisions=True)
  results.append(result);c.dump(a.output/("case-%02d.json"%index),result)
 owner_files={x.stem for x in (a.native/"owner-cas/owners").glob("*.json")};block_files={x.name[:-3] for x in (a.native/"owner-cas/blocks").glob("*.gz")}
 c.need(reader.used_owners==owner_files and reader.used_blocks==block_files,"entire physical CAS population consumed")
 c.need(not forbidden and all(c.pin(Path(path))==value for path,value in inputs.items()),"all complete pure inputs unchanged and no forbidden event")
 report=dict(schema="heptatorch.f64-mixed48.whole-pure.v2",status="PASS_COMPLETE_MIXED48_NATIVE_RECORD_REPLAY",cases=48,rows=results,frames=sum(r["frames"] for r in results),complete_Owner_observations=checked,cumulative_raw_Owner_bytes=raw_bytes,unique_owners=len(reader.used_owners),unique_blocks=len(reader.used_blocks),inputs=inputs,actual_pid=os.getpid(),actual_argv=sys.orig_argv,process_events=0,Torch_import_events=0,native_children_started=0,original_native_failures_preserved=actual["failed"],original_observed_gaps=actual["observed_gaps"],original_native_numerical_PASS=not actual["failed"],complete_AD_owner_semantic_model=False,runtime_qualified=False)
 c.dump(a.output/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k not in ("rows","inputs","actual_argv")}),flush=True)
if __name__=="__main__":main()
