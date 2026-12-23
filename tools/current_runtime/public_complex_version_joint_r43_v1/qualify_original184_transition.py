"""Complete original complex184 semantics and record the separate metadata protocol transition."""
import argparse,sys,traceback
from pathlib import Path
IMAGE={"bytes":15155200,"sha256":"272ce54e345e89822bc65c7c3ce32d105e2325376cffaf3f02ca54adc4beef1f"}
PRIOR={"bytes":14733,"sha256":"10c4700a2b53dc0216223fc2bdd7b0313a2c451e6e0691e4b3f39c7a9a62039e"}
TRANSPORT={"bytes":11422,"sha256":"2ec64ccd5975f54b0143390f4b034a4ed1a22f27a00f553a0e4cc1c3d8a786e2"}
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for key in("prior","historical-fill16","output"):ap.add_argument("--"+key,type=Path,required=True)
 a=ap.parse_args();prior=a.prior;pkg=prior/"bound-joint";out=a.output
 sys.path.insert(0,str(pkg));import public_common as c
 c.guard();c.direct(prior);c.direct(a.historical_fill16);c.direct(out);c.need(not out.exists(),"fresh output");out.mkdir(mode=0o700)
 report={"schema":1,"status":"FAILURES_PRESERVED","full_pytorch_rewrite_complete":False};errors=[];phases=[]
 def attempt(label,fn):
  try:return fn()
  except BaseException as e:
   error={"stage":label,"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()};errors.append(error);c.put(out/(label+"-failure.json"),c.encoded(error));return None
 def phase(label,args,timeout=900):
  result=c.phase(out,label,[sys.executable,"-I","-S","-B"]+[str(x)for x in args],timeout);phases.append(result);return result
 try:
  here=Path(__file__).resolve().parent;c.read(Path(__file__).resolve());fb=c.parse(c.read(here/"TRANSITION_INPUTS.json")[0])
  framing=c.module(here/"frame_audit.py",fb["frame_audit.py"],"complex_frame_transition")
  prior_raw,prior_pin=c.read(prior/"report.json",PRIOR);old=c.parse(prior_raw)
  c.need(old["status"]=="FAIL"and old["all_inputs_unchanged"],"original failed frame gate preserved")
  idx=c.index(pkg,"95f24ecab695276ed137fe7f8784a5a7214a8c936b323477a5f0f8642ecf6a4b")
  for name,p in idx["source_outputs"].items():c.read(prior/"source-binding"/c.relative(name),p)
  profile=c.parse(c.read(prior/"focused/fill16/profile.json")[0]);products=profile["products"]
  c.need({k:products["image"][k]for k in("bytes","sha256")}==IMAGE,"fixed V6 image")
  for p in products.values():c.read(Path(p["path"]),p)
  modules=idx["modules"];client=prior/"source-binding/client/heptatorch"
  c.need(len(modules)==14 and {x.name for x in client.iterdir()}==set(modules),"complete14 client")
  for n,p in modules.items():c.read(client/n,p)
  original=c.read(prior/"originals/rankn_f64_complex_joint_r40_v1/run_fill16.py",{"bytes":6775,"sha256":"fcf0c3ad532ce92a80f5431de2fe648c0bd727d06bf84ceb6f331953c096e2c0"})[0]
  c.need(original.count(b'c.need(frames==commands==712,"original complete fill frame/command population")')==1,"old strict frame predicate unchanged")
  frame_gate={"status":"FAILURES_PRESERVED","original_report":prior_pin,"predicate":"frames == commands == 712","actual_frames":608,"actual_commands":712,"predicate_modified":False}
  c.put(out/"original-frame-gate.json",c.encoded(frame_gate));c.put(out/"inputs-before.json",c.encoded(c.WATCH))
  construct=[p for p in old["populations"]if p["name"]=="complex_construction_and_refusal32"]
  c.need(len(construct)==1 and construct[0]["cases"]==construct[0]["passed"]==construct[0]["lifetime_passed"]==construct[0]["wire_replay_passed"]==32 and construct[0]["failed"]==0,"all original32")
  alias=c.parse(c.read(prior/"focused/alias64-comparison/report.json")[0])
  c.need(alias["status"]=="PASS_EXACT_FROZEN_ACTUAL_TORCH_ALIAS64"and alias["positive_passed"]==alias["packet_refusals"]==32 and alias["lifetime_cases_passed"]==64 and alias["observation_fields_compared"]==416 and alias["complete_payload_bytes_compared"]==8162880 and alias["full_saved_wire_bytes_equal"],"all original alias64")
  fill16=prior/"focused/fill16";ref=idx["fill16"]["reference"];reference=prior/"evidence/alias"/c.relative(ref["rows"]["member"])
  c.read(reference,ref["rows"]);actual=c.parse(c.read(prior/"evidence/alias"/c.relative(ref["report"]["member"]),ref["report"])[0])
  c.need(actual["status"]=="PASS_ACTUAL_TORCH_REFERENCE"and actual["cases"]==16,"original actualTorch16")
  attempt("fill16-comparison",lambda:phase("fill16-comparison",[pkg/"fill16/source/compare.py","--reference",reference,"--candidate",fill16/"native/case-results.jsonl","--output",out/"fill16-comparison"],180))
  transport=c.module(pkg/"fill16/source/transport.py",TRANSPORT,"complex_protocol")
  transition=attempt("metadata-protocol-transition",lambda:framing.audit(c,transport,a.historical_fill16,fill16/"native",idx["fill16"]["qualified_rows"],out))
  def capacity():
   fill=out/"fill72";fill.mkdir();fi=idx["fill72"];evidence=prior/"evidence/fill72"
   reference=c.read(evidence/c.relative(fi["reference"]["member"]),fi["reference"])[1];fixture=c.read(pkg/"fill72/FIXTURE_INPUTS.json",fi["fixture_index"])[1]
   profile={"schema":"heptatorch.complex-fill72.profile.r40.v1","fixture":fixture,"bindings":str(client),"modules":modules,"products":products};pp=c.put(fill/"profile.json",c.encoded(profile))
   runner=[pkg/"fill72/source/runner.py","--profile",fill/"profile.json","--profile-sha256",pp["sha256"]]
   attempt("fill72-native",lambda:phase("fill72-native",runner+["--output",fill/"native","--mode","native"]))
   attempt("fill72-replay",lambda:phase("fill72-replay",runner+["--output",fill/"replay","--mode","replay","--replay",fill/"native"]))
   attempt("fill72-comparison",lambda:phase("fill72-comparison",[pkg/"fill72/source/compare.py","--reference",reference["path"],"--candidate",fill/"native/case-results.jsonl","--output",fill/"comparison"],180))
   nr=c.parse(c.read(fill/"native/report.json")[0]);rr=c.parse(c.read(fill/"replay/report.json")[0]);comp=c.parse(c.read(fill/"comparison/report.json")[0])
   for row in(nr,rr):c.need(row["status"]=="PASS_NATIVE_OBSERVATIONS"and row["captured"]==row["lifetime_pass_count"]==row["complete_protocol_sessions"]==72 and row["raised"]==0 and row["all_inputs_bytes_and_nine_fields_unchanged"],"all72 original lifecycle/protocol")
   c.need(nr["native_processes"]==72 and rr["native_processes"]==0 and rr["full_saved_wire_observation_bytes_equal"],"all72 exact saved wire")
   fresh=c.read(fill/"native/case-results.jsonl")[0];replay=c.read(fill/"replay/case-results.jsonl")[0];frozen=c.read(evidence/c.relative(fi["native72_observations"]["member"]),fi["native72_observations"])[0]
   c.need(fresh==replay==frozen,"whole original frozen72 observation bytes")
   c.need(comp["status"]=="PASS"and comp["cases"]==comp["passed"]==72 and comp["failed"]==0 and comp["compared_fields"]==14832 and comp["float_tolerance"]is None and comp["expected_fields_dropped"]is False,"all original14832 fields")
   return {"name":"complex_fill_capacity72","cases":72,"passed":72,"failed":0,"lifetime_passed":72,"wire_replay_passed":72,"compared_fields":14832}
  capacity_result=attempt("fill72-gates",capacity)
  def finish16():
   nr=c.parse(c.read(fill16/"native/report.json")[0]);rr=c.parse(c.read(fill16/"replay/report.json")[0]);comp=c.parse(c.read(out/"fill16-comparison/report.json")[0])
   for row in(nr,rr):c.need(row["status"]=="PASS_NATIVE_OBSERVATIONS"and row["captured"]==row["lifetime_pass_count"]==row["complete_protocol_sessions"]==16 and row["raised"]==0,"all original16 lifecycle")
   c.need(rr["full_saved_wire_observation_bytes_equal"]and comp["status"]=="PASS"and comp["passed"]==16 and comp["failed"]==0 and comp["compared_fields"]==3296 and comp["float_tolerance"]is None and comp["expected_fields_dropped"]is False,"all original3296 exact fields")
   return {"name":"complex_fill16","cases":16,"passed":16,"failed":0,"lifetime_passed":16,"wire_replay_passed":16,"compared_fields":3296,"native_frames":608,"native_commands":712}
  fill16_result=attempt("fill16-gates",finish16);c.unchanged();after=c.put(out/"inputs-after.json",c.encoded(c.WATCH))
  populations=construct+[{"name":"complex_alias64","cases":64,"passed":64,"failed":0,"lifetime_passed":64,"wire_replay_passed":64,"compared_fields":416},fill16_result,capacity_result]
  report.update(status="PASS_ORIGINAL184_SEMANTICS_AND_EXPLICIT_METADATA_PROTOCOL_TRANSITION"if not errors and transition else"FAILURES_PRESERVED",populations=populations,image=IMAGE,client=modules,inputs=after,all_inputs_unchanged=True,original_frame_gate=frame_gate,metadata_protocol_transition=None if transition is None else c.read(out/"metadata-protocol-transition.json")[1],all_original_observers_expected_and_numerical_policies_unchanged=True,cases=184,phases=phases,errors=errors)
 except BaseException as e:
  errors.append({"stage":"entry","type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()});report.update(errors=errors,phases=phases)
  try:c.unchanged();report["inputs"]=c.put(out/"inputs-after-failure.json",c.encoded(c.WATCH));report["all_inputs_unchanged"]=True
  except BaseException as nested:report["input_validation_error"]=str(nested)
 rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"errors":errors,"populations":report.get("populations")}).decode(),flush=True)
 raise SystemExit(0 if report["status"].startswith("PASS_")else 2)
if __name__=="__main__":main()
